import pytest

from chat_messages.models import Message
from chat_messages.serializers import SendMessageSerializer, MessageSerializer
from chats.models import Chat


class TestSerializers():

    @pytest.fixture
    def chat(self):
        return Chat.objects.create(type=Chat.GROUP)

    def test_send_message_serializer_success(self):

        data = {
            'chatId': 1,
            'receiverId': 2,
            'text': 'test'
        }
        serializer = SendMessageSerializer(data=data)

        assert serializer.is_valid() is True
        assert serializer.validated_data == data

    def test_send_message_serializer_exception(self):

        data = {
            'chatId': 1,
            'receiverId': 2
        }
        serializer = SendMessageSerializer(data=data)

        assert serializer.is_valid() is False
        assert 'text' in serializer.errors
