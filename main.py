import os
from dotenv import load_dotenv
import requests
import time
from rgbmatrix import RGBMatrix, RGBMatrixOptions

from authorization import first_time_login
from get_song_img import get_current_song_img

options = RGBMatrixOptions()
options.drop_privileges = False
options.hardware_mapping = 'adafruit-hat'

options.rows = 64
options.cols = 64
matrix = RGBMatrix(options = options)

load_dotenv()

CLIENT_ID = os.getenv("CLIENT_ID")
CLIENT_SECRET = os.getenv("CLIENT_SECRET")
REDIRECT_URI = os.getenv("REDIRECT_URI")

tokens = first_time_login(CLIENT_ID, CLIENT_SECRET, REDIRECT_URI)

tick_interval = 0.5
task_interval = 3.0

last_task_time = time.perf_counter()

last_url = ''
last_img = None

result, new_url = get_current_song_img(tokens["access_token"], last_url, last_img)

while True:
    loop_start = time.perf_counter()
    
    try:
        if loop_start - last_task_time >= task_interval:
            result, new_url = get_current_song_img(tokens["access_token"], last_url, last_img)
            
            last_task_time += task_interval

        if new_url == "refresh_needed":
            new_tokens = refresh_access_token(CLIENT_ID, CLIENT_SECRET, tokens["refresh_token"])
            tokens["access_token"] = new_tokens["access_token"]
            if "refresh_token" in new_tokens:
                tokens["refresh_token"] = new_tokens["refresh_token"]
            continue

        if new_url == "nothing is playing":
            elapsed = time.perf_counter() - loop_start
            sleep_time = max(0.0, tick_interval - elapsed)
            time.sleep(sleep_time)
            continue

        if new_url != last_url:
            last_url = new_url
            last_img = result
            print("new song")
            
            # send last_img to your LED matrix here
            
        for i in range(64):
            for j in range(64):
                matrix.SetPixel(i, j, last_img[i][j][0],
                                    last_img[i][j][1],
                                    last_img[i][j][2])

        elapsed = time.perf_counter() - loop_start
        sleep_time = max(0.0, tick_interval - elapsed)
        time.sleep(sleep_time)

    except requests.RequestException as e:
        print(f"Request failed: {e}")
        
        elapsed = time.perf_counter() - loop_start
        sleep_time = max(0.0, tick_interval - elapsed)
        time.sleep(sleep_time)