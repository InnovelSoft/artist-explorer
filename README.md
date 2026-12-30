Artist Explorer
===============

See Artist Explorer at [https://artist-explorer.glitch.me/](https://artist-explorer.glitch.me/)

Artists Explorer is a tool that helps serious music enthusiasts explore artist relationships and discover new music. Start from any artist and quickly navigate through trees of related artists, previewing their music as you go.

The app pulls related artist information from Spotify Web APIs. Have a look at the documentation at:

* [https://developer.spotify.com/web-api/](https://developer.spotify.com/web-api/)

Running Locally
===============
Requires Python 3 and a Spotify app ([dashboard](https://developer.spotify.com/dashboard)).

1. Copy `server/.env.example` to `server/.env` and fill in the app's client ID and secret.
2. Put the same client ID in `js/oauth-config.js` and register `http://127.0.0.1:8000/callback.html` as a redirect URI in the dashboard (needed to log in).
3. Start the API server:

```
cd server
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements.txt
.venv/Scripts/python server.py
```

4. In another terminal, serve the site from the project root and open http://127.0.0.1:8000:

```
python -m http.server 8000 --bind 127.0.0.1
```

On macOS and Linux use `.venv/bin/python`.

Related artists and audio previews come from the [Deezer API](https://developers.deezer.com/api), because Spotify no longer offers them to newer apps. Browsing by genre still depends on a Spotify endpoint that is closed to those apps.

App
===
<img src="./img/ScreenShot.png" width="750px"/>

Libraries Used:
--------------
* [d3](http://d3js.org/)
* [Spotify Web API Wrapper](https://github.com/JMPerez/spotify-web-api-js)

