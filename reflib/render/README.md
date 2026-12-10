# Diagram renderers

`render_diagram.mjs <input> <output.png> <width>` renders editable diagram formats to PNG with headless Chromium:

| ext | how |
|---|---|
| `.bpmn` | bpmn-js viewer loaded from `node_modules`, `importXML`, screenshot |
| `.mmd` | mermaid ESM bundle from `node_modules`, `mermaid.render`, screenshot of the SVG |
| `.drawio` | the draw.io *viewer* (`viewer.min.js` from the jgraph/drawio clone in `.cache/repos/drawio`) rendering the XML offline |
| `.excalidraw` / `.excalidrawlib` | the source repo ships a PNG preview per library, so these normally never reach the renderer; fallback draws element bounding boxes |

Setup once: `cd reflib/render && npm install`. The browser path defaults to `/opt/pw-browsers/chromium*/chrome-linux/chrome` or `$CHROMIUM_PATH`.
