"""Who may talk to the small web servers of this folder (live_telemetry.py, mcp_server.py, detect.py --http).

A server on this PC is not private by itself: every web page that is open in the browser can send requests to
http://localhost, and with --bind 0.0.0.0 everybody in the same Wi-Fi can. So each request passes three checks:

  1. It comes from this PC under a name of this PC (localhost, 127.0.0.1, ::1). A foreign name that only points here is refused.
  2. If a browser sends it, it comes from the page of this very server, not from another website.
  3. Everybody who is not this PC needs the key. It is printed at the start; choose your own with --key or FPV_GS_KEY.

The key goes as the header "Authorization: Bearer <key>", or once as ?key=<key> in the address (the browser then keeps it in a
cookie). It is sent without encryption: fine in your own Wi-Fi, never through the internet.
Only the standard library is needed.
"""
import hashlib, hmac, ipaddress, os, secrets
from urllib.parse import parse_qsl, urlencode

NAMES = ('localhost', '127.0.0.1', '[::1]')
COOKIE = 'fpv_gs'
ABC = 'abcdefghjkmnpqrstuvwxyz23456789'          # without characters that look alike


def is_here(ip):
    """Is this the address of this PC itself (loopback)?"""
    try:
        a = ipaddress.ip_address(str(ip).split('%')[0])
    except ValueError:
        return False
    return (getattr(a, 'ipv4_mapped', None) or a).is_loopback


def make_key(given=None):
    k = given or os.environ.get('FPV_GS_KEY')
    if k and (len(k) < 8 or not k.isascii() or not k.isprintable() or ' ' in k):
        raise SystemExit('The key needs at least 8 characters: letters and digits, no spaces.')
    return k or ''.join(secrets.choice(ABC) for _ in range(8))


class Door:
    """key = None: only this PC gets in."""

    def __init__(self, key=None):
        self.key = key

    def token(self):
        return hashlib.sha256(('fpv ' + self.key).encode()).hexdigest()          # what the browser keeps: not the key itself

    def refuse(self, headers, ip, path='/'):
        """None = come in. Otherwise (status, reason). headers: anything with .get() and names in small letters."""
        host, origin = (headers.get('host') or '').strip().lower(), headers.get('origin')
        name = host[:host.find(']') + 1] if host.startswith('[') else host.rsplit(':', 1)[0]
        here = is_here(ip)
        if here and name not in NAMES:
            return 403, f'refused: asked for "{name}", but this is localhost'
        if origin is not None and origin.strip().lower() != 'http://' + host:
            return 403, 'refused: this request comes from another web page'
        if headers.get('sec-fetch-site') in ('cross-site', 'same-site') and headers.get('sec-fetch-mode') != 'navigate':
            return 403, 'refused: this request comes from another web page'
        if here:
            return None
        if not self.key:
            return 403, 'refused: only for this PC'
        if not self.has_key(headers, path):
            return 401, 'key needed: it stands in the window of the ground station. Header "Authorization: Bearer <key>" or ?key=<key>'
        return None

    def has_key(self, headers, path):
        same = lambda a, b: hmac.compare_digest(a.encode('utf-8', 'replace'), b.encode())
        kind, _, k = (headers.get('authorization') or '').partition(' ')
        if kind.lower() == 'bearer' and same(k.strip(), self.key):
            return True
        if any(n == 'key' and same(v, self.key) for n, v in parse_qsl(path.partition('?')[2])):
            return True
        return any(c.strip().startswith(COOKIE + '=') and same(c.strip()[len(COOKIE) + 1:], self.token()) for c in (headers.get('cookie') or '').split(';'))

    def enter(self, handler):
        """For a BaseHTTPRequestHandler: True = go on. Otherwise the answer has already been sent."""
        h, path = handler.headers, handler.path
        no = self.refuse(h, handler.client_address[0], path)
        if no is None and self.key and 'text/html' in (h.get('accept') or '') and any(n == 'key' for n, _ in parse_qsl(path.partition('?')[2])):
            # the key was in the address: keep it as a cookie and take it out of the address (and so out of the history)
            base, _, q = path.partition('?')
            rest = urlencode([(n, v) for n, v in parse_qsl(q) if n != 'key'])
            return self._say(handler, 303, 'key accepted', {'Location': '/' + base.lstrip('/') + ('?' + rest if rest else ''), 'Set-Cookie': f'{COOKIE}={self.token()}; Path=/; HttpOnly; SameSite=Strict'})
        if no is None:
            return True
        if no[0] == 401:
            import time
            time.sleep(0.5)                                          # guessing keys gets slow
        return self._say(handler, *no)

    @staticmethod
    def _say(handler, code, text, more=None):
        handler.close_connection = True                                # a refused body is not read, so nothing may follow on this connection
        b = text.encode()
        handler.send_response(code)
        for k, v in {'Content-Type': 'text/plain; charset=utf-8', 'Content-Length': str(len(b)), 'Cache-Control': 'no-store', 'Connection': 'close', **(more or {})}.items():
            handler.send_header(k, v)
        handler.end_headers()
        handler.wfile.write(b)
        return False


class AsgiDoor:
    """The same door in front of an ASGI app (mcp_server.py --http)."""

    def __init__(self, app, door):
        self.app, self.door = app, door

    async def __call__(self, scope, receive, send):
        if scope['type'] == 'http':
            h = {k.decode('latin-1').lower(): v.decode('latin-1') for k, v in scope['headers']}
            no = self.door.refuse(h, (scope.get('client') or ('?',))[0], scope['path'] + '?' + scope.get('query_string', b'').decode('latin-1'))
            if no:
                if no[0] == 401:
                    import asyncio
                    await asyncio.sleep(0.5)
                b = no[1].encode()
                await send({'type': 'http.response.start', 'status': no[0], 'headers': [(b'content-type', b'text/plain; charset=utf-8'), (b'content-length', str(len(b)).encode())]})
                await send({'type': 'http.response.body', 'body': b})
                return
        await self.app(scope, receive, send)
