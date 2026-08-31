from collections import defaultdict

from django.core.management.base import BaseCommand

from web.documents.rag.vector_store import InterviewVectorStore
from web.models.character import Character


class Command(BaseCommand):
    help = '清理已删除角色和非活动版本的面经向量片段'

    def add_arguments(self, parser):
        parser.add_argument('--dry-run', action='store_true')

    def handle(self, *args, **options):
        store = InterviewVectorStore()
        rows = store.list_metadata()
        versions_by_character = defaultdict(set)
        for row in rows:
            versions_by_character[row['character_id']].add(row['document_version'])

        characters = {character.id: character for character in Character.objects.all()}
        actions = []
        for character_id, versions in versions_by_character.items():
            character = characters.get(character_id)
            if not character:
                actions.append(('character', character_id, None))
                continue
            keep = {
                character.interview_rag_active_version,
                character.interview_rag_pending_version,
            } - {''}
            for version in versions - keep:
                actions.append(('version', character_id, version))

        for action, character_id, version in actions:
            label = f'{action} character_id={character_id}'
            if version:
                label += f' version={version}'
            if options['dry_run']:
                self.stdout.write(f'[dry-run] {label}')
            elif action == 'character':
                store.delete_character(character_id)
                self.stdout.write(f'已清理 {label}')
            else:
                store.delete_version(character_id, version)
                self.stdout.write(f'已清理 {label}')

        self.stdout.write(f'待清理项={len(actions)}')
