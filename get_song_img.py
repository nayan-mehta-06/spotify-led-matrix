import requests
import json
import numpy as np
from io import BytesIO
from PIL import Image

def get_current_song_img(access_token, last_url, last_img):
    currently_playing_request = requests.get(
        url = "https://api.spotify.com/v1/me/player/currently-playing",
        headers = {"Authorization": f"Bearer {access_token}"},
        timeout=5,
    )
    
    if currently_playing_request.status_code == 401:
        print("refresh needed")
        return None, "refresh_needed"

    if currently_playing_request.status_code == 204:
        print("Nothing is playing.")
        return None, 'nothing is playing'
    
    currently_playing_request.raise_for_status()
    
    currently_playing_data = currently_playing_request.json()
    
    #print(json.dumps(currently_playing_data, indent=4))
    
    if (currently_playing_data['item'] != None 
    and 'album' in currently_playing_data['item']):
        print(currently_playing_data['item']['name'])
        image_url = currently_playing_data['item']['album']['images'][2]['url']
        
        if image_url == last_url:
            print("same song")
            return last_img, last_url
        
        img_response = requests.get(image_url, timeout=10)
        img_response.raise_for_status()

        img = Image.open(BytesIO(img_response.content)).convert("RGB")
        return np.array(img), image_url
    
    print("Error")
    return 'error'