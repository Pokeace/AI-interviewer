# Generated manually for the interview-experience RAG rollout.

from django.db import migrations, models


def initialize_rag_status(apps, schema_editor):
    Character = apps.get_model('web', 'Character')
    Character.objects.filter(interview_experience_text='').update(
        interview_rag_status='EMPTY',
    )
    Character.objects.exclude(interview_experience_text='').update(
        interview_rag_status='PENDING',
    )


class Migration(migrations.Migration):
    dependencies = [
        ('web', '0011_character_interview_experience_file_and_more'),
    ]

    operations = [
        migrations.AddField(
            model_name='character',
            name='interview_rag_status',
            field=models.CharField(
                choices=[
                    ('EMPTY', '无面经'),
                    ('DISABLED', '检索已关闭'),
                    ('PENDING', '待建索引'),
                    ('INDEXING', '索引中'),
                    ('READY', '可检索'),
                    ('ERROR', '索引失败'),
                ],
                default='EMPTY',
                max_length=16,
            ),
        ),
        migrations.AddField(
            model_name='character',
            name='interview_rag_active_version',
            field=models.CharField(blank=True, default='', max_length=64),
        ),
        migrations.AddField(
            model_name='character',
            name='interview_rag_pending_version',
            field=models.CharField(blank=True, default='', max_length=64),
        ),
        migrations.AddField(
            model_name='character',
            name='interview_rag_chunk_count',
            field=models.PositiveIntegerField(default=0),
        ),
        migrations.AddField(
            model_name='character',
            name='interview_rag_indexed_at',
            field=models.DateTimeField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name='character',
            name='interview_rag_error',
            field=models.TextField(blank=True, default='', max_length=2000),
        ),
        migrations.AddField(
            model_name='character',
            name='interview_rag_embedding_model',
            field=models.CharField(blank=True, default='', max_length=100),
        ),
        migrations.RunPython(initialize_rag_status, migrations.RunPython.noop),
    ]
