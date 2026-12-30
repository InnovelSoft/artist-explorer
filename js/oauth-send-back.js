(function () {
  'use strict';
  var params = new URLSearchParams(location.search);
  var channel = new BroadcastChannel(OAuthConfig.channel);
  channel.postMessage({
    code: params.get('code'),
    state: params.get('state'),
    error: params.get('error')
  });
  channel.close();
  window.close();
})();
