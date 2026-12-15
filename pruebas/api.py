"""Cliente de prueba para las dos peticiones .http del laboratorio local."""
from pathlib import Path
from urllib.request import build_opener, ProxyHandler, Request
import json
import sys

base = Path(__file__).resolve().parents[1]
env = dict(line.split("=", 1) for line in (base / ".env").read_text().splitlines() if "=" in line)
http = build_opener(ProxyHandler({}))


def ejecutar(nombre):
    texto = (base / "fuente" / (nombre + ".http")).read_text(encoding="utf-8")
    cabeceras, _, cuerpo = texto.partition("\n\n")
    linea, *campos = cabeceras.splitlines()
    metodo, url = linea.split()
    if not url.startswith("http://127.0.0.1:3000/"):
        raise ValueError("El cliente solo admite Redmine local.")
    headers = dict(c.split(": ", 1) for c in campos)
    headers["X-Redmine-API-Key"] = env["API_KEY"]
    print(linea)
    if cuerpo:
        print(cuerpo.rstrip())
    req = Request(url, cuerpo.encode() or None, headers, method=metodo)
    with http.open(req, timeout=90) as r:
        print(f"HTTP {r.status} {r.reason}")
        data = json.load(r)
    if nombre == "list":
        print("Peticiones en el proyecto:", data["total_count"])
    for item in data["issues"] if nombre == "list" else [data["issue"]]:
        print(f'#{item["id"]} | {item["status"]["name"]} | {item["subject"]}')
    return data


if __name__ == "__main__":
    if sys.argv[1:] not in (["list"], ["send"]):
        sys.exit("Uso: python pruebas/api.py list | send")
    ejecutar(sys.argv[1])
