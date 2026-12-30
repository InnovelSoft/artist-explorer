"""Data Spotify no longer gives to this app: related artists and audio previews."""
import unicodedata
from concurrent.futures import ThreadPoolExecutor

import requests

API = 'https://api.deezer.com'
DAY = 24 * 60 * 60
RELATED_POOL = 40
BATCH = 5


class DeezerError(Exception):
    pass


def normalize(name):
    text = unicodedata.normalize('NFKD', name).casefold().replace('&', 'and')
    letters = ''.join(c for c in text if c.isalnum())
    return letters[3:] if text.startswith('the ') else letters


def _get(path, **params):
    try:
        response = requests.get(API + path, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
    except (requests.RequestException, ValueError) as error:
        raise DeezerError(str(error))
    # Deezer reports errors with status 200; code 800 means "no data"
    error = data.get('error')
    if error:
        if error.get('code') == 800:
            return {}
        raise DeezerError(error.get('message', 'Deezer error'))
    return data


def _same_name(candidates, name, rank):
    matches = [c for c in candidates if c and normalize(c['name']) == normalize(name)]
    return max(matches, key=rank, default=None)


def related_names(name, cache):
    key = 'deezer-related/' + normalize(name)
    names = cache.get(key)
    if names is None:
        found = _get('/search/artist', q=name, limit=25).get('data', [])
        artist = _same_name(found, name, lambda a: a.get('nb_fan', 0))
        names = []
        if artist:
            data = _get('/artist/%s/related' % artist['id'], limit=RELATED_POOL)
            names = [a['name'] for a in data.get('data', [])]
        cache.set(key, names, timeout=DAY)
    return names


def _spotify_artist(sp, name, cache):
    key = 'spotify-artist/' + normalize(name)
    artist = cache.get(key)
    if artist is None:
        found = sp.search(name, type='artist', limit=10)['artists']['items']
        # False marks "not on Spotify", so it is cached too
        artist = _same_name(found, name, lambda a: a.get('popularity') or 0) or False
        cache.set(key, artist, timeout=DAY)
    return artist


def related_artists(sp, name, limit, exclude, cache):
    """Deezer's related artists as Spotify artists, looked up in small batches."""
    names = related_names(name, cache)
    seen = set(exclude)
    result = []
    with ThreadPoolExecutor(BATCH) as pool:
        for start in range(0, len(names), BATCH):
            batch = names[start:start + BATCH]
            for artist in pool.map(lambda n: _spotify_artist(sp, n, cache), batch):
                if artist and artist['id'] not in seen:
                    seen.add(artist['id'])
                    result.append(artist)
            if len(result) >= limit:
                break
    return result[:limit]


def preview_url(isrc, artist, title):
    """A fresh preview URL (Deezer's expire), by ISRC first and then by name."""
    if isrc:
        track = _get('/track/isrc:' + isrc)
        if track.get('preview'):
            return track['preview']
    if artist and title:
        query = 'artist:"%s" track:"%s"' % (artist.replace('"', ''), title.replace('"', ''))
        for track in _get('/search/track', q=query, limit=10).get('data', []):
            if track.get('preview') and normalize(track['artist']['name']) == normalize(artist):
                return track['preview']
    return None
