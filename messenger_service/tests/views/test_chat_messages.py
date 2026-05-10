import pytest
from chat_messages.models import Message, MessageAttachment, Reaction
from chat_messages.services import send_message
from chat_messages.views import AddReactionView, MessageHistoryView, SendMessageView
from chats.models import Chat, ChatParticipant
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from rest_framework import status
from rest_framework.test import APIRequestFactory, force_authenticate

User = get_user_model()


@pytest.mark.django_db
class TestSendMessageView:

    @pytest.fixture
    def factory(self):
        return APIRequestFactory()

    @pytest.fixture
    def view(self):
        return SendMessageView.as_view()

    @pytest.fixture
    def user(self):
        return User.objects.create(username="testuser")

    @pytest.fixture
    def chat(self, user):
        chat = Chat.objects.create(type=Chat.PRIVATE)
        ChatParticipant.objects.create(chat=chat, user_id=user.id)
        return chat

    def test_send_text_message(self, factory, view, user, chat):
        request = factory.post(
            "/messages/send/",
            {
                "text": "Hello world",
                "receiverId": 2,
            },
        )
        force_authenticate(request, user=user)

        response = view(request)

        assert response.status_code == status.HTTP_201_CREATED
        assert Message.objects.count() == 1

        msg = Message.objects.first()
        assert msg.text == "Hello world"
        assert msg.message_type == "text"

    def test_send_file_message(self, factory, view, user, chat):
        file = SimpleUploadedFile("file.txt", b"hello file", content_type="text/plain")

        request = factory.post(
            "/messages/send/",
            {
                "text": "file msg",
                "receiverId": 2,
                "files": file,
            },
        )
        force_authenticate(request, user=user)

        response = view(request)

        assert response.status_code == status.HTTP_201_CREATED

        msg = Message.objects.first()
        assert msg.message_type == "file"
        assert MessageAttachment.objects.filter(message=msg).exists()

    def test_send_image_message(self, factory, view, user, chat):
        image = SimpleUploadedFile(
            "image.png", b"fake-image-content", content_type="image/png"
        )

        request = factory.post(
            "/messages/send/",
            {
                "text": "image msg",
                "receiverId": 2,
                "files": image,
            },
        )
        force_authenticate(request, user=user)

        response = view(request)

        assert response.status_code == status.HTTP_201_CREATED

        msg = Message.objects.first()
        assert msg.message_type == "image"

        attachment = MessageAttachment.objects.first()
        assert attachment.file_type == "image"

    def test_send_sticker_message(self, factory, view, user, chat):
        sticker = SimpleUploadedFile(
            "sticker.webp", b"fake-sticker-content", content_type="sticker/webp"
        )

        request = factory.post(
            "/messages/send/",
            {
                "text": "sticker msg",
                "receiverId": 2,
                "files": sticker,
            },
        )
        force_authenticate(request, user=user)

        response = view(request)

        assert response.status_code == status.HTTP_201_CREATED

        msg = Message.objects.first()
        assert msg.message_type == "file"

        attachment = MessageAttachment.objects.first()
        assert attachment.file_type == "sticker"

    def test_send_video_message(self, factory, view, user, chat):
        video = SimpleUploadedFile(
            "video.mp4", b"fake-video-content", content_type="video/mp4"
        )

        request = factory.post(
            "/messages/send/",
            {
                "text": "sticker msg",
                "receiverId": 2,
                "files": video,
            },
        )
        force_authenticate(request, user=user)

        response = view(request)

        assert response.status_code == status.HTTP_201_CREATED

        msg = Message.objects.first()
        assert msg.message_type == "file"

        attachment = MessageAttachment.objects.first()
        assert attachment.file_type == "video"

    def test_send_audio_message(self, factory, view, user, chat):
        audio = SimpleUploadedFile(
            "audio.mp3", b"fake-audio-content", content_type="audio/mp3"
        )

        request = factory.post(
            "/messages/send/",
            {
                "text": "sticker msg",
                "receiverId": 2,
                "files": audio,
            },
        )
        force_authenticate(request, user=user)

        response = view(request)

        assert response.status_code == status.HTTP_201_CREATED

        msg = Message.objects.first()
        assert msg.message_type == "file"

        attachment = MessageAttachment.objects.first()
        assert attachment.file_type == "audio"

    def test_invalid_serializer_returns_400(self, factory, view, user):
        request = factory.post(
            "/messages/send/",
            {},
        )
        force_authenticate(request, user=user)

        response = view(request)

        assert response.status_code == status.HTTP_400_BAD_REQUEST


