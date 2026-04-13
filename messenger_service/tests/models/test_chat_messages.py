import pytest
from chat_messages.models import Message, MessageAttachment, MessageStatus
from chats.models import Chat
from django.db import IntegrityError


@pytest.mark.django_db
class TestChatMessages:

    @pytest.fixture
    def f_chat(self):
        """Создание тестового группового чата."""
        return Chat.objects.create()

    @pytest.fixture
    def f_message(self, f_chat):
        """Создание сообщения в чате."""
        return Message.objects.create(
            chat=f_chat, sender_id=1, receiver_id=2, text="Test message"
        )

    @pytest.fixture
    def f_status(self, f_message):
        """Создание статуса сообщения."""
        return MessageStatus.objects.create(
            message=f_message, user_id=2, status=MessageStatus.SENT
        )

    @pytest.fixture
    def f_attachment(self, f_message, tmp_path):
        """Создание вложения сообщения."""
        test_file = tmp_path / "test.txt"
        test_file.write_text("file content")

        return MessageAttachment.objects.create(message=f_message, file=str(test_file))

    def test_message_creation(self, f_message):
        """Создание и проверка объекта Message."""
        expected = f"Message {f_message.id} from {f_message.sender_id}"

        assert str(f_message) == expected
        assert f_message.pk is not None
        assert f_message.sender_id == 1
        assert f_message.receiver_id == 2
        assert f_message.text == "Test message"
        assert f_message.created_at is not None

    def test_message_without_receiver(self, f_chat):
        """Проверка возможности создания сообщения без receiver_id."""
        message = Message.objects.create(
            chat=f_chat, sender_id=1, text="Broadcast message"
        )

        assert message.receiver_id is None

    def test_related_messages_in_chat(self, f_chat):
        """Проверка доступа к сообщениям через related_name messages."""
        Message.objects.create(chat=f_chat, sender_id=1, text="msg1")
        Message.objects.create(chat=f_chat, sender_id=2, text="msg2")

        assert f_chat.messages.count() == 2

    def test_message_status_creation(self, f_status):
        """Проверка корректности создания статуса сообщения."""
        assert f_status.pk is not None
        assert f_status.status == MessageStatus.SENT
        assert f_status.timestamp is not None

    def test_message_status_unique_constraint(self, f_message, f_status):
        """Проверка ограничения уникальности статуса сообщения
        для одного пользователя.
        """
        with pytest.raises(IntegrityError):
            MessageStatus.objects.create(
                message=f_message, user_id=2, status=MessageStatus.READ
            )

    def test_related_statuses(self, f_message):
        """Проверка доступа к статусам сообщения и их удаление."""
        MessageStatus.objects.create(
            message=f_message, user_id=1, status=MessageStatus.SENT
        )

        MessageStatus.objects.create(
            message=f_message, user_id=2, status=MessageStatus.DELIVERED
        )
        assert f_message.statuses.count() == 2

        f_message.delete()
        assert MessageStatus.objects.count() == 0

    def test_attachment_creation(self, f_attachment):
        """Проверка корректности создания вложения сообщения."""
        assert f_attachment.pk is not None
        assert f_attachment.uploaded_at is not None

    def test_related_attachments(self, f_message):
        """Проверка доступа к вложениям сообщения и их удаление."""
        MessageAttachment.objects.create(
            message=f_message, file="attachments/test1.txt"
        )

        MessageAttachment.objects.create(
            message=f_message, file="attachments/test2.txt"
        )
        assert f_message.attachments.count() == 2

        f_message.delete()
        assert MessageAttachment.objects.count() == 0
