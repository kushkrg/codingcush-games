'use strict';
const MANIFEST = 'flutter-app-manifest';
const TEMP = 'flutter-temp-cache';
const CACHE_NAME = 'flutter-app-cache';

const RESOURCES = {"favicon.png": "fd47618a3255fde0387e8b56ad596665",
"canvaskit/canvaskit.js": "8331fe38e66b3a898c4f37648aaf7ee2",
"canvaskit/skwasm_heavy.js": "740d43a6b8240ef9e23eed8c48840da4",
"canvaskit/skwasm_heavy.wasm": "b0be7910760d205ea4e011458df6ee01",
"canvaskit/chromium/canvaskit.js": "a80c765aaa8af8645c9fb1aae53f9abf",
"canvaskit/chromium/canvaskit.js.symbols": "e2d09f0e434bc118bf67dae526737d07",
"canvaskit/chromium/canvaskit.wasm": "a726e3f75a84fcdf495a15817c63a35d",
"canvaskit/skwasm.js": "8060d46e9a4901ca9991edd3a26be4f0",
"canvaskit/canvaskit.js.symbols": "a3c9f77715b642d0437d9c275caba91e",
"canvaskit/skwasm_heavy.js.symbols": "0755b4fb399918388d71b59ad390b055",
"canvaskit/skwasm.wasm": "7e5f3afdd3b0747a1fd4517cea239898",
"canvaskit/skwasm.js.symbols": "3a4aadf4e8141f284bd524976b1d6bdc",
"canvaskit/canvaskit.wasm": "9b6a7830bf26959b200594729d73538e",
"flutter_bootstrap.js": "009b35944f507684ecbdf8bb468b3c9c",
"assets/NOTICES": "342e22ef8f2f0c70391883b4161667dc",
"assets/packages/cupertino_icons/assets/CupertinoIcons.ttf": "33b7d9392238c04c131b6ce224e13711",
"assets/AssetManifest.bin": "4aadce5024d4bac990902d90903f6844",
"assets/assets/images/cc_coin.png": "b30ac617676a857a238111848fd7e270",
"assets/assets/pengu/anim_celebrate_03.png": "da4b1d23da4435c245a7c26ca7913528",
"assets/assets/pengu/icon_face.png": "619b842bf9161252c6779dc1fbaa4ae6",
"assets/assets/pengu/anim_giggle_01.png": "4cbf439bcce4fba2720fef95e0d5c314",
"assets/assets/pengu/pose_shrug.png": "974b0aec7c088d04949f28ebb162e0c9",
"assets/assets/pengu/anim_celebrate_06.png": "75131cfa571fce0bc6944acdee6646fa",
"assets/assets/pengu/pose_look_left.png": "a2e4a32191c386375c697c24938a1220",
"assets/assets/pengu/pose_celebrate.png": "5646d2f7ccf6fea0c77420ec265f9adf",
"assets/assets/pengu/anim_wave_06.png": "b7458525af3f5f5bacd9235b913ff35b",
"assets/assets/pengu/anim_happy_03.png": "2505bbb4b8cc88c6bddf40010acc2c75",
"assets/assets/pengu/pose_wave.png": "96aa83b81c3b136195337bf2b3eb631d",
"assets/assets/pengu/anim_giggle_00.png": "02f9d66eaa2971eff9f77a56dc9ca77e",
"assets/assets/pengu/anim_giggle_03.png": "8810b6784e2485341eceb88d42763dbd",
"assets/assets/pengu/anim_clap_00.png": "e076b54ddbfb96053ef41aa1980c97d1",
"assets/assets/pengu/anim_happy_04.png": "e7902df22f6eb0263f4c3ad5ca96add5",
"assets/assets/pengu/anim_celebrate_09.png": "75131cfa571fce0bc6944acdee6646fa",
"assets/assets/pengu/anim_giggle_06.png": "45e1818374aa95e7fcbfb7230e218bbd",
"assets/assets/pengu/anim_giggle_05.png": "4cbf439bcce4fba2720fef95e0d5c314",
"assets/assets/pengu/anim_idle_02.png": "09932069d648deb563fd4057a1cad4b2",
"assets/assets/pengu/pose_happy.png": "a745ae286df9cff1c4bbdec9689ac779",
"assets/assets/pengu/anim_clap_03.png": "bb9b04f9f57002d75c748a815dd6e4aa",
"assets/assets/pengu/anim_wave_01.png": "0c4c61914c3c36c41456fe3f63905cfa",
"assets/assets/pengu/anim_wave_04.png": "dfbdd3c2b42cf25ee35b3d87512fc1f8",
"assets/assets/pengu/anim_idle_00.png": "1044f5d40102f29efaf9ee04407cf9f7",
"assets/assets/pengu/anim_wave_02.png": "95985ebe735f8835e9738e4e46ee1d72",
"assets/assets/pengu/pose_idle.png": "ef049fc05f9372e424fcc2a8d872e74e",
"assets/assets/pengu/anim_giggle_07.png": "8810b6784e2485341eceb88d42763dbd",
"assets/assets/pengu/icon_face_sleepy.png": "2444171ee87659d8679f369737b8aa65",
"assets/assets/pengu/anim_happy_07.png": "236ae11146b665866769a2fa664f64d0",
"assets/assets/pengu/anim_clap_07.png": "bb9b04f9f57002d75c748a815dd6e4aa",
"assets/assets/pengu/anim_happy_02.png": "42ce6210cb60cffc3e02fd6dfa864ef8",
"assets/assets/pengu/anim_happy_00.png": "e7902df22f6eb0263f4c3ad5ca96add5",
"assets/assets/pengu/anim_clap_04.png": "e076b54ddbfb96053ef41aa1980c97d1",
"assets/assets/pengu/pose_look_right.png": "2ff7d778c83112219cbca2be4612d15e",
"assets/assets/pengu/pose_thumbsup.png": "c345ad8ec76ad69c4594cc4cac078a64",
"assets/assets/pengu/icon_face_happy.png": "d94116cf388301b722ba7ec30d208edd",
"assets/assets/pengu/anim_clap_05.png": "5a3175b1bd49cfafb88bfd41b266e406",
"assets/assets/pengu/anim_celebrate_01.png": "1d6852bc622b7aeda1f4d503f57e0023",
"assets/assets/pengu/anim_happy_01.png": "2505bbb4b8cc88c6bddf40010acc2c75",
"assets/assets/pengu/anim_wave_03.png": "bde83f3606a74e16f4fa76fee25aa3df",
"assets/assets/pengu/anim_clap_01.png": "5a3175b1bd49cfafb88bfd41b266e406",
"assets/assets/pengu/pose_surprised.png": "d775d168835fb363543862d3afd3283f",
"assets/assets/pengu/anim_celebrate_02.png": "da4b1d23da4435c245a7c26ca7913528",
"assets/assets/pengu/pose_trophy.png": "92afe6508dd7f1a58fb47dc6940cd8e7",
"assets/assets/pengu/anim_idle_03.png": "d7459b8b3ddf38009ea8dee79f9ed5a8",
"assets/assets/pengu/anim_wave_00.png": "d30a5536a07fdc2da6788387d390da27",
"assets/assets/pengu/anim_wave_07.png": "0c18fff9e3068347baada9347c9bcb60",
"assets/assets/pengu/anim_happy_06.png": "22ff8bc0779a02cb5b35d3fe8a3b8bf8",
"assets/assets/pengu/anim_happy_05.png": "236ae11146b665866769a2fa664f64d0",
"assets/assets/pengu/anim_idle_05.png": "1823414e49fdebfd62ec6b14cc3f4503",
"assets/assets/pengu/anim_idle_06.png": "bd88d32785764604077d122113173101",
"assets/assets/pengu/pose_encourage.png": "6dd25173b7eb44c7d8b2bb538407c140",
"assets/assets/pengu/pose_proud.png": "f5514956c2275db303a577bfe1c71272",
"assets/assets/pengu/anim_idle_04.png": "1044f5d40102f29efaf9ee04407cf9f7",
"assets/assets/pengu/pose_sleepy.png": "7845683f03565fedbe30d1ef4ce0bd3c",
"assets/assets/pengu/anim_celebrate_00.png": "03f23a14c68e12588c67fae394c94e33",
"assets/assets/pengu/pose_teach.png": "81f5d4952a848925217290a283b55411",
"assets/assets/pengu/anim_giggle_02.png": "45e1818374aa95e7fcbfb7230e218bbd",
"assets/assets/pengu/anim_clap_02.png": "e076b54ddbfb96053ef41aa1980c97d1",
"assets/assets/pengu/anim_celebrate_08.png": "67bc0f1b856563c145338b882a3ecada",
"assets/assets/pengu/anim_celebrate_07.png": "67bc0f1b856563c145338b882a3ecada",
"assets/assets/pengu/anim_giggle_04.png": "02f9d66eaa2971eff9f77a56dc9ca77e",
"assets/assets/pengu/anim_clap_06.png": "e076b54ddbfb96053ef41aa1980c97d1",
"assets/assets/pengu/anim_celebrate_04.png": "1d6852bc622b7aeda1f4d503f57e0023",
"assets/assets/pengu/anim_idle_01.png": "d7459b8b3ddf38009ea8dee79f9ed5a8",
"assets/assets/pengu/anim_idle_07.png": "1823414e49fdebfd62ec6b14cc3f4503",
"assets/assets/pengu/anim_celebrate_05.png": "03f23a14c68e12588c67fae394c94e33",
"assets/assets/pengu/anim_wave_05.png": "55e3e4d5848b50bc312269778d1ffd16",
"assets/assets/pengu/pose_party.png": "caf5cdf6898a3cf94d7e97a0c68d1a1a",
"assets/assets/sounds/lesson.wav": "bab939c60f4565053b57cca9035d36c4",
"assets/assets/sounds/pengu.wav": "bb8e0df906c2262e5cde45f4dc9fa0c8",
"assets/assets/sounds/wrong.wav": "dd68f2d52b8152724f490aa1c7febef8",
"assets/assets/sounds/streak.wav": "918b246777e98ea748fbf93df71b1b01",
"assets/assets/sounds/tap.wav": "c9ffcd75d24dc13102b167cb50d42907",
"assets/assets/sounds/combo.wav": "5975a9855e001b2e8d7d16f90c03e7dd",
"assets/assets/sounds/key.wav": "5ffa169b8c13319d9ed920eaadf58083",
"assets/assets/sounds/round.wav": "04517c1a7a8ff32fde056053762b0992",
"assets/assets/sounds/coin.wav": "107d282eaf9af2a6b0f289f5db4482c8",
"assets/assets/sounds/buy.wav": "135dca3f8727b5800ffa116cc356ae08",
"assets/assets/branding/logo_mark.png": "c1456e672f2ab5a243fa73ef7b0499b1",
"assets/assets/fonts/BalooDa2.ttf": "a9819040843bcf4c5a6e90528782d43b",
"assets/FontManifest.json": "af18d6983e6421f499b07fb655b947b6",
"assets/fonts/MaterialIcons-Regular.otf": "2d22075dd769f1ea6e96229853f34aa5",
"assets/AssetManifest.bin.json": "dfb8957c934922c098c73cf0a38311fa",
"assets/shaders/stretch_effect.frag": "40d68efbbf360632f614c731219e95f0",
"assets/shaders/ink_sparkle.frag": "ecc85a2e95f5e9f53123dcaf8cb9b6ce",
"boot.js": "ca1ee5ad77771a9b4fd7e7355a2a0a9f",
"splash_logo.png": "2926a62f7a68644f021c2b6031b6afed",
"favicon.ico": "9b3e6c6e1b42ca604ede7191b6d12559",
"index.html": "a586afae5389f2c53e69c04e561180fd",
"/": "a586afae5389f2c53e69c04e561180fd",
"flutter.js": "24bc71911b75b5f8135c949e27a2984e",
"main.dart.js": "2823ba0f03a7fc401e692a4e20dde160",
"manifest.json": "461468327e812ceb951620dde3ae2492",
"icons/Icon-512.png": "7b7dfec3ddf1ea76baf3b808bff9a0fe",
"icons/Icon-maskable-512.png": "9ca4a81bb7d03b44bd2fd8d742597409",
"icons/Icon-maskable-192.png": "cc9492c764089996bb468bc7ee566ea5",
"icons/Icon-192.png": "c9cd09f77b75e861957cb34585673b1d",
"icons/apple-touch-icon.png": "26a56ccd9cb06b60daf1d7dad9933bf3",
"version.json": "50e2dc14577e8b8994a532d079f76a11",
"favicon-32.png": "b7d833b5cce829dbc1e59d4dae52f44c"};
// The application shell files that are downloaded before a service worker can
// start.
const CORE = ["main.dart.js",
"index.html",
"flutter_bootstrap.js",
"assets/AssetManifest.bin.json",
"assets/FontManifest.json"];

