from locale import normalize
import spotipy
from spotipy.oauth2 import SpotifyOAuth

from config import *

def login():
    return spotipy.Spotify(
        auth_manager=SpotifyOAuth(
            client_id=CLIENT_ID,
            client_secret=CLIENT_SECRET,
            redirect_uri=REDIRECT_URI,
            scope=SCOPES,
            show_dialog=True
        )
    )

def get_user(sp):
    return sp.current_user()

def load_playlist(sp, playlist_id):
    results = sp.playlist_tracks(playlist_id)
    tracks = []
    artists = {}

    while True:
        for item in results["items"]:
            track = item.get("item")

            if track is None:
                continue

            try:
                artists[track[normalize("artists")][0]["name"]] += 1
            except KeyError:
                artists[track[normalize("artists")][0]["name"]] = 1

            tracks.append({
                "id": track["id"],
                "name": track["name"],
                "artist": track["artists"][0]["name"]
            })

        if results["next"]:
            results = sp.next(results)
        else:
            break
    
    
    return tracks, artists
