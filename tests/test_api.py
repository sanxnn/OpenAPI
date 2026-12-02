import os
import unittest
from unittest.mock import patch

import httpx
from fastapi.testclient import TestClient

from app.main import app


class GatewayTests(unittest.TestCase):
    def setUp(self):
        config = patch.dict(os.environ, {
            "SANXNN_APP_TOKENS": '{"cineon":"test-token"}',
            "TMDB_ACCESS_TOKEN": "mock-tmdb",
            "TMDB_API_KEY": "unused-test-key",
            "REDIS_URL": "",
        })
        self.enterContext(config)
        self.client = self.enterContext(TestClient(app))
        self.headers = {"Authorization": "Bearer test-token"}

    def mock_tmdb(self, handler):
        original = app.state.tmdb
        mock = httpx.AsyncClient(
            base_url="https://api.themoviedb.org/3/",
            transport=httpx.MockTransport(handler),
        )
        app.state.tmdb = mock

        @self.addCleanup
        def restore():
            app.state.tmdb = original
            self.client.portal.call(mock.aclose)

    def test_root_redirects_to_swagger_ui(self):
        response = self.client.get("/", follow_redirects=False)
        self.assertEqual(response.status_code, 307)
        self.assertEqual(response.headers["location"], "/docs")
        self.assertEqual(self.client.get("/").status_code, 200)
        self.assertNotIn("/", app.openapi()["paths"])

    def test_health_auth_and_input_validation(self):
        self.assertEqual(self.client.get("/health/ready").status_code, 200)
        response = self.client.get("/v1/movies")
        self.assertEqual(response.status_code, 401)
        self.assertEqual(response.json()["request_id"], response.headers["X-Request-ID"])
        response = self.client.get("/v1/tv?page=0", headers=self.headers)
        self.assertEqual(response.status_code, 422)
        self.assertEqual(response.json()["error"]["code"], "VALIDATION_ERROR")

    def test_mixed_search_filters_people_and_preserves_upstream_pagination(self):
        def upstream(request):
            self.assertEqual(request.headers["authorization"], "Bearer mock-tmdb")
            self.assertNotIn("api_key", request.url.params)
            if request.url.path == "/3/configuration":
                return httpx.Response(200, json={"images": {"secure_base_url": "https://image.tmdb.org/t/p/"}})
            self.assertEqual(request.url.path, "/3/search/multi")
            self.assertEqual(request.url.params["query"], "star")
            return httpx.Response(200, json={
                "page": 1, "total_pages": 2,
                "results": [
                    {"media_type": "person", "id": 3, "name": "Person"},
                    {"media_type": "movie", "id": 42, "title": "Film", "poster_path": "/film.jpg"},
                    {"media_type": "tv", "id": 42, "name": "Serial"},
                ],
            })

        self.mock_tmdb(upstream)
        response = self.client.get("/v1/search?q=star", headers=self.headers)
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertTrue(data["has_next"])
        self.assertEqual([item["media_type"] for item in data["items"]], ["movie", "tv"])
        self.assertEqual(data["items"][0]["poster_url"], "https://image.tmdb.org/t/p/w500/film.jpg")

    def test_v3_key_works_without_bearer_token(self):
        def upstream(request):
            self.assertEqual(request.url.params["api_key"], "test-v3-key")
            self.assertNotIn("authorization", request.headers)
            return httpx.Response(200, json={"genres": [{"id": 18, "name": "Drama"}]})

        with patch.dict(os.environ, {"TMDB_ACCESS_TOKEN": "", "TMDB_API_KEY": "test-v3-key"}):
            with TestClient(app) as client:
                original = app.state.tmdb
                mock = httpx.AsyncClient(
                    base_url="https://api.themoviedb.org/3/",
                    transport=httpx.MockTransport(upstream),
                )
                try:
                    app.state.tmdb = mock
                    self.assertEqual(client.get("/health/ready").status_code, 200)
                    response = client.get("/v1/genres?type=movie", headers=self.headers)
                    self.assertEqual(response.status_code, 200)
                    self.assertEqual(response.json(), [{"id": 18, "name": "Drama"}])
                finally:
                    app.state.tmdb = original
                    client.portal.call(mock.aclose)

    def test_upstream_rate_limit_is_a_retryable_gateway_failure(self):
        self.mock_tmdb(lambda _: httpx.Response(429, headers={"Retry-After": "10"}))
        response = self.client.get("/v1/movies/42", headers=self.headers)
        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.headers["Retry-After"], "10")

    def test_openapi_error_schemas_match_runtime(self):
        responses = self.client.get("/openapi.json").json()["paths"]["/v1/search"]["get"]["responses"]
        for status in ("401", "404", "422", "503"):
            schema = responses[status]["content"]["application/json"]["schema"]
            self.assertEqual(schema["$ref"], "#/components/schemas/ErrorResponse")

    def test_invalid_search_item_returns_gateway_error(self):
        def upstream(request):
            if request.url.path.endswith("/configuration"):
                return httpx.Response(200, json={"images": {"secure_base_url": "https://image.example/"}})
            return httpx.Response(200, json={"results": [None], "page": 1, "total_pages": 1})

        self.mock_tmdb(upstream)
        response = self.client.get("/v1/search?q=star", headers=self.headers)
        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.json()["error"]["code"], "UPSTREAM_UNAVAILABLE")

    def test_invalid_upstream_payload_returns_gateway_error(self):
        self.mock_tmdb(lambda _: httpx.Response(200, json={}))
        response = self.client.get("/v1/movies/42", headers=self.headers)
        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.json()["error"]["code"], "UPSTREAM_UNAVAILABLE")


if __name__ == "__main__":
    unittest.main()
