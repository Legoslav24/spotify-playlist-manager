import random
import json
import requests
import time
from collections import Counter
from spotify_api import login, get_user
from config import LASTFM_API_KEY
from pathlib import Path

sp = login()

ARTISTS_FILE = Path(__file__).resolve().parent / "artists.json"
GENRES_FILE = Path(__file__).resolve().parent / "genres.json"

with open(ARTISTS_FILE, "r", encoding="utf-8") as f:
    ARTISTS = json.load(f)
with open(GENRES_FILE, "r", encoding="utf-8") as f:
    GENRES = json.load(f)

allowed_genres = {
    "rock": [
        "rock",
        "alternative rock",
        "indie",
        "indie rock",
        "indie pop",
        "hard rock",
        "punk",
        "punk rock"
    ],
    "metal": [
        "metal",
        "heavy metal",
        "death metal",
        "black metal"
    ],
    "electronic and dance": [
        "electronic",
        "house",
        "deep house",
        "tech house",
        "techno",
        "trance",
        "dubstep",
        "drum and bass",
        "ambient",
        "disco",
        "dance",
        "edm"
    ],
    "hip hop and r&b": [
        "hip hop",
        "rap",
        "r&b",
        "soul",
        "funk"
    ],
    "jazz and blues": [
        "jazz",
        "blues"
    ],
    "country and folk": [
        "country",
        "folk",
        "singer-songwriter"
    ],
    "reggae and ska": [
        "reggae",
        "ska"
    ],
    "latin": [
        "latin",
        "reggaeton"
    ],
    "classical": [
        "classical",
        "opera"
    ],
    "soundtrack": [
        "soundtrack"
    ]
}

language_tags = ["english - en",
                 "czech - cs",
                 "slovak - sk",
                 "german - de",
                 "french - fr",
                 "spanish - es",
                 "italian - it",
                 "portuguese - pt",
                 "polish - pl",
                 "russian - ru",
                 "ukrainian - uk",
                 "dutch - nl",
                 "swedish- sv",
                 "norwegian - no",
                 "danish - da",
                 "finnish - fi",
                 "japanese - ja",
                 "korean - ko",
                 "chinese - zh",
                 "hungarian - hu",
                 "romanian - ro",
                 "croatian - hr",
                 "serbian - sr",
                 "bulgarian - bg",
                 "greek - el",
                 "turkish - tr",
                 "arabic - ar",
                 "hebrew - he",
                 "hindi - hi",
                 "thai - th",
                 "indonesian - id",
                 "instrumental"
                 ]

def restore_window(root):
    root.deiconify()
    root.update_idletasks()
    root.update()

    root.after(100, lambda: root.attributes("-fullscreen", True))
    root.after(200, lambda: root.attributes("-topmost", True))
    root.after(300, lambda: root.attributes("-topmost", False))
    root.after(400, root.focus_force)

def get_language(artist, root):
    root.withdraw()
    print(f'Výpis povolených tagů:\n{"\n".join(language_tags)}')
    answer = input(f"Zadejte jazyk pro interpreta '{artist}' pomocí jednoho či více z výše uvedených tagů: ")

    languages = [answer.strip().lower() for answer in answer.split(",")]
    restore_window(root)
    return languages

def get_lang_fam(languages):
    language_families = {
        "germanske": ["en", "de", "nl", "sv", "no", "da"],
        "slovanske": ["cs", "sk", "pl", "ru", "uk", "hr", "sr", "bg"],
        "romanske": ["fr", "es", "it", "pt", "ro"],
        "ugrofinske": ["fi", "hu"],
        "recke": ["el"],
        "turkicke": ["tr"],
        "semitske": ["ar", "he"],
        "indoarijske": ["hi"],
        "vychodoasijske": ["ja", "ko", "zh"],
        "jihovychodoasijske": ["th", "id"],
        "bez textu": ["instrumental"],
    }

    lang_fams = []

    for family, langs in language_families.items():
        if any(lang in languages for lang in langs):
            lang_fams.append(family)

    return lang_fams

