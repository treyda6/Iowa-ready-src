/* Offline map: MapLibre GL + PMTiles basemap + county lines + points of interest.
   Everything loads from this site, so it works offline once saved. */
(function () {
  "use strict";
  var root = document.body.dataset.root || "./";
  var shell = document.getElementById("map-shell");
  var state = shell.dataset.state;
  var base = new URL(root, location.href).href;
  var $ = function (id) { return document.getElementById(id); };
  var KINDS = {
    hospital: { label: "Hospital", color: "#ff5a52" },
    fire: { label: "Fire station", color: "#ff8c1a" },
    police: { label: "Police", color: "#4da3ff" },
    shelter: { label: "Shelter", color: "#4dff9a" },
    airport: { label: "Airport or airfield", color: "#c07dff" },
    water: { label: "Drinking water", color: "#39d0ff" }
  };
  var me = null;          // [lon, lat] from GPS
  var pois = [];          // GeoJSON features
  var map;

  var msgTimer;
  function msg(text) {
    var el = $("map-msg"); el.textContent = text ? text + " (tap to close)" : ""; el.hidden = !text;
    clearTimeout(msgTimer);
    if (text) msgTimer = setTimeout(function () { el.hidden = true; }, 8000);
  }
  $("map-msg").addEventListener("click", function () { this.hidden = true; });
  function esc(s) { return String(s).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); }

  if (!window.maplibregl) {
    msg("The map viewer is not saved on this device yet. Connect once and open Offline settings to download the map pack.");
    return;
  }

  // --- palette follows the light / dark theme
  function palette() {
    var light = document.documentElement.dataset.theme === "light";
    return light ? {
      bg: "#ece9dd", earth: "#f4f2ea", water: "#9cc7e0", park: "#dfe8d3", road: "#ffffff", major: "#e8b04a",
      highway: "#d9822b", boundary: "#7a6f9b", county: "#6c7a70", label: "#22302a", halo: "#f4f2ea", countyLabel: "#55605a"
    } : {
      bg: "#050806", earth: "#0b120d", water: "#0f3446", park: "#0f1f14", road: "#2a3a30", major: "#5c6b3a",
      highway: "#a8791f", boundary: "#6f5f9b", county: "#2f6b45", label: "#cfe3d4", halo: "#050806", countyLabel: "#4dff9a"
    };
  }

  function style() {
    var p = palette();
    var sources = {};
    var layers = [{ id: "bg", type: "background", paint: { "background-color": p.bg } }];
    if (shell.dataset.basemap === "yes") {
      sources.base = { type: "vector", url: "pmtiles://" + base + "maps/" + state + "-basemap.pmtiles",
        attribution: "© OpenStreetMap contributors, Protomaps" };
      layers.push(
        { id: "earth", type: "fill", source: "base", "source-layer": "earth", paint: { "fill-color": p.earth } },
        { id: "park", type: "fill", source: "base", "source-layer": "landuse",
          filter: ["in", ["get", "kind"], ["literal", ["park", "nature_reserve", "forest", "wood", "national_park", "protected_area"]]],
          paint: { "fill-color": p.park } },
        { id: "water", type: "fill", source: "base", "source-layer": "water",
          filter: ["==", ["geometry-type"], "Polygon"], paint: { "fill-color": p.water } },
        { id: "waterway", type: "line", source: "base", "source-layer": "water",
          filter: ["==", ["geometry-type"], "LineString"],
          paint: { "line-color": p.water, "line-width": ["interpolate", ["linear"], ["zoom"], 6, 0.6, 12, 2] } },
        { id: "boundary", type: "line", source: "base", "source-layer": "boundaries",
          paint: { "line-color": p.boundary, "line-width": 1.2, "line-dasharray": [3, 2] } },
        { id: "road-minor", type: "line", source: "base", "source-layer": "roads", minzoom: 10,
          filter: ["in", ["get", "kind"], ["literal", ["minor_road", "other"]]],
          paint: { "line-color": p.road, "line-width": ["interpolate", ["linear"], ["zoom"], 10, 0.4, 14, 2] } },
        { id: "road-major", type: "line", source: "base", "source-layer": "roads",
          filter: ["==", ["get", "kind"], "major_road"],
          paint: { "line-color": p.major, "line-width": ["interpolate", ["linear"], ["zoom"], 6, 0.5, 12, 2.5] } },
        { id: "road-highway", type: "line", source: "base", "source-layer": "roads",
          filter: ["==", ["get", "kind"], "highway"],
          paint: { "line-color": p.highway, "line-width": ["interpolate", ["linear"], ["zoom"], 5, 0.8, 12, 3.5] } }
      );
    }
    if (shell.dataset.counties === "yes") {
      sources.counties = { type: "geojson", data: base + "maps/" + state + "-counties.geojson",
        attribution: "US Census Bureau" };
      layers.push(
        { id: "county-line", type: "line", source: "counties",
          paint: { "line-color": p.county, "line-width": ["interpolate", ["linear"], ["zoom"], 6, 0.6, 10, 1.4] } },
        { id: "county-label", type: "symbol", source: "counties", minzoom: 7.5,
          layout: { "text-field": ["upcase", ["get", "name"]], "text-font": ["noto-regular"], "text-size": 11,
            "text-letter-spacing": 0.15 },
          paint: { "text-color": p.countyLabel, "text-opacity": 0.7, "text-halo-color": p.halo, "text-halo-width": 1 } }
      );
    }
    if (shell.dataset.basemap === "yes") {
      layers.push({ id: "places", type: "symbol", source: "base", "source-layer": "places",
        filter: ["==", ["get", "kind"], "locality"],
        layout: { "text-field": ["get", "name"], "text-font": ["noto-regular"],
          "text-size": ["interpolate", ["linear"], ["zoom"], 6, 11, 12, 15] },
        paint: { "text-color": p.label, "text-halo-color": p.halo, "text-halo-width": 1.5 } });
    }
    if (shell.dataset.poi === "yes") {
      sources.poi = { type: "geojson", data: { type: "FeatureCollection", features: [] }, attribution: "© OpenStreetMap contributors" };
      var colorExpr = ["match", ["get", "kind"]];
      Object.keys(KINDS).forEach(function (k) { colorExpr.push(k, KINDS[k].color); });
      colorExpr.push("#ffffff");
      layers.push(
        { id: "poi", type: "circle", source: "poi",
          paint: { "circle-color": colorExpr, "circle-radius": ["interpolate", ["linear"], ["zoom"], 6, 3.5, 12, 7],
            "circle-stroke-color": p.halo, "circle-stroke-width": 1 } },
        { id: "poi-label", type: "symbol", source: "poi", minzoom: 11,
          layout: { "text-field": ["get", "name"], "text-font": ["noto-regular"], "text-size": 11,
            "text-offset": [0, 1.1], "text-anchor": "top", "text-optional": true },
          paint: { "text-color": p.label, "text-halo-color": p.halo, "text-halo-width": 1.2 } }
      );
    }
    return { version: 8, glyphs: base + "maps-lib/fonts/{fontstack}/{range}.pbf", sources: sources, layers: layers };
  }

  if (window.pmtiles) {
    var protocol = new pmtiles.Protocol();
    maplibregl.addProtocol("pmtiles", protocol.tile);
  }

  map = new maplibregl.Map({
    container: "map", style: style(), bounds: [[-96.64, 40.37], [-90.14, 43.50]],
    fitBoundsOptions: { padding: 10 }, maxZoom: 15, minZoom: 5, attributionControl: { compact: true },
    fadeDuration: 0, pitchWithRotate: false, dragRotate: false
  });
  map.addControl(new maplibregl.NavigationControl({ showCompass: false }), "top-right");
  map.addControl(new maplibregl.ScaleControl({ unit: "imperial" }), "bottom-left");

  if (shell.dataset.basemap !== "yes") msg("Street map not built yet. Showing county lines and points only.");

  map.on("error", function (e) {
    var m = e && e.error && String(e.error.message || e.error);
    if (m && /Failed to fetch|NetworkError|404|offline/i.test(m)) {
      msg("Some map data is not saved on this device. Open Offline settings and download the map pack.");
    }
  });

  // --- points of interest
  function activeKinds() {
    return Array.prototype.filter.call(document.querySelectorAll("#map-chips .chip"), function (c) {
      return c.getAttribute("aria-pressed") === "true";
    }).map(function (c) { return c.dataset.kind; });
  }
  function applyFilter() {
    if (!map.getLayer("poi")) return;
    var f = ["in", ["get", "kind"], ["literal", activeKinds()]];
    map.setFilter("poi", f);
    map.setFilter("poi-label", f);
  }
  document.querySelectorAll("#map-chips .chip").forEach(function (c) {
    c.addEventListener("click", function () {
      c.setAttribute("aria-pressed", c.getAttribute("aria-pressed") === "true" ? "false" : "true");
      applyFilter();
    });
  });

  function loadPois() {
    if (shell.dataset.poi !== "yes") return;
    fetch(base + "maps/" + state + "-poi.geojson").then(function (r) { return r.json(); }).then(function (gj) {
      pois = gj.features;
      var src = map.getSource("poi");
      if (src) src.setData(gj);
      applyFilter();
    }).catch(function () { msg("Points of interest are not saved on this device yet."); });
  }
  map.on("load", loadPois);

  // --- distance helpers
  function km(a, b) {
    var R = 6371, toR = Math.PI / 180;
    var dLat = (b[1] - a[1]) * toR, dLon = (b[0] - a[0]) * toR;
    var h = Math.sin(dLat / 2) * Math.sin(dLat / 2) + Math.cos(a[1] * toR) * Math.cos(b[1] * toR) * Math.sin(dLon / 2) * Math.sin(dLon / 2);
    return 2 * R * Math.asin(Math.sqrt(h));
  }
  function bearing(a, b) {
    var toR = Math.PI / 180, y = Math.sin((b[0] - a[0]) * toR) * Math.cos(b[1] * toR);
    var x = Math.cos(a[1] * toR) * Math.sin(b[1] * toR) - Math.sin(a[1] * toR) * Math.cos(b[1] * toR) * Math.cos((b[0] - a[0]) * toR);
    var deg = (Math.atan2(y, x) / toR + 360) % 360;
    return ["N", "NE", "E", "SE", "S", "SW", "W", "NW"][Math.round(deg / 45) % 8];
  }
  function distText(c) {
    if (!me) return "";
    var mi = km(me, c) * 0.621371;
    return (mi < 10 ? mi.toFixed(1) : Math.round(mi)) + " mi " + bearing(me, c);
  }
  function fmtCoord(c) {
    return Math.abs(c[1]).toFixed(5) + "°" + (c[1] >= 0 ? "N" : "S") + " " + Math.abs(c[0]).toFixed(5) + "°" + (c[0] >= 0 ? "E" : "W");
  }

  // --- detail sheet
  function openSheet(title, html) {
    $("sheet-title").textContent = title;
    $("sheet-body").innerHTML = html;
    $("sheet").hidden = false;
  }
  $("sheet-close").addEventListener("click", function () { $("sheet").hidden = true; });

  function poiHtml(f) {
    var p = f.properties, c = f.geometry.coordinates, out = [];
    out.push('<p class="mono small dim">' + esc(KINDS[p.kind] ? KINDS[p.kind].label.toUpperCase() : p.kind) +
      (p.ref ? " · " + esc(p.ref) : "") + (p.er === "yes" ? ' · <span class="amber">EMERGENCY ROOM</span>' : "") + "</p>");
    if (p.addr) out.push("<p>" + esc(p.addr) + "</p>");
    if (p.phone) out.push('<p><a href="tel:' + esc(p.phone.replace(/[^0-9+]/g, "")) + '">' + esc(p.phone) + "</a></p>");
    out.push('<p class="mono small">' + fmtCoord(c) + (me ? " · " + distText(c) : "") + "</p>");
    return out.join("");
  }

  map.on("click", "poi", function (e) {
    var f = e.features && e.features[0];
    if (f) openSheet(f.properties.name, poiHtml(f));
  });
  map.on("mouseenter", "poi", function () { map.getCanvas().style.cursor = "pointer"; });
  map.on("mouseleave", "poi", function () { map.getCanvas().style.cursor = ""; });

  // --- GPS: works with no signal; the phone's GPS does not need data
  var meMarker = null;
  $("locate").addEventListener("click", function () {
    if (!navigator.geolocation) { msg("This device cannot report its location."); return; }
    $("hud-pos").textContent = "ACQUIRING…";
    navigator.geolocation.getCurrentPosition(function (pos) {
      me = [pos.coords.longitude, pos.coords.latitude];
      $("hud-pos").textContent = fmtCoord(me) + " ±" + Math.round(pos.coords.accuracy * 3.28084) + " FT";
      if (!meMarker) {
        var el = document.createElement("div");
        el.className = "me-dot";
        el.style.cssText = "width:16px;height:16px;border-radius:50%;background:#ffb627;border:3px solid #050806;box-shadow:0 0 0 2px #ffb627";
        meMarker = new maplibregl.Marker({ element: el });
      }
      meMarker.setLngLat(me).addTo(map);
      map.flyTo({ center: me, zoom: Math.max(map.getZoom(), 11), duration: 0 });
      $("nearest-btn").disabled = !pois.length;
    }, function (err) {
      $("hud-pos").textContent = "NO FIX";
      msg(err.code === 1 ? "Location permission is off. Turn it on for this app in your phone settings."
        : "Could not get a GPS fix. Go outside or near a window and try again.");
    }, { enableHighAccuracy: true, timeout: 30000, maximumAge: 60000 });
  });

  $("nearest-btn").addEventListener("click", function () {
    if (!me || !pois.length) return;
    var kinds = activeKinds();
    var html = kinds.map(function (k) {
      var list = pois.filter(function (f) { return f.properties.kind === k; })
        .map(function (f) { return { f: f, d: km(me, f.geometry.coordinates) }; })
        .sort(function (a, b) { return a.d - b.d; }).slice(0, 3);
      if (!list.length) return "";
      return '<p class="mono small amber">' + esc(KINDS[k].label.toUpperCase()) + "</p><ol>" + list.map(function (x) {
        var c = x.f.geometry.coordinates;
        return '<li><a href="#" data-lon="' + c[0] + '" data-lat="' + c[1] + '">' + esc(x.f.properties.name) + "</a> <span class=\"dim mono small\">" + distText(c) + "</span></li>";
      }).join("") + "</ol>";
    }).join("");
    openSheet("Nearest to you", html || "<p>No points of the selected kinds.</p>");
  });
  $("sheet-body").addEventListener("click", function (e) {
    var a = e.target.closest("a[data-lon]");
    if (!a) return;
    e.preventDefault();
    map.flyTo({ center: [+a.dataset.lon, +a.dataset.lat], zoom: 13, duration: 0 });
  });

  // Re-style when the theme toggles
  new MutationObserver(function () {
    map.setStyle(style());
    map.once("styledata", function () { loadPois(); });
  }).observe(document.documentElement, { attributes: true, attributeFilter: ["data-theme"] });
})();
