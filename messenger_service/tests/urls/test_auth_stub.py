from django.urls import resolve
from auth_stub.views import UserSearchView


def test_user_search_url():
    """
    Проверка маршрута auth_stub/search/
    """

    resolver = resolve("/api/users/search/")

    assert resolver.func.view_class == UserSearchView