import asyncio
import os
import unittest
from unittest.mock import patch

from httpx import ASGITransport, AsyncClient

with patch.dict(os.environ, ASYNC_DATABASE_URL="mysql+aiomysql://localhost/test",
                REDIS_HOST="localhost", REDIS_PORT="6379", REDIS_DB="0"):
    from main import app
    from services import rag_init, rag_service
    from utils.auth import get_current_user


class RagLifespanTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.enterContext(patch.dict(app.dependency_overrides, {get_current_user: lambda: object()}))
        self.client = await self.enterAsyncContext(
            AsyncClient(transport=ASGITransport(app=app), base_url="http://test")
        )

    async def ask(self):
        return await self.client.post("/api/rag/AIchat", json={"question": "今日新闻"})

    async def test_loading_then_ready(self):
        started = asyncio.Event()
        release = asyncio.Event()
        store = object()

        async def slow_init():
            started.set()
            await release.wait()
            return store

        self.enterContext(patch.object(rag_init, "init_rag", slow_init))
        chat = self.enterContext(patch.object(rag_service, "chat", return_value={"answer": "回答"}))
        async with asyncio.timeout(5), app.router.lifespan_context(app):
            await started.wait()
            for path in ("/", "/docs", "/openapi.json"):
                self.assertEqual((await self.client.get(path)).status_code, 200)
            response = await self.ask()
            self.assertEqual(response.status_code, 503)
            self.assertIn("正在初始化", response.json()["message"])
            chat.assert_not_awaited()

            release.set()
            await asyncio.sleep(0)
            self.assertEqual((await self.ask()).status_code, 200)
            chat.assert_awaited_once_with(question="今日新闻", vector_store=store)
        self.assertIsNone(app.state.vector_store)

    async def test_failure_keeps_docs_available(self):
        self.enterContext(patch.object(rag_init, "init_rag", side_effect=RuntimeError("test")))
        with self.assertLogs(rag_init.logger, level="ERROR"):
            async with app.router.lifespan_context(app):
                await asyncio.sleep(0)
                self.assertEqual((await self.client.get("/docs")).status_code, 200)
                response = await self.ask()
                self.assertEqual(response.status_code, 503)
                self.assertIn("初始化失败", response.json()["message"])

    async def test_shutdown_cancels_unfinished_task(self):
        started = asyncio.Event()
        stopped = asyncio.Event()

        async def slow_init():
            started.set()
            try:
                await asyncio.Event().wait()
            finally:
                stopped.set()

        with patch.object(rag_init, "init_rag", slow_init):
            async with asyncio.timeout(5), app.router.lifespan_context(app):
                await started.wait()
        self.assertTrue(stopped.is_set())
        self.assertIsNone(app.state.vector_store)
