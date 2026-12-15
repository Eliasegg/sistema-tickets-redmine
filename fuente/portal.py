"""Portal de demostración local. Solo publica los tres recursos de la interfaz."""
import base64
import binascii
import json
import os
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

BASE = os.environ.get("REDMINE_URL", "http://127.0.0.1:3000").rstrip("/")
KEY = os.environ["API_KEY"]
STATIC = {"/": ("index.html", "text/html"), "/estilos.css": ("estilos.css", "text/css"),
          "/app.js": ("app.js", "text/javascript")}
MAX = 5 * 1024 * 1024
http = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def redmine(route, data=None):
    headers = {"X-Redmine-API-Key": KEY, "Accept": "application/json"}
    if isinstance(data, bytes):
        headers["Content-Type"] = "application/octet-stream"
    elif data is not None:
        headers["Content-Type"] = "application/json"
        data = json.dumps(data).encode()
    req = urllib.request.Request(BASE + route, data, headers)
    with http.open(req, timeout=60) as response:
        return json.load(response)


def texto(value, limit, required=False):
    if not isinstance(value, str) or len(value.strip()) > limit or (required and not value.strip()):
        raise ValueError("Revise el asunto y la longitud de los campos.")
    return value.strip()


def crear(datos):
    if not isinstance(datos, dict):
        raise ValueError("Solicitud incorrecta.")
    asunto = texto(datos.get("asunto"), 180, True)
    detalle = texto(datos.get("detalle", ""), 3000)
    imagen = datos.get("imagen")
    if imagen is not None:
        if not isinstance(imagen, str):
            raise ValueError("Imagen inválida.")
        raw = base64.b64decode(imagen, validate=True)
        if len(raw) > MAX:
            raise ValueError("La captura supera los 5 MB.")
        if raw.startswith(b"\x89PNG\r\n\x1a\n") and raw[12:16] == b"IHDR":
            ext, mime = "png", "image/png"
        elif raw.startswith(b"\xff\xd8\xff") and raw.endswith(b"\xff\xd9"):
            ext, mime = "jpg", "image/jpeg"
        else:
            raise ValueError("Adjunte una captura PNG o JPEG.")
    proyecto = redmine("/projects/soporte-gti.json?include=trackers")["project"]
    issue = {"project_id": proyecto["id"], "tracker_id": proyecto["trackers"][0]["id"],
             "subject": asunto, "description": detalle}
    if imagen is not None:
        nombre = "captura." + ext
        token = redmine("/uploads.json?filename=" + nombre, raw)["upload"]["token"]
        issue["uploads"] = [{"token": token, "filename": nombre, "content_type": mime}]
    return redmine("/issues.json", {"issue": issue})["issue"]["id"]


class Portal(BaseHTTPRequestHandler):
    def responder(self, status, data, tipo="application/json"):
        if not isinstance(data, bytes):
            data = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", tipo + "; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy", "default-src 'self'; img-src 'self' blob:; frame-ancestors 'none'")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path not in STATIC:
            return self.responder(404, {"error": "Ruta inexistente."})
        nombre, tipo = STATIC[self.path]
        self.responder(200, Path(__file__).with_name(nombre).read_bytes(), tipo)

    def do_POST(self):
        if self.path != "/tickets":
            return self.responder(404, {"error": "Ruta inexistente."})
        if self.headers.get_content_type() != "application/json":
            return self.responder(415, {"error": "Se requiere JSON."})
        try:
            n = int(self.headers.get("Content-Length", 0))
            if not 0 < n <= 7 * 1024 * 1024:
                return self.responder(413, {"error": "Tamaño de solicitud inválido."})
            numero = crear(json.loads(self.rfile.read(n)))
        except (ValueError, binascii.Error):
            return self.responder(400, {"error": "Revise el asunto y la captura PNG o JPEG de hasta 5 MB."})
        except urllib.error.HTTPError as error:
            self.log_error("Redmine HTTP %d", error.code)
            return self.responder(502, {"error": "Redmine rechazó la solicitud. Revise permisos y configuración."})
        except (OSError, KeyError, IndexError):
            return self.responder(503, {"error": "No se pudo confirmar el envío. Consulte Redmine antes de repetirlo."})
        self.responder(201, {"id": numero})


if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", 8080), Portal).serve_forever()
