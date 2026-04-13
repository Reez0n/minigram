from unittest import mock

import pytest
from chat_messages.models import Message
from chat_messages.services import send_message
from chat_messages.views import MessageHistoryView, SendMessageView
from chats.models import Chat, ChatParticipant
from django.test import RequestFactory
from rest_framework import status


@pytest.mark.django_db
class TestSendMessageView:

    @pytest.fixture
    def factory(self):
        """RequestFactory для создания запросов."""
        return RequestFactory()

    @pytest.fixture
    def view(self):
        """Экземпляр view."""
        return SendMessageView.as_view()

    @pytest.fixture
    def sender_id(self):
        """id отправителя."""
        return 1

    @pytest.fixture
    def receiver_id(self):
        """id получателя."""
        return 2

    @pytest.fixture
    def private_chat(self, sender_id, receiver_id):
        """Создание приватного чата и добавление обоих участников."""
        chat = Chat.objects.create(type=Chat.PRIVATE)
        ChatParticipant.objects.create(chat=chat, user_id=sender_id)
        ChatParticipant.objects.create(chat=chat, user_id=receiver_id)
        return chat

    @pytest.mark.django_db
    def test_send_message_success(
        self, factory, view, private_chat, sender_id, receiver_id
    ):
        """Проверка успешной отправки сообщения и его получения."""
        payload = {"receiverId": receiver_id, "text": "Hello!"}
        request = factory.post("/send-message/", payload, format="json")
        response = view(request)

        assert response.status_code == status.HTTP_200_OK
        assert response.data["text"] == "Hello!"
        assert response.data["senderId"] == sender_id
        assert response.data["receiverId"] == receiver_id

        message = Message.objects.get(id=response.data["id"])
        assert message.text == "Hello!"
        assert message.chat == private_chat

    @pytest.mark.django_db
    def test_send_message_exception(self, factory, view):
        """Проверка исключения при отправке сообщения."""
        invalid_payload = {"receiverId": "not_int", "text": ""}
        request = factory.post("/send-message/", invalid_payload, format="json")
        response = view(request)

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert "receiverId" in response.data or "text" in response.data


@pytest.mark.django_db
class TestMessageHistoryView:

    @pytest.fixture
    def factory(self):
        """RequestFactory для создания запросов."""
        return RequestFactory()

    @pytest.fixture
    def view(self):
        """Экземпляр view."""
        return MessageHistoryView.as_view()

    @pytest.fixture
    def user_id(self):
        return 1

    @pytest.fixture
    def private_chat(self):
        """Создание приватного чат в БД."""
        chat = Chat.objects.create(type=Chat.PRIVATE)
        return chat

    @pytest.fixture
    def chat_with_participant(self, private_chat, user_id):
        """Проверка чата, где user_id является участником."""
        ChatParticipant.objects.create(chat=private_chat, user_id=user_id)
        return private_chat

    @pytest.fixture
    def messages_in_chat(self, chat_with_participant, user_id):
        """Создание нескольких сообщений в чате."""
        msgs = []
        for i in range(5):
            msg = Message.objects.create(
                chat=chat_with_participant,
                sender_id=user_id,
                receiver_id=2,
                text=f"Message {i}",
            )
            msgs.append(msg)
        return msgs

    def test_get_messages_user_has_no_access_returns_403(
        self, factory, view, private_chat
    ):
        """Проверка пользователя не участника чата."""

        request = factory.get("/history/", {"chatId": private_chat.id})
        response = view(request)
        assert response.status_code == status.HTTP_403_FORBIDDEN
        assert response.data == {"error": "No access"}

    def test_get_messages_user_has_access_returns_messages(
        self, factory, view, chat_with_participant, messages_in_chat
    ):
        """При доступе возвращаются сообщения, отсортированные по убыванию created_at, с учётом limit/offset"""

        request = factory.get("/history/", {"chatId": chat_with_participant.id})
        response = view(request)

        assert response.status_code == status.HTTP_200_OK

        assert len(response.data) == 5

        expected_ids = [msg.id for msg in reversed(messages_in_chat)]
        returned_ids = [msg["id"] for msg in response.data]
        assert returned_ids == expected_ids

    def test_get_messages_with_limit_offset(
        self, factory, view, chat_with_participant, messages_in_chat
    ):
        """Проверка пагинации через limit и offset."""
        request = factory.get(
            "/history/", {"chatId": chat_with_participant.id, "limit": 2, "offset": 1}
        )
        response = view(request)

        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 2

        expected = [
            {"id": messages_in_chat[-2].id, "text": "Message 3"},
            {"id": messages_in_chat[-3].id, "text": "Message 2"},
        ]
        assert response.data[0]["id"] == expected[0]["id"]
        assert response.data[1]["id"] == expected[1]["id"]

    def test_get_messages_limit_exceeds_total(
        self, factory, view, chat_with_participant, messages_in_chat
    ):
        """Проверка если limit больше количества сообщений."""
        request = factory.get(
            "/history/", {"chatId": chat_with_participant.id, "limit": 100}
        )
        response = view(request)
        assert len(response.data) == 5

    def test_get_messages_offset_beyond_total_returns_empty(
        self, factory, view, chat_with_participant, messages_in_chat
    ):
        """Проверка если offset за пределами количества сообщений."""
        request = factory.get(
            "/history/", {"chatId": chat_with_participant.id, "offset": 10}
        )
        response = view(request)
        assert response.data == []