def normalize(name):
    return name.strip().lower()

def get_artist_language(artist):
    return ARTISTS.get(artist, ["unknown"])

def get_current_language_info(languages, result):
    if len(languages) >= 3:
        lang1 = languages[0]
        lang2 = languages[1]
        lang3 = languages[2]
        language1_current_count = sum(1 for track in result if lang1 in languages)
        language2_current_count = sum(1 for track in result if lang2 in languages)
        language3_current_count = sum(1 for track in result if lang3 in languages)

        if language1_current_count > 0:
            language1_current_ratio = language1_current_count / len(result)
        else:
            language1_current_ratio = 0
        
        if language2_current_count > 0:
            language2_current_ratio = language2_current_count / len(result)
        else:
            language2_current_ratio = 0
        
        if language3_current_count > 0:
            language3_current_ratio = language3_current_count / len(result)
        else:
            language3_current_ratio = 0
        
        return language1_current_ratio, language2_current_ratio, language3_current_ratio
    
    elif len(languages) == 2:
        lang1 = languages[0]
        lang2 = languages[1]
        language1_current_count = sum(1 for track in result if lang1 in languages)
        language2_current_count = sum(1 for track in result if lang2 in languages)

        if language1_current_count > 0:
            language1_current_ratio = language1_current_count / len(result)
        else:
            language1_current_ratio = 0
        
        if language2_current_count > 0:
            language2_current_ratio = language2_current_count / len(result)
        else:
            language2_current_ratio = 0
        
        return language1_current_ratio, language2_current_ratio
    
    else:
        lang1 = languages[0]
        language1_current_count = sum(1 for track in result if lang1 in languages)

        if language1_current_count > 0:
            language1_current_ratio = language1_current_count / len(result)
        else:
            language1_current_ratio = 0

        return language1_current_ratio
    
def get_language_info(languages, tracks):
    if len(languages) >= 3:
        lang1 = languages[0]
        lang2 = languages[1]
        lang3 = languages[2]
        language1_current_count = sum(1 for track in tracks if lang1 in languages)
        language2_current_count = sum(1 for track in tracks if lang2 in languages)
        language3_current_count = sum(1 for track in tracks if lang3 in languages)

        if language1_current_count > 0:
            language1_current_ratio = language1_current_count / len(tracks)
        else:
            language1_current_ratio = 0
        
        if language2_current_count > 0:
            language2_current_ratio = language2_current_count / len(tracks)
        else:
            language2_current_ratio = 0
        
        if language3_current_count > 0:
            language3_current_ratio = language3_current_count / len(tracks)
        else:
            language3_current_ratio = 0
        
        return language1_current_ratio, language2_current_ratio, language3_current_ratio
    
    elif len(languages) == 2:
        lang1 = languages[0]
        lang2 = languages[1]
        language1_current_count = sum(1 for track in tracks if lang1 in languages)
        language2_current_count = sum(1 for track in tracks if lang2 in languages)

        if language1_current_count > 0:
            language1_current_ratio = language1_current_count / len(tracks)
        else:
            language1_current_ratio = 0
        
        if language2_current_count > 0:
            language2_current_ratio = language2_current_count / len(tracks)
        else:
            language2_current_ratio = 0
        
        return language1_current_ratio, language2_current_ratio
    
    else:
        lang1 = languages[0]
        language1_current_count = sum(1 for track in tracks if lang1 in languages)

        if language1_current_count > 0:
            language1_current_ratio = language1_current_count / len(tracks)
        else:
            language1_current_ratio = 0

        return language1_current_ratio
    