@pytest.mark.django_db
class TestAddReactionView:

    @pytest.fixture
    def factory(self):
        return APIRequestFactory()

    @pytest.fixture
    def view(self):
        return AddReactionView.as_view()

    @pytest.fixture
    def user(self):
        return User.objects.create_user(username="user1", password="pass")

    @pytest.fixture
    def chat(self, user):
        chat = Chat.objects.create(type=Chat.PRIVATE)
        ChatParticipant.objects.create(chat=chat, user_id=user.id)
        return chat

    @pytest.fixture
    def message(self, chat, user):
        return Message.objects.create(
            chat=chat, sender_id=user.id, message_type="text", text="Hello"
        )

    def test_add_reaction_created(self, factory, view, user, message):
        request = factory.post(
            "/reaction/", {"message_id": message.id, "reaction_type": "like"}
        )
        force_authenticate(request, user=user)

        response = view(request)

        assert response.status_code == status.HTTP_200_OK
        assert response.data["status"] == "ok"

        reaction = Reaction.objects.first()
        assert reaction is not None
        assert reaction.message_id == message.id
        assert reaction.user_id == user.id
        assert reaction.reaction_type == "like"

    def test_add_reaction_updates_existing(self, factory, view, user, message):
        Reaction.objects.create(message=message, user_id=user.id, reaction_type="like")

        request = factory.post(
            "/reaction/", {"message_id": message.id, "reaction_type": "dislike"}
        )
        force_authenticate(request, user=user)

        response = view(request)

        assert response.status_code == status.HTTP_200_OK

        reaction = Reaction.objects.get(message=message, user_id=user.id)
        assert reaction.reaction_type == "dislike"

    def test_add_reaction_message_not_found(self, factory, view, user):
        request = factory.post(
            "/reaction/", {"message_id": 999999, "reaction_type": "like"}
        )
        force_authenticate(request, user=user)

        response = view(request)

        assert response.status_code == status.HTTP_404_NOT_FOUND


@pytest.mark.django_db
class TestMessageHistoryView:

    @pytest.fixture
    def factory(self):
        return APIRequestFactory()

    @pytest.fixture
    def view(self):
        return MessageHistoryView.as_view()

    @pytest.fixture
    def user(self):
        return User.objects.create_user(username="user1", password="pass")

    @pytest.fixture
    def chat(self, user):
        chat = Chat.objects.create(type=Chat.PRIVATE)
        ChatParticipant.objects.create(chat=chat, user_id=user.id)
        return chat

    @pytest.fixture
    def messages(self, chat, user):
        msgs = []
        for i in range(5):
            msg = Message.objects.create(
                chat=chat, sender_id=user.id, message_type="Text", text=f"Message {i}"
            )
            msgs.append(msg)
        return msgs

    def test_get_messages_success(self, factory, view, user, chat, messages):

        request = factory.get("/messages/history/", {"chatId": chat.id})

        request.user = user  # важно, view не использует auth_classes
        response = view(request)

        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 5

    def test_access_denied_if_not_participant(self, factory, view, user):

        chat = Chat.objects.create(type=Chat.PRIVATE)

        request = factory.get("/messages/history/", {"chatId": chat.id})
        request.user = user

        response = view(request)

        assert response.status_code == status.HTTP_403_FORBIDDEN
        assert response.data["error"] == "No access"

    def test_limit_pagination(self, factory, view, user, chat, messages):

        request = factory.get("/messages/history/", {"chatId": chat.id, "limit": 2})
        request.user = user

        response = view(request)

        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 2

    def test_offset_pagination(self, factory, view, user, chat, messages):

        request = factory.get(
            "/messages/history/", {"chatId": chat.id, "limit": 2, "offset": 1}
        )
        request.user = user

        response = view(request)

        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 2

    def test_messages_order_desc(self, factory, view, user, chat, messages):
        request = factory.get("/messages/history/", {"chatId": chat.id})
        request.user = user

        response = view(request)

        assert response.status_code == status.HTTP_200_OK

        texts = [m["text"] for m in response.data]
        expected = sorted([m.text for m in messages], reverse=True)

        assert texts == expected
