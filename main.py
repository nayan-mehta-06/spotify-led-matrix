import os
import sys
import time
import select
import termios
import tty

import numpy as np
import requests
from PIL import Image
from dotenv import load_dotenv
from rgbmatrix import RGBMatrix, RGBMatrixOptions

from authorization import first_time_login, refresh_access_token  # adjust if refresh lives elsewhere
from get_song_img import get_current_song_img

# ---- Matrix setup ----
options = RGBMatrixOptions()
options.drop_privileges = False
options.hardware_mapping = 'adafruit-hat-pwm'
options.gpio_slowdown = 2
options.brightness = 80
options.rows = 64
options.cols = 64
matrix = RGBMatrix(options=options)
canvas = matrix.CreateFrameCanvas()

# ---- Spotify credentials ----
load_dotenv()
CLIENT_ID = os.getenv("CLIENT_ID")
CLIENT_SECRET = os.getenv("CLIENT_SECRET")
REDIRECT_URI = os.getenv("REDIRECT_URI")

tokens = first_time_login(CLIENT_ID, CLIENT_SECRET, REDIRECT_URI)

POLL_INTERVAL = 1.0  # seconds between Spotify checks


def show(arr):
    """Draw an image array on the matrix in one go, whatever its size."""
    global canvas
    # transpose keeps the original [x][y] indexing; remove it if the art looks mirrored
    img = Image.fromarray(np.asarray(arr, dtype=np.uint8).transpose(1, 0, 2)).convert("RGB")
    canvas.SetImage(img.resize((64, 64)))
    canvas = matrix.SwapOnVSync(canvas)


def get_key():
    """Return a pressed key if there is one, else None (non-blocking)."""
    if select.select([sys.stdin], [], [], 0)[0]:
        return sys.stdin.read(1)
    return None


last_url = ''
last_img = None
last_poll = 0.0
paused = False

old_settings = termios.tcgetattr(sys.stdin)
tty.setcbreak(sys.stdin.fileno())  # read keys instantly, no Enter needed
print("Controls: p = pause/resume, q = quit")

try:
    while True:
        key = get_key()
        if key == 'q':
            break
        if key == 'p':
            paused = not paused
            if paused:
                matrix.Clear()
                print("paused")
            else:
                print("resumed")
                last_poll = 0.0  # poll straight away
                if last_img is not None:
                    show(last_img)

        if not paused:
            now = time.perf_counter()
            if now - last_poll >= POLL_INTERVAL:
                last_poll = now
                try:
                    result, new_url = get_current_song_img(
                        tokens["access_token"], last_url, last_img
                    )

                    if new_url == "refresh_needed":
                        new_tokens = refresh_access_token(
                            CLIENT_ID, CLIENT_SECRET, tokens["refresh_token"]
                        )
                        tokens["access_token"] = new_tokens["access_token"]
                        if "refresh_token" in new_tokens:
                            tokens["refresh_token"] = new_tokens["refresh_token"]
                        last_poll = 0.0  # poll again immediately with the new token

                    elif new_url == "nothing is playing":
                        pass  # keep showing the last art (or call matrix.Clear() here)

                    elif new_url != last_url:
                        last_url = new_url
                        last_img = result
                        print("new song")
                        show(result)

                except requests.RequestException as e:
                    print(f"Request failed: {e}")

        time.sleep(0.05)

except KeyboardInterrupt:
    pass
finally:
    termios.tcsetattr(sys.stdin, termios.TCSADRAIN, old_settings)  # restore terminal
    matrix.Clear()