def load_genres(tracks):
    artists = set(track["artist"] for track in tracks)

    allowed_genres = {
        "pop",
        "rock",
        "alternative rock",
        "indie",
        "indie rock",
        "indie pop",
        "hard rock",
        "punk",
        "punk rock",
        "metal",
        "heavy metal",
        "death metal",
        "black metal",
        "electronic",
        "house",
        "deep house",
        "tech house",
        "techno",
        "trance",
        "dubstep",
        "drum and bass",
        "ambient",
        "hip hop",
        "rap",
        "r&b",
        "soul",
        "funk",
        "jazz",
        "blues",
        "country",
        "folk",
        "reggae",
        "ska",
        "latin",
        "reggaeton",
        "classical",
        "opera",
        "soundtrack",
        "disco",
        "dance",
        "edm",
        "singer-songwriter"
    }

    for artist in artists:

        if not artist.strip():
            continue

        if artist in GENRES:
            continue

        print(f"Hledám žánr: {artist}")

        try:
            response = requests.get(
                "https://musicbrainz.org/ws/2/artist/",
                params={
                    "query": f'artist:"{artist}"',
                    "fmt": "json",
                    "limit": 5
                },
                headers={
                    "User-Agent": "SpotifyRandomizer/1.0"
                }
            )

            data = response.json()
            artists_found = data.get("artists", [])

        except Exception as e:
            print(f"  → MusicBrainz chyba: {e}")
            artists_found = []

        if artists_found:

            best_artist = artists_found[0]

            for found_artist in artists_found:
                if found_artist["name"].lower() == artist.lower():
                    best_artist = found_artist
                    break

            mbid = best_artist["id"]

            print(f"  → MusicBrainz: {best_artist['name']}")

            time.sleep(1)

            try:
                response = requests.get(
                    f"https://musicbrainz.org/ws/2/artist/{mbid}",
                    params={
                        "inc": "genres",
                        "fmt": "json"
                    },
                    headers={
                        "User-Agent": "SpotifyRandomizer/1.0"
                    }
                )

                data = response.json()
                genres = data.get("genres", [])

            except Exception as e:
                print(f"  → MusicBrainz žánr chyba: {e}")
                genres = []

            if genres:
                genre = genres[0]["name"].lower()

                GENRES[artist] = genre

                print(f"  → žánr: {genre}")

                with open(GENRES_FILE, "w", encoding="utf-8") as f:
                    json.dump(GENRES, f, ensure_ascii=False, indent=4)

                continue

        print("  → MusicBrainz žánr nenalezen, zkouším Last.fm...")

        try:
            response = requests.get(
                "https://ws.audioscrobbler.com/2.0/",
                params={
                    "method": "artist.getTopTags",
                    "artist": artist,
                    "api_key": LASTFM_API_KEY,
                    "format": "json",
                    "autocorrect": 1
                }
            )

            data = response.json()

            tags = data.get("toptags", {}).get("tag", [])

        except Exception as e:
            print(f"  → Last.fm chyba: {e}")
            tags = []

        genre = None

        for tag in tags:
            tag_name = tag.get("name", "").strip().lower()

            if tag_name in allowed_genres:
                genre = tag_name
                break

        if genre:
            GENRES[artist] = genre
            print(f"  → Last.fm žánr: {genre}")
        else:
            GENRES[artist] = "OTHER"
            print("  → žánr nenalezen → OTHER")

        with open(GENRES_FILE, "w", encoding="utf-8") as f:
            json.dump(GENRES, f, ensure_ascii=False, indent=4)

        time.sleep(1)

def get_genre(track):
    for artist in GENRES:
        if normalize(track["artist"]) == normalize(artist):
            return GENRES[artist]

    return "OTHER"

def get_genre_info(genre, tracks):
    genres_count = Counter(
        get_genre(track)
        for track in tracks
    )

    genre_count = genres_count[genre]

    if genre_count > 0:
        genre_target_ratio = genre_count / len(tracks)
    else:
        genre_target_ratio = 0

    return genre_target_ratio

def get_current_genre_info(genre, result):
    genres_current_count = Counter(
        get_genre(track)
        for track in result
    )

    genre_current_count = genres_current_count[genre]

    if genre_current_count > 0:
        genre_current_ratio = genre_current_count / len(result)
    else:
        genre_current_ratio = 0

    return genre_current_ratio

