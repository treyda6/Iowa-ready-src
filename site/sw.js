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
    if (res && res.ok && res.type === "basic") {
      var copy = res.clone();
      caches.open(CONTENT_CACHE).then(function (c) { c.put(req, copy); });
    }
    return res;
  });
}

self.addEventListener("fetch", function (e) {
  var req = e.request;
  if (req.method !== "GET") return;
  var url = new URL(req.url);
  if (url.origin !== location.origin || !req.url.startsWith(scope)) return; // live data APIs handled later (step 7)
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
