import unittest

import httpx

from app.errors import APIError
from app.sansekai import Catalog, SansekaiClient


class SansekaiTests(unittest.IsolatedAsyncioTestCase):
    async def test_paths_and_catalog_parameters(self):
        actual = []

        async def upstream(request):
            actual.append((request.url.path, dict(request.url.params)))
            return httpx.Response(200, json=[])

        async with httpx.AsyncClient(
            base_url="https://api.sansekai.my.id/api/", transport=httpx.MockTransport(upstream)
        ) as http:
            client = SansekaiClient(http, "fixture-key")
            for catalog in Catalog:
                await client.browse(catalog)
                await client.detail(catalog, "123")
            await client.browse(Catalog.PINEDRAMA, "opaque-next")
            await client.search(Catalog.REELSHORT, "judul")
            await client.dramabox_episodes("123")
            await client.melolo_episode("456")
            await client.numbered_episode(Catalog.REELSHORT, "123", 2)
            await client.numbered_episode(Catalog.PINEDRAMA, "123", 2)

        self.assertEqual(actual, [
            ("/api/dramabox/foryou", {"page": "1", "lang": "id"}),
            ("/api/dramabox/details", {"bookId": "123", "lang": "id"}),
            ("/api/reelshort/foryou", {"page": "1", "lang": "id"}),
            ("/api/reelshort/details", {"bookId": "123", "lang": "id"}),
            ("/api/melolo/foryou", {"offset": "0", "lang": "id"}),
            ("/api/melolo/detail", {"book_id": "123", "lang": "id"}),
            ("/api/pinedrama/foryou", {"cursor": "0", "lang": "id"}),
            ("/api/pinedrama/detail", {"collection_id": "123", "lang": "id"}),
            ("/api/pinedrama/foryou", {"cursor": "opaque-next", "lang": "id"}),
            ("/api/reelshort/search", {"query": "judul", "lang": "id"}),
            ("/api/dramabox/get-allepisode", {"bookId": "123", "apikey": "fixture-key"}),
            ("/api/melolo/get-episode", {"videoId": "456", "apikey": "fixture-key"}),
            ("/api/reelshort/get-episode", {
                "bookId": "123", "episodeNumber": "2", "lang": "id", "apikey": "fixture-key"
            }),
            ("/api/pinedrama/get-episode", {
                "collection_id": "123", "episodeNumber": "2", "lang": "id", "apikey": "fixture-key"
            }),
        ])

    async def test_missing_key_and_upstream_quota(self):
        requests = []

        async def upstream(request):
            requests.append(request)
            return httpx.Response(429, headers={"Retry-After": "20"})

        async with httpx.AsyncClient(
            base_url="https://api.sansekai.my.id/api/", transport=httpx.MockTransport(upstream)
        ) as http:
            client = SansekaiClient(http, "")
            with self.assertRaises(APIError) as missing:
                await client.dramabox_episodes("123")
            self.assertEqual(missing.exception.status, 503)
            self.assertEqual(requests, [])
            with self.assertRaises(APIError) as limited:
                await client.browse(Catalog.MELOLO)
            self.assertEqual(limited.exception.status, 503)
            self.assertEqual(limited.exception.headers, {"Retry-After": "20"})
