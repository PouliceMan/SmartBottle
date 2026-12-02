#!/usr/bin/env python3
"""Live load cell plotter: reads 'raw:<n>' lines from the ESP32 serial port
and serves a live graph at http://localhost:8765

usage: python3 live_plot.py [port|auto] [http_port]
  port 를 생략하거나 auto 면 /dev/cu.usbmodem* 중 첫 번째를 매번 다시 찾음
  (Omit port or pass auto to pick the first /dev/cu.usbmodem* on every reconnect)
"""
import os, sys, re, time, json, threading, select, tty, glob
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

SERIAL = sys.argv[1] if len(sys.argv) > 1 else "auto"


def find_port():
    if SERIAL != "auto":
        return SERIAL
    c = sorted(glob.glob("/dev/cu.usbmodem*"))
    if not c:
        raise OSError("usbmodem 포트 없음 / no usbmodem port (USB 연결 확인)")
    return c[0]
HTTP_PORT = int(sys.argv[2]) if len(sys.argv) > 2 else 8765
HERE = os.path.dirname(os.path.abspath(__file__))
RAW_RE = re.compile(rb"raw:(-?\d+)")
FIELD_RE = re.compile(rb"(\w+):(-?\d+(?:\.\d+)?)")
latest = {}           # 마지막 실시간 줄의 모든 값 (grams, tilt ...) / all fields of the last stream line

samples = []          # (seq, t, raw)
textlog = []          # (seq, t, line)  raw 가 아닌 줄 (명령 응답 등) / non-raw lines such as command replies
lock = threading.Lock()
status = {"connected": False, "error": ""}
serial_fd = None


def reader():
    global serial_fd
    buf = b""
    seq = 0
    while True:
        try:
            port = find_port()
            fd = os.open(port, os.O_RDWR | os.O_NOCTTY | os.O_NONBLOCK)
            tty.setraw(fd)
            serial_fd = fd
            status.update(connected=True, error="", port=port)
            while True:
                r, _, _ = select.select([fd], [], [], 1.0)
                if not r:
                    continue
                chunk = os.read(fd, 4096)
                if not chunk:
                    raise OSError("serial port closed")
                buf += chunk
                *lines, buf = buf.split(b"\n")
                for ln in lines:
                    m = RAW_RE.search(ln)
                    if not m and ln.strip():
                        seq += 1
                        with lock:
                            textlog.append((seq, time.time(), ln.decode("utf-8", "replace").rstrip("\r")))
                            del textlog[:-500]
                    if m:
                        seq += 1
                        fields = {k.decode(): float(v) for k, v in FIELD_RE.findall(ln)}
                        with lock:
                            latest.clear(); latest.update(fields)
                            samples.append((seq, time.time(), int(m.group(1))))
                            if len(samples) > 20000:
                                del samples[:5000]
        except (OSError, BlockingIOError) as e:
            status.update(connected=False, error=str(e))
            if serial_fd is not None:
                try:
                    os.close(serial_fd)
                except OSError:
                    pass
            serial_fd = None
            time.sleep(1.0)


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self, code, body, ctype):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        u = urlparse(self.path)
        if u.path == "/":
            with open(os.path.join(HERE, "index.html"), "rb") as f:
                self._send(200, f.read(), "text/html; charset=utf-8")
        elif u.path == "/data":
            since = int(parse_qs(u.query).get("since", ["0"])[0])
            with lock:
                new = [s for s in samples[-2000:] if s[0] > since]
            self._send(200, json.dumps({"status": status, "samples": new, "fields": dict(latest)}).encode(), "application/json")
        elif u.path == "/log":
            since = int(parse_qs(u.query).get("since", ["0"])[0])
            with lock:
                new = [s for s in textlog if s[0] > since]
            self._send(200, json.dumps(new, ensure_ascii=False).encode(), "application/json; charset=utf-8")
        else:
            self._send(404, b"not found", "text/plain")

    def do_POST(self):
        # forward a one-letter sketch command (t, z, m, h ...) to the board
        u = urlparse(self.path)
        if u.path == "/cmd" and serial_fd is not None:
            cmd = parse_qs(u.query).get("c", [""])[0][:16]
            os.write(serial_fd, (cmd + "\n").encode())
            self._send(200, b"ok", "text/plain")
        else:
            self._send(400, b"not connected", "text/plain")


if __name__ == "__main__":
    threading.Thread(target=reader, daemon=True).start()
    print(f"serial {SERIAL} -> http://localhost:{HTTP_PORT}  (포트 사용 중엔 업로드 불가 / holds the port)", flush=True)
    ThreadingHTTPServer(("127.0.0.1", HTTP_PORT), H).serve_forever()
