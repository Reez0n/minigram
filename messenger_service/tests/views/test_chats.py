import pytest
from chat_messages.models import Message
from chats.models import Chat, ChatParticipant
from chats.views import ChatListView
from django.test import RequestFactory
from rest_framework import status


@pytest.mark.django_db
class TestChatListView:

    @pytest.fixture
    def factory(self):
        """RequestFactory для создания запросов."""
        return RequestFactory()

    @pytest.fixture
    def view(self):
        """Экземпляр view."""
        return ChatListView.as_view()

    @pytest.fixture
    def first_user_id(self):
        """id 1 пользователя."""
        return 1

    @pytest.fixture
    def second_user_id(self):
        """id 2 пользователя."""
        return 2

    @pytest.fixture
    def private_chat(self, first_user_id, second_user_id):
        """Создание приватного чата и добавление обоих участников."""
        chat = Chat.objects.create(type=Chat.PRIVATE)
        ChatParticipant.objects.create(chat=chat, user_id=first_user_id)
        ChatParticipant.objects.create(chat=chat, user_id=second_user_id)
        return chat

    @pytest.fixture
    def group_chat(self, first_user_id, second_user_id):
        """Создание группового чата и добавление обоих участников."""
        chat = Chat.objects.create(type=Chat.GROUP)
        ChatParticipant.objects.create(chat=chat, user_id=first_user_id)
        ChatParticipant.objects.create(chat=chat, user_id=second_user_id)
        return chat

    @pytest.fixture
    def chat_without_messages(self, private_chat):
        """Чат без сообщений."""
        return private_chat

    @pytest.fixture
    def chat_with_messages(self, private_chat, first_user_id, second_user_id):
        """Чат с несколькими сообщениями."""
        Message.objects.create(
            chat=private_chat,
            sender_id=first_user_id,
            receiver_id=second_user_id,
            text="First message",
        )
        Message.objects.create(
            chat=private_chat,
            sender_id=second_user_id,
            receiver_id=first_user_id,
            text="Second message",
        )
        return private_chat

    def test_get_chats_empty_list(self, factory, view):
        """Проверка пользователя, которого нет в чатах."""
        request = factory.get("/chats/")
        response = view(request)
        assert response.status_code == status.HTTP_200_OK
        assert response.data == []

    def test_get_chats_returns_only_user_chats(
        self, factory, view, first_user_id, second_user_id, private_chat, group_chat
    ):
        """Проверка возврата чатов, где пользователь является участником."""

        chat_without_user = Chat.objects.create(type=Chat.PRIVATE)
        ChatParticipant.objects.create(chat=chat_without_user, user_id=second_user_id)

        request = factory.get("/chats/")
        response = view(request)

        assert len(response.data) == 2
        returned_ids = {chat["id"] for chat in response.data}
        assert returned_ids == {private_chat.id, group_chat.id}

    def test_get_chats_structure_no_messages(
        self, factory, view, chat_without_messages, first_user_id, second_user_id
    ):
        """Проверка ответа для чата без сообщений."""
        request = factory.get("/chats/")
        response = view(request)

        assert len(response.data) == 1
        chat_data = response.data[0]
        assert chat_data["id"] == chat_without_messages.id
        assert chat_data["type"] == chat_without_messages.type
        assert set(chat_data["participants"]) == {first_user_id, second_user_id}
        assert chat_data["lastMessage"] is None

    def test_get_chats_structure_with_messages(
        self, factory, view, chat_with_messages, first_user_id, second_user_id
    ):
        """Проверка ответа для чата с сообщениями."""

        request = factory.get("/chats/")
        response = view(request)

        assert len(response.data) == 1
        chat_data = response.data[0]
        assert chat_data["id"] == chat_with_messages.id
        assert chat_data["type"] == chat_with_messages.type
        assert set(chat_data["participants"]) == {first_user_id, second_user_id}
        assert chat_data["lastMessage"] == "Second message"
