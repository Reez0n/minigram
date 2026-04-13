from django.urls import resolve


def test_admin_url():
    """Проверка доступности admin url."""

    resolver = resolve("/admin/")

    assert resolver