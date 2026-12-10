import requests
import webbrowser
import urllib.parse
import base64
import json

def first_time_login(CLIENT_ID, CLIENT_SECRET, REDIRECT_URI):
    SCOPE = "user-read-currently-playing"
    
    AUTH_HEADER = base64.b64encode(f"{CLIENT_ID}:{CLIENT_SECRET}".encode()).decode()

    url = "https://accounts.spotify.com/authorize?" + urllib.parse.urlencode({
        "response_type": "code",
        "client_id": CLIENT_ID,
        "scope": SCOPE,
        "redirect_uri": REDIRECT_URI,
    })
    webbrowser.open(url)
    redirected = input("paste the url after authorising access: ").strip()
    
    params = urllib.parse.parse_qs(urllib.parse.urlparse(redirected).query)
    
    code = params['code'][0]
    
    access_token_request = requests.post(
        url = 'https://accounts.spotify.com/api/token',
        auth = (CLIENT_ID, CLIENT_SECRET),
        data = {
            "grant_type": "authorization_code",
            "code": code,
            "redirect_uri": REDIRECT_URI
        }
    )
    
    tokens = access_token_request.json()
    
    return tokens

def refresh_access_token(CLIENT_ID, CLIENT_SECRET, refresh_token):
    access_token_request = requests.post(
        url = 'https://accounts.spotify.com/api/token',
        auth = (CLIENT_ID, CLIENT_SECRET),
        data = {
            "grant_type": "refresh_token",
            "refresh_token": refresh_token,
        }
    )
    
    tokens = access_token_request.json()
    
    return tokens