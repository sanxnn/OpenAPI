import unittest

import httpx

from app.anichin import AnichinClient, Catalog
from app.errors import APIError


class AnichinTests(unittest.IsolatedAsyncioTestCase):
    async def test_documented_endpoints_and_parameters(self):
        actual = []

        async def upstream(request):
            self.assertEqual(request.headers["X-API-Key"], "mock-key")
            self.assertEqual(request.headers["User-Agent"], "Mozilla/5.0")
            self.assertNotIn("apikey", request.url.params)
            actual.append((request.url.path, dict(request.url.params)))
            return httpx.Response(200, json={"data": []})

        async with httpx.AsyncClient(
            base_url="https://api.anichin.bio/", transport=httpx.MockTransport(upstream)
        ) as http:
            client = AnichinClient(http, "mock-key")
            await client.browse(Catalog.MELOLO, 2)
            await client.browse(Catalog.DRAMABOX)
            await client.browse(Catalog.REELSHORT)
            await client.search(Catalog.DRAMABOX, "love")
            await client.detail(Catalog.REELSHORT, "id")
            await client.episode(Catalog.MELOLO, "id", 1)

        self.assertEqual(actual, [
            ("/melolo/foryou", {"page": "2"}),
            ("/dramabox/foryou", {"page": "1"}),
            ("/reelshort/foryou", {"page": "1"}),
            ("/dramabox/search", {"query": "love"}),
            ("/reelshort/detail", {"id": "id"}),
            ("/melolo/episode", {"id": "id", "ep": "1"}),
        ])

    async def test_auth_errors_and_rate_limit(self):
        for status in (401, 403, 429):
            with self.subTest(status=status):
                transport = httpx.MockTransport(
                    lambda _: httpx.Response(status, headers={"Retry-After": "10"})
                )
                async with httpx.AsyncClient(
                    base_url="https://api.anichin.bio/", transport=transport
                ) as http:
                    with self.assertRaises(APIError) as error:
                        await AnichinClient(http, "mock-key").detail(Catalog.MELOLO, "id")
                self.assertEqual(error.exception.status, 503)
                if status == 429:
                    self.assertEqual(error.exception.headers, {"Retry-After": "10"})
