from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from web.models.character import Character, Voice
from web.models.user import UserProfile
from web.documents.utils.interview_experience import (
    InterviewExperienceError,
    extract_interview_experience,
)
from web.documents.rag.indexing import request_character_index, rag_status_payload


class CreateCharacterView(APIView):
    permission_classes = [IsAuthenticated]
    def post(self, request):
        try:
            user = request.user
            user_profile = UserProfile.objects.get(user=user)
            name = (request.data.get('name') or '').strip()
            voice_id = request.data.get('voice_id')
            profile = (request.data.get('profile') or '').strip()[:100000]
            photo = request.FILES.get('photo', None)
            background_image = request.FILES.get('background_image', None)
            interview_experience_file = request.FILES.get('interview_experience', None)
            interview_experience_text = ''

            if interview_experience_file:
                try:
                    interview_experience_text = extract_interview_experience(interview_experience_file)
                except InterviewExperienceError as exc:
                    return Response({'result': str(exc)})

            if not name:
                return Response({
                    'result': '面试官名称不能为空'
                })
            if not profile:
                return Response({
                    'result': '岗位方向与面试风格不能为空'
                })
            if not photo:
                return Response({
                    'result': '头像不能为空'
                })
            if not background_image:
                return Response({
                    'result': '面试场景封面不能为空'
                })

            voice = Voice.objects.get(id=voice_id)

            character = Character.objects.create(
                author=user_profile,
                name=name,
                voice=voice,
                profile=profile,
                photo=photo,
                background_image=background_image,
                interview_experience_file=interview_experience_file,
                interview_experience_name=(
                    interview_experience_file.name[:255] if interview_experience_file else ''
                ),
                interview_experience_text=interview_experience_text,
            )
            if interview_experience_text:
                character = request_character_index(character.id)
            return Response({
                'result': 'success',
                'rag': rag_status_payload(character, include_error=True),
            })
        except:
            return Response({
                'result': '系统异常，请稍后重试'
            })
