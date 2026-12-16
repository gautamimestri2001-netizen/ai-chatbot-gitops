import io
import json
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from unittest import mock

import app

real_urlopen = urllib.request.urlopen


class QuietHandler(app.Handler):
    def log_message(self, *args):
        pass


class TestChatbot(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), QuietHandler)
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.base = f"http://127.0.0.1:{cls.server.server_port}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def get(self, path):
        try:
            with real_urlopen(self.base + path) as response:
                return response.status, response.read().decode()
        except urllib.error.HTTPError as error:
            with error:
                return error.code, error.read().decode()

    def test_health(self):
        self.assertEqual(self.get("/health")[0], 200)

    def test_chat_returns_model_answer(self):
        with mock.patch("app.ask_model", return_value="Hello"):
            status, body = self.get("/chat?q=hi")
        self.assertEqual((status, json.loads(body)["answer"]), (200, "Hello"))

    def test_empty_question_is_rejected(self):
        self.assertEqual(self.get("/chat?q=")[0], 400)

    def test_model_failure_is_counted(self):
        before = app.METRICS["errors"]
        with mock.patch("app.ask_model", side_effect=OSError):
            self.assertEqual(self.get("/chat?q=hi")[0], 502)
        self.assertEqual(app.METRICS["errors"], before + 1)

    def test_ask_model_reads_ollama_reply(self):
        reply = io.BytesIO(b'{"response": " Hi there "}')
        with mock.patch("urllib.request.urlopen", return_value=reply):
            self.assertEqual(app.ask_model("hi"), "Hi there")


if __name__ == "__main__":
    unittest.main()
