var OAuthConfig = (function() {
  'use strict';

  // Spotify rejects "localhost" as a redirect URI, so the app lives on 127.0.0.1
  if (location.hostname === 'localhost') {
    location.replace(location.href.replace('//localhost', '//127.0.0.1'));
  }

  return {
    clientId: '8692bfa7245743709e8c28e79a4b990b',
    // Must be registered in the Spotify dashboard
    redirectUri: location.origin + '/callback.html',
    channel: 'ae-oauth'
  };
})();
