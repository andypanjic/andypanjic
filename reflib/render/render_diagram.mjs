// Usage: node render_diagram.mjs <input> <output.png> [width]
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { chromium } from "playwright-core";

const [,, input, output, widthArg] = process.argv;
const width = parseInt(widthArg || "800", 10);
const here = path.dirname(fileURLToPath(import.meta.url));
const nm = path.join(here, "node_modules");
const ext = path.extname(input).toLowerCase();
const xml = fs.readFileSync(input, "utf8");

function chromePath() {
  if (process.env.CHROMIUM_PATH) return process.env.CHROMIUM_PATH;
  const base = "/opt/pw-browsers";
  if (fs.existsSync(base)) {
    for (const d of fs.readdirSync(base)) {
      if (d.startsWith("chromium-")) {
        const p = [path.join(base, d, "chrome-linux64", "chrome"), path.join(base, d, "chrome-linux", "chrome")].find(fs.existsSync);
        if (p) return p;
      }
    }
  }
  return undefined;
}

const esc = (s) => s.replace(/<\/script/g, "<\\/script");

let html;
if (ext === ".bpmn") {
  const js = fs.readFileSync(path.join(nm, "bpmn-js/dist/bpmn-viewer.production.min.js"), "utf8");
  const css = fs.readFileSync(path.join(nm, "bpmn-js/dist/assets/bpmn-js.css"), "utf8");
  html = `<!doctype html><html><head><style>${css} body{margin:0;background:#fff} #c{width:${width}px;height:${width}px}</style></head>
  <body><div id="c"></div><script>${esc(js)}</script><script>
  window.__done = (async () => { const v = new BpmnJS({ container: '#c' });
    await v.importXML(${JSON.stringify(xml)}); v.get('canvas').zoom('fit-viewport'); return true; })();
  </script></body></html>`;
} else if (ext === ".mmd") {
  const js = fs.readFileSync(path.join(nm, "mermaid/dist/mermaid.min.js"), "utf8");
  html = `<!doctype html><html><head><style>body{margin:0;background:#fff} #c{display:inline-block;padding:8px}</style></head>
  <body><div id="c"></div><script>${esc(js)}</script><script>
  window.__done = (async () => { mermaid.initialize({ startOnLoad:false, theme:'neutral' });
    const { svg } = await mermaid.render('g', ${JSON.stringify(xml)}); document.getElementById('c').innerHTML = svg; return true; })();
  </script></body></html>`;
} else if (ext === ".drawio" || ext === ".xml") {
  const viewer = path.join(here, "..", "..", ".cache", "repos", "drawio", "src", "main", "webapp", "js", "viewer.min.js");
  if (!fs.existsSync(viewer)) { console.error("drawio viewer.min.js not found; clone jgraph/drawio into .cache/repos/drawio"); process.exit(2); }
  const js = fs.readFileSync(viewer, "utf8");
  const cfg = { highlight: "#0000ff", nav: false, resize: true, toolbar: null, xml };
  html = `<!doctype html><html><head><style>body{margin:0;background:#fff}</style></head><body>
  <div id="c" class="mxgraph" style="max-width:100%;" data-mxgraph='${esc(JSON.stringify(cfg)).replace(/'/g, "&#39;")}'></div>
  <script>window.mxBasePath='file://${path.dirname(viewer)}/';</script><script>${esc(js)}</script>
  <script>window.__done = new Promise(r => setTimeout(() => r(true), 1500));</script></body></html>`;
} else if (ext === ".excalidraw" || ext === ".excalidrawlib") {
  const data = JSON.parse(xml);
  const els = data.elements || (data.libraryItems || data.library || []).flatMap(li => li.elements || li);
  const rects = els.filter(e => !e.isDeleted && e.width != null).map(e => `<rect x="${e.x}" y="${e.y}" width="${e.width}" height="${e.height}" fill="${e.backgroundColor === 'transparent' ? 'none' : (e.backgroundColor || 'none')}" stroke="${e.strokeColor || '#1e1e1e'}" stroke-width="1.5" rx="${e.roundness ? 8 : 0}"/>`).join("");
  const xs = els.map(e => e.x), ys = els.map(e => e.y), xe = els.map(e => e.x + (e.width || 0)), ye = els.map(e => e.y + (e.height || 0));
  const vb = `${Math.min(...xs) - 20} ${Math.min(...ys) - 20} ${Math.max(...xe) - Math.min(...xs) + 40} ${Math.max(...ye) - Math.min(...ys) + 40}`;
  html = `<!doctype html><html><body style="margin:0;background:#fff"><div id="c" style="display:inline-block"><svg xmlns="http://www.w3.org/2000/svg" width="${width}" viewBox="${vb}">${rects}</svg></div><script>window.__done=Promise.resolve(true)</script></body></html>`;
} else {
  console.error("unsupported extension " + ext); process.exit(2);
}

const browser = await chromium.launch({ executablePath: chromePath(), args: ["--no-sandbox"] });
try {
  const page = await browser.newPage({ viewport: { width, height: width }, deviceScaleFactor: 1 });
  page.on("pageerror", e => console.error("pageerror:", e.message));
  await page.setContent(html, { waitUntil: "load" });
  await page.evaluate(() => window.__done);
  await page.waitForTimeout(300);
  const el = await page.$("#c");
  await (el || page).screenshot({ path: output });
} finally { await browser.close(); }
