# net.py: Wi-Fi and the kitchen feed, done a little at a time so the main loop
# (and the brew timer's beeps) never stalls waiting on the network.
#
#   wifi = WiFi(ssid, password)      connects in the background, reconnects if dropped
#   feed = Feed("http://192.168.1.20:8795/kitchen.json")
#   every loop:  wifi.poll(now);  feed.poll(now, allowed=wifi.ok())
#
# The feed URL should use the server's IP address, not a name: looking up a name
# blocks the loop until the answer comes back.
import json
import socket
import select

try:
    from time import ticks_diff, ticks_add      # MicroPython: wrap-safe
except ImportError:                              # regular Python (for testing)
    def ticks_diff(a, b):
        return a - b

    def ticks_add(a, b):
        return a + b

EINPROGRESS, EAGAIN, EALREADY = 115, 11, 114
try:
    import errno
    EINPROGRESS, EAGAIN = errno.EINPROGRESS, errno.EAGAIN
    EALREADY = getattr(errno, "EALREADY", EALREADY)
except ImportError:
    pass
WAIT = (EINPROGRESS, EAGAIN, EALREADY)

CONNECT_GIVE_UP_MS = 30_000    # no Wi-Fi after this long: start the connection over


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


class Fetch:
    """One HTTP GET, moved forward a step at a time by step(). Never waits."""

    def __init__(self, url, now, timeout_ms=8000):
        host, port, path = _split(url)
        self.req = ("GET %s HTTP/1.0\r\nHost: %s\r\nConnection: close\r\n\r\n"
                    % (path, host)).encode()
        self.started = now
        self.timeout_ms = timeout_ms
        self.buf = b""
        self.result = None
        self.error = None
        self.done = False
        addr = socket.getaddrinfo(host, port)[0][-1]   # instant for an IP address
        self.s = socket.socket()
        self.s.setblocking(False)
        try:
            self.s.connect(addr)
        except OSError as e:
            if e.args[0] not in WAIT:
                self.s.close()
                raise
        self.poller = select.poll()
        self.poller.register(self.s, select.POLLOUT)
        self.sending = True

    def _end(self, error=None):
        try:
            self.s.close()
        except Exception:
            pass
        self.error = error
        self.done = True
        return True

    def step(self, now):
        """Call every loop. True once finished: then read .result or .error."""
        if self.done:
            return True
        if ticks_diff(now, self.started) > self.timeout_ms:
            return self._end("timed out")
        try:
            ready = self.poller.poll(0)
            if not ready:
                return False
            flags = ready[0][1]
            if flags & select.POLLERR:
                return self._end("can't connect")
            if self.sending:
                if flags & select.POLLHUP:
                    return self._end("can't connect")
                n = self.s.send(self.req)
                self.req = self.req[n:]
                if not self.req:
                    self.sending = False
                    self.poller.modify(self.s, select.POLLIN)
                return False
            chunk = self.s.recv(1024)
            if chunk:
                self.buf += chunk
                if len(self.buf) > 24_000:
                    return self._end("reply too big")
                return False
            return self._parse()                      # server closed: reply complete
        except OSError as e:
            if e.args[0] in WAIT:
                return False
            return self._end("network error %s" % e.args[0])

    def _parse(self):
        split = self.buf.find(b"\r\n\r\n")
        head, body = self.buf[:max(split, 0)], self.buf[split + 4:]
        self.buf = b""
        status = head.split(b"\r\n", 1)[0].split(b" ")
        if split < 0 or len(status) < 2 or status[1] != b"200":
            return self._end("server said %s" % (status[1].decode() if len(status) > 1 else "?"))
        try:
            self.result = json.loads(body.decode())
        except ValueError:
            return self._end("bad JSON")
        return self._end()


class Feed:
    """Keeps the latest kitchen.json and fetches a new one every few minutes."""
    EVERY_MS = 10 * 60_000
    RETRY_MS = 60_000

    def __init__(self, url):
        self.url = url
        self.data = None
        self.got_at = 0          # ticks_ms of the last good fetch
        self.version = 0         # goes up with every good fetch (for redraws)
        self.job = None
        self.next_at = None      # None = as soon as allowed
        self.error = None

    def poll(self, now, allowed=True):
        if self.job:
            if self.job.step(now):
                if self.job.error is None:
                    self.data = self.job.result
                    self.got_at = now
                    self.version += 1
                    self.error = None
                    self.next_at = ticks_add(now, self.EVERY_MS)
                else:
                    self.error = self.job.error
                    self.next_at = ticks_add(now, self.RETRY_MS)
                self.job = None
            return
        if allowed and (self.next_at is None or ticks_diff(now, self.next_at) >= 0):
            try:
                self.job = Fetch(self.url, now)
            except Exception as e:
                self.error = str(e) or type(e).__name__
                self.next_at = ticks_add(now, self.RETRY_MS)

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
        if self.data and ticks_diff(now, self.got_at) > ms and not self.job:
            self.next_at = None
