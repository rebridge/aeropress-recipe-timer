# Copy this to config.py (git ignores config.py), fill it in, and upload config.py
# to the Pico next to main.py. Without config.py the timer still works; the day
# screens just say there's no Wi-Fi set up.

WIFI_SSID = "your-network"
WIFI_PASSWORD = "your-password"

# The kitchen-feed server. Use its IP address, not a name (see net.py).
FEED_URL = "http://192.168.1.20:8795/kitchen.json"

# The screen turns off by itself between these hours (24 h clock) if nobody
# touches the knob for a minute, and turns back on at the second one.
# NIGHT = None keeps it on all night.
NIGHT = (22, 6)

# True if turning the knob clockwise goes back in time instead of forward.
REVERSE_KNOB = False
