/* Playlist calls on Spotify's current routes; the bundled wrapper uses retired ones. */
var PlaylistApi = (function () {
    'use strict';

    var BASE = 'https://api.spotify.com/v1';
    var token = null;

    function request(method, path, body) {
        return fetch(BASE + path, {
            method: method,
            headers: {
                'Authorization': 'Bearer ' + token,
                'Content-Type': 'application/json'
            },
            body: body ? JSON.stringify(body) : undefined
        }).then(function (response) {
            if (!response.ok) {
                throw new Error('Spotify ' + response.status + ' on ' + method + ' ' + path);
            }
            return response.json();
        });
    }

    return {
        setAccessToken: function (value) { token = value; },
        list: function (offset, limit) {
            return request('GET', '/me/playlists?offset=' + offset + '&limit=' + limit);
        },
        create: function (name) {
            return request('POST', '/me/playlists', {name: name, 'public': true});
        },
        getTrackIds: function (playlistId) {
            return request('GET', '/playlists/' + playlistId + '/items?limit=50').then(function (page) {
                return page.items.map(function (entry) {
                    var track = entry.item || entry.track;
                    return track && track.id;
                }).filter(Boolean);
            });
        },
        addTracks: function (playlistId, trackIds) {
            return request('POST', '/playlists/' + playlistId + '/items', {
                uris: trackIds.map(function (id) { return 'spotify:track:' + id; })
            });
        }
    };
})();
