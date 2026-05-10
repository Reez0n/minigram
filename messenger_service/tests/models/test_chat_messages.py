import pytest
from chat_messages.models import Message, MessageAttachment, MessageStatus, Reaction
from chats.models import Chat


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
            chat=f_chat, sender_id=1, text="Test message", message_type="Text"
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

        assert f_message.pk is not None
        assert f_message.sender_id == 1
        assert f_message.text == "Test message"
        assert f_message.message_type == "Text"
        assert f_message.created_at is not None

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

    def test_create_message_status(self, f_status):
        """Проверка создания статуса сообщения."""
        assert f_status.id is not None
        assert f_status.status == MessageStatus.SENT
        assert f_status.user_id == 2
        assert f_status.message.text == "Test message"

    def test_status_choices(self, f_message):
        """Проверка допустимых статусов."""
        for status in [
            MessageStatus.SENT,
            MessageStatus.DELIVERED,
            MessageStatus.READ,
        ]:
            obj = MessageStatus.objects.create(
                message=f_message,
                user_id=status.__hash__(),
                status=status,
            )
            assert obj.status == status

    def test_create_attachment(self, f_attachment):
        """Проверка создания вложения."""
        assert f_attachment.id is not None
        assert f_attachment.message.text == "Test message"
        assert f_attachment.file.name.endswith("test.txt")

    def test_attachment_file_types(self, f_message, tmp_path):
        """Проверка допустимых типов файлов."""
        test_file = tmp_path / "file.txt"
        test_file.write_text("content")

        for idx, file_type in enumerate(
            [
                MessageAttachment.IMAGE,
                MessageAttachment.VIDEO,
                MessageAttachment.FILE,
                MessageAttachment.AUDIO,
                MessageAttachment.STICKER,
            ]
        ):
            attachment = MessageAttachment.objects.create(
                message=f_message,
                file=str(test_file),
                file_type=file_type,
                mime_type="text/plain",
                size=100,
            )

            assert attachment.file_type == file_type

    def test_create_reaction(self, f_message):
        """Проверка создания реакции."""
        reaction = Reaction.objects.create(
            message=f_message,
            user_id=2,
            reaction_type=Reaction.LIKE,
        )

        assert reaction.id is not None
        assert reaction.user_id == 2
        assert reaction.reaction_type == Reaction.LIKE
        assert reaction.message == f_message

    def test_reaction_types(self, f_message):
        """Проверка допустимых типов реакций."""
        reactions = [
            Reaction.LIKE,
            Reaction.LOVE,
            Reaction.LAUGH,
            Reaction.FIRE,
        ]

        for idx, reaction_type in enumerate(reactions, start=1):
            reaction = Reaction.objects.create(
                message=f_message,
                user_id=idx,
                reaction_type=reaction_type,
            )

            assert reaction.reaction_type == reaction_type
