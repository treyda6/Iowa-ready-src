/* Offline map: MapLibre GL + PMTiles basemaps + county lines + points of interest, one
   pack per state (maps/states.json lists them). The home state comes from the shared
   region setting (js/region.js); other states can be added on top. Everything loads from
   this site, so it works offline once the state packs are saved. */
(function () {
  "use strict";
  var root = document.body.dataset.root || "./";
  var shell = document.getElementById("map-shell");
  var base = new URL(root, location.href).href;
  var $ = function (id) { return document.getElementById(id); };
  // Layer groups. Point kind ids match POI_LAYERS in scripts/fetch_map_data.py;
  // "line" kinds come from the lines file, and "publand" also shades public land.
  var GROUPS = [
    { id: "emergency", label: "Emergency", kinds: {
      hospital: { label: "Hospitals", one: "Hospital", color: "#ff5a52", on: true },
      pharmacy: { label: "Pharmacies", one: "Pharmacy", color: "#ff8fc0" },
      fire: { label: "Fire", one: "Fire station", color: "#ff8c1a", on: true },
      police: { label: "Police", one: "Police", color: "#4da3ff", on: true },
      shelter: { label: "Shelters", one: "Shelter", color: "#4dff9a", on: true },
      airport: { label: "Airports", one: "Airport or airfield", color: "#c07dff", on: true } } },
    { id: "water", label: "Water", kinds: {
      water: { label: "Drinking water", one: "Drinking water", color: "#39d0ff" },
      spring: { label: "Springs", one: "Spring", color: "#8ee8ff" },
      well: { label: "Wells", one: "Well", color: "#2f86d9" },
      boatramp: { label: "Boat ramps", one: "Boat ramp", color: "#3fb5a8" },
      fishing: { label: "Fishing access", one: "Fishing access", color: "#9fc8e8" } } },
    { id: "supplies", label: "Supplies", kinds: {
      grocery: { label: "Grocery", one: "Grocery store", color: "#f2d24b" },
      convenience: { label: "Convenience", one: "Convenience store", color: "#c9b37a" },
      fuel: { label: "Fuel", one: "Fuel", color: "#ffa64d" },
      hardware: { label: "Hardware and farm", one: "Hardware or farm store", color: "#d68a5c" } } },
    { id: "gather", label: "Gathering places", kinds: {
      school: { label: "Schools", one: "School", color: "#e8e3a0" },
      worship: { label: "Places of worship", one: "Place of worship", color: "#d6c2ff" },
      community: { label: "Community centers", one: "Community center or town hall", color: "#b9e6b0" } } },
    { id: "infra", label: "Comms and power", kinds: {
      tower: { label: "Radio and cell towers", one: "Radio or cell tower", color: "#ff5fd8" },
      substation: { label: "Substations", one: "Power substation", color: "#ffe24d" },
      powerline: { label: "Power lines", color: "#e0bf3a", line: true } } },
    { id: "land", label: "Outdoors", kinds: {
      campground: { label: "Campgrounds", one: "Campground", color: "#8fd16a" },
      publand: { label: "Public land", one: "Public land", color: "#3fbf6f" },
      dam: { label: "Dams", one: "Dam", color: "#a9b6bf" },
      rail: { label: "Rail lines", color: "#9a9a9a", line: true } } }
  ];
  var KINDS = {};
  GROUPS.forEach(function (g) { Object.keys(g.kinds).forEach(function (k) { KINDS[k] = g.kinds[k]; g.kinds[k].group = g; }); });
  var STORE_KEY = "ir-map-layers";
  var active = (function () {
    try { var saved = JSON.parse(localStorage.getItem(STORE_KEY)); if (Array.isArray(saved)) return saved.filter(function (k) { return KINDS[k]; }); } catch (e) {}
    return Object.keys(KINDS).filter(function (k) { return KINDS[k].on; });
  })();
  function isOn(k) { return active.indexOf(k) !== -1; }
  function pointKinds() { return active.filter(function (k) { return !KINDS[k].line; }); }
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

  // --- states: the home state plus any extras the user ticked
  var EXTRA_KEY = "ir-map-states";
  var INFO = {};          // code -> entry from maps/states.json
  var LIST = [];
  var outline = false;
  function home() {
    var c = window.IRRegion && IRRegion.get ? IRRegion.get() : null;
    return c && INFO[c] ? c : shell.dataset.default;
  }
  function extras() {
    try { var x = JSON.parse(localStorage.getItem(EXTRA_KEY)); if (Array.isArray(x)) return x.filter(function (c) { return INFO[c]; }); } catch (e) {}
    return [];
  }
  function setExtras(list) { try { localStorage.setItem(EXTRA_KEY, JSON.stringify(list)); } catch (e) {} }
  function enabled() {
    var out = [home()];
    extras().forEach(function (c) { if (out.indexOf(c) === -1) out.push(c); });
    return out.filter(function (c) { return INFO[c] && INFO[c].available; });
  }
  function savedOffline(code) {
    try { var h = JSON.parse(localStorage.getItem("ir-offline-hashes")) || {}; return !!h["maps/" + code + "-poi.json"]; } catch (e) { return false; }
  }
  function fmtMB(b) { return b ? (b / 1048576 < 1 ? "<1" : Math.round(b / 1048576)) + " MB" : ""; }

  // --- palette follows the light / dark theme
  function palette() {
    var light = document.documentElement.dataset.theme === "light";
    return light ? {
      bg: "#ece9dd", earth: "#f4f2ea", water: "#9cc7e0", park: "#dfe8d3", road: "#ffffff", major: "#e8b04a",
      highway: "#d9822b", boundary: "#7a6f9b", county: "#6c7a70", label: "#22302a", halo: "#f4f2ea", countyLabel: "#55605a",
      state: "#7a6f9b", empty: "#e2dfd2"
    } : {
      bg: "#050806", earth: "#0b120d", water: "#0f3446", park: "#0f1f14", road: "#2a3a30", major: "#5c6b3a",
      highway: "#a8791f", boundary: "#6f5f9b", county: "#2f6b45", label: "#cfe3d4", halo: "#050806", countyLabel: "#4dff9a",
      state: "#6f5f9b", empty: "#080d09"
    };
  }

  var TOGGLED = [];       // [layer id, kind] pairs whose visibility follows the layer picker
  function style() {
    var p = palette();
    var on = enabled();
    var sources = {};
    var layers = [{ id: "bg", type: "background", paint: { "background-color": p.bg } }];
    TOGGLED = [];
    if (outline) {
      sources.us = { type: "geojson", data: base + "maps/us-states.geojson", attribution: "US Census Bureau" };
      layers.push({ id: "us-fill", type: "fill", source: "us",
        paint: { "fill-color": ["case", ["in", ["get", "code"], ["literal", on]], p.earth, p.empty] } });
    }
    var withBase = on.filter(function (c) { return INFO[c].basemap; });
    withBase.forEach(function (c) {
      sources["base-" + c] = { type: "vector", url: "pmtiles://" + base + "maps/" + c + "-basemap.pmtiles",
        attribution: "© OpenStreetMap contributors, Protomaps" };
    });
    // Each basemap layer type is drawn for every state before the next type, so one
    // state's land never covers a neighbor's roads where the extracts overlap.
    var BASE = [
      { id: "earth", type: "fill", "source-layer": "earth", paint: { "fill-color": p.earth } },
      { id: "park", type: "fill", "source-layer": "landuse",
        filter: ["in", ["get", "kind"], ["literal", ["park", "nature_reserve", "forest", "wood", "national_park", "protected_area"]]],
        paint: { "fill-color": p.park } },
      { id: "publand-fill", kind: "publand", type: "fill", "source-layer": "landuse",
        filter: ["in", ["get", "kind"], ["literal", ["nature_reserve", "national_park", "protected_area", "park", "forest"]]],
        paint: { "fill-color": KINDS.publand.color, "fill-opacity": 0.22, "fill-outline-color": KINDS.publand.color } },
      { id: "water", type: "fill", "source-layer": "water",
        filter: ["==", ["geometry-type"], "Polygon"], paint: { "fill-color": p.water } },
      { id: "waterway", type: "line", "source-layer": "water",
        filter: ["==", ["geometry-type"], "LineString"],
        paint: { "line-color": p.water, "line-width": ["interpolate", ["linear"], ["zoom"], 6, 0.6, 12, 2] } },
      { id: "boundary", type: "line", "source-layer": "boundaries",
        paint: { "line-color": p.boundary, "line-width": 1.2, "line-dasharray": [3, 2] } },
      { id: "road-minor", type: "line", "source-layer": "roads", minzoom: 10,
        filter: ["in", ["get", "kind"], ["literal", ["minor_road", "other"]]],
        paint: { "line-color": p.road, "line-width": ["interpolate", ["linear"], ["zoom"], 10, 0.4, 14, 2] } },
      { id: "road-major", type: "line", "source-layer": "roads",
        filter: ["==", ["get", "kind"], "major_road"],
        paint: { "line-color": p.major, "line-width": ["interpolate", ["linear"], ["zoom"], 6, 0.5, 12, 2.5] } },
      { id: "road-highway", type: "line", "source-layer": "roads",
        filter: ["==", ["get", "kind"], "highway"],
        paint: { "line-color": p.highway, "line-width": ["interpolate", ["linear"], ["zoom"], 5, 0.8, 12, 3.5] } }
    ];
    BASE.forEach(function (l) {
      withBase.forEach(function (c) {
        var layer = { id: l.id + "-" + c, type: l.type, source: "base-" + c, "source-layer": l["source-layer"], paint: l.paint };
        if (l.filter) layer.filter = l.filter;
        if (l.minzoom) layer.minzoom = l.minzoom;
        if (l.kind) { layer.layout = { visibility: isOn(l.kind) ? "visible" : "none" }; TOGGLED.push([layer.id, l.kind]); }
        layers.push(layer);
      });
    });
    on.filter(function (c) { return INFO[c].counties; }).forEach(function (c) {
      sources["counties-" + c] = { type: "geojson", data: base + "maps/" + c + "-counties.geojson", attribution: "US Census Bureau" };
      layers.push(
        { id: "county-line-" + c, type: "line", source: "counties-" + c,
          paint: { "line-color": p.county, "line-width": ["interpolate", ["linear"], ["zoom"], 6, 0.6, 10, 1.4] } },
        { id: "county-label-" + c, type: "symbol", source: "counties-" + c, minzoom: 7.5,
          layout: { "text-field": ["upcase", ["get", "name"]], "text-font": ["noto-regular"], "text-size": 11,
            "text-letter-spacing": 0.15 },
          paint: { "text-color": p.countyLabel, "text-opacity": 0.7, "text-halo-color": p.halo, "text-halo-width": 1 } });
    });
    on.filter(function (c) { return INFO[c].lines; }).forEach(function (c) {
      sources["lines-" + c] = { type: "geojson", data: base + "maps/" + c + "-lines.geojson", attribution: "© OpenStreetMap contributors" };
      layers.push(
        { id: "line-rail-" + c, type: "line", source: "lines-" + c, filter: ["==", ["get", "kind"], "rail"],
          layout: { visibility: isOn("rail") ? "visible" : "none" },
          paint: { "line-color": KINDS.rail.color, "line-width": ["interpolate", ["linear"], ["zoom"], 6, 0.8, 12, 2], "line-dasharray": [4, 2] } },
        { id: "line-power-" + c, type: "line", source: "lines-" + c, filter: ["==", ["get", "kind"], "powerline"],
          layout: { visibility: isOn("powerline") ? "visible" : "none" },
          paint: { "line-color": KINDS.powerline.color, "line-opacity": 0.85, "line-width": ["interpolate", ["linear"], ["zoom"], 6, 0.6, 12, 1.8] } });
      TOGGLED.push(["line-rail-" + c, "rail"], ["line-power-" + c, "powerline"]);
    });
    if (outline) {
      layers.push(
        { id: "us-line", type: "line", source: "us",
          paint: { "line-color": p.state, "line-width": ["interpolate", ["linear"], ["zoom"], 3, 0.6, 8, 1.6] } },
        { id: "us-label", type: "symbol", source: "us", maxzoom: 6.5,
          layout: { "text-field": ["get", "name"], "text-font": ["noto-regular"], "text-size": 11 },
          paint: { "text-color": p.label, "text-opacity": ["case", ["in", ["get", "code"], ["literal", on]], 1, 0.55],
            "text-halo-color": p.halo, "text-halo-width": 1.2 } });
    }
    withBase.forEach(function (c) {
      layers.push({ id: "places-" + c, type: "symbol", source: "base-" + c, "source-layer": "places", minzoom: 5.5,
        filter: ["==", ["get", "kind"], "locality"],
        layout: { "text-field": ["get", "name"], "text-font": ["noto-regular"],
          "text-size": ["interpolate", ["linear"], ["zoom"], 6, 11, 12, 15] },
        paint: { "text-color": p.label, "text-halo-color": p.halo, "text-halo-width": 1.5 } });
    });
    sources.poi = { type: "geojson", data: { type: "FeatureCollection", features: pois }, attribution: "© OpenStreetMap contributors" };
    var colorExpr = ["match", ["get", "kind"]];
    Object.keys(KINDS).forEach(function (k) { colorExpr.push(k, KINDS[k].color); });
    colorExpr.push("#ffffff");
    layers.push(
      { id: "poi", type: "circle", source: "poi", filter: kindFilter(),
        paint: { "circle-color": colorExpr, "circle-radius": ["interpolate", ["linear"], ["zoom"], 6, 3.5, 12, 7],
          "circle-stroke-color": p.halo, "circle-stroke-width": 1 } },
      { id: "poi-label", type: "symbol", source: "poi", minzoom: 11, filter: kindFilter(),
        layout: { "text-field": ["get", "name"], "text-font": ["noto-regular"], "text-size": 11,
          "text-offset": [0, 1.1], "text-anchor": "top", "text-optional": true },
        paint: { "text-color": p.label, "text-halo-color": p.halo, "text-halo-width": 1.2 } });
    return { version: 8, glyphs: base + "maps-lib/fonts/{fontstack}/{range}.pbf", sources: sources, layers: layers };
  }

  if (window.pmtiles) {
    var protocol = new pmtiles.Protocol();
    maplibregl.addProtocol("pmtiles", protocol.tile);
  }

  function boundsOf(codes) {
    var b = null;
    codes.forEach(function (c) {
      var x = INFO[c] && INFO[c].bbox;
      if (!x) return;
      b = b ? [Math.min(b[0], x[0]), Math.min(b[1], x[1]), Math.max(b[2], x[2]), Math.max(b[3], x[3])] : x.slice();
    });
    return b ? [[b[0], b[1]], [b[2], b[3]]] : [[-125, 24], [-66, 50]];
  }

  fetch(base + "maps/states.json").then(function (r) { return r.json(); }).then(function (d) {
    LIST = d.states; outline = !!d.outline;
    LIST.forEach(function (s) { INFO[s.code] = s; });
    start();
  }).catch(function () {
    msg("The map index is not saved on this device yet. Connect once and open Offline settings to download the map pack.");
  });

  function start() {
    buildPicker();
    buildStatePicker();
    map = new maplibregl.Map({
      container: "map", style: style(), bounds: boundsOf([home()]),
      fitBoundsOptions: { padding: 10 }, maxZoom: 15, minZoom: 2, attributionControl: { compact: true },
      fadeDuration: 0, pitchWithRotate: false, dragRotate: false
    });
    map.addControl(new maplibregl.NavigationControl({ showCompass: false }), "top-right");
    map.addControl(new maplibregl.ScaleControl({ unit: "imperial" }), "bottom-left");
    if (!enabled().length) msg("No state maps are built yet. Check back after the next weekly data update.");
    else if (!INFO[home()].basemap) msg("Street map for " + INFO[home()].name + " is not built yet. Showing county lines and points only.");
    map.on("error", function (e) {
      var m = e && e.error && String(e.error.message || e.error);
      if (m && /Failed to fetch|NetworkError|404|504|offline/i.test(m)) {
        msg("Some map data is not saved on this device. Open Offline settings and download the state packs you need.");
      }
    });
    map.on("load", loadPois);
    bindMap();
    if (window.IRRegion && IRRegion.onChange) IRRegion.onChange(function () { refresh(); map.fitBounds(boundsOf([home()]), { padding: 10, duration: 0 }); });
  }

  // Rebuild the style after the set of states changes, then load their points.
  function refresh() {
    renderStateList();
    map.setStyle(style());
    loadPois();
  }

  // --- state picker
  function buildStatePicker() {
    $("states-btn").addEventListener("click", function () {
      var open = $("states-panel").hidden;
      $("states-panel").hidden = !open;
      $("layers-panel").hidden = true;
      this.setAttribute("aria-expanded", open ? "true" : "false");
    });
    $("states-close").addEventListener("click", function () { $("states-panel").hidden = true; $("states-btn").setAttribute("aria-expanded", "false"); });
    $("states-filter").addEventListener("input", renderStateList);
    $("states-list").addEventListener("change", function (e) {
      var box = e.target.closest("input[data-code]");
      if (!box) return;
      toggleState(box.dataset.code, box.checked);
    });
    $("states-list").addEventListener("click", function (e) {
      var b = e.target.closest("button[data-home]");
      if (b) makeHome(b.dataset.home);
    });
    renderStateList();
  }
  function toggleState(code, on) {
    var x = extras().filter(function (c) { return c !== code; });
    if (on) x.push(code);
    setExtras(x);
    refresh();
    if (on && INFO[code].bbox) map.fitBounds(boundsOf([code]), { padding: 10, duration: 0 });
  }
  function makeHome(code) {
    if (window.IRRegion && IRRegion.set) IRRegion.set(code); // onChange refreshes the map
    else msg("Choosing a home state is not available in this version of the app.");
    if (!(window.IRRegion && IRRegion.onChange)) refresh();
  }
  function renderStateList() {
    var on = enabled(), h = home();
    $("states-count").textContent = "· " + on.map(function (c) { return c.toUpperCase(); }).slice(0, 3).join(" ") + (on.length > 3 ? " +" + (on.length - 3) : "");
    var q = ($("states-filter").value || "").trim().toLowerCase();
    $("states-list").innerHTML = LIST.filter(function (s) {
      return !q || s.name.toLowerCase().indexOf(q) !== -1 || s.code === q;
    }).map(function (s) {
      var isHome = s.code === h;
      var meta = !s.available ? "not built yet"
        : fmtMB(s.bytes) + (s.basemap ? "" : " · no street map yet") + (savedOffline(s.code) ? " · saved" : "");
      return '<label class="state-row' + (s.available ? "" : " dim") + '"><input type="checkbox" data-code="' + s.code + '"' +
        (on.indexOf(s.code) !== -1 ? " checked" : "") + (isHome || !s.available ? " disabled" : "") + "> <span>" + esc(s.name) +
        ' <span class="mono small dim">' + esc(meta) + "</span></span>" +
        (isHome ? '<span class="mono small amber">HOME</span>'
          : s.available ? '<button type="button" class="link-btn small" data-home="' + s.code + '">Make home</button>' : "") + "</label>";
    }).join("") || '<p class="small dim">No state matches.</p>';
  }

  // --- layer picker
  function kindFilter() { return ["in", ["get", "kind"], ["literal", pointKinds()]]; }
  var counts = {};
  function applyFilter() {
    try { localStorage.setItem(STORE_KEY, JSON.stringify(active)); } catch (e) {}
    $("layers-count").textContent = active.length ? "· " + active.length + " on" : "· off";
    document.querySelectorAll("#layers-groups .chip[data-kind]").forEach(function (c) {
      c.setAttribute("aria-pressed", isOn(c.dataset.kind) ? "true" : "false");
    });
    document.querySelectorAll("#map-chips .chip[data-group]").forEach(function (c) {
      var ks = Object.keys(GROUPS.filter(function (g) { return g.id === c.dataset.group; })[0].kinds);
      var n = ks.filter(isOn).length;
      c.setAttribute("aria-pressed", n ? "true" : "false");
      c.querySelector(".n").textContent = n && n < ks.length ? n + "/" + ks.length : "";
    });
    if (!map) return;
    if (map.getLayer("poi")) {
      map.setFilter("poi", kindFilter());
      map.setFilter("poi-label", kindFilter());
    }
    TOGGLED.forEach(function (x) {
      if (map.getLayer(x[0])) map.setLayoutProperty(x[0], "visibility", isOn(x[1]) ? "visible" : "none");
    });
  }
  function setKinds(ks, on) {
    ks.forEach(function (k) {
      var i = active.indexOf(k);
      if (on && i === -1) active.push(k);
      if (!on && i !== -1) active.splice(i, 1);
    });
    applyFilter();
  }
  function buildPicker() {
    var row = $("map-chips"), box = $("layers-groups");
    GROUPS.forEach(function (g) {
      var ks = Object.keys(g.kinds);
      // Quick toggle for the whole group in the top row
      var gc = document.createElement("button");
      gc.type = "button"; gc.className = "chip"; gc.dataset.group = g.id;
      gc.innerHTML = '<span class="dot" style="background:' + g.kinds[ks[0]].color + '"></span>' + esc(g.label) + ' <span class="n mono small"></span>';
      gc.addEventListener("click", function () { setKinds(ks, !ks.some(isOn)); });
      row.appendChild(gc);
      // Full list in the panel
      var sec = document.createElement("section");
      sec.className = "layer-group";
      sec.innerHTML = '<div class="layer-group-head"><span class="mono small">' + esc(g.label.toUpperCase()) +
        '</span><span><button type="button" class="link-btn" data-all="1">All</button> · <button type="button" class="link-btn" data-all="0">None</button></span></div>';
      var wrap = document.createElement("div");
      wrap.className = "layer-chips";
      ks.forEach(function (k) {
        var c = document.createElement("button");
        c.type = "button"; c.className = "chip"; c.dataset.kind = k;
        c.innerHTML = '<span class="dot' + (g.kinds[k].line ? " dot-line" : "") + '" style="background:' + g.kinds[k].color + '"></span>' +
          esc(g.kinds[k].label) + ' <span class="cnt mono small dim"></span>';
        c.addEventListener("click", function () { setKinds([k], !isOn(k)); });
        wrap.appendChild(c);
      });
      sec.appendChild(wrap);
      sec.querySelectorAll("[data-all]").forEach(function (b) {
        b.addEventListener("click", function () { setKinds(ks, b.dataset.all === "1"); });
      });
      box.appendChild(sec);
    });
    $("layers-btn").addEventListener("click", function () {
      var open = $("layers-panel").hidden;
      $("layers-panel").hidden = !open;
      $("states-panel").hidden = true;
      this.setAttribute("aria-expanded", open ? "true" : "false");
    });
    $("layers-close").addEventListener("click", function () { $("layers-panel").hidden = true; $("layers-btn").setAttribute("aria-expanded", "false"); });
    applyFilter();
  }
  function showCounts() {
    counts = {};
    pois.forEach(function (f) { counts[f.properties.kind] = (counts[f.properties.kind] || 0) + 1; });
    document.querySelectorAll("#layers-groups .chip[data-kind]").forEach(function (c) {
      var k = c.dataset.kind;
      if (KINDS[k].line) return;
      c.querySelector(".cnt").textContent = (counts[k] || 0).toLocaleString();
      c.disabled = !counts[k];
    });
  }

  // Point files are compact rows: [kind index, lon, lat, name or null, extras?].
  var poiCache = {};
  function poiFile(code) {
    if (!poiCache[code]) {
      poiCache[code] = fetch(base + "maps/" + code + "-poi.json").then(function (r) {
        if (!r.ok) throw new Error(r.status);
        return r.json();
      }).then(function (d) {
        return d.points.map(function (row) {
          var kind = d.kinds[row[0]], props = { kind: kind, name: row[3] || (KINDS[kind] ? KINDS[kind].one : kind) };
          if (row[4]) Object.keys(row[4]).forEach(function (k) { props[k] = row[4][k]; });
          return { type: "Feature", properties: props, geometry: { type: "Point", coordinates: [row[1], row[2]] } };
        });
      }).catch(function (e) { delete poiCache[code]; throw e; });
    }
    return poiCache[code];
  }
  function loadPois() {
    var codes = enabled().filter(function (c) { return INFO[c].poi; });
    var missing = [];
    Promise.all(codes.map(function (c) {
      return poiFile(c).catch(function () { missing.push(INFO[c].name); return []; });
    })).then(function (lists) {
      pois = [].concat.apply([], lists);
      var src = map.getSource("poi");
      if (src) src.setData({ type: "FeatureCollection", features: pois });
      showCounts();
      applyFilter();
      if (missing.length) msg("Points for " + missing.join(", ") + " are not saved on this device yet.");
      $("nearest-btn").disabled = !(me && pois.length);
    });
  }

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
    out.push('<p class="mono small dim">' + esc(KINDS[p.kind] ? KINDS[p.kind].one.toUpperCase() : p.kind) +
      (p.ref ? " · " + esc(p.ref) : "") + (p.er === "yes" ? ' · <span class="amber">EMERGENCY ROOM</span>' : "") + "</p>");
    if (p.note) out.push('<p class="small">' + esc(p.note) + "</p>");
    if (p.addr) out.push("<p>" + esc(p.addr) + "</p>");
    if (p.hours) out.push('<p class="small dim">Hours: ' + esc(p.hours) + "</p>");
    if (p.phone) out.push('<p><a href="tel:' + esc(p.phone.replace(/[^0-9+]/g, "")) + '">' + esc(p.phone) + "</a></p>");
    out.push('<p class="mono small">' + fmtCoord(c) + (me ? " · " + distText(c) : "") + "</p>");
    return out.join("");
  }

  function stateHtml(s) {
    if (!s.available) return "<p>This state's map is not built yet. It will appear after a weekly data update.</p>";
    return "<p>Not shown on the map right now. Its pack is " + fmtMB(s.bytes) + (s.basemap ? "" : " (points and county lines only so far)") +
      (savedOffline(s.code) ? ", saved on this device." : ". Save it in Offline settings to use it without signal.") + "</p>" +
      '<p><button type="button" class="btn btn-primary" data-add="' + s.code + '">Show ' + esc(s.name) + '</button> ' +
      '<button type="button" class="btn" data-home="' + s.code + '">Make it my home state</button></p>';
  }

  function bindMap() {
    map.on("click", function (e) {
      var hit = map.queryRenderedFeatures(e.point, { layers: ["poi"] })[0];
      if (hit) { openSheet(hit.properties.name, poiHtml(hit)); return; }
      if (!map.getLayer("us-fill")) return;
      var st = map.queryRenderedFeatures(e.point, { layers: ["us-fill"] })[0];
      var info = st && INFO[st.properties.code];
      if (info && enabled().indexOf(info.code) === -1) openSheet(info.name, stateHtml(info));
    });
    map.on("mouseenter", "poi", function () { map.getCanvas().style.cursor = "pointer"; });
    map.on("mouseleave", "poi", function () { map.getCanvas().style.cursor = ""; });
    // Re-style when the theme toggles
    new MutationObserver(function () {
      map.setStyle(style());
    }).observe(document.documentElement, { attributes: true, attributeFilter: ["data-theme"] });
  }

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
    var kinds = pointKinds();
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
    var add = e.target.closest("button[data-add]"), mk = e.target.closest("button[data-home]");
    if (add || mk) { $("sheet").hidden = true; if (add) toggleState(add.dataset.add, true); else makeHome(mk.dataset.home); return; }
    var a = e.target.closest("a[data-lon]");
    if (!a) return;
    e.preventDefault();
    map.flyTo({ center: [+a.dataset.lon, +a.dataset.lat], zoom: 13, duration: 0 });
  });
})();
