import threading, json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from . import metrics

def prometheus(s):
    L = [f"pulsedeck_cpu_percent {s['cpu']}", f"pulsedeck_ram_percent {s['ram']}",
         f"pulsedeck_disk_percent {s['disk']}", f"pulsedeck_net_down_bytes {s['down']}",
         f"pulsedeck_net_up_bytes {s['up']}"]
    for i, g in enumerate(s["gpu"]):
        L += [f'pulsedeck_gpu_util{{gpu="{i}"}} {g["util"]}', f'pulsedeck_gpu_temp{{gpu="{i}"}} {g["temp"]}']
    return "\n".join(L) + "\n"

def start(host="127.0.0.1", port=9109):
    class H(BaseHTTPRequestHandler):
        def log_message(self, *a): pass
        def do_GET(self):
            if self.path == "/health":
                body, ct = b'{"status":"ok"}', "application/json"
            elif self.path == "/ports":
                body, ct = json.dumps(metrics.listening()).encode(), "application/json"
            else:
                s = metrics.snapshot()
                if self.path == "/metrics":
                    body, ct = prometheus(s).encode(), "text/plain"
                else:
                    body, ct = json.dumps(s, default=str).encode(), "application/json"
            self.send_response(200); self.send_header("Content-Type", ct)
            self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)
    srv = ThreadingHTTPServer((host, port), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv
