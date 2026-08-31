from celery import shared_task

from web.documents.rag.indexing import index_character_experience


@shared_task(name='web.index_character_rag')
def index_character_rag(character_id, expected_version):
    return index_character_experience(character_id, expected_version)
