import pytest
from django.db import IntegrityError, transaction

from chats.models import Chat
from chat_messages.models import Message, MessageStatus
from chat_messages.services import send_message


class TestSendMessage():

    @pytest.fixture
    def f_chat(self):
        return Chat.objects.create(type=Chat.GROUP)

    @pytest.mark.django_db
    def test_send_message_success(self, f_chat):
        chat = f_chat

        sender_id = 1
        receiver_id = 2
        text = "Test message."

        message = send_message(chat.id, sender_id, receiver_id, text)

        assert Message.objects.count() == 1
        assert message.chat_id == chat.id
        assert message.sender_id == sender_id
        assert message.text == text
        assert message.created_at is not None

        assert MessageStatus.objects.count() == 2
        status_sender = MessageStatus.objects.get(message=message, user_id=sender_id)
        assert status_sender.status == MessageStatus.SENT
        status_receiver = MessageStatus.objects.get(message=message, user_id=receiver_id)
        assert status_receiver.status == MessageStatus.DELIVERED

    @pytest.mark.django_db
    def test_send_message_exception(self, f_chat):
        chat = f_chat

        user_id = 1
        text = "test"

        with transaction.atomic():
            with pytest.raises(IntegrityError):
                send_message(chat.id, user_id, user_id, text)

        assert Message.objects.count() == 0
        assert MessageStatus.objects.count() == 0
