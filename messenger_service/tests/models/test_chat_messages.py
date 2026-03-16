import pytest
from datetime import datetime, timezone

from chat_messages.models import Message, MessageStatus, MessageAttachment
from chats.models import Chat


class TestChatMessages():

    @pytest.fixture
    def f_chat(self):
        return Chat.objects.create(type=Chat.GROUP)

    @pytest.fixture
    def f_message(self, f_chat):
        chat = f_chat
        return Message.objects.create(
            chat=chat,
            sender_id=1,
            text="test",
            edited_at=str(datetime.now(tz=timezone.utc))
        )

    @pytest.fixture
    def f_message_status(self, message):
        return MessageStatus.objects.create(
            message=message,
            user_id=2,
            status=MessageStatus.SENT
        )

    @pytest.fixture
    def f_message_attachment(self, f_message):
        return MessageAttachment.objects.create(
            message=f_message,
            file="attachments/test.txt"
        )

    @pytest.mark.django_db
    def test_message_creation(self, f_chat, f_message):
        msg = f_message

        expected = f"Message {msg.id} from {msg.sender_id}"
        assert str(msg) == expected
        assert msg.pk is not None
        assert msg.chat == f_chat
        assert msg.sender_id == 1
        assert msg.text == "test"
        assert msg.created_at is not None
        assert msg.edited_at is not None

    @pytest.mark.django_db
    def test_message_status_creation(self, f_message):
        message = f_message

        status = MessageStatus.objects.create(
            message=message,
            user_id=5,
            status=MessageStatus.DELIVERED
        )
        assert status.pk is not None
        assert status.message == message
        assert status.user_id == 5
        assert status.status == MessageStatus.DELIVERED
        assert status.timestamp is not None

    @pytest.mark.django_db
    def test_message_attachment_creation(self, f_message):
        message = f_message

        attachment = MessageAttachment.objects.create(
            message=message,
            file="attachments/test_image.jpg"
        )
        assert attachment.pk is not None
        assert attachment.message == message
        assert attachment.file == "attachments/test_image.jpg"
        assert attachment.uploaded_at is not None
