/* "Download everything for offline": reads offline-manifest.json and fills the caches. */
(function () {
  "use strict";
  var root = document.body.dataset.root || "./";
  var base = new URL(root, location.href);
  var $ = function (id) { return document.getElementById(id); };
  var CACHE = { core: "ir-content", content: "ir-content", maps: "ir-maps" };
  var PACK_LABEL = { core: "App and search", content: "Encyclopedia topics", maps: "Offline Iowa map (viewer, streets, points)" };
  var manifest = null;

  function fmt(bytes) {
    if (bytes > 1048576) return (bytes / 1048576).toFixed(1) + " MB";
    return Math.max(1, Math.round(bytes / 1024)) + " KB";
  }
  function getJSON(k, d) { try { return JSON.parse(localStorage.getItem(k)) || d; } catch (e) { return d; } }
  function setJSON(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} }

  function showStorage() {
    if (navigator.storage && navigator.storage.estimate) {
      navigator.storage.estimate().then(function (est) {
        $("off-used").textContent = fmt(est.usage || 0) + " / " + fmt(est.quota || 0);
      });
    } else { $("off-used").textContent = "UNKNOWN"; }
  }

  function selectedPacks() {
    return Array.prototype.map.call(document.querySelectorAll("#off-packs input:checked"), function (i) { return i.value; });
  }

  function updateSize() {
    if (!manifest) return;
    var hashes = getJSON("ir-offline-hashes", {});
    var total = 0, todo = 0;
    selectedPacks().forEach(function (p) {
      manifest.packs[p].files.forEach(function (f) { total += f.bytes; if (hashes[f.url] !== f.hash) todo += f.bytes; });
    });
    $("off-size").textContent = fmt(total) + (todo < total ? " (" + fmt(todo) + " NEW)" : "");
  }

  var last = localStorage.getItem("ir-offline-saved");
  $("off-last").textContent = last ? new Date(last).toLocaleString() : "NEVER";
  showStorage();

  fetch(root + "offline-manifest.json", { cache: "no-store" }).then(function (r) { return r.json(); }).then(function (m) {
    manifest = m;
    $("off-build").textContent = new Date(m.built).toLocaleString();
    var fs = $("off-packs");
    Object.keys(m.packs).forEach(function (p) {
      var lab = document.createElement("label");
      lab.innerHTML = '<input type="checkbox" value="' + p + '" checked> <span>' + (PACK_LABEL[p] || p) +
        ' <span class="dim mono small">' + fmt(m.packs[p].bytes) + "</span></span>";
      fs.appendChild(lab);
    });
    fs.addEventListener("change", updateSize);
    updateSize();
  }).catch(function () {
    $("off-msg").textContent = "YOU ARE OFFLINE. CONNECT TO CHECK FOR UPDATES.";
    $("off-download").disabled = true;
  });

  $("off-download").addEventListener("click", function () {
    if (!manifest || !("caches" in window)) { $("off-msg").textContent = "THIS BROWSER CANNOT SAVE OFFLINE DATA."; return; }
    var btn = this, bar = $("off-progress");
    if (navigator.storage && navigator.storage.persist) navigator.storage.persist();
    var hashes = getJSON("ir-offline-hashes", {});
    var jobs = [];
    selectedPacks().forEach(function (p) {
      manifest.packs[p].files.forEach(function (f) { if (hashes[f.url] !== f.hash) jobs.push({ f: f, cache: CACHE[p] || "ir-content" }); });
    });
    var total = jobs.reduce(function (s, j) { return s + j.f.bytes; }, 0) || 1, done = 0, failed = 0, i = 0;
    btn.disabled = true; bar.hidden = false; bar.value = 0;
    $("off-msg").textContent = "DOWNLOADING " + jobs.length + " FILES…";

    function worker() {
      if (i >= jobs.length) return Promise.resolve();
      var j = jobs[i++];
      var url = new URL(j.f.url, base).href;
      return fetch(url, { cache: "no-cache" }).then(function (res) {
        if (!res.ok) throw new Error(res.status);
        return caches.open(j.cache).then(function (c) { return c.put(url, res); });
      }).then(function () { hashes[j.f.url] = j.f.hash; }, function () { failed++; })
        .then(function () { done += j.f.bytes; bar.value = Math.round(done / total * 100); return worker(); });
    }
    Promise.all([worker(), worker(), worker(), worker()]).then(function () {
      setJSON("ir-offline-hashes", hashes);
      btn.disabled = false;
      if (failed) { $("off-msg").textContent = failed + " FILES FAILED. TAP AGAIN TO RETRY."; return; }
      var now = new Date().toISOString();
      localStorage.setItem("ir-offline-saved", now);
      $("off-last").textContent = new Date(now).toLocaleString();
      $("off-msg").textContent = "ALL SET. THIS DEVICE NOW WORKS OFFLINE.";
      updateSize(); showStorage();
    });
  });
})();
