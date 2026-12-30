/* Spotify login: authorization code with PKCE (the implicit grant was retired). */
var OAuthManager = (function() {
  'use strict';

  function randomString() {
    return base64Url(crypto.getRandomValues(new Uint8Array(48)));
  }

  function base64Url(bytes) {
    return btoa(String.fromCharCode.apply(null, bytes))
      .replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
  }

  function challengeFor(verifier) {
    return crypto.subtle.digest('SHA-256', new TextEncoder().encode(verifier))
      .then(function(hash) { return base64Url(new Uint8Array(hash)); });
  }

  function exchangeCode(code, verifier) {
    return fetch('https://accounts.spotify.com/api/token', {
      method: 'POST',
      body: new URLSearchParams({
        client_id: OAuthConfig.clientId,
        grant_type: 'authorization_code',
        code: code,
        redirect_uri: OAuthConfig.redirectUri,
        code_verifier: verifier
      })
    }).then(function(response) {
      if (!response.ok) {
        throw new Error('Spotify token request failed: ' + response.status);
      }
      return response.json();
    }).then(function(data) { return data.access_token; });
  }

  // The popup answers over a BroadcastChannel: it keeps working even if Spotify's
  // pages cut the link between the popup and this window.
  function waitForCode(state) {
    return new Promise(function(resolve, reject) {
      var channel = new BroadcastChannel(OAuthConfig.channel);
      channel.onmessage = function(event) {
        if (event.data.state !== state) {
          return;
        }
        channel.close();
        if (event.data.code) {
          resolve(event.data.code);
        } else {
          reject(new Error(event.data.error || 'access_denied'));
        }
      };
    });
  }

  function obtainToken(options) {
    var verifier = randomString(),
        state = randomString(),
        width = 400,
        height = 600,
        left = (screen.width / 2) - (width / 2),
        top = (screen.height / 2) - (height / 2);

    // Opened before any async work, or the browser blocks it as a popup
    var authWindow = window.open('', 'Spotify',
      'width=' + width + ',height=' + height + ',top=' + top + ',left=' + left);
    if (!authWindow) {
      return Promise.reject(new Error('The login window was blocked by the browser'));
    }

    var code = waitForCode(state);
    return challengeFor(verifier).then(function(challenge) {
      authWindow.location = 'https://accounts.spotify.com/authorize?' + new URLSearchParams({
        client_id: OAuthConfig.clientId,
        redirect_uri: OAuthConfig.redirectUri,
        response_type: 'code',
        code_challenge_method: 'S256',
        code_challenge: challenge,
        state: state,
        scope: ((options && options.scopes) || []).join(' ')
      });
      return code;
    }).then(function(value) {
      return exchangeCode(value, verifier);
    });
  }

  return {
    obtainToken: obtainToken
  };

})();
