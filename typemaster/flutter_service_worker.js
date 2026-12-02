'use strict';
const MANIFEST = 'flutter-app-manifest';
const TEMP = 'flutter-temp-cache';
const CACHE_NAME = 'flutter-app-cache';

const RESOURCES = {"canvaskit/canvaskit.js": "8331fe38e66b3a898c4f37648aaf7ee2",
"canvaskit/skwasm_heavy.js": "740d43a6b8240ef9e23eed8c48840da4",
"canvaskit/skwasm_heavy.js.symbols": "0755b4fb399918388d71b59ad390b055",
"canvaskit/chromium/canvaskit.js": "a80c765aaa8af8645c9fb1aae53f9abf",
"canvaskit/chromium/canvaskit.wasm": "a726e3f75a84fcdf495a15817c63a35d",
"canvaskit/chromium/canvaskit.js.symbols": "e2d09f0e434bc118bf67dae526737d07",
"canvaskit/skwasm.js.symbols": "3a4aadf4e8141f284bd524976b1d6bdc",
"canvaskit/skwasm.js": "8060d46e9a4901ca9991edd3a26be4f0",
"canvaskit/skwasm.wasm": "7e5f3afdd3b0747a1fd4517cea239898",
"canvaskit/skwasm_heavy.wasm": "b0be7910760d205ea4e011458df6ee01",
"canvaskit/canvaskit.wasm": "9b6a7830bf26959b200594729d73538e",
"canvaskit/canvaskit.js.symbols": "a3c9f77715b642d0437d9c275caba91e",
"flutter.js": "24bc71911b75b5f8135c949e27a2984e",
"flutter_bootstrap.js": "e3fcf72ca044babc9952aaed5852e9f7",
"index.html": "4f00e80b76a3dd8c980165ac5d61cc6a",
"/": "4f00e80b76a3dd8c980165ac5d61cc6a",
"main.dart.js": "272643eaf7dc807b2c78d3b05192c9af",
"version.json": "acf348b0b4ca63aa92288ccad32b51ac",
"assets/packages/cupertino_icons/assets/CupertinoIcons.ttf": "33b7d9392238c04c131b6ce224e13711",
"assets/fonts/MaterialIcons-Regular.otf": "c1a557b981d52a7d426cc8b2d645de8c",
"assets/shaders/ink_sparkle.frag": "ecc85a2e95f5e9f53123dcaf8cb9b6ce",
"assets/shaders/stretch_effect.frag": "40d68efbbf360632f614c731219e95f0",
"assets/AssetManifest.bin": "44c9fd2b23a3b0e2392723ce9f400b7a",
"assets/AssetManifest.bin.json": "c8a4723cafba4dc29a040aa8292df730",
"assets/FontManifest.json": "af18d6983e6421f499b07fb655b947b6",
"assets/NOTICES": "e8cbac55e4719a54fa2da3eb8794c354",
"assets/assets/images/cc_coin.png": "b30ac617676a857a238111848fd7e270",
"assets/assets/fonts/BalooDa2.ttf": "a9819040843bcf4c5a6e90528782d43b",
"assets/assets/branding/logo_mark.png": "707cb781cbd4735c661900f89db09da1",
"assets/assets/pengu/anim_celebrate_00.png": "4cd3dd7932d5e81f110bfc330eec502f",
"assets/assets/pengu/anim_wave_05.png": "8bbb45f944ba150902f0894ed203eb66",
"assets/assets/pengu/anim_wave_04.png": "6289b92e1527f37a7e28cba6c3ca5a72",
"assets/assets/pengu/anim_idle_06.png": "770073708b54e1ae6d3486a7011df8ad",
"assets/assets/pengu/anim_happy_07.png": "14cc476419a36eaf29e226cd82343756",
"assets/assets/pengu/anim_celebrate_05.png": "4cd3dd7932d5e81f110bfc330eec502f",
"assets/assets/pengu/anim_wave_03.png": "4c923966e5ffb03f55db7666745ab5ea",
"assets/assets/pengu/anim_happy_05.png": "14cc476419a36eaf29e226cd82343756",
"assets/assets/pengu/anim_wave_02.png": "88ce88cf7af63f3e00f39cc433b8458c",
"assets/assets/pengu/anim_celebrate_04.png": "da2f52ca47b64557557947d4cd769312",
"assets/assets/pengu/anim_celebrate_06.png": "0ae47a27533316f9407572731a9b16a1",
"assets/assets/pengu/anim_celebrate_08.png": "17a17c4493ebb32b48355c13dfad8640",
"assets/assets/pengu/anim_wave_01.png": "a817494a9879322145522ea1bf97b7f4",
"assets/assets/pengu/anim_celebrate_02.png": "a7577394dc2db808858ca3c9e945ce27",
"assets/assets/pengu/anim_wave_00.png": "6b8c71c9dfd8da2761e4430f6a2b5d53",
"assets/assets/pengu/anim_celebrate_09.png": "0ae47a27533316f9407572731a9b16a1",
"assets/assets/pengu/anim_happy_02.png": "647c1903db16c6d7de7e219184c2b2ac",
"assets/assets/pengu/anim_idle_05.png": "9c886bcddf9d6cac65693d8e8c16485e",
"assets/assets/pengu/anim_idle_03.png": "2f8c900d2c7478a7f543a706025ee97a",
"assets/assets/pengu/anim_idle_07.png": "9c886bcddf9d6cac65693d8e8c16485e",
"assets/assets/pengu/anim_idle_01.png": "2f8c900d2c7478a7f543a706025ee97a",
"assets/assets/pengu/anim_idle_00.png": "bc98ae7539528b50c723f40c26fb3923",
"assets/assets/pengu/anim_happy_01.png": "10bca5a282b5f67761a6b79f09cb535b",
"assets/assets/pengu/anim_happy_06.png": "6279c5a2848a14571378a246bea23cdc",
"assets/assets/pengu/anim_happy_04.png": "1939cfc1d6b3834cd7330222af3427cc",
"assets/assets/pengu/anim_happy_03.png": "10bca5a282b5f67761a6b79f09cb535b",
"assets/assets/pengu/anim_idle_02.png": "b056f37fe184b9de64444256fed74e06",
"assets/assets/pengu/anim_happy_00.png": "1939cfc1d6b3834cd7330222af3427cc",
"assets/assets/pengu/anim_celebrate_07.png": "17a17c4493ebb32b48355c13dfad8640",
"assets/assets/pengu/anim_idle_04.png": "bc98ae7539528b50c723f40c26fb3923",
"assets/assets/pengu/anim_celebrate_03.png": "a7577394dc2db808858ca3c9e945ce27",
"assets/assets/pengu/anim_celebrate_01.png": "da2f52ca47b64557557947d4cd769312",
"assets/assets/pengu/anim_wave_06.png": "735254d0167edf45cfd20a8161b5d976",
"assets/assets/pengu/anim_wave_07.png": "5645ba911965c0c1c4822253deb807cf",
"assets/assets/pengu/icon_face_happy.png": "5ef75eea0281553fa1181da7721e98a3",
"assets/assets/pengu/icon_face.png": "79a3d00f5120c9977081a2e811d465bb",
"assets/assets/pengu/icon_face_sleepy.png": "6102b8c03f68d91ad82064b49d16d70b",
"assets/assets/pengu/pose_encourage.png": "b577b0e9d0db2703210706c469ff78d5",
"assets/assets/pengu/pose_celebrate.png": "5477c5d6e0bc38f35b4d1bce1abe6383",
"assets/assets/pengu/pose_happy.png": "fddfa7dcd598790785d79a02263f5487",
"assets/assets/pengu/pose_idle.png": "9f90f8b856c67a40ed404a4d344addfc",
"assets/assets/pengu/pose_party.png": "1eb80bf34ecac0b2caf159c2c63401fd",
"assets/assets/pengu/pose_shrug.png": "8f943ab140eee551304495f34422b392",
"assets/assets/pengu/pose_proud.png": "fc79cd531bcd9da615cd9c73ff757c78",
"assets/assets/pengu/pose_sleepy.png": "2a08c9c8294c177b5ef305821b45c304",
"assets/assets/pengu/pose_teach.png": "8e35f4cf92a930d47b1d9120e5c39395",
"assets/assets/pengu/pose_thumbsup.png": "b254704e16f37ce36e6938a565e6e203",
"assets/assets/pengu/pose_trophy.png": "8a230b7882d4633554c54cd503735903",
"assets/assets/pengu/pose_wave.png": "9c874f35c0ea639b7035da8d06b4c182",
"assets/assets/sounds/coin.wav": "0d9f0aef709c0a21cf022b778989d631",
"assets/assets/sounds/combo.wav": "2fe9ecdf26dc0a9c43d227533a474283",
"assets/assets/sounds/key.wav": "281673bfc8d11a6a2ee7687302059d70",
"assets/assets/sounds/lesson.wav": "e8e75c829d97e6a63f6ee5b4a779c664",
"assets/assets/sounds/round.wav": "85a5dd74ef2197788c71a7a5bf7538cb",
"assets/assets/sounds/streak.wav": "d6ee121679ba99a0c925dd076379bf96",
"assets/assets/sounds/tap.wav": "b50fe372232a2d671b5054613941c379",
"assets/assets/sounds/wrong.wav": "aad02d534b1b3fcbfffc9cec4cad075d",
"favicon.png": "91dbec64562ae177d58976d30e01d6b3",
"icons/Icon-512.png": "7c5bb9a5ffe194da2d8ef183158c7162",
"icons/Icon-maskable-192.png": "be21839f8ceb8bccad6c46cae7fa6733",
"icons/Icon-maskable-512.png": "8e79bbad959be0785e5996dd35b5469a",
"icons/Icon-192.png": "2c4c5de8674c8d18117d1257cb788676",
"manifest.json": "461468327e812ceb951620dde3ae2492",
"splash_logo.png": "9316b5c4c16cf155ec47c9a1656eef53"};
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
