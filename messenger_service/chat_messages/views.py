from django.shortcuts import get_object_or_404
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from chats.models import ChatParticipant
from .models import Message, MessageAttachment, Reaction
from .serializers import SendMessageSerializer, MessageSerializer
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.permissions import IsAuthenticated


class SendMessageView(APIView):
    
    permission_classes = [IsAuthenticated]
    parser_classes = (MultiPartParser, FormParser)

    def post(self, request):
        serializer = SendMessageSerializer(data=request.data)

        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        data = serializer.validated_data

        files = request.FILES.getlist("files")
        text = data.get("text")

        if files and any(f.content_type.startswith("image") for f in files):
            message_type = "image"
        elif files:
            message_type = "file"
        else:
            message_type = "text"
        
        message = Message.objects.create(
            chat_id=1,
            sender_id=request.user.id,
            text=text,
            message_type=message_type
        )
        def detect_file_type(mime: str):
            if mime.startswith("image"):
                return "image"
            if mime.startswith("sticker"):
                return "sticker"
            if mime.startswith("video"):
                return "video"
            if mime.startswith("audio"):
                return "audio"
            return "file"
        
        for f in files:
            MessageAttachment.objects.create(
                message=message,
                file=f,
                file_type=detect_file_type(f.content_type),
                mime_type=f.content_type,
                size=f.size
            )
            
        
        return Response(MessageSerializer(message).data, status=status.HTTP_201_CREATED)


class AddReactionView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        message_id = request.data.get("message_id")
        reaction_type = request.data.get("reaction_type")

        message = get_object_or_404(Message, id=message_id)

        #  проверка доступа
        '''if not ChatParticipant.objects.filter(
            chat=message.chat,
            user_id=request.user.id
        ).exists():
            return Response({"error": "No access"}, status=403)'''

        reaction, created = Reaction.objects.update_or_create(
            message=message,
            user_id=request.user.id,
            defaults={"reaction_type": reaction_type}
        )

        return Response({"status": "ok"})


class MessageHistoryView(APIView):

    def get(self, request):

        chat_id = request.GET.get("chatId")
        limit = int(request.GET.get("limit", 50))
        offset = int(request.GET.get("offset", 0))
        if not ChatParticipant.objects.filter(
            chat_id=chat_id,
            user_id=1
        ).exists():
            return Response({"error": "No access"}, status=403)
        messages = (
            Message.objects
            .filter(chat_id=chat_id)
            .order_by("-created_at")[offset:offset+limit]
        )

        serializer = MessageSerializer(messages, many=True)

        return Response(serializer.data)
