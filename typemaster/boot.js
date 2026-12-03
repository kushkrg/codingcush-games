// CodingCush Type Master — page boot (kept in a file so the page needs no
// inline script and can run under a strict Content-Security-Policy).
(function () {
  'use strict';

  // First-paint splash: remove it once Flutter draws its first frame.
  window.addEventListener('flutter-first-frame', function () {
    var s = document.getElementById('splash');
    if (!s) return;
    s.style.opacity = '0';
    setTimeout(function () { s.remove(); }, 320);
  });

  var meta = document.querySelector('meta[name="tm-build"]');
  var build = meta ? meta.getAttribute('content') : '';

  function start() {
    var el = document.createElement('script');
    // The build id makes every deploy fetch a fresh bootstrap.
    el.src = 'flutter_bootstrap.js?b=' + encodeURIComponent(build);
    el.async = true;
    document.body.appendChild(el);
  }

  // Clean up after older builds: unregister their service worker and
  // delete its caches, so nobody is stuck on stale files.
  var jobs = [];
  try {
    if ('serviceWorker' in navigator) {
      jobs.push(navigator.serviceWorker.getRegistrations().then(function (regs) {
        return Promise.all(regs.map(function (r) { return r.unregister(); }));
      }));
    }
    if (window.caches) {
      jobs.push(caches.keys().then(function (keys) {
        return Promise.all(keys.filter(function (k) {
          return k.indexOf('flutter-') === 0;
        }).map(function (k) { return caches.delete(k); }));
      }));
    }
  } catch (e) { /* storage blocked: just start */ }

  // First visit after a deploy: pull fresh copies of the files whose names
  // never change (the icon font above all) into the browser's HTTP cache,
  // so a copy saved from an older build can never be used with new code.
  try {
    var seen = window.localStorage.getItem('tm.build');
    if (build && seen !== build) {
      [
        'assets/fonts/MaterialIcons-Regular.otf',
        'assets/FontManifest.json',
        'assets/AssetManifest.bin.json'
      ].forEach(function (url) {
        jobs.push(fetch(url, { cache: 'reload' }).catch(function () {}));
      });
      window.localStorage.setItem('tm.build', build);
    }
  } catch (e) { /* private mode: skip */ }

  // Never let the clean-up hold the app back: start after 1.5 s at most.
  var started = false;
  function once() {
    if (started) return;
    started = true;
    start();
  }
  setTimeout(once, 1500);
  Promise.all(jobs).catch(function () {}).then(once);
})();
