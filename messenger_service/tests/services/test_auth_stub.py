from unittest import mock

import pytest
import requests
from auth_stub.services import UserServiceClient


@pytest.mark.django_db
class TestUserServiceClient:

    @pytest.fixture
    def mock_settings(self, settings):
        """Тестовый URL сервиса пользователей"""
        settings.USER_SERVICE_URL = "http://test-user-service"
        return settings

    def test_search_users_success(self, mock_settings):
        """При успешном запросе возвращается список пользователей"""
        mock_response = mock.Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = [
            {"id": 1, "username": "test1"},
            {"id": 2, "username": "test2"},
        ]
        mock_response.raise_for_status = mock.Mock()

        with mock.patch("requests.get", return_value=mock_response) as mock_get:
            result = UserServiceClient.search_users(query="test")

        mock_get.assert_called_once_with(
            "http://test-user-service/users/search/", params={"q": "test"}, timeout=3
        )

        assert result == [
            {"id": 1, "username": "test1"},
            {"id": 2, "username": "test2"},
        ]

    def test_search_users_empty_response(self, mock_settings):
        """При пустом ответе возвращается пустой список."""

        mock_response = mock.Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = []
        mock_response.raise_for_status = mock.Mock()

        with mock.patch("requests.get", return_value=mock_response):
            result = UserServiceClient.search_users(query="nonexistent")

            assert result == []

    def test_search_users_request_exception(self, mock_settings):
        """При RequestException возвращается fallback-список"""
        with mock.patch(
            "requests.get",
            side_effect=requests.exceptions.RequestException("Connection error"),
        ):
            result = UserServiceClient.search_users(query="error")

            expected = [
                {"id": 1, "username": "test_user_1"},
                {"id": 2, "username": "test_user_2"},
            ]
            assert result == expected

    def test_search_users_network_error_returns_fallback(self, mock_settings):
        """При сетевой ошибке возвращается fallback-список"""
        result = UserServiceClient.search_users(query="timeout")

        expected = [
            {"id": 1, "username": "test_user_1"},
            {"id": 2, "username": "test_user_2"},
        ]
        assert result == expected
