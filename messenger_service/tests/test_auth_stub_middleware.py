import pytest
from django.test import RequestFactory
from unittest.mock import Mock

from auth_stub.middleware import DevAuthMiddleware


@pytest.mark.django_db
class TestDevAuthMiddleware:

    @pytest.fixture
    def factory(self):
        """RequestFactory для создания запросов."""
        return RequestFactory()

    @pytest.fixture
    def get_response(self):
        """Фикстура заглушки middleware.
        """
        return Mock(return_value="response")


    def test_sets_user_id_from_bearer_token(self, factory, get_response):
        """
        Тестирование установки request.user_id
        при наличии Authorization Bearer токена.

        Проверяется, что:
        - токен извлекается из заголовка
        - request.user_id устанавливается корректно
        """

        request = factory.get("/", HTTP_AUTHORIZATION="Bearer 123")

        middleware = DevAuthMiddleware(get_response)
        middleware(request)

        assert request.user_id == 123


    def test_sets_user_id_none_if_no_header(self, factory, get_response):
        """Тестирование установки request.user_id = None
        при отсутствии заголовка Authorization.
        """
        request = factory.get("/")

        middleware = DevAuthMiddleware(get_response)
        middleware(request)

        assert request.user_id is None


    def test_sets_user_id_none_if_not_bearer(self, factory, get_response):
        """Тестирование установки request.user_id = None
        если Authorization заголовок есть,
        но не содержит Bearer токен.
        """
        request = factory.get("/", HTTP_AUTHORIZATION="Basic 123")

        middleware = DevAuthMiddleware(get_response)
        middleware(request)

        assert request.user_id is None
