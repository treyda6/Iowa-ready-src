/* Iowa Ready service worker. Version and shell list are filled in by build/build.py. */
"use strict";
var VERSION = "__VERSION__";
var SHELL = __SHELL__;
var SHELL_CACHE = "ir-shell-" + VERSION;
var CONTENT_CACHE = "ir-content"; // kept across builds; refreshed by "Download everything" and background revalidation
var MAPS_CACHE = "ir-maps";
var LIVE_CACHE = "ir-live";
var scope = self.registration.scope;

self.addEventListener("install", function (e) {
  e.waitUntil(caches.open(SHELL_CACHE).then(function (c) {
    return c.addAll(SHELL.map(function (u) { return new Request(new URL(u, scope).href, { cache: "reload" }); }));
  }));
});

self.addEventListener("activate", function (e) {
  e.waitUntil(caches.keys().then(function (keys) {
    return Promise.all(keys.filter(function (k) { return k.indexOf("ir-shell-") === 0 && k !== SHELL_CACHE; })
      .map(function (k) { return caches.delete(k); }));
  }).then(function () { return self.clients.claim(); }));
});

self.addEventListener("message", function (e) { if (e.data === "skip-waiting") self.skipWaiting(); });

// Check this build's shell first so an older copy in another cache never shadows it.
function fromCaches(req) {
  var opts = { ignoreSearch: req.mode === "navigate" };
  return caches.open(SHELL_CACHE).then(function (c) { return c.match(req, opts); })
    .then(function (hit) { return hit || caches.match(req, opts); });
}

function revalidate(req) {
  return fetch(req).then(function (res) {
    if (res && res.status === 200 && res.type === "basic") {
      var copy = res.clone();
      caches.open(CONTENT_CACHE).then(function (c) { c.put(req, copy); });
    }
    return res;
  });
}

// Blobs from the cache are backed by disk, so slicing them does not load the whole
// map file into memory. Keep one blob per file while the worker is alive.
var blobs = {};
function cachedBlob(url) {
  if (!blobs[url]) {
    blobs[url] = caches.match(url).then(function (hit) {
      if (!hit) { delete blobs[url]; return null; }
      return hit.blob().then(function (b) { return { blob: b, type: hit.headers.get("Content-Type") }; });
    });
  }
  return blobs[url];
}

function rangeResponse(req, range) {
  return cachedBlob(req.url).then(function (hit) {
    if (!hit) return fetch(req);
    var buf = hit.blob;
    {
      var m = /bytes=(\d*)-(\d*)/.exec(range);
      var size = buf.size;
      var start = m && m[1] !== "" ? parseInt(m[1], 10) : 0;
      var end = m && m[2] !== "" ? Math.min(parseInt(m[2], 10), size - 1) : size - 1;
      if (m && m[1] === "" && m[2] !== "") { start = Math.max(0, size - parseInt(m[2], 10)); end = size - 1; }
      if (start >= size || start > end) {
        return new Response(null, { status: 416, headers: { "Content-Range": "bytes */" + size } });
      }
      return new Response(buf.slice(start, end + 1), {
        status: 206,
        headers: {
          "Content-Type": hit.type || "application/octet-stream",
          "Content-Range": "bytes " + start + "-" + end + "/" + size,
          "Content-Length": String(end - start + 1),
          "Accept-Ranges": "bytes"
        }
      });
    }
  });
}

self.addEventListener("fetch", function (e) {
  var req = e.request;
  if (req.method !== "GET") return;
  var url = new URL(req.url);
  if (url.origin !== location.origin || !req.url.startsWith(scope)) return; // live data APIs handled later (step 7)
  // Map tiles (PMTiles) are read with HTTP Range requests. Serve the slice from the
  // saved file when we have it, so the map works with no network.
  var range = req.headers.get("range");
  if (range) {
    e.respondWith(rangeResponse(req, range));
    return;
  }
  if (url.pathname.endsWith("/offline-manifest.json")) {
    e.respondWith(fetch(req).catch(function () { return fromCaches(req); }));
    return;
  }
  // Cache first, then network (and keep a copy). Offline navigations fall back to the offline page.
  e.respondWith(fromCaches(req).then(function (hit) {
    if (hit) {
      if (self.navigator.onLine) e.waitUntil(revalidate(req).catch(function () {}));
      return hit;
    }
    return revalidate(req).catch(function () {
      if (req.mode === "navigate") return caches.match(new URL("offline/", scope).href);
      return new Response("", { status: 504, statusText: "Offline" });
    });
  }));
});
