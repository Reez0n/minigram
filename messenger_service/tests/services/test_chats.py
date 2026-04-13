from unittest.mock import Mock, patch

import pytest
from chats.models import Chat
from chats.services import get_or_create_private_chat


@pytest.mark.django_db
class TestGetOrCreatePrivateChat:

    def test_chat_already_exists(self):
        """Тестирование получения уже существующего приватного чата."""

        user1_id = 1
        user2_id = 2

        fake_chat = Mock()
        fake_chat.participants.values_list.return_value = [1, 2]

        fake_queryset = [fake_chat]

        with patch("chats.services.Chat.objects.filter") as mock_filter:
            mock_filter.return_value = fake_queryset

            result = get_or_create_private_chat(user1_id, user2_id)

            assert result == fake_chat
            mock_filter.assert_called_once_with(type=Chat.PRIVATE)

    def test_chat_created(self):
        """Тестирование создания нового приватного чата,
        если чат между пользователями не найден."""

        user1_id = 1
        user2_id = 2

        with patch("chats.services.Chat.objects.filter") as mock_filter, patch(
            "chats.services.Chat.objects.create"
        ) as mock_create_chat, patch(
            "chats.services.ChatParticipant.objects.create"
        ) as mock_create_participant:

            mock_filter.return_value = []

            fake_chat = Mock()
            mock_create_chat.return_value = fake_chat

            result = get_or_create_private_chat(user1_id, user2_id)

            mock_create_chat.assert_called_once_with(type=Chat.PRIVATE)

            assert mock_create_participant.call_count == 2

            mock_create_participant.assert_any_call(chat=fake_chat, user_id=user1_id)
            mock_create_participant.assert_any_call(chat=fake_chat, user_id=user2_id)

            assert result == fake_chat
