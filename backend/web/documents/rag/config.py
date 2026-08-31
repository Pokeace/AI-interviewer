from dataclasses import dataclass

from django.conf import settings


CHUNKER_VERSION = 'interview-v1'


@dataclass(frozen=True)
class RagConfig:
    enabled: bool
    async_indexing: bool
    db_uri: str
    table_name: str
    embedding_model: str
    embedding_dimensions: int
    embedding_batch_size: int
    embedding_timeout: float
    retrieval_candidates: int
    retrieval_top_k: int
    max_context_chars: int


def get_rag_config():
    return RagConfig(
        enabled=settings.INTERVIEW_RAG_ENABLED,
        async_indexing=settings.INTERVIEW_RAG_ASYNC,
        db_uri=settings.INTERVIEW_RAG_DB_URI,
        table_name=settings.INTERVIEW_RAG_TABLE_NAME,
        embedding_model=settings.INTERVIEW_RAG_EMBEDDING_MODEL,
        embedding_dimensions=settings.INTERVIEW_RAG_EMBEDDING_DIMENSIONS,
        embedding_batch_size=settings.INTERVIEW_RAG_EMBEDDING_BATCH_SIZE,
        embedding_timeout=settings.INTERVIEW_RAG_EMBEDDING_TIMEOUT,
        retrieval_candidates=settings.INTERVIEW_RAG_RETRIEVAL_CANDIDATES,
        retrieval_top_k=settings.INTERVIEW_RAG_RETRIEVAL_TOP_K,
        max_context_chars=settings.INTERVIEW_RAG_MAX_CONTEXT_CHARS,
    )
