import hashlib
import re
import uuid

from langchain_text_splitters import RecursiveCharacterTextSplitter

from web.documents.rag.config import CHUNKER_VERSION, get_rag_config
from web.documents.rag.schemas import RagChunk


TARGET_CHUNK_SIZE = 600
CHUNK_OVERLAP = 100
MIN_CHUNK_SIZE = 80
MAX_CHUNK_SIZE = 900

HEADING_PATTERN = re.compile(
    r'^(?:#{1,6}\s+.+|'
    r'第?[一二三四五六七八九十0-9]+[轮面]\s*[:：]?$|'
    r'[一二三四五六七八九十0-9]+[、.．)]\s*[^。！？?]{1,60})$'
)


def normalize_for_index(text):
    text = text.replace('\x00', '')
    text = re.sub(r'[ \t]+', ' ', text)
    text = re.sub(r'\r\n?', '\n', text)
    text = re.sub(r'\n{3,}', '\n\n', text)
    return text.strip()


def build_document_version(text):
    config = get_rag_config()
    payload = '\n'.join([
        normalize_for_index(text),
        CHUNKER_VERSION,
        config.embedding_model,
        str(config.embedding_dimensions),
    ])
    return hashlib.sha256(payload.encode('utf-8')).hexdigest()


def build_index_version(text):
    """Return a unique build version while retaining the content hash as its seed."""
    content_version = build_document_version(text)
    payload = f'{content_version}:{uuid.uuid4().hex}'
    return hashlib.sha256(payload.encode('utf-8')).hexdigest()


def _split_sections(text):
    sections = []
    heading = ''
    buffer = []

    def flush():
        section_text = '\n'.join(buffer).strip()
        if section_text:
            sections.append((heading, section_text))
        buffer.clear()

    for line in text.splitlines():
        stripped = line.strip()
        if stripped and HEADING_PATTERN.match(stripped):
            flush()
            heading = stripped.lstrip('#').strip()
            continue
        buffer.append(line)
    flush()
    return sections or [('', text)]


def _merge_short_chunks(items):
    merged = []
    for heading, text in items:
        text = text.strip()
        if not text:
            continue
        if (
            merged
            and len(text) < MIN_CHUNK_SIZE
            and len(merged[-1][1]) + len(text) + 1 <= MAX_CHUNK_SIZE
            and merged[-1][0] == heading
        ):
            old_heading, old_text = merged[-1]
            merged[-1] = (old_heading, f'{old_text}\n{text}')
        else:
            merged.append((heading, text))
    return merged


def chunk_interview_experience(text, character_id=0):
    normalized = normalize_for_index(text)
    if not normalized:
        return []

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=TARGET_CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        length_function=len,
        separators=['\n\n', '\n', '。', '？', '！', '；', '，', ' ', ''],
    )
    pieces = []
    for heading, section_text in _split_sections(normalized):
        for piece in splitter.split_text(section_text):
            pieces.append((heading, piece))
    pieces = _merge_short_chunks(pieces)

    chunks = []
    seen_hashes = set()
    for _, (heading, piece) in enumerate(pieces):
        content_hash = hashlib.sha256(piece.encode('utf-8')).hexdigest()
        if content_hash in seen_hashes:
            continue
        seen_hashes.add(content_hash)
        chunk_index = len(chunks)
        chunk_seed = f'{character_id}:{chunk_index}:{content_hash}'
        chunk_id = hashlib.sha256(chunk_seed.encode('utf-8')).hexdigest()[:32]
        chunks.append(RagChunk(
            chunk_id=chunk_id,
            chunk_index=chunk_index,
            text=piece,
            heading=heading,
            content_hash=content_hash,
        ))
    return chunks