def get_artist_info(artist, tracks):
    artists_count = Counter(track["artist"] for track in tracks)
    artist_count = artists_count[artist]
    
    if artist_count > 0:
        artist_target_ratio = artist_count/len(tracks)
    else:
        artist_target_ratio = 0
    
    return artist_target_ratio
    
def get_current_artist_info(artist, tracks, remaining):
    added = [x for x in tracks if x not in remaining]
    artists_current_count = Counter(track["artist"] for track in added)
    artist_current_count = artists_current_count[artist]

    if artist_current_count > 0:
        artist_current_ratio = artist_current_count/len(added)
    else:
        artist_current_ratio = 0
    
    return artist_current_ratio

def artist_score(track, recent_tracks, tracks, remaining):
    score = 0
    recent_artists = []
    artist = track["artist"]
    artist_target_ratio = get_artist_info(artist, tracks)
    artist_current_ratio = get_current_artist_info(artist, tracks, remaining)

    for song in recent_tracks:
        recent_artists.append(song["artist"])
    
    if track["artist"] in recent_artists:
        score -= 1000
    elif artist_current_ratio > artist_target_ratio:
        score -= 250
    elif artist_current_ratio < artist_target_ratio:
        score += 250
    
    return score

def language_score(track, recent_tracks, root, result, tracks):
    languages = get_artist_language(track["artist"])
    if languages == ["unknown"]:
        languages = get_language(track["artist"], root)
        ARTISTS[track["artist"]] = languages
        with open(ARTISTS_FILE, "w", encoding="utf-8") as f:
            json.dump(ARTISTS, f, ensure_ascii=False, indent=4)

    score = 0
    if len(languages) >= 3:
        lang1_current_ratio, lang2_current_ratio, lang3_current_ratio = get_current_language_info(languages, result)

        lang1_target_ratio, lang2_target_ratio, lang3_target_ratio = get_language_info(languages, tracks)
    elif len(languages) == 2:
        lang1_current_ratio, lang2_current_ratio = get_current_language_info(languages, result)
        lang3_current_ratio = 0

        lang1_target_ratio, lang2_target_ratio = get_language_info(languages, tracks)
        lang3_target_ratio = 0
    else:
        lang1_current_ratio = get_current_language_info(languages, result)
        lang2_current_ratio = 0
        lang3_current_ratio = 0

        lang1_target_ratio = get_language_info(languages, tracks)
        lang2_target_ratio = 0
        lang3_target_ratio = 0

    if languages in get_artist_language(recent_tracks[-1]["artist"]):
        score -= 1000
    elif languages in [get_artist_language(t["artist"]) for t in recent_tracks]:
        score -= 500
    elif "cs" in languages and "sk" in [get_artist_language(t["artist"]) for t in recent_tracks]:
        score -= 500
    elif "sk" in languages and "cs" in [get_artist_language(t["artist"]) for t in recent_tracks]:
            score -= 500
    elif get_lang_fam(languages) in get_lang_fam([get_artist_language(t["artist"]) for t in recent_tracks]):
        score -= 250

    if len(languages) >= 3:
        if lang1_current_ratio > lang1_target_ratio:
            score -= 250
        elif lang1_current_ratio < lang1_target_ratio:
            score += 250

        if lang2_current_ratio > lang2_target_ratio:
            score -= 250
        elif lang2_current_ratio < lang2_target_ratio:
            score += 250

        if lang3_current_ratio > lang3_target_ratio:
            score -= 250
        elif lang3_current_ratio < lang3_target_ratio:
            score += 250
    elif len(languages) == 2:
        if lang1_current_ratio > lang1_target_ratio:
            score -= 250
        elif lang1_current_ratio < lang1_target_ratio:
            score += 250

        if lang2_current_ratio > lang2_target_ratio:
            score -= 250
        elif lang2_current_ratio < lang2_target_ratio:
            score += 250
    elif len(languages) == 1:
        if lang1_current_ratio > lang1_target_ratio:
            score -= 250
        elif lang1_current_ratio < lang1_target_ratio:
            score += 250
    return score

