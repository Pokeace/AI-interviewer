import logging
import time

from django.db import transaction
from django.utils.timezone import now

from web.documents.rag.chunking import (
    build_index_version,
    chunk_interview_experience,
)
from web.documents.rag.config import get_rag_config
from web.documents.rag.vector_store import InterviewVectorStore
from web.documents.utils.custom_embeddings import CustomEmbeddings
from web.models.character import Character, InterviewRagStatus


logger = logging.getLogger(__name__)


def rag_status_payload(character, include_error=False):
    payload = {
        'status': character.interview_rag_status,
        'chunk_count': character.interview_rag_chunk_count,
        'indexed_at': (
            character.interview_rag_indexed_at.isoformat()
            if character.interview_rag_indexed_at else None
        ),
    }
    if include_error:
        payload['error'] = character.interview_rag_error
    return payload


def prepare_character_index(character):
    text = character.interview_experience_text or ''
    if not text.strip():
        character.interview_rag_status = InterviewRagStatus.EMPTY
        character.interview_rag_active_version = ''
        character.interview_rag_pending_version = ''
        character.interview_rag_chunk_count = 0
        character.interview_rag_indexed_at = None
        character.interview_rag_error = ''
        character.interview_rag_embedding_model = ''
    else:
        version = build_index_version(text)
        character.interview_rag_status = InterviewRagStatus.PENDING
        character.interview_rag_pending_version = version
        character.interview_rag_error = ''
    character.save(update_fields=[
        'interview_rag_status',
        'interview_rag_active_version',
        'interview_rag_pending_version',
        'interview_rag_chunk_count',
        'interview_rag_indexed_at',
        'interview_rag_error',
        'interview_rag_embedding_model',
    ])
    return character.interview_rag_pending_version


def _mark_index_error(character_id, version, exc):
    error_message = f'{type(exc).__name__}: {exc}'[:2000]
    with transaction.atomic():
        character = Character.objects.select_for_update().filter(pk=character_id).first()
        if not character or character.interview_rag_pending_version != version:
            return
        character.interview_rag_status = InterviewRagStatus.ERROR
        character.interview_rag_error = error_message
        character.save(update_fields=['interview_rag_status', 'interview_rag_error'])


def index_character_experience(
    character_id,
    expected_version=None,
    *,
    embedder=None,
    vector_store=None,
    raise_errors=False,
):
    config = get_rag_config()
    character = Character.objects.filter(pk=character_id).first()
    if not character:
        return {'status': 'missing'}
    if not character.interview_experience_text.strip():
        clear_character_vectors(character.id, vector_store=vector_store)
        return {'status': InterviewRagStatus.EMPTY}

    version = expected_version or character.interview_rag_pending_version
    if not version:
        return {'status': 'not-prepared'}
    if character.interview_rag_pending_version != version:
        if character.interview_rag_active_version == version:
            return {
                'status': InterviewRagStatus.READY,
                'version': version,
                'chunk_count': character.interview_rag_chunk_count,
            }
        return {'status': 'stale'}

    claimed = Character.objects.filter(
        pk=character.id,
        interview_rag_pending_version=version,
    ).exclude(
        interview_rag_status=InterviewRagStatus.INDEXING,
    ).update(
        interview_rag_status=InterviewRagStatus.INDEXING,
        interview_rag_error='',
    )
    if not claimed:
        return {'status': 'already-running'}

    store = vector_store or InterviewVectorStore()
    old_version = character.interview_rag_active_version
    started_at = time.perf_counter()
    try:
        chunks = chunk_interview_experience(
            character.interview_experience_text,
            character_id=character.id,
        )
        if not chunks:
            raise ValueError('面经没有产生可索引片段')
        embeddings = embedder or CustomEmbeddings()
        vectors = embeddings.embed_documents([chunk.embedding_text for chunk in chunks])
        chunk_count = store.write_version(
            character_id=character.id,
            document_version=version,
            source_name=character.interview_experience_name,
            chunks=chunks,
            vectors=vectors,
        )

        switched = False
        with transaction.atomic():
            locked = Character.objects.select_for_update().filter(pk=character.id).first()
            if locked and locked.interview_rag_pending_version == version:
                old_version = locked.interview_rag_active_version
                locked.interview_rag_active_version = version
                locked.interview_rag_pending_version = ''
                locked.interview_rag_status = InterviewRagStatus.READY
                locked.interview_rag_chunk_count = chunk_count
                locked.interview_rag_indexed_at = now()
                locked.interview_rag_error = ''
                locked.interview_rag_embedding_model = config.embedding_model
                locked.save(update_fields=[
                    'interview_rag_active_version',
                    'interview_rag_pending_version',
                    'interview_rag_status',
                    'interview_rag_chunk_count',
                    'interview_rag_indexed_at',
                    'interview_rag_error',
                    'interview_rag_embedding_model',
                ])
                switched = True

        if not switched:
            store.delete_version(character.id, version)
            return {'status': 'stale'}
        if old_version and old_version != version:
            try:
                store.delete_version(character.id, old_version)
            except Exception:
                logger.exception(
                    '删除旧面经索引失败 character_id=%s version=%s',
                    character.id,
                    old_version,
                )
        logger.info(
            '面经索引完成 character_id=%s version=%s chunks=%s duration_ms=%.2f',
            character.id,
            version,
            chunk_count,
            (time.perf_counter() - started_at) * 1000,
        )
        return {
            'status': InterviewRagStatus.READY,
            'version': version,
            'chunk_count': chunk_count,
        }
    except Exception as exc:
        logger.exception('面经索引失败 character_id=%s version=%s', character.id, version)
        _mark_index_error(character.id, version, exc)
        if raise_errors:
            raise
        return {'status': InterviewRagStatus.ERROR, 'error': str(exc)}


def request_character_index(character_id, *, force=False):
    character = Character.objects.get(pk=character_id)
    config = get_rag_config()
    if not config.enabled:
        character.interview_rag_status = InterviewRagStatus.DISABLED
        character.interview_rag_pending_version = ''
        character.interview_rag_error = ''
        character.save(update_fields=[
            'interview_rag_status',
            'interview_rag_pending_version',
            'interview_rag_error',
        ])
        return character
    version = prepare_character_index(character)
    if not version:
        return Character.objects.get(pk=character_id)

    if config.async_indexing:
        from web.tasks.interview_rag import index_character_rag

        def enqueue():
            try:
                index_character_rag.delay(character_id, version)
            except Exception as exc:
                logger.exception(
                    '提交面经索引任务失败 character_id=%s version=%s',
                    character_id,
                    version,
                )
                _mark_index_error(character_id, version, exc)

        transaction.on_commit(enqueue)
    else:
        index_character_experience(character_id, version)
    return Character.objects.get(pk=character_id)


def clear_character_vectors(character_id, *, vector_store=None):
    try:
        (vector_store or InterviewVectorStore()).delete_character(character_id)
    except Exception:
        logger.exception('清理面经向量失败 character_id=%s', character_id)


def deactivate_character_rag(character):
    character.interview_rag_status = InterviewRagStatus.EMPTY
    character.interview_rag_active_version = ''
    character.interview_rag_pending_version = ''
    character.interview_rag_chunk_count = 0
    character.interview_rag_indexed_at = None
    character.interview_rag_error = ''
    character.interview_rag_embedding_model = ''
    character.save(update_fields=[
        'interview_rag_status',
        'interview_rag_active_version',
        'interview_rag_pending_version',
        'interview_rag_chunk_count',
        'interview_rag_indexed_at',
        'interview_rag_error',
        'interview_rag_embedding_model',
    ])
    clear_character_vectors(character.id)
