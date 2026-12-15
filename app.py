from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import os
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import urlopen


CHAO_SERVICE_URL = os.getenv(
    "CHAO_SERVICE_URL",
    "http://ms-chao-jchuquilla:8000/chao",
)

def get_chao_response():
    try:
        with urlopen(CHAO_SERVICE_URL) as response:
            if 200 <= response.status < 300:
                return response.read().decode("utf-8").strip()
            return f"Servicio chao respondió con estado {response.status}"
    except HTTPError as error:
        return f"Servicio chao respondió con estado {error.code}"
    except (URLError, OSError) as error:
        return f"No fue posible contactar el servicio chao: {error}"


class RequestHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        path = urlsplit(self.path).path

        if path == "/hola":
            chao_response = get_chao_response()
            self.respond(f"Hola ---> {chao_response}", 200)
        elif path == "/live":
            self.respond("Ok", 200)
        else:
            self.respond(f"No existe el path indicado: {path}", 404)

    def respond(self, body, status):
        content = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def log_message(self, format, *args):
        return


if __name__ == "__main__":
    port = int(os.getenv("PORT", "8090"))
    server = ThreadingHTTPServer(("0.0.0.0", port), RequestHandler)
    server.serve_forever()