def genre_score(track, recent_tracks, result, tracks):
    score = 0

    if get_genre(track) == get_genre(recent_tracks[-1]):
        score -= 1000
    elif get_genre(track) in [get_genre(t) for t in recent_tracks]:
        score -= 500    
    
    if get_current_genre_info(get_genre(track), result) > get_genre_info(get_genre(track), tracks):
        score -= 250
    elif get_current_genre_info(get_genre(track), result) < get_genre_info(get_genre(track), tracks):
        score += 250

    return score

def score_candidate(track, result, tracks, remaining, artist_shuffle, language_shuffle, genre_shuffle, root):
    score = 0

    recent_tracks = result[-5:]
    if artist_shuffle:
        score += artist_score(track, recent_tracks, tracks, remaining)
    if language_shuffle:
        score += language_score(track, recent_tracks, root, result, tracks)
    if genre_shuffle:
        score += genre_score(track, recent_tracks, result, tracks)

    return score

def smart_shuffle(
    tracks,
    artist_shuffle=True,
    language_shuffle=True,
    genre_shuffle=True,
    progress_callback=None,
    root=None
):
    tracks = [track.copy() for track in tracks]

    load_genres(tracks)

    remaining = tracks.copy()
    result = []

    track_count = 0
    total_tracks = len(tracks)

    while remaining:
        if not result:
            first = random.choice(remaining)
            result.append(first)
            remaining.remove(first)
            continue

        candidates = random.sample(
            remaining,
            min(50, len(remaining))
        )

        best_tracks = []

        for track in candidates:
            score = score_candidate(
                track,
                result,
                tracks,
                remaining,
                artist_shuffle,
                language_shuffle,
                genre_shuffle,
                root
            )

            if not best_tracks or score > best_tracks[0][0]:
                best_tracks = [(score, track)]
            elif score == best_tracks[0][0]:
                best_tracks.append((score, track))

        chosen = random.choice(best_tracks)[1]

        result.append(chosen)
        remaining.remove(chosen)
        track_count += 1

        languages = get_artist_language(chosen["artist"])

        if track_count % 50 == 0:
            print(
                f"Zpracováno {track_count}/{total_tracks} skladeb, "
            )

        if progress_callback:
            progress_callback(
                track_count,
                total_tracks
            )

    return result

def genre_playlist(tracks, genre, allowed_genres, progress_callback, root):
    track_count = 0
    total_tracks = len(tracks)

    chosen_tracks = []

    for track in tracks:
        if any(genre in get_genre(track) for genre in allowed_genres):
            chosen_tracks.append(track)
            track_count += 1

    if progress_callback:
        progress_callback(
            track_count,
            total_tracks
            )

    return chosen_tracks

def create_playlist(sp, tracks, name):
    playlist = sp.current_user_playlist_create(
        name=name,
        public=False,
    )

    uris = [
        f"spotify:track:{t['id']}"
        for t in tracks
        if t["id"]
    ]

    for i in range(0, len(uris), 100):
        sp._post(
            f"playlists/{playlist['id']}/items",
            payload={
                "uris": uris[i:i + 100]
            }
        )

    return playlist

def get_user_playlists(sp):
    playlists = []
    user_id = get_user(sp)["id"]

    results = sp.current_user_playlists(limit=50)

    while results:
        for playlist in results["items"]:
            owner_id = playlist.get("owner", {}).get("id")

            if owner_id and owner_id != user_id and not playlist.get("collaborative"):
                continue

            playlists.append({
                "id": playlist["id"],
                "name": playlist["name"],
                "tracks": playlist["items"]["total"]
            })

        if results["next"]:
            results = sp.next(results)
        else:
            break

    return playlists