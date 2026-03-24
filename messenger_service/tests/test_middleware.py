import pytest
from django.http import HttpResponse
from django.test import RequestFactory

from auth_stub.middleware import DevAuthMiddleware


class TestMiddleware():

    @pytest.fixture
    def f_get_response(self):

        def response_func(request):
            return HttpResponse("OK")

        return response_func

    @pytest.fixture
    def f_middleware(self, f_get_response):
        return DevAuthMiddleware(f_get_response)

    def test_middleware_with_user_id(self, f_middleware):
        factory = RequestFactory()

        request = factory.get('/', HTTP_AUTHORIZATION='Bearer 123')
        response = f_middleware(request)

        assert request.user_id == 123
        assert response.status_code == 200
        assert response.content == b"OK"

    def test_middleware_without_user_id(self, f_middleware):
        factory = RequestFactory()

        request = factory.get('/')
        response = f_middleware(request)

        assert request.user_id is None
        assert response.status_code == 200
        assert response.content == b"OK"
