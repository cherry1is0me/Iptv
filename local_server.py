#!/usr/bin/env python3
"""
Yerel CORS Proxy + Statik Sunucu (Samsung IPTV Clone)
Kullanım: python local_server.py
Tarayıcıda otomatik olarak http://127.0.0.1:8080 adresini açar.
"""

from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs, urljoin, quote
import urllib.request
import urllib.error
import webbrowser
import threading
import ssl
import os
import re

PORT = 8080
USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/125.0.0.0 Safari/537.36"
)


def rewrite_m3u8(text, base_url):
    lines = text.splitlines()
    out = []
    uri_attr_re = re.compile(r'URI="([^"]+)"')
    for line in lines:
        stripped = line.strip()
        if not stripped:
            out.append(line)
            continue
        if stripped.startswith("#"):
            def repl(match):
                abs_uri = urljoin(base_url, match.group(1))
                return 'URI="/api/proxy?url=' + quote(abs_uri, safe="") + '"'
            out.append(uri_attr_re.sub(repl, line))
        else:
            abs_url = urljoin(base_url, stripped)
            out.append("/api/proxy?url=" + quote(abs_url, safe=""))
    return "\n".join(out)


class IPTVHandler(SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, HEAD, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "*")
        self.send_header("Access-Control-Expose-Headers", "*")
        super().end_headers()

    def do_OPTIONS(self):
        self.send_response(204)
        self.end_headers()

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path == "/api/proxy":
            self._handle_proxy(parsed)
            return
        super().do_GET()

    def _handle_proxy(self, parsed):
        params = parse_qs(parsed.query)
        target_url = params.get("url", [None])[0]
        if not target_url or not target_url.startswith(("http://", "https://")):
            self.send_response(400)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.end_headers()
            self.wfile.write(b'{"error":"Missing or invalid url parameter"}')
            return

        req_headers = {"User-Agent": USER_AGENT, "Accept": "*/*"}
        if "Range" in self.headers:
            req_headers["Range"] = self.headers["Range"]

        req = urllib.request.Request(target_url, headers=req_headers, method="GET")
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE

        try:
            with urllib.request.urlopen(req, timeout=15, context=ctx) as resp:
                status = resp.getcode() or 200
                final_url = resp.geturl() or target_url
                content_type = resp.headers.get("Content-Type", "application/octet-stream")
                body = resp.read()

                is_m3u8 = (
                    "mpegurl" in content_type.lower()
                    or final_url.split("?")[0].lower().endswith(".m3u8")
                    or (body.lstrip().startswith(b"#EXTM3U") and b"#EXT-X-" in body)
                )

                if is_m3u8:
                    text = body.decode("utf-8", errors="replace")
                    rewritten = rewrite_m3u8(text, final_url).encode("utf-8")
                    self.send_response(status)
                    self.send_header("Content-Type", "application/vnd.apple.mpegurl; charset=utf-8")
                    self.send_header("Cache-Control", "no-cache")
                    self.end_headers()
                    self.wfile.write(rewritten)
                else:
                    self.send_response(status)
                    self.send_header("Content-Type", content_type)
                    if resp.headers.get("Content-Range"):
                        self.send_header("Content-Range", resp.headers.get("Content-Range"))
                    if resp.headers.get("Accept-Ranges"):
                        self.send_header("Accept-Ranges", resp.headers.get("Accept-Ranges"))
                    self.end_headers()
                    self.wfile.write(body)
        except urllib.error.HTTPError as e:
            self.send_response(e.code)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.end_headers()
            self.wfile.write(f"Upstream HTTP error: {e.code}".encode("utf-8"))
        except Exception as e:
            self.send_response(502)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.end_headers()
            self.wfile.write(f"Proxy error: {str(e)}".encode("utf-8"))


if __name__ == "__main__":
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    server = ThreadingHTTPServer(("127.0.0.1", PORT), IPTVHandler)
    url = f"http://127.0.0.1:{PORT}/index.html"
    print(f"IPTV CORS Sunucusu baslatildi: {url}")
    threading.Timer(0.8, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nSunucu durduruldu.")
        server.server_close()
