/* "Where you live" blocks: any element with data-region-block="name|climate|hazards|snakes|wildlife|link"
   is filled from the home state's region guide. Without JS or data, the element's own text stays. */
(function () {
  "use strict";
  var els = document.querySelectorAll("[data-region-block]");
  if (!els.length || !window.IRRegion) return;
  var root = document.body.dataset.root || "./";
  function el(tag, text, cls) { var e = document.createElement(tag); if (text) e.textContent = text; if (cls) e.className = cls; return e; }

  function fill() {
    IRRegion.data().then(function (d) {
      var code = IRRegion.get(), st = d.states[code];
      if (!st) return;
      var g = (d.guides || {})[st.region];
      if (!g) return;
      var label = st.name + " (" + d.regions[st.region] + ")";
      Array.prototype.forEach.call(els, function (e) {
        var kind = e.dataset.regionBlock;
        if (kind === "name") { e.textContent = label; return; }
        if (kind === "state") { e.textContent = st.name; return; }
        if (kind === "climate") { e.textContent = g.climate; return; }
        if (kind === "snakes") { e.textContent = g.snakes; return; }
        if (kind === "wildlife") { e.textContent = g.wildlife; return; }
        if (kind === "link") {
          e.innerHTML = "";
          var a = el("a", d.regions[st.region] + " guide"); a.href = root + "regions/" + st.region + "/";
          e.appendChild(a);
          return;
        }
        if (kind === "hazards") {
          e.innerHTML = "";
          var ol = el("ol", null, "hazard-list");
          g.hazards.forEach(function (h) {
            var li = el("li");
            var name = el("strong", h.name);
            if (h.url) { var a = el("a"); a.href = root + h.url; a.appendChild(name); li.appendChild(a); } else li.appendChild(name);
            if (h.where) li.appendChild(el("span", " · " + h.where, "dim"));
            li.appendChild(el("span", h.first, "block"));
            ol.appendChild(li);
          });
          e.appendChild(ol);
        }
      });
    }).catch(function () {});
  }
  IRRegion.onChange(fill);
  fill();
})();
