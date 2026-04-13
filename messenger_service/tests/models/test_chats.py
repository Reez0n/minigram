import pytest
from chats.models import Chat, ChatParticipant
from django.db import IntegrityError


@pytest.mark.django_db
class TestChats:

    @pytest.fixture
    def f_chat(self):
        """Создание тестового группового чата."""
        return Chat.objects.create(type=Chat.GROUP)

    @pytest.fixture
    def f_participant(self, f_chat):
        """Создание тестового участника чата."""
        return ChatParticipant.objects.create(chat=f_chat, user_id=1)

    def test_chat_creation(self, f_chat):
        """Создание и проверка объекта Chat."""
        expected_str = f"Chat {f_chat.id} ({Chat.GROUP})"

        assert str(f_chat) == expected_str
        assert f_chat.pk is not None
        assert f_chat.type == Chat.GROUP
        assert f_chat.created_at is not None

    def test_default_chat_type(self):
        """Создание и проверка объекта Chat по умолчанию."""
        chat = Chat.objects.create()

        assert chat.type == Chat.PRIVATE

    def test_participant_creation(self, f_participant, f_chat):
        """Создание и проверка объекта ChatParticipant."""
        expected = f"user 1 in chat {f_chat.id}"

        assert str(f_participant) == expected
        assert f_participant.chat == f_chat
        assert f_participant.user_id == 1
        assert f_participant.joined_at is not None

    def test_unique_participant_constraint(self, f_chat, f_participant):
        """Проверка ограничения уникальности пользователя
        в рамках одного чата.
        """
        with pytest.raises(IntegrityError):
            ChatParticipant.objects.create(chat=f_chat, user_id=1)

    def test_related_name_participants(self, f_chat):
        """Проверка корректности доступа к участникам чата
        через related_name participants и также их удаление.
        """
        ChatParticipant.objects.create(chat=f_chat, user_id=1)
        ChatParticipant.objects.create(chat=f_chat, user_id=2)

        participants = f_chat.participants.all()
        assert participants.count() == 2

        f_chat.delete()
        assert ChatParticipant.objects.count() == 0
