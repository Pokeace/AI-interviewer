import re
import threading
import logging
from datetime import datetime, timezone

import lancedb
import pyarrow as pa

from web.documents.rag.config import get_rag_config
from web.documents.rag.schemas import RetrievedChunk


_LOCK = threading.RLock()
_VERSION_PATTERN = re.compile(r'^[0-9a-f]{64}$')
logger = logging.getLogger(__name__)


class RagVectorStoreError(RuntimeError):
    pass


def _validate_scope(character_id, document_version=None):
    character_id = int(character_id)
    if character_id <= 0:
        raise ValueError('character_id 必须是正整数')
    if document_version is not None and not _VERSION_PATTERN.fullmatch(document_version):
        raise ValueError('document_version 格式不正确')
    return character_id


def _schema():
    dimensions = get_rag_config().embedding_dimensions
    return pa.schema([
        pa.field('chunk_id', pa.string(), nullable=False),
        pa.field('character_id', pa.int64(), nullable=False),
        pa.field('document_version', pa.string(), nullable=False),
        pa.field('chunk_index', pa.int32(), nullable=False),
        pa.field('text', pa.string(), nullable=False),
        pa.field('heading', pa.string(), nullable=False),
        pa.field('source_name', pa.string(), nullable=False),
        pa.field('page_start', pa.int32()),
        pa.field('page_end', pa.int32()),
        pa.field('content_hash', pa.string(), nullable=False),
        pa.field('char_count', pa.int32(), nullable=False),
        pa.field('created_at', pa.string(), nullable=False),
        pa.field('vector', pa.list_(pa.float32(), dimensions), nullable=False),
    ])


class InterviewVectorStore:
    def __init__(self):
        config = get_rag_config()
        self.db = lancedb.connect(config.db_uri)
        self.table_name = config.table_name

    def table_exists(self):
        return self.table_name in self.db.table_names()

    def get_table(self, create=False):
        with _LOCK:
            if self.table_exists():
                return self.db.open_table(self.table_name)
            if not create:
                return None
            table = self.db.create_table(self.table_name, schema=_schema())
            try:
                table.create_scalar_index('character_id')
                table.create_scalar_index('document_version')
            except Exception:
                logger.exception('创建面经 RAG 标量索引失败，继续使用全表过滤')
            return table

    @staticmethod
    def scope_filter(character_id, document_version=None):
        character_id = _validate_scope(character_id, document_version)
        predicate = f'character_id = {character_id}'
        if document_version:
            predicate += f" AND document_version = '{document_version}'"
        return predicate

    def write_version(self, *, character_id, document_version, source_name, chunks, vectors):
        _validate_scope(character_id, document_version)
        if len(chunks) != len(vectors):
            raise RagVectorStoreError('片段数与向量数不一致')
        dimensions = get_rag_config().embedding_dimensions
        for vector in vectors:
            if len(vector) != dimensions:
                raise RagVectorStoreError(f'向量维度必须为 {dimensions}')

        table = self.get_table(create=True)
        predicate = self.scope_filter(character_id, document_version)
        now_value = datetime.now(timezone.utc).isoformat()
        rows = []
        for chunk, vector in zip(chunks, vectors, strict=True):
            rows.append({
                'chunk_id': chunk.chunk_id,
                'character_id': int(character_id),
                'document_version': document_version,
                'chunk_index': chunk.chunk_index,
                'text': chunk.text,
                'heading': chunk.heading,
                'source_name': source_name or '',
                'page_start': None,
                'page_end': None,
                'content_hash': chunk.content_hash,
                'char_count': len(chunk.text),
                'created_at': now_value,
                'vector': [float(value) for value in vector],
            })

        with _LOCK:
            table.delete(predicate)
            if rows:
                table.add(rows)
        actual_count = self.count_version(character_id, document_version)
        if actual_count != len(rows):
            raise RagVectorStoreError(
                f'索引完整性校验失败：期望 {len(rows)} 行，实际 {actual_count} 行'
            )
        return actual_count

    def count_version(self, character_id, document_version):
        table = self.get_table()
        if table is None:
            return 0
        predicate = self.scope_filter(character_id, document_version)
        return table.count_rows(predicate)

    def delete_version(self, character_id, document_version):
        table = self.get_table()
        if table is None:
            return
        with _LOCK:
            table.delete(self.scope_filter(character_id, document_version))

    def delete_character(self, character_id):
        table = self.get_table()
        if table is None:
            return
        with _LOCK:
            table.delete(self.scope_filter(character_id))

    def search(self, *, character_id, document_version, query_vector, limit):
        table = self.get_table()
        if table is None:
            return []
        predicate = self.scope_filter(character_id, document_version)
        rows = (
            table.search(query_vector)
            .where(predicate, prefilter=True)
            .select([
                'chunk_id', 'chunk_index', 'text', 'heading', 'source_name',
                'page_start', 'page_end', 'content_hash', '_distance',
            ])
            .limit(int(limit))
            .to_list()
        )
        return [RetrievedChunk(
            chunk_id=row['chunk_id'],
            chunk_index=row['chunk_index'],
            text=row['text'],
            heading=row.get('heading') or '',
            source_name=row.get('source_name') or '',
            page_start=row.get('page_start'),
            page_end=row.get('page_end'),
            distance=row.get('_distance'),
            content_hash=row.get('content_hash') or '',
        ) for row in rows]

    def list_metadata(self):
        table = self.get_table()
        if table is None:
            return []
        arrow_table = table.to_arrow()
        columns = [
            'chunk_id', 'character_id', 'document_version',
            'chunk_index', 'content_hash',
        ]
        return arrow_table.select(columns).to_pylist()
