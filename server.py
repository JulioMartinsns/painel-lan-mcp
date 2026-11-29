"""Servidor do painel: escaneia a rede em segundo plano e serve o dashboard.

Uso:  python server.py   ->   http://localhost:8080
"""
import json
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from net_scan import scan

PORT = 8080
INTERVAL = 20  # segundos entre varreduras
HERE = Path(__file__).parent

state = {"subnet": "", "devices": [], "updated": None,
         "scanning": True, "history": []}


def scan_loop():
    while True:
        state["scanning"] = True
        try:
            result = scan()
            state["subnet"] = result["subnet"]
            state["devices"] = result["devices"]
            state["updated"] = time.strftime("%H:%M:%S")
            state["history"] = (state["history"] + [len(result["devices"])])[-30:]
        except Exception as exc:  # não derruba o servidor se uma varredura falhar
            print("Erro na varredura:", exc)
        state["scanning"] = False
        time.sleep(INTERVAL)


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/api/devices":
            body, kind = json.dumps(state).encode(), "application/json"
        elif self.path in ("/", "/dashboard.html"):
            body = (HERE / "dashboard.html").read_bytes()
            kind = "text/html; charset=utf-8"
        else:
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):  # silencia o log de cada requisição
        pass


if __name__ == "__main__":
    threading.Thread(target=scan_loop, daemon=True).start()
    print(f"Painel em http://localhost:{PORT}  (Ctrl+C para parar)")
    ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
