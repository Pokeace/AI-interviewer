from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from web.documents.rag.indexing import request_character_index, rag_status_payload
from web.models.character import Character


class RebuildCharacterRagView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            character = Character.objects.get(
                id=request.data.get('character_id'),
                author__user=request.user,
            )
            if not character.interview_experience_text.strip():
                return Response({'result': '当前面试官没有可索引的面经'})
            character = request_character_index(character.id, force=True)
            return Response({
                'result': 'success',
                'rag': rag_status_payload(character, include_error=True),
            })
        except Character.DoesNotExist:
            return Response({'result': '面试官不存在'}, status=404)
        except Exception:
            return Response({'result': '系统异常，请稍后重试'}, status=500)
