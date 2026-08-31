from django.core.management.base import BaseCommand, CommandError

from web.documents.rag.indexing import (
    index_character_experience,
    prepare_character_index,
)
from web.models.character import Character, InterviewRagStatus


class Command(BaseCommand):
    help = '重建一个或全部面试官的面经 RAG 索引'

    def add_arguments(self, parser):
        group = parser.add_mutually_exclusive_group(required=True)
        group.add_argument('--all', action='store_true', help='处理全部有面经的角色')
        group.add_argument('--character-id', type=int, help='只处理指定角色')
        parser.add_argument('--only-missing', action='store_true', help='跳过已经 READY 的角色')
        parser.add_argument('--dry-run', action='store_true', help='只显示将处理的角色')

    def handle(self, *args, **options):
        queryset = Character.objects.exclude(interview_experience_text='').order_by('id')
        if options['character_id']:
            queryset = queryset.filter(pk=options['character_id'])
        if options['only_missing']:
            queryset = queryset.exclude(interview_rag_status=InterviewRagStatus.READY)
        characters = list(queryset)
        if options['character_id'] and not characters:
            raise CommandError('指定角色不存在或没有面经')

        success = failed = skipped = 0
        for character in characters:
            if options['dry_run']:
                self.stdout.write(
                    f'[dry-run] character_id={character.id} name={character.name}'
                )
                skipped += 1
                continue
            version = prepare_character_index(character)
            result = index_character_experience(character.id, version)
            if result.get('status') == InterviewRagStatus.READY:
                success += 1
                self.stdout.write(self.style.SUCCESS(
                    f'完成 character_id={character.id} chunks={result["chunk_count"]}'
                ))
            else:
                failed += 1
                self.stderr.write(
                    f'失败 character_id={character.id} result={result}'
                )

        self.stdout.write(
            f'总计={len(characters)} 成功={success} 失败={failed} 跳过={skipped}'
        )
