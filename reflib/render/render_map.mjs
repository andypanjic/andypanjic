// Usage: node render_map.mjs <style.json> <out.png>  — renders a MapLibre style at a fixed city view with headless Chromium.
import fs from "node:fs"; import path from "node:path"; import { fileURLToPath } from "node:url"; import { chromium } from "playwright-core";
const [,, stylePath, out] = process.argv; const here = path.dirname(fileURLToPath(import.meta.url));
const nm = path.join(here, "node_modules", "maplibre-gl", "dist");
const js = fs.readFileSync(path.join(nm, "maplibre-gl.js"), "utf8"), css = fs.readFileSync(path.join(nm, "maplibre-gl.css"), "utf8");
const style = fs.readFileSync(stylePath, "utf8");
const html = `<!doctype html><html><head><style>${css} body{margin:0} #m{width:800px;height:800px}</style></head><body><div id="m"></div>
<script>${js.replace(/<\/script/g, "<\\/script")}</script><script>
const map = new maplibregl.Map({container:'m', style: ${style}, center:[-122.41,37.78], zoom: 12.5, attributionControl:false, interactive:false, fadeDuration:0});
window.__done = new Promise(r => { map.once('idle', () => r(true)); setTimeout(() => r(false), 25000); });
</script></body></html>`;
function chromePath(){ if (process.env.CHROMIUM_PATH) return process.env.CHROMIUM_PATH; const base="/opt/pw-browsers"; if (fs.existsSync(base)) for (const d of fs.readdirSync(base)) if (d.startsWith("chromium-")) { const p=[path.join(base,d,"chrome-linux64","chrome"),path.join(base,d,"chrome-linux","chrome")].find(fs.existsSync); if (p) return p; } }
const browser = await chromium.launch({ executablePath: chromePath(), args: ["--no-sandbox", "--use-gl=swiftshader", "--enable-webgl", "--ignore-gpu-blocklist"] });
try { const page = await browser.newPage({ viewport: { width: 800, height: 800 } }); page.on("pageerror", e => console.error("pageerror:", e.message));
  await page.setContent(html, { waitUntil: "load" }); const ok = await page.evaluate(() => window.__done); if (!ok) console.error("map did not reach idle; screenshot may be partial");
  await page.screenshot({ path: out }); } finally { await browser.close(); }
