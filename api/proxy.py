from http.server import BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs, urljoin, quote
import urllib.request
import urllib.error
import ssl
import re

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/125.0.0.0 Safari/537.36"
)

def build_proxy_url(target_url, proxy_prefix="/api/proxy?url="):
    return proxy_prefix + quote(target_url, safe="")

def rewrite_m3u8(text, base_url, proxy_prefix="/api/proxy?url="):
    lines = text.splitlines()
    out = []
    uri_attr_re = re.compile(r'URI="([^"]+)"')

    for line in lines:
        stripped = line.strip()
        if not stripped:
            out.append(line)
            continue

        if stripped.startswith("#"):
            # Rewrite URI="..." inside tags like #EXT-X-KEY or #EXT-X-MAP or #EXT-X-MEDIA
            def repl(match):
                abs_uri = urljoin(base_url, match.group(1))
                return 'URI="' + build_proxy_url(abs_uri, proxy_prefix) + '"'

            out.append(uri_attr_re.sub(repl, line))
        else:
            abs_url = urljoin(base_url, stripped)
            out.append(build_proxy_url(abs_url, proxy_prefix))

    return "\n".join(out)


class handler(BaseHTTPRequestHandler):
    def _send_cors_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, HEAD, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "*")
        self.send_header("Access-Control-Expose-Headers", "*")

    def do_OPTIONS(self):
        self.send_response(204)
        self._send_cors_headers()
        self.end_headers()

    def do_GET(self):
        parsed = urlparse(self.path)
        params = parse_qs(parsed.query)
        target_url = params.get("url", [None])[0]

        if not target_url or not target_url.startswith(("http://", "https://")):
            self.send_response(400)
            self._send_cors_headers()
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.end_headers()
            self.wfile.write(b'{"error":"Missing or invalid url parameter"}')
            return

        req_headers = {
            "User-Agent": USER_AGENT,
            "Accept": "*/*",
        }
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
                    or final_url.split("?")[0].lower().endswith((".m3u8", ".m3u"))
                    or body.lstrip().startswith(b"#EXTM3U")
                )

                if is_m3u8 and final_url.split("?")[0].lower().endswith(".m3u8") or (
                    is_m3u8 and b"#EXT-X-" in body
                ):
                    text = body.decode("utf-8", errors="replace")
                    rewritten = rewrite_m3u8(text, final_url).encode("utf-8")
                    self.send_response(status)
                    self._send_cors_headers()
                    self.send_header("Content-Type", "application/vnd.apple.mpegurl; charset=utf-8")
                    self.send_header("Cache-Control", "no-cache")
                    self.end_headers()
                    self.wfile.write(rewritten)
                else:
                    self.send_response(status)
                    self._send_cors_headers()
                    self.send_header("Content-Type", content_type)
                    if resp.headers.get("Content-Range"):
                        self.send_header("Content-Range", resp.headers.get("Content-Range"))
                    if resp.headers.get("Accept-Ranges"):
                        self.send_header("Accept-Ranges", resp.headers.get("Accept-Ranges"))
                    self.end_headers()
                    self.wfile.write(body)

        except urllib.error.HTTPError as e:
            self.send_response(e.code)
            self._send_cors_headers()
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.end_headers()
            self.wfile.write(f"Upstream HTTP error: {e.code}".encode("utf-8"))
        except Exception as e:
            self.send_response(502)
            self._send_cors_headers()
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.end_headers()
            self.wfile.write(f"Proxy error: {str(e)}".encode("utf-8"))
