import pytest
from django.db import IntegrityError

from chats.models import Chat, ChatParticipant


class TestChats():

    @pytest.fixture
    def f_chat(self):
        return Chat.objects.create(type=Chat.GROUP)

    @pytest.fixture
    def f_participant(self, chat):
        return ChatParticipant.objects.create(chat=chat, user_id=42)

    @pytest.mark.django_db
    def test_chat_creation(self):
        chat = Chat.objects.create(type=Chat.GROUP)
        expected_str = f"Chat {chat.id} ({Chat.GROUP})"
        assert str(chat) == expected_str
        assert chat.pk is not None
        assert chat.type == Chat.GROUP
        assert chat.created_at is not None

    @pytest.mark.django_db
    def test_chat_participant_creation(self, f_chat):
        participant = ChatParticipant.objects.create(chat=f_chat, user_id=123)
        expected = f"user {participant.user_id} in chat {participant.chat_id}"
        assert str(participant) == expected
        assert participant.pk is not None
        assert participant.chat == f_chat
        assert participant.user_id == 123
        assert participant.joined_at is not None

    @pytest.mark.django_db
    def test_unique_together_constraint(self, f_chat):
        ChatParticipant.objects.create(chat=f_chat, user_id=42)

        with pytest.raises(IntegrityError):
            ChatParticipant.objects.create(chat=f_chat, user_id=42)