# net.py: Wi-Fi and the kitchen feed.
#
#   wifi = WiFi(ssid, password)      connects in the background, reconnects if dropped
#   feed = Feed("http://192.168.1.20:8795/kitchen.json")
#   every loop:  wifi.poll(now);  feed.poll(now, allowed=...)
#
# Fetching is an ordinary request with a short time limit. On the home network it
# takes a few milliseconds; only when the server is down does it hold the loop, for
# up to TIMEOUT_S, so main.py never fetches during a brew or on the Brew page, and
# failures back off to one try every 10 minutes.
#
# The feed URL should use the server's IP address, not a name: looking up a name
# can take much longer.
import json
import socket

try:
    from time import ticks_diff, ticks_add      # MicroPython: wrap-safe
except ImportError:                              # regular Python (for testing)
    def ticks_diff(a, b):
        return a - b

    def ticks_add(a, b):
        return a + b

CONNECT_GIVE_UP_MS = 30_000    # no Wi-Fi after this long: start the connection over
TIMEOUT_S = 2                  # longest a fetch may take
MAX_REPLY = 24_000             # bytes; kitchen.json is usually 1-3 KB

# short names for the errors you're likely to see, to fit on the screen
ERRORS = {110: "timed out", 111: "refused", 113: "unreachable", 104: "reset", 103: "aborted"}


class WiFi:
    def __init__(self, ssid, password, hostname="kitchen-timer"):
        import network
        self.ssid, self.password = ssid, password
        for setup in (lambda: network.country("US"), lambda: network.hostname(hostname)):
            try:
                setup()
            except Exception:
                pass                          # older MicroPython: fine without
        self.wlan = network.WLAN(network.STA_IF)
        self.wlan.active(True)
        try:
            self.wlan.config(pm=0xA11140)     # turn off power saving: replies come quicker
        except Exception:
            pass
        self.tried_at = None

    def ok(self):
        return self.wlan.isconnected()

    def poll(self, now):
        if self.wlan.isconnected():
            return True
        if self.tried_at is None or ticks_diff(now, self.tried_at) > CONNECT_GIVE_UP_MS:
            try:
                self.wlan.disconnect()
            except Exception:
                pass
            self.wlan.connect(self.ssid, self.password)   # returns at once
            self.tried_at = now
        return False


def _split(url):
    """http://host:port/path -> (host, port, path)"""
    if not url.startswith("http://"):
        raise ValueError("FEED_URL must start with http://")
    rest = url[7:]
    slash = rest.find("/")
    hostport, path = (rest, "/") if slash < 0 else (rest[:slash], rest[slash:])
    colon = hostport.find(":")
    if colon < 0:
        return hostport, 80, path
    return hostport[:colon], int(hostport[colon + 1:]), path


def get_json(url, timeout_s=TIMEOUT_S):
    """GET url and return the parsed JSON. Raises on any problem."""
    host, port, path = _split(url)
    addr = socket.getaddrinfo(host, port)[0][-1]
    req = ("GET %s HTTP/1.0\r\nHost: %s\r\nConnection: close\r\n\r\n" % (path, host)).encode()
    s = socket.socket()
    try:
        s.settimeout(timeout_s)
        s.connect(addr)
        while req:
            req = req[s.send(req):]
        buf = b""
        while True:
            chunk = s.recv(1024)
            if not chunk:
                break                                  # server closed: reply complete
            buf += chunk
            if len(buf) > MAX_REPLY:
                raise ValueError("reply too big")
    finally:
        s.close()
    split = buf.find(b"\r\n\r\n")
    status = buf[:max(split, 0)].split(b"\r\n", 1)[0].split(b" ")
    if split < 0 or len(status) < 2 or status[1] != b"200":
        raise ValueError("server said %s" % (status[1].decode() if len(status) > 1 else "?"))
    return json.loads(buf[split + 4:].decode())


def describe(e):
    """A short reason for the screen (16 characters)."""
    if isinstance(e, OSError) and e.args and isinstance(e.args[0], int):
        return ERRORS.get(e.args[0], "net error %d" % e.args[0])
    if isinstance(e, OSError) and "timed out" in str(e):
        return "timed out"
    if isinstance(e, ValueError) and e.args:
        return str(e.args[0])[:16]
    return type(e).__name__[:16]


class Feed:
    """Keeps the latest kitchen.json and fetches a new one every few minutes."""
    EVERY_MS = 10 * 60_000
    RETRY_MS = 30_000            # first retry after a failure; doubles up to EVERY_MS

    def __init__(self, url):
        self.url = url
        self.data = None
        self.got_at = 0          # ticks_ms of the last good fetch
        self.version = 0         # goes up with every good fetch (for redraws)
        self.next_at = None      # None = as soon as allowed
        self.error = None
        self.fails = 0

    def poll(self, now, allowed=True):
        if not allowed or (self.next_at is not None and ticks_diff(now, self.next_at) < 0):
            return
        try:
            self.data = get_json(self.url)
        except Exception as e:
            self.error = describe(e)
            self.fails += 1
            wait = min(self.EVERY_MS, self.RETRY_MS * (1 << min(self.fails - 1, 5)))
            self.next_at = ticks_add(now, wait)
            print("feed:", self.error)
            return
        self.got_at = now
        self.version += 1
        self.error = None
        self.fails = 0
        self.next_at = ticks_add(now, self.EVERY_MS)

    def age_ms(self, now):
        return ticks_diff(now, self.got_at) if self.data else None

    def clock(self, now):
        """(days since the data's first day, seconds into the local day), or None.
        Uses the server's clock, so the Pico needs no time zone or clock of its own."""
        if not self.data:
            return None
        s = self.data["now_s"] + ticks_diff(now, self.got_at) // 1000
        return s // 86400, s % 86400

    def refresh_if_older(self, now, ms):
        if self.data and ticks_diff(now, self.got_at) > ms:
            self.next_at = None
