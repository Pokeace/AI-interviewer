import uuid

from django.db import models
from django.utils.timezone import now, localtime

from web.models.user import UserProfile


def photo_upload_to(instance, filename):
    ext = filename.split('.')[-1]
    filename = f'{uuid.uuid4().hex[:10]}.{ext}'
    return f'character/photos/{instance.author.user_id}_{filename}'


def background_image_upload_to(instance, filename):
    ext = filename.split('.')[-1]
    filename = f'{uuid.uuid4().hex[:10]}.{ext}'
    return f'character/background_images/{instance.author.user_id}_{filename}'


def interview_experience_upload_to(instance, filename):
    ext = filename.rsplit('.', 1)[-1].lower()
    filename = f'{uuid.uuid4().hex[:10]}.{ext}'
    return f'character/interview_experiences/{instance.author.user_id}_{filename}'


class Voice(models.Model):
    name = models.CharField(max_length=100)
    voice_id = models.CharField(max_length=100)
    create_time = models.DateTimeField(default=now)

    def __str__(self):
        return f"{self.name} - {self.voice_id} - {localtime(self.create_time).strftime('%Y-%m-%d %H:%M:%S')}"


class InterviewRagStatus(models.TextChoices):
    EMPTY = 'EMPTY', '无面经'
    DISABLED = 'DISABLED', '检索已关闭'
    PENDING = 'PENDING', '待建索引'
    INDEXING = 'INDEXING', '索引中'
    READY = 'READY', '可检索'
    ERROR = 'ERROR', '索引失败'


class Character(models.Model):
    author = models.ForeignKey(UserProfile, on_delete=models.CASCADE)
    name = models.CharField(max_length=50)
    photo = models.ImageField(upload_to=photo_upload_to)
    voice = models.ForeignKey(Voice, default=None, on_delete=models.CASCADE, blank=True, null=True)
    profile = models.TextField(max_length=100000)
    background_image = models.ImageField(upload_to=background_image_upload_to)
    interview_experience_file = models.FileField(
        upload_to=interview_experience_upload_to,
        blank=True,
        null=True,
    )
    interview_experience_name = models.CharField(max_length=255, blank=True, default='')
    interview_experience_text = models.TextField(max_length=50000, blank=True, default='')
    interview_rag_status = models.CharField(
        max_length=16,
        choices=InterviewRagStatus.choices,
        default=InterviewRagStatus.EMPTY,
    )
    interview_rag_active_version = models.CharField(max_length=64, blank=True, default='')
    interview_rag_pending_version = models.CharField(max_length=64, blank=True, default='')
    interview_rag_chunk_count = models.PositiveIntegerField(default=0)
    interview_rag_indexed_at = models.DateTimeField(blank=True, null=True)
    interview_rag_error = models.TextField(max_length=2000, blank=True, default='')
    interview_rag_embedding_model = models.CharField(max_length=100, blank=True, default='')
    create_time = models.DateTimeField(default=now)
    update_time = models.DateTimeField(default=now)

    def __str__(self):
        return f"{self.author.user.username} - {self.name} - {localtime(self.create_time).strftime('%Y-%m-%d %H:%M:%S')}"
