import threading
import unittest
from http.server import ThreadingHTTPServer
from unittest.mock import patch
from urllib.request import urlopen

from app import RequestHandler


class AppTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), RequestHandler)
        cls.port = cls.server.server_address[1]
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def get(self, path):
        with urlopen(f"http://127.0.0.1:{self.port}{path}", timeout=2) as response:
            return response.status, response.read().decode("utf-8")

    def test_live(self):
        status, body = self.get("/live")
        self.assertEqual(status, 200)
        self.assertEqual(body, "Ok")

    @patch("app.urlopen")
    def test_hola_includes_chao_response(self, mock_urlopen):
        class Response:
            status = 200

            def __enter__(self):
                return self

            def __exit__(self, *args):
                return False

            def read(self):
                return b"Chao Desarrollo"

        mock_urlopen.return_value = Response()
        status, body = self.get("/hola")
        self.assertEqual(status, 200)
        self.assertEqual(body, "Hola ---> Chao Desarrollo")


if __name__ == "__main__":
    unittest.main()
