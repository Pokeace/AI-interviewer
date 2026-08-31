from dataclasses import dataclass


@dataclass(frozen=True)
class RagChunk:
    chunk_id: str
    chunk_index: int
    text: str
    heading: str
    content_hash: str

    @property
    def embedding_text(self):
        if self.heading and not self.text.startswith(self.heading):
            return f'{self.heading}\n{self.text}'
        return self.text


@dataclass(frozen=True)
class RetrievedChunk:
    chunk_id: str
    chunk_index: int
    text: str
    heading: str = ''
    source_name: str = ''
    page_start: int | None = None
    page_end: int | None = None
    distance: float | None = None
    content_hash: str = ''
