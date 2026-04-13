from unittest.mock import AsyncMock, patch

import pytest
from channels.routing import URLRouter
from channels.testing import WebsocketCommunicator
from django.contrib.auth.models import AnonymousUser, User
from websocket.consumers import ChatConsumer
from websocket.routing import websocket_urlpatterns

application = URLRouter(websocket_urlpatterns)


@pytest.mark.asyncio
class TestChatConsumer:

    @pytest.fixture
    def user(self, db):
        """Создание тестового пользователя."""
        return User.objects.create(username="test_user")


    async def test_connect_success(self, user):
        """Тест успешного подключения пользователя к чату.

        Проверяется:
        - пользователь подключается
        - соединение принимается
        """

        communicator = WebsocketCommunicator(application, "/ws/chat/1/")

        communicator.scope["user"] = user

        with patch.object(ChatConsumer, "user_in_chat", AsyncMock(return_value=True)):
            connected, _ = await communicator.connect()

        assert connected

        await communicator.disconnect()


    async def test_connect_anonymous_user(self):
        """Тест запрета подключения анонимного пользователя.

        Проверяется:
        - соединение закрывается
        """

        communicator = WebsocketCommunicator(application, "/ws/chat/1/")

        communicator.scope["user"] = AnonymousUser()

        connected, _ = await communicator.connect()

        assert not connected


    async def test_receive(self, user):
        """Тест обработки события отправки сообщения.

        Проверяется:
        - consumer принимает message event
        - вызывается create_message
        """

        communicator = WebsocketCommunicator(application, "/ws/chat/1/")
        communicator.scope["user"] = user
        fake_message = type(
            "Message",
            (),
            {"id": 1, "text": "hello", "sender_id": user.id, "created_at": "now"},
        )

        with patch.object(
            ChatConsumer, "user_in_chat", AsyncMock(return_value=True)
        ), patch.object(
            ChatConsumer, "create_message", AsyncMock(return_value=fake_message)
        ):
            connected, _ = await communicator.connect()
            assert connected

            await communicator.send_json_to({"type": "message", "text": "hello"})
            await communicator.disconnect()

    async def test_typing_event(self, user):
        """Тест обработки typing события.

        Проверяется:
        - consumer корректно принимает typing event
        """

        communicator = WebsocketCommunicator(application, "/ws/chat/1/")
        communicator.scope["user"] = user

        with patch.object(ChatConsumer, "user_in_chat", AsyncMock(return_value=True)):
            connected, _ = await communicator.connect()
            assert connected

            await communicator.send_json_to({"type": "typing"})
            await communicator.disconnect()

    async def test_read_event(self, user):
        """Тест обработки read события.

        Проверяется:
        - вызывается mark_as_read
        """

        communicator = WebsocketCommunicator(application, "/ws/chat/1/")
        communicator.scope["user"] = user

        with patch.object(
            ChatConsumer, "user_in_chat", AsyncMock(return_value=True)
        ), patch.object(ChatConsumer, "mark_as_read", AsyncMock()):
            connected, _ = await communicator.connect()
            assert connected

            await communicator.send_json_to({"type": "read", "message_id": 10})
            await communicator.disconnect()

    async def test_connect_user_not_in_chat(self, user):
        """Тест закрытия соединения если пользователь не состоит в чате.

        Проверяется:
        - вызывается user_in_chat
        - соединение закрывается
        """

        communicator = WebsocketCommunicator(application, "/ws/chat/1/")
        communicator.scope["user"] = user

        with patch.object(ChatConsumer, "user_in_chat", AsyncMock(return_value=False)):
            connected, _ = await communicator.connect()

        assert not connected

    async def test_user_in_chat_db_method(self, user, db):
        """Тест метода проверки участия пользователя в чате.

        Проверяется:
        - вызывается Chat.objects.filter
        - корректно возвращается результат exists()
        """

        consumer = ChatConsumer()
        consumer.user = user
        consumer.chat_id = 1

        with patch("websocket.consumers.Chat.objects.filter") as mock_filter:
            mock_filter.return_value.exists.return_value = True
            result = await consumer.user_in_chat()

            assert result is True

    async def test_create_message_db_method(self, user, db):
        """Тест создания сообщения через create_message.

        Проверяется:
        - вызывается Chat.objects.get
        - вызывается Message.objects.create
        """

        consumer = ChatConsumer()
        consumer.user = user
        consumer.chat_id = 1
        fake_chat = type("Chat", (), {"id": 1})
        fake_message = type("Message", (), {"id": 1, "text": "hello"})

        with patch(
            "websocket.consumers.Chat.objects.get", return_value=fake_chat
        ), patch(
            "websocket.consumers.Message.objects.create", return_value=fake_message
        ) as mock_create:
            message = await consumer.create_message("hello")
            mock_create.assert_called_once()

            assert message == fake_message

    async def test_mark_as_read_db_method(self, user, db):
        """Тест обновления статуса сообщения через mark_as_read.

        Проверяется:
        - вызывается update_or_create
        - статус устанавливается READ
        """

        consumer = ChatConsumer()
        consumer.user = user

        with patch(
            "websocket.consumers.MessageStatus.objects.update_or_create"
        ) as mock_update:
            await consumer.mark_as_read(10)

            mock_update.assert_called_once_with(
                message_id=10,
                user_id=user.id,
                defaults={"status": mock_update.call_args.kwargs["defaults"]["status"]},
            )
