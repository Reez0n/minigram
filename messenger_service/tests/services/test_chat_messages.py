from unittest.mock import patch

import pytest
from chat_messages.models import Message, MessageStatus
from chat_messages.services import send_message


@pytest.mark.django_db
class TestSendMessage:

    @pytest.fixture
    def chat(self):
        """Мок чата."""

        class FakeChat:
            id = 1

        return FakeChat()

    @pytest.fixture
    def sender_id(self):
        return 1

    @pytest.fixture
    def receiver_id(self):
        return 2

    @pytest.fixture
    def mock_chat_service(self, chat):
        """Мок метода get_or_create_private_chat."""
        with patch("chats.services.get_or_create_private_chat") as mock_get_chat:
            mock_get_chat.return_value = chat
            yield mock_get_chat

    def test_send_message_success(self, mock_chat_service, sender_id, receiver_id):
        """Успешная отправка сообщения."""

        with patch("chats.services.ChatParticipant.objects.filter") as mock_filter:
            mock_filter.return_value.exists.return_value = True
            message = send_message(sender_id, receiver_id, "hello")

            assert Message.objects.count() == 1
            assert MessageStatus.objects.count() == 2
            assert message.text == "hello"
            assert message.sender_id == sender_id
            assert message.receiver_id == receiver_id

    def test_send_message_no_access(self, mock_chat_service, sender_id, receiver_id):
        """Проверка исключения, когда пользователь не имеет доступ к чату."""

        with patch("chats.services.ChatParticipant.objects.filter") as mock_filter:
            mock_filter.return_value.exists.return_value = False
            with pytest.raises(Exception) as exc:
                send_message(sender_id, receiver_id, "hello")

            assert str(exc.value) == "User has no access to this chat"
            assert Message.objects.count() == 0
            assert MessageStatus.objects.count() == 0
