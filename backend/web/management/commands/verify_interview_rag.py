from collections import Counter

from django.core.management.base import BaseCommand

from web.documents.rag.vector_store import InterviewVectorStore
from web.models.character import Character


class Command(BaseCommand):
    help = '检查 Character RAG 状态与 LanceDB 片段是否一致'

    def handle(self, *args, **options):
        store = InterviewVectorStore()
        rows = store.list_metadata()
        counts = Counter(
            (row['character_id'], row['document_version'])
            for row in rows
        )
        characters = {character.id: character for character in Character.objects.all()}
        errors = []

        for character in characters.values():
            version = character.interview_rag_active_version
            if not version:
                continue
            actual = counts.get((character.id, version), 0)
            expected = character.interview_rag_chunk_count
            if actual != expected:
                errors.append(
                    f'character_id={character.id} version={version} '
                    f'expected={expected} actual={actual}'
                )

        orphan_count = sum(
            1 for row in rows if row['character_id'] not in characters
        )
        if orphan_count:
            errors.append(f'孤儿片段={orphan_count}')

        if errors:
            for error in errors:
                self.stderr.write(self.style.ERROR(error))
            raise SystemExit(1)
        self.stdout.write(self.style.SUCCESS(
            f'RAG 索引一致：characters={len(characters)} chunks={len(rows)}'
        ))
