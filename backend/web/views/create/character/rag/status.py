from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from web.documents.rag.indexing import rag_status_payload
from web.models.character import Character


class CharacterRagStatusView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        try:
            character = Character.objects.get(
                id=request.query_params.get('character_id'),
                author__user=request.user,
            )
            return Response({
                'result': 'success',
                'rag': rag_status_payload(character, include_error=True),
            })
        except Character.DoesNotExist:
            return Response({'result': '面试官不存在'}, status=404)
        except Exception:
            return Response({'result': '系统异常，请稍后重试'}, status=500)
