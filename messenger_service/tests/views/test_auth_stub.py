from unittest import mock

import pytest
from auth_stub.views import UserSearchView
from django.test import RequestFactory
from rest_framework import status


@pytest.mark.django_db
class TestUserSearchView:

    @pytest.fixture
    def factory(self):
        """RequestFactory для создания запросов."""
        return RequestFactory()

    @pytest.fixture
    def view(self):
        """Экземпляр view."""
        return UserSearchView.as_view()

    def test_search_users_empty_q(self, factory, view):
        """Проверка возврата [] при пустом q."""
        request = factory.get("/users/search/")
        response = view(request)

        assert response.status_code == status.HTTP_200_OK
        assert response.data == []

        request = factory.get("/users/search/", {"q": ""})
        response = view(request)

        assert response.status_code == status.HTTP_200_OK
        assert response.data == []

    @mock.patch("auth_stub.views.UserServiceClient.search_users")
    def test_search_users_success(self, mock_search_users, factory, view):
        """Проверка успешного ответа с пользователями."""
        expected_users = [
            {"id": 1, "username": "test1"},
            {"id": 2, "username": "test2"},
        ]
        mock_search_users.return_value = expected_users

        request = factory.get("/users/search/", {"q": "test"})
        response = view(request)

        mock_search_users.assert_called_once_with("test")
        assert response.status_code == status.HTTP_200_OK
        assert response.data == expected_users

    @mock.patch("auth_stub.views.UserServiceClient.search_users")
    def test_search_users_exception(self, mock_search_users, factory, view):
        """Проверка возврата исключения при отсутствии пользователей."""
        mock_search_users.return_value = None

        request = factory.get("/users/search/", {"q": "anything"})
        response = view(request)

        mock_search_users.assert_called_once_with("anything")
        assert response.status_code == status.HTTP_503_SERVICE_UNAVAILABLE
        assert response.data == {"error": "User service unavailable"}
