from unittest.mock import Mock, patch

import pytest
from chats.models import Chat
from chats.services import create_group_chat, get_or_create_private_chat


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

            assert result == fake_chat


@pytest.mark.django_db
class TestCreateGroupChat:

    def test_group_chat_created_with_participants(self):
        """Проверка создания группового чата и участников."""

        owner_id = 1
        user_ids = [2, 3]

        with patch("chats.services.Chat.objects.create") as mock_create_chat, patch(
            "chats.services.ChatParticipant.objects.bulk_create"
        ) as mock_bulk_create:
            fake_chat = Chat(id=1, type=Chat.GROUP)
            mock_create_chat.return_value = fake_chat

            result = create_group_chat(
                owner_id=owner_id,
                user_ids=user_ids,
                title="Test chat",
                avatar="avatar.png",
            )

            mock_create_chat.assert_called_once_with(
                type=Chat.GROUP, title="Test chat", avatar="avatar.png"
            )

            mock_bulk_create.assert_called_once()

            created_participants = mock_bulk_create.call_args[0][0]
            created_user_ids = {p.user_id for p in created_participants}

            assert created_user_ids == {1, 2, 3}
            assert result == fake_chat

    def test_group_chat_deduplicates_users(self):
        """Проверка, что дубликаты user_ids удаляются (set behavior)."""

        owner_id = 1
        user_ids = [2, 2, 3, 3]

        with patch("chats.services.Chat.objects.create") as mock_create_chat, patch(
            "chats.services.ChatParticipant.objects.bulk_create"
        ) as mock_bulk_create:
            fake_chat = Chat(id=1, type=Chat.GROUP)
            mock_create_chat.return_value = fake_chat

            create_group_chat(owner_id=owner_id, user_ids=user_ids)

            mock_bulk_create.assert_called_once()

            created_participants = mock_bulk_create.call_args[0][0]
            created_user_ids = {p.user_id for p in created_participants}

            assert created_user_ids == {1, 2, 3}

    def test_group_chat_includes_owner(self):
        """Проверка, что owner всегда добавляется в участники."""

        owner_id = 10
        user_ids = [20, 30]

        with patch("chats.services.Chat.objects.create") as mock_create_chat, patch(
            "chats.services.ChatParticipant.objects.bulk_create"
        ) as mock_bulk_create:
            fake_chat = Chat(id=1, type=Chat.GROUP)
            mock_create_chat.return_value = fake_chat

            create_group_chat(owner_id=owner_id, user_ids=user_ids)

            created_participants = mock_bulk_create.call_args[0][0]
            created_user_ids = {p.user_id for p in created_participants}

            assert owner_id in created_user_ids
            assert created_user_ids == {10, 20, 30}
