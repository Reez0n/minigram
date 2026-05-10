from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.permissions import IsAuthenticated
from .serializers import CreateGroupChatSerializer
from .services import create_group_chat
from .models import Chat


class ChatListView(APIView):
    permission_classes = [IsAuthenticated]  # Теперь работает благодаря твоему Go-токену
    parser_classes = [MultiPartParser, FormParser]

    def get(self, request):
        """Получение списка чатов текущего пользователя"""
        user_id = request.user.id  # Больше никакого хардкода!
        chats = Chat.objects.filter(participants__user_id=user_id).distinct()

        result = []
        for chat in chats:
            participants = list(chat.participants.values_list("user_id", flat=True))
            last_message = chat.messages.order_by("-created_at").first()
            result.append({
                "id": chat.id,
                "type": chat.type,
                "participants": participants,
                "lastMessage": last_message.text if last_message else None
            })
        return Response(result)

    def post(self, request):
        """Создание нового чата"""
        serializer = CreateGroupChatSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        # Создаем чат, используя ID из JWT
        chat = create_group_chat(
            owner_id=request.user.id,
            user_ids=serializer.validated_data['userIds']
        )

        return Response({
            "id": chat.id,
            "type": chat.type,
            "message": "Chat created successfully"
        }, status=status.HTTP_201_CREATED)
