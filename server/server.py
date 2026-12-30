from flask import Flask, abort, jsonify, redirect, request
from functools import  wraps
from flask_cors import CORS, cross_origin
from cachelib import SimpleCache
from dotenv import load_dotenv
import uuid
import time
from functools import update_wrapper
from flask import request, g
import zlib
import json
from urllib.parse import urlencode
import deezer
import spotipy
from spotipy.oauth2 import SpotifyClientCredentials

# Reads SPOTIPY_CLIENT_ID and SPOTIPY_CLIENT_SECRET from server/.env
load_dotenv()

cache = SimpleCache(threshold=20000)

app = Flask(__name__)

#Allowed origins
ORIGINS = ['*']

app.config['CORS_HEADERS'] = "Content-Type"
app.config['CORS_RESOURCES'] = {r"/*": {"origins": ORIGINS}}
app.config['PROPAGATE_EXCEPTIONS'] = True

cors = CORS(app)

client_credentials_manager = SpotifyClientCredentials()
# No automatic retries: on a rate limit Spotify can ask to wait for hours
sp = spotipy.Spotify(client_credentials_manager=client_credentials_manager,
                     retries=0, status_retries=0, requests_timeout=10)


@app.errorhandler(spotipy.SpotifyException)
def spotify_error(error):
    return jsonify(error=str(error)), error.http_status if error.http_status >= 400 else 502


@app.errorhandler(deezer.DeezerError)
def deezer_error(error):
    return jsonify(error=str(error)), 502


genres = {
    "genres": [ "acoustic", "afrobeat", "alt-rock", "alternative", "ambient", "anime", "black-metal", "bluegrass", "blues", "bossanova", "brazil", "breakbeat", "british", "cantopop", "chicago-house", "children", "chill", "classical", "club", "comedy", "country", "dance", "dancehall", "death-metal", "deep-house", "detroit-techno", "disco", "disney", "drum-and-bass", "dub", "dubstep", "edm", "electro", "electronic", "emo", "folk", "forro", "french", "funk", "garage", "german", "gospel", "goth", "grindcore", "groove", "grunge", "guitar", "happy", "hard-rock", "hardcore", "hardstyle", "heavy-metal", "hip-hop", "holidays", "honky-tonk", "house", "idm", "indian", "indie", "indie-pop", "industrial", "iranian", "j-dance", "j-idol", "j-pop", "j-rock", "jazz", "k-pop", "kids", "latin", "latino", "malay", "mandopop", "metal", "metal-misc", "metalcore", "minimal-techno", "movies", "mpb", "new-age", "new-release", "opera", "pagode", "party", "philippines-opm", "piano", "pop", "pop-film", "post-dubstep", "power-pop", "progressive-house", "psych-rock", "punk", "punk-rock", "r-n-b", "rainy-day", "reggae", "reggaeton", "road-trip", "rock", "rock-n-roll", "rockabilly", "romance", "sad", "salsa", "samba", "sertanejo", "show-tunes", "singer-songwriter", "ska", "sleep", "songwriter", "soul", "soundtracks", "spanish", "study", "summer", "swedish", "synth-pop", "tango", "techno", "trance", "trip-hop", "turkish", "work-out", "world-music" ]
}


def cached(timeout=5 * 60, key='view/%s'):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            cache_key = key % request.path
            rv = cache.get(cache_key)
            if rv is not None:
                return rv
            rv = f(*args, **kwargs)
            cache.set(cache_key, rv, timeout=timeout)
            return rv
        return decorated_function
    return decorator


@app.route('/api/genres/<genre_name>/artists')
@cached(timeout=30 * 60)
def get_genre_artists(genre_name):
    response = sp.recommendations(seed_genres=genre_name, limit=50)
    return jsonify(response)

@app.route('/api/genres')
@cached(timeout=30 * 60)
def get_all_genres():
    return jsonify(genres)

@app.route('/spotify/artists/<artist_id>')
def get_artist(artist_id):
    response = sp.artist(artist_id)
    return jsonify(response)

@app.route('/spotify/artists')
def get_artists():
    ids = request.args.get('ids').split(',')
    response = sp.artists(ids)
    return jsonify(response)

@app.route('/spotify/artists/<artist_id>/related-artists')
def get_related_artists(artist_id):
    limit = min(max(request.args.get('limit', 20, type=int), 1), 20)
    exclude = [i for i in request.args.get('exclude', '').split(',') if i]
    name = sp.artist(artist_id)['name']
    artists = deezer.related_artists(sp, name, limit, [artist_id] + exclude, cache)
    return jsonify(artists=artists)

@app.route('/spotify/artists/<artist_id>/top-tracks')
def get_top_tracks(artist_id):
    country = request.args.get('country')
    response = sp.artist_top_tracks(artist_id, country)
    for track in response['tracks']:
        if not track.get('preview_url'):
            track['preview_url'] = request.host_url + 'preview?' + urlencode({
                'isrc': track.get('external_ids', {}).get('isrc', ''),
                'artist': track['artists'][0]['name'],
                'title': track['name'],
            })
    return jsonify(response)


@app.route('/preview')
def preview():
    args = request.args
    url = deezer.preview_url(args.get('isrc'), args.get('artist'), args.get('title'))
    if not url:
        abort(404)
    return redirect(url)


@app.route('/spotify/search')
def search():
    q = request.args.get('q')
    type = request.args.get('type')
    limit = request.args.get('limit')

    response = sp.search(q, type=type, limit=limit)
    return jsonify(response)


if __name__ == '__main__':
    app.run(host='127.0.0.1', port=10000)
