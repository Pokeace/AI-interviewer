import json
import tempfile
from pathlib import Path

from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from langchain_core.messages import HumanMessage
from rest_framework.test import APIClient

from web.documents.utils.interview_experience import extract_interview_experience
from web.models.character import Character, Voice
from web.models.friend import Friend
from web.models.user import UserProfile
from web.views.friend.message.chat.chat import add_system_prompt


@override_settings(DEBUG=True)
class AccountFlowTests(TestCase):
    def test_register_and_refresh_token_from_local_frontend(self):
        origin = 'http://127.0.0.1:5173'
        register_response = self.client.post(
            '/api/user/account/register/',
            data=json.dumps({
                'username': 'local-test-user',
                'password': 'local-test-password',
            }),
            content_type='application/json',
            HTTP_ORIGIN=origin,
        )

        self.assertEqual(register_response.status_code, 200)
        self.assertEqual(register_response.json()['result'], 'success')
        self.assertEqual(register_response.json()['photo'], '/static/web/default-avatar.svg')
        self.assertEqual(register_response.headers['Access-Control-Allow-Origin'], origin)
        self.assertFalse(register_response.cookies['refresh_token']['secure'])

        refresh_response = self.client.post(
            '/api/user/account/refresh_token/',
            data=json.dumps({}),
            content_type='application/json',
            HTTP_ORIGIN=origin,
        )

        self.assertEqual(refresh_response.status_code, 200)
        self.assertEqual(refresh_response.json()['result'], 'success')
        self.assertIn('access', refresh_response.json())


class InterviewExperienceTests(TestCase):
    def setUp(self):
        self.media_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.media_dir.cleanup)
        self.settings_override = override_settings(MEDIA_ROOT=Path(self.media_dir.name))
        self.settings_override.enable()
        self.addCleanup(self.settings_override.disable)

        self.user = User.objects.create_user(username='candidate', password='password')
        self.profile = UserProfile.objects.create(user=self.user)
        self.voice = Voice.objects.create(name='专业女声', voice_id='test-voice')
        self.api = APIClient()
        self.api.force_authenticate(self.user)

    @staticmethod
    def upload(name, content, content_type='application/octet-stream'):
        return SimpleUploadedFile(name, content, content_type=content_type)

    def test_text_extractor_normalizes_interview_experience(self):
        upload = self.upload(
            'frontend-interview.md',
            '# 前端岗位\n\n\n请介绍性能优化项目。\n'.encode(),
            'text/markdown',
        )

        text = extract_interview_experience(upload)

        self.assertEqual(text, '# 前端岗位\n\n请介绍性能优化项目。')
        self.assertEqual(upload.tell(), 0)

    def test_create_and_remove_interview_experience(self):
        response = self.api.post(
            '/api/create/character/create/',
            {
                'name': '资深前端面试官',
                'voice_id': str(self.voice.id),
                'profile': '面向高级前端岗位，关注工程化和性能优化。',
                'photo': self.upload('photo.png', b'photo', 'image/png'),
                'background_image': self.upload('scene.png', b'scene', 'image/png'),
                'interview_experience': self.upload(
                    'experience.txt',
                    '一面：如何定位首屏性能问题？'.encode(),
                    'text/plain',
                ),
            },
            format='multipart',
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['result'], 'success')
        character = Character.objects.get(name='资深前端面试官')
        self.assertEqual(character.interview_experience_name, 'experience.txt')
        self.assertIn('首屏性能问题', character.interview_experience_text)
        self.assertTrue(character.interview_experience_file.name)

        detail = self.api.get(
            '/api/create/character/get_single/',
            {'character_id': character.id},
        ).json()['character']
        self.assertTrue(detail['has_interview_experience'])
        self.assertEqual(detail['interview_experience_name'], 'experience.txt')

        update_response = self.api.post(
            '/api/create/character/update/',
            {
                'character_id': str(character.id),
                'name': character.name,
                'voice_id': str(self.voice.id),
                'profile': character.profile,
                'remove_interview_experience': 'true',
            },
            format='multipart',
        )
        self.assertEqual(update_response.json()['result'], 'success')
        character.refresh_from_db()
        self.assertFalse(character.interview_experience_file)
        self.assertEqual(character.interview_experience_name, '')
        self.assertEqual(character.interview_experience_text, '')

    def test_interview_experience_is_injected_into_ai_prompt(self):
        character = Character.objects.create(
            author=self.profile,
            name='后端面试官',
            voice=self.voice,
            profile='关注分布式系统设计。',
            photo='character/photos/test.png',
            background_image='character/background_images/test.png',
            interview_experience_name='backend.md',
            interview_experience_text='请设计一个高并发订单系统。',
        )
        friend = Friend.objects.create(me=self.profile, character=character)

        result = add_system_prompt({'messages': [HumanMessage('开始面试')]}, friend)
        system_prompt = result['messages'][0].content

        self.assertIn('AI 面试官', system_prompt)
        self.assertIn('请设计一个高并发订单系统', system_prompt)
        self.assertIn('不要透露或逐字复述资料来源', system_prompt)
