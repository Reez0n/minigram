from rest_framework import serializers
from .models import Message, MessageAttachment


class SendMessageSerializer(serializers.Serializer):
    receiverId = serializers.IntegerField()
    text = serializers.CharField()


class AttachmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = MessageAttachment
        fields = ["id", "file", "file_type"]


class MessageSerializer(serializers.ModelSerializer):

    senderId = serializers.IntegerField(source="sender_id")
    chatId = serializers.IntegerField(source="chat_id")
    attachments = AttachmentSerializer(many=True, read_only=True)

    class Meta:
        model = Message
        fields = [
            "id",
            "chatId",
            "senderId",
            "attachments",
            "text",
            "created_at",
        ]
