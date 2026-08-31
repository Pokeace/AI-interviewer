from django.utils.timezone import now
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated

from web.models.character import Character, Voice
from web.views.utils.photo import remove_old_photo
from web.documents.utils.interview_experience import (
    InterviewExperienceError,
    extract_interview_experience,
)
from web.documents.rag.indexing import (
    deactivate_character_rag,
    request_character_index,
    rag_status_payload,
)


class UpdateCharacterView(APIView):
    permission_classes = [IsAuthenticated]
    def post(self, request):
        try:
            character_id = request.data['character_id']
            character = Character.objects.get(id=character_id, author__user=request.user)
            name = request.data['name'].strip()
            voice_id = request.data['voice_id']
            profile = request.data['profile'].strip()[:100000]
            photo = request.FILES.get('photo', None)
            background_image = request.FILES.get('background_image', None)
            interview_experience_file = request.FILES.get('interview_experience', None)
            remove_interview_experience = request.data.get('remove_interview_experience') == 'true'

            interview_experience_text = None
            if interview_experience_file:
                try:
                    interview_experience_text = extract_interview_experience(interview_experience_file)
                except InterviewExperienceError as exc:
                    return Response({'result': str(exc)})

            if not name:
                return Response({
                    'result': "面试官名称不能为空"
                })
            if not profile:
                return Response({
                    'result': '岗位方向与面试风格不能为空'
                })
            if photo:
                remove_old_photo(character.photo)
                character.photo = photo
            if background_image:
                remove_old_photo(character.background_image)
                character.background_image = background_image
            if interview_experience_file:
                remove_old_photo(character.interview_experience_file)
                character.interview_experience_file = interview_experience_file
                character.interview_experience_name = interview_experience_file.name[:255]
                character.interview_experience_text = interview_experience_text
            elif remove_interview_experience:
                remove_old_photo(character.interview_experience_file)
                character.interview_experience_file = None
                character.interview_experience_name = ''
                character.interview_experience_text = ''

            voice = Voice.objects.get(id=voice_id)

            character.name = name
            character.voice = voice
            character.profile = profile
            character.update_time = now()
            character.save()
            if interview_experience_file:
                character = request_character_index(character.id)
            elif remove_interview_experience:
                deactivate_character_rag(character)
                character.refresh_from_db()
            return Response({
                'result': 'success',
                'rag': rag_status_payload(character, include_error=True),
            })
        except:
            return Response({
                'result': '系统异常，请稍后重试'
            })
