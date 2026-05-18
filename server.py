"""Servidor local para el mapa: archivos estáticos + guardar pins en pins.json."""
import json
import os
from http.server import HTTPServer, SimpleHTTPRequestHandler
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PINS_FILE = ROOT / "pins.json"


def load_pins():
    if not PINS_FILE.exists():
        return {"pins": []}
    with PINS_FILE.open(encoding="utf-8") as f:
        return json.load(f)


def save_pins(data):
    with PINS_FILE.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def end_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        super().end_headers()

    def do_OPTIONS(self):
        self.send_response(204)
        self.end_headers()

    def do_POST(self):
        if self.path != "/api/pins":
            self.send_error(404)
            return

        length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(length)
        try:
            pin = json.loads(body.decode("utf-8"))
        except json.JSONDecodeError:
            self.send_error(400, "JSON inválido")
            return

        if "lat" not in pin or "lon" not in pin:
            self.send_error(400, "Faltan lat/lon")
            return

        data = load_pins()
        data["pins"].append(pin)
        save_pins(data)

        self.send_response(201)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.end_headers()
        self.wfile.write(json.dumps(pin, ensure_ascii=False).encode("utf-8"))

    def log_message(self, format, *args):
        print(format % args)


if __name__ == "__main__":
    port = 8080
    print(f"Mapa en http://localhost:{port}/index.html")
    print("Pins se guardan en pins.json")
    HTTPServer(("", port), Handler).serve_forever()
