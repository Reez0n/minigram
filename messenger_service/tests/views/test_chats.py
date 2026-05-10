import pytest
from chat_messages.models import Message
from chats.models import Chat, ChatParticipant
from chats.views import ChatListView
from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APIClient

User = get_user_model()


@pytest.mark.django_db
class TestChatListView:

    @pytest.fixture
    def user1(self):
        """Первый тестовый пользователь."""
        return User.objects.create(username="user1", id=1)

    @pytest.fixture
    def user2(self):
        """Второй тестовый пользователь."""
        return User.objects.create(username="user2", id=2)

    @pytest.fixture
    def user3(self):
        """Третий тестовый пользователь."""
        return User.objects.create(username="user3", id=3)

    @pytest.fixture
    def api_client(self):
        """Неаутентифицированный клиент API."""
        return APIClient()

    @pytest.fixture
    def auth_client(self, api_client, user1):
        """Клиент, аутентифицированный как user1."""
        api_client.force_authenticate(user=user1)
        return api_client

    @pytest.fixture
    def chat_with_data(self, user1, user2, user3):
        """
        Создаёт несколько чатов с участием user1 и сообщения.
        Возвращает словарь с полезными объектами для тестов GET.
        """

        chat1 = Chat.objects.create(type="private")
        ChatParticipant.objects.create(chat=chat1, user_id=user1.id)
        ChatParticipant.objects.create(chat=chat1, user_id=user2.id)
        Message.objects.create(
            chat=chat1, sender_id=user2.id, message_type="Text", text="Hi from user2"
        )

        chat2 = Chat.objects.create(type="group")
        ChatParticipant.objects.create(chat=chat2, user_id=user1.id)
        ChatParticipant.objects.create(chat=chat2, user_id=user2.id)
        ChatParticipant.objects.create(chat=chat2, user_id=user3.id)
        Message.objects.create(
            chat=chat2, sender_id=user3.id, message_type="Text", text="Hello group"
        )

        chat3 = Chat.objects.create(type="private")
        ChatParticipant.objects.create(chat=chat3, user_id=user2.id)
        ChatParticipant.objects.create(chat=chat3, user_id=user3.id)

        return {"chat1": chat1, "chat2": chat2, "chat3": chat3, "user1": user1}

    def test_get_returns_only_user_chats(self, auth_client, chat_with_data):
        """GET должен вернуть только чаты, в которых участвует аутентифицированный пользователь."""
        response = auth_client.get("/api/chats/")

        assert response.status_code == status.HTTP_200_OK
        data = response.data
        assert len(data) == 2

        for chat_data in data:
            assert set(chat_data.keys()) == {
                "id",
                "type",
                "participants",
                "lastMessage",
            }
            assert isinstance(chat_data["participants"], list)
            assert 1 in chat_data["participants"]

        chat_ids = {chat["id"] for chat in data}
        assert chat_with_data["chat1"].id in chat_ids
        assert chat_with_data["chat2"].id in chat_ids
        assert chat_with_data["chat3"].id not in chat_ids

    def test_get_last_message_populated(self, auth_client, chat_with_data):
        """Поле lastMessage должно содержать текст последнего сообщения."""
        response = auth_client.get("/api/chats/")
        data = {chat["id"]: chat for chat in response.data}

        chat1 = data[chat_with_data["chat1"].id]
        assert chat1["lastMessage"] == "Hi from user2"

        chat2 = data[chat_with_data["chat2"].id]
        assert chat2["lastMessage"] == "Hello group"

    def test_get_empty_list_for_user_without_chats(self, api_client, user2):
        """Если у пользователя нет чатов, должен вернуться пустой список."""
        api_client.force_authenticate(user=user2)

        ChatParticipant.objects.filter(user_id=user2.id).delete()

        response = api_client.get("/api/chats/")
        assert response.status_code == status.HTTP_200_OK
        assert response.data == []

    def test_create_group_chat_success(self, auth_client, user2, user3):
        """
        Успешное создание группового чата.
        """

        payload = {
            "userIds": [user2.id, user3.id],
            "title": "Test Group",
        }

        response = auth_client.post("/api/chats/", data=payload)

        assert response.status_code == status.HTTP_201_CREATED

        data = response.data

        assert data["message"] == "Chat created successfully"
        assert data["type"] == Chat.GROUP
        assert "id" in data

        chat = Chat.objects.get(id=data["id"])

        assert chat.type == Chat.GROUP

        participants = ChatParticipant.objects.filter(chat=chat)

        participant_ids = set(participants.values_list("user_id", flat=True))

        assert participant_ids == {1, 2, 3}

    def test_create_group_chat_without_title(self, auth_client, user2):
        """
        Ошибка валидации если не передан title.
        """

        payload = {
            "userIds": [user2.id],
        }

        response = auth_client.post("/api/chats/", data=payload)

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert "title" in response.data

    def test_create_group_chat_with_empty_users(self, auth_client):
        """
        Ошибка валидации при пустом списке пользователей.
        """

        payload = {
            "userIds": [],
            "title": "Empty Group",
        }

        response = auth_client.post("/api/chats/", data=payload)

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert "userIds" in response.data

    def test_create_group_chat_unauthorized(self, api_client, user2):
        """
        Неавторизованный пользователь не может создать чат.
        """

        payload = {
            "userIds": [user2.id],
            "title": "Unauthorized Chat",
        }

        response = api_client.post("/api/chats/", data=payload, format="json")

        assert response.status_code == status.HTTP_403_FORBIDDEN
