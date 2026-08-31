import logging
import time

from django.conf import settings

from web.documents.rag.schemas import RetrievedChunk
from web.documents.rag.vector_store import InterviewVectorStore
from web.documents.utils.custom_embeddings import CustomEmbeddings
from web.models.friend import Message


logger = logging.getLogger(__name__)


def build_retrieval_query(friend, current_message):
    previous = Message.objects.filter(friend=friend).order_by('-id').first()
    previous_question = previous.output if previous else ''
    current_message = (current_message or '').strip()
    if len(current_message) < 12:
        goal = '从真实面经中选择适合作为开场或继续面试的核心问题'
    else:
        goal = '寻找最适合根据候选人当前回答继续追问或验证的真实面经问题'
    return (
        f'岗位方向：{friend.character.profile[:1000]}\n'
        f'上一轮面试官问题：{previous_question[:1000] or "暂无"}\n'
        f'候选人当前回答：{current_message[:1500] or "暂无"}\n'
        f'目标：{goal}'
    )


def select_chunks_with_budget(chunks, *, top_k=None, max_chars=None):
    top_k = top_k or settings.INTERVIEW_RAG_RETRIEVAL_TOP_K
    max_chars = max_chars or settings.INTERVIEW_RAG_MAX_CONTEXT_CHARS
    selected = []
    seen_hashes = set()
    heading_counts = {}
    used_chars = 0

    for chunk in chunks:
        dedupe_key = chunk.content_hash or chunk.chunk_id
        if dedupe_key in seen_hashes:
            continue
        heading_key = chunk.heading or '__no_heading__'
        if heading_counts.get(heading_key, 0) >= 2:
            continue
        if selected and used_chars + len(chunk.text) > max_chars:
            continue
        if not selected and len(chunk.text) > max_chars:
            chunk = RetrievedChunk(
                **{
                    **chunk.__dict__,
                    'text': chunk.text[:max_chars],
                }
            )
        selected.append(chunk)
        seen_hashes.add(dedupe_key)
        heading_counts[heading_key] = heading_counts.get(heading_key, 0) + 1
        used_chars += len(chunk.text)
        if len(selected) >= top_k:
            break
    return selected


def retrieve_interview_chunks(
    *,
    character,
    query,
    embedder=None,
    vector_store=None,
):
    if not settings.INTERVIEW_RAG_ENABLED:
        return []
    version = character.interview_rag_active_version
    if not version:
        return []
    embeddings = embedder or CustomEmbeddings()
    query_vector = embeddings.embed_query(query)
    store = vector_store or InterviewVectorStore()
    candidates = store.search(
        character_id=character.id,
        document_version=version,
        query_vector=query_vector,
        limit=settings.INTERVIEW_RAG_RETRIEVAL_CANDIDATES,
    )
    return select_chunks_with_budget(candidates)


def retrieve_for_friend(friend, current_message):
    query = build_retrieval_query(friend, current_message)
    started_at = time.perf_counter()
    try:
        chunks = retrieve_interview_chunks(
            character=friend.character,
            query=query,
        )
        logger.info(
            '面经 RAG 检索完成 friend_id=%s character_id=%s query_chars=%s '
            'selected=%s duration_ms=%.2f',
            friend.id,
            friend.character_id,
            len(query),
            len(chunks),
            (time.perf_counter() - started_at) * 1000,
        )
        return chunks
    except Exception:
        logger.exception(
            '面经 RAG 检索降级 friend_id=%s character_id=%s',
            friend.id,
            friend.character_id,
        )
        return []