// During install, the TEMP cache is populated with the application shell files.
self.addEventListener("install", (event) => {
  self.skipWaiting();
  return event.waitUntil(
    caches.open(TEMP).then((cache) => {
      return cache.addAll(
        CORE.map((value) => new Request(value, {'cache': 'reload'})));
    })
  );
});
// During activate, the cache is populated with the temp files downloaded in
// install. If this service worker is upgrading from one with a saved
// MANIFEST, then use this to retain unchanged resource files.
self.addEventListener("activate", function(event) {
  return event.waitUntil(async function() {
    try {
      var contentCache = await caches.open(CACHE_NAME);
      var tempCache = await caches.open(TEMP);
      var manifestCache = await caches.open(MANIFEST);
      var manifest = await manifestCache.match('manifest');
      // When there is no prior manifest, clear the entire cache.
      if (!manifest) {
        await caches.delete(CACHE_NAME);
        contentCache = await caches.open(CACHE_NAME);
        for (var request of await tempCache.keys()) {
          var response = await tempCache.match(request);
          await contentCache.put(request, response);
        }
        await caches.delete(TEMP);
        // Save the manifest to make future upgrades efficient.
        await manifestCache.put('manifest', new Response(JSON.stringify(RESOURCES)));
        // Claim client to enable caching on first launch
        self.clients.claim();
        return;
      }
      var oldManifest = await manifest.json();
      var origin = self.location.origin;
      for (var request of await contentCache.keys()) {
        var key = request.url.substring(origin.length + 1);
        if (key == "") {
          key = "/";
        }
        // If a resource from the old manifest is not in the new cache, or if
        // the MD5 sum has changed, delete it. Otherwise the resource is left
        // in the cache and can be reused by the new service worker.
        if (!RESOURCES[key] || RESOURCES[key] != oldManifest[key]) {
          await contentCache.delete(request);
        }
      }
      // Populate the cache with the app shell TEMP files, potentially overwriting
      // cache files preserved above.
      for (var request of await tempCache.keys()) {
        var response = await tempCache.match(request);
        await contentCache.put(request, response);
      }
      await caches.delete(TEMP);
      // Save the manifest to make future upgrades efficient.
      await manifestCache.put('manifest', new Response(JSON.stringify(RESOURCES)));
      // Claim client to enable caching on first launch
      self.clients.claim();
      return;
    } catch (err) {
      // On an unhandled exception the state of the cache cannot be guaranteed.
      console.error('Failed to upgrade service worker: ' + err);
      await caches.delete(CACHE_NAME);
      await caches.delete(TEMP);
      await caches.delete(MANIFEST);
    }
  }());
});
// The fetch handler redirects requests for RESOURCE files to the service
// worker cache.
self.addEventListener("fetch", (event) => {
  if (event.request.method !== 'GET') {
    return;
  }
  var origin = self.location.origin;
  var key = event.request.url.substring(origin.length + 1);
  // Redirect URLs to the index.html
  if (key.indexOf('?v=') != -1) {
    key = key.split('?v=')[0];
  }
  if (event.request.url == origin || event.request.url.startsWith(origin + '/#') || key == '') {
    key = '/';
  }
  // If the URL is not the RESOURCE list then return to signal that the
  // browser should take over.
  if (!RESOURCES[key]) {
    return;
  }
  // If the URL is the index.html, perform an online-first request.
  if (key == '/') {
    return onlineFirst(event);
  }
  event.respondWith(caches.open(CACHE_NAME)
    .then((cache) =>  {
      return cache.match(event.request).then((response) => {
        // Either respond with the cached resource, or perform a fetch and
        // lazily populate the cache only if the resource was successfully fetched.
        return response || fetch(event.request).then((response) => {
          if (response && Boolean(response.ok)) {
            cache.put(event.request, response.clone());
          }
          return response;
        });
      })
    })
  );
});
self.addEventListener('message', (event) => {
  // SkipWaiting can be used to immediately activate a waiting service worker.
  // This will also require a page refresh triggered by the main worker.
  if (event.data === 'skipWaiting') {
    self.skipWaiting();
    return;
  }
  if (event.data === 'downloadOffline') {
    downloadOffline();
    return;
  }
});
// Download offline will check the RESOURCES for all files not in the cache
// and populate them.
async function downloadOffline() {
  var resources = [];
  var contentCache = await caches.open(CACHE_NAME);
  var currentContent = {};
  for (var request of await contentCache.keys()) {
    var key = request.url.substring(origin.length + 1);
    if (key == "") {
      key = "/";
    }
    currentContent[key] = true;
  }
  for (var resourceKey of Object.keys(RESOURCES)) {
    if (!currentContent[resourceKey]) {
      resources.push(resourceKey);
    }
  }
  return contentCache.addAll(resources);
}
// Attempt to download the resource online before falling back to
// the offline cache.
function onlineFirst(event) {
  return event.respondWith(
    fetch(event.request).then((response) => {
      return caches.open(CACHE_NAME).then((cache) => {
        cache.put(event.request, response.clone());
        return response;
      });
    }).catch((error) => {
      return caches.open(CACHE_NAME).then((cache) => {
        return cache.match(event.request).then((response) => {
          if (response != null) {
            return response;
          }
          throw error;
        });
      });
    })
  );
}
