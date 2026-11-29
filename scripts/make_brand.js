// Regenerates every Handcrank logo asset from one spec: favicon, PWA icons, maskable icon,
// Apple touch icon and iOS splash screens. Run with Node and Playwright (uses Chromium to rasterize):
//   node scripts/make_brand.js
// The mark is drawn on a 24-unit grid with round 2-unit strokes, the same grid as icons/sprite.svg (#i-mark).
const fs = require("fs");
const path = require("path");
const { chromium } = require("playwright");

const BRAND = {
  // Side-view hand crank: axle collar, shaft, arm, and a solid grip.
  mark: '<path d="M2.75 5.9H8.75V17.4H14.75"/><path d="M2.75 3.9V7.9"/><rect x="13.25" y="14.65" width="8" height="5.5" rx="2.75" fill="currentColor"/>',
  bg: "#131211",      // dark background (matches --bg)
  tile: "#181614",    // icon tile
  accent: "#f08a3e",  // dark-mode accent
  fg: "#eeeae4",      // dark-mode text
};

const SITE = path.join(__dirname, "..", "site");

function svg(size, { scale = 0.62, rx = 0, bg = BRAND.tile, stroke = 2 } = {}) {
  const s = (size * scale) / 24;
  const off = (size - 24 * s) / 2;
  const tx = off, ty = off;
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${size} ${size}" width="${size}" height="${size}">` +
    `<rect width="${size}" height="${size}" rx="${rx}" fill="${bg}"/>` +
    `<g transform="translate(${tx.toFixed(2)} ${ty.toFixed(2)}) scale(${s.toFixed(4)})" fill="none" stroke="${BRAND.accent}" ` +
    `stroke-width="${stroke}" stroke-linecap="round" stroke-linejoin="round" color="${BRAND.accent}">${BRAND.mark}</g></svg>`;
}

// iOS splash screens (portrait, device pixels and CSS-pixel size for the media query).
const SPLASH = [
  [1290, 2796, 430, 932], [1179, 2556, 393, 852], [1284, 2778, 428, 926],
  [1170, 2532, 390, 844], [1125, 2436, 375, 812], [1242, 2688, 414, 896],
  [828, 1792, 414, 896], [750, 1334, 375, 667],
];

function splashHtml(w, h, dpr) {
  const icon = 84 * dpr;
  return `<html><body style="margin:0;width:${w}px;height:${h}px;background:${BRAND.bg};display:flex;flex-direction:column;align-items:center;justify-content:center;gap:${18 * dpr}px">` +
    svg(icon, { rx: icon * 0.225 }) +
    `<div style="font:700 ${22 * dpr}px/1 system-ui,-apple-system,'Segoe UI',Roboto,sans-serif;letter-spacing:-.015em;color:${BRAND.fg}">Handcrank</div></body></html>`;
}

(async () => {
  const favicon = svg(64, { scale: 0.8, rx: 14, stroke: 2.3 });
  fs.writeFileSync(path.join(SITE, "favicon.svg"), favicon + "\n");

  const browser = await chromium.launch();
  const page = await browser.newPage();
  async function png(markup, w, h, out) {
    await page.setViewportSize({ width: w, height: h });
    await page.setContent(`<html><body style="margin:0;background:transparent">${markup}</body></html>`);
    await page.screenshot({ path: out, omitBackground: true, clip: { x: 0, y: 0, width: w, height: h } });
  }
  const icons = path.join(SITE, "icons");
  await png(svg(512, { rx: 112 }), 512, 512, path.join(icons, "icon-512.png"));
  await png(svg(192, { rx: 42 }), 192, 192, path.join(icons, "icon-192.png"));
  await png(svg(32, { scale: 0.8, rx: 7, stroke: 2.3 }), 32, 32, path.join(icons, "icon-32.png"));
  // Full-bleed: the OS applies its own mask. Keep the mark inside the 80% safe zone.
  await png(svg(512, { scale: 0.5 }), 512, 512, path.join(icons, "maskable-512.png"));
  await png(svg(180, { scale: 0.6 }), 180, 180, path.join(icons, "apple-touch-icon.png"));

  const splashDir = path.join(SITE, "splash");
  fs.mkdirSync(splashDir, { recursive: true });
  for (const [w, h, cw] of SPLASH) {
    const dpr = w / cw;
    await page.setViewportSize({ width: w, height: h });
    await page.setContent(splashHtml(w, h, dpr));
    await page.screenshot({ path: path.join(splashDir, `splash-${w}x${h}.png`) });
  }
  await browser.close();
  console.log("Brand assets written to site/");
})();
