from contextlib import chdir
import os
from pathlib import Path
import runpy
from shutil import copyfile
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from pydantic import ValidationError
from rag_langchain.config.query_config import QueryConfig, RetrievalConfig, RewriteConfig


class EnvironmentTests(unittest.TestCase):
    def setUp(self):
        # 使用临时目录和虚构配置，避免接触开发机上的 .env。
        root = Path(self.enterContext(TemporaryDirectory()))
        self.enterContext(patch.dict(os.environ, clear=True))
        self.conf = root / "backend/config/conf.py"
        self.conf.parent.mkdir(parents=True)
        copyfile(Path(__file__).resolve().parents[1] / "config/conf.py", self.conf)
        self.env = root / "backend/.env"
        self.env.write_text(
            "ASYNC_DATABASE_URL=mysql+aiomysql://localhost/example\n"
            "REDIS_HOST=localhost\nREDIS_PORT=6379\nREDIS_DB=0\n"
            "HYDE_ENABLED=false\nQWEN_API_KEY=test-key\n"
            "ORIGINAL_TOP_K=5\nHYDE_TOP_K=7\n",
            encoding="utf-8",
        )
        self.enterContext(chdir(root))
        (root / ".env").write_text("REDIS_DB=9\nHYDE_ENABLED=true\n", encoding="utf-8")

    def test_backend_and_rag_share_environment(self):
        os.environ.update(REDIS_PORT="6380", ORIGINAL_TOP_K="8")
        settings = runpy.run_path(str(self.conf))["settings"]
        self.assertEqual(settings.REDIS_PORT, 6380)
        self.assertEqual(settings.REDIS_DB, 0)
        self.assertFalse(QueryConfig().HYDE_ENABLED)
        self.assertEqual(RewriteConfig().QWEN_API_KEY.get_secret_value(), "test-key")
        defaults = RetrievalConfig.for_request()
        self.assertEqual((defaults.ORIGINAL_TOP_K, defaults.HYDE_TOP_K), (8, 7))
        request = RetrievalConfig.for_request(k=3, threshold=0)
        self.assertEqual((request.ORIGINAL_TOP_K, request.HYDE_TOP_K), (3, 3))
        self.assertEqual(request.RETRIEVAL_SIMILARITY_THRESHOLD, 0)

    def test_missing_setting_does_not_fall_back_to_working_directory(self):
        self.env.write_text(self.env.read_text().replace("REDIS_DB=0", ""), encoding="utf-8")
        with self.assertRaises(ValidationError) as error:
            runpy.run_path(str(self.conf))
        self.assertIn(("REDIS_DB",), [e["loc"] for e in error.exception.errors()])


if __name__ == "__main__":
    unittest.main()
