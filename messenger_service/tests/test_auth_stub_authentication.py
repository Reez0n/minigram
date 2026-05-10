import jwt
import pytest
from auth_stub.authentication import GoJWTAuthentication
from django.conf import settings
from django.contrib.auth.models import User
from rest_framework.exceptions import AuthenticationFailed
from rest_framework.test import APIRequestFactory


@pytest.mark.django_db
class TestGoJWTAuthentication:

    @pytest.fixture
    def factory(self):
        return APIRequestFactory()

    @pytest.fixture
    def auth(self):
        return GoJWTAuthentication()

    @pytest.fixture
    def valid_token(self):
        payload = {"user_id": 1}

        return jwt.encode(payload, settings.JWT_SECRET_KEY, algorithm="HS256")

    @pytest.fixture
    def expired_token(self):
        payload = {"user_id": 1, "exp": 1}

        return jwt.encode(payload, settings.JWT_SECRET_KEY, algorithm="HS256")

    @pytest.fixture
    def invalid_token(self):
        return "invalid.token.string"

    def test_authenticate_success(self, factory, auth, valid_token):
        """
        Успешная аутентификация пользователя.
        """

        request = factory.get("/api/chats/", HTTP_AUTHORIZATION=f"Bearer {valid_token}")

        user, token = auth.authenticate(request)

        assert user.id == 1
        assert user.username == "user_1"
        assert token == valid_token

        assert User.objects.filter(id=1).exists()

    def test_authenticate_without_header(self, factory, auth):
        """
        Если заголовок Authorization отсутствует,
        authenticate должен вернуть None.
        """

        request = factory.get("/api/chats/")

        result = auth.authenticate(request)

        assert result is None

    def test_authenticate_with_invalid_token(self, factory, auth, invalid_token):
        """
        Ошибка при невалидном JWT токене.
        """

        request = factory.get(
            "/api/chats/", HTTP_AUTHORIZATION=f"Bearer {invalid_token}"
        )

        with pytest.raises(AuthenticationFailed) as exc:
            auth.authenticate(request)

        assert str(exc.value) == "Неверный токен"

    def test_authenticate_with_expired_token(self, factory, auth, expired_token):
        """
        Ошибка при просроченном токене.
        """

        request = factory.get(
            "/api/chats/", HTTP_AUTHORIZATION=f"Bearer {expired_token}"
        )

        with pytest.raises(AuthenticationFailed) as exc:
            auth.authenticate(request)

        assert str(exc.value) == "Токен просрочен"

    def test_authenticate_without_user_id(self, factory, auth):
        """
        Ошибка если user_id отсутствует в payload.
        """

        token = jwt.encode({}, settings.JWT_SECRET_KEY, algorithm="HS256")

        request = factory.get("/api/chats/", HTTP_AUTHORIZATION=f"Bearer {token}")

        with pytest.raises(AuthenticationFailed) as exc:
            auth.authenticate(request)

        assert str(exc.value) == "ID пользователя не найден в токене"

    def test_existing_user_not_recreated(self, factory, auth):
        """
        Если пользователь уже существует,
        новый создаваться не должен.
        """

        existing_user = User.objects.create_user(
            id=10, username="existing_user", password="testpass"
        )

        token = jwt.encode({"user_id": 10}, settings.JWT_SECRET_KEY, algorithm="HS256")

        request = factory.get("/api/chats/", HTTP_AUTHORIZATION=f"Bearer {token}")

        user, _ = auth.authenticate(request)

        assert user.id == existing_user.id
        assert user.username == "existing_user"

        assert User.objects.filter(id=10).count() == 1
