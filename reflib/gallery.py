"""Self-contained index.html: thumbnail grid with facet filters. Data is embedded inline."""
from __future__ import annotations
import html
import json
from dataclasses import asdict
from pathlib import Path

TEMPLATE = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>Design reference library</title>
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>
:root{--bg:#f6f7f9;--fg:#1d2230;--mut:#6b7280;--card:#fff;--line:#e3e6ea;--acc:#2456d6}
*{box-sizing:border-box}body{margin:0;font:14px/1.4 system-ui,-apple-system,Segoe UI,Roboto,sans-serif;background:var(--bg);color:var(--fg)}
header{position:sticky;top:0;z-index:5;background:#fff;border-bottom:1px solid var(--line);padding:10px 16px;display:flex;flex-wrap:wrap;gap:10px;align-items:center}
header h1{font-size:16px;margin:0 12px 0 0}#q{padding:6px 10px;border:1px solid var(--line);border-radius:6px;min-width:220px}
#count{color:var(--mut);margin-left:auto}#clear{border:1px solid var(--line);background:#fff;border-radius:6px;padding:5px 10px;cursor:pointer}
main{display:grid;grid-template-columns:240px 1fr;gap:0}
aside{border-right:1px solid var(--line);padding:12px;height:calc(100vh - 52px);overflow:auto;position:sticky;top:52px;background:#fff}
aside h3{font-size:11px;text-transform:uppercase;letter-spacing:.06em;color:var(--mut);margin:14px 0 6px}aside h3:first-child{margin-top:0}
.chip{display:inline-flex;align-items:center;gap:4px;margin:2px 3px 2px 0;padding:3px 8px;border:1px solid var(--line);border-radius:999px;background:#fff;cursor:pointer;font-size:12px}
.chip.on{background:var(--acc);color:#fff;border-color:var(--acc)}.chip small{color:inherit;opacity:.7}
#grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:12px;padding:14px}
.card{background:var(--card);border:1px solid var(--line);border-radius:8px;overflow:hidden;display:flex;flex-direction:column}
.card a.th{display:block;aspect-ratio:1/1;background:#fff url('data:image/svg+xml;utf8,<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20"><rect width="10" height="10" fill="%23f0f1f3"/><rect x="10" y="10" width="10" height="10" fill="%23f0f1f3"/></svg>')}
.card img{width:100%;height:100%;object-fit:contain;display:block}
.card .b{padding:8px 9px;font-size:12px;display:flex;flex-direction:column;gap:3px}
.card .t{font-weight:600;line-height:1.25;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.card .m{color:var(--mut);font-size:11px}.card .l{display:flex;gap:8px;font-size:11px}.card .l a{color:var(--acc);text-decoration:none}
.card .l a:hover{text-decoration:underline}.tag{display:inline-block;background:#eef1f6;border-radius:4px;padding:0 5px;margin-right:3px;font-size:10px;color:#3b4252}
.nothumb{display:flex;align-items:center;justify-content:center;height:100%;color:var(--mut);font-size:12px}
dialog{border:none;border-radius:10px;max-width:720px;width:92vw;padding:0;box-shadow:0 20px 60px rgba(0,0,0,.3)}dialog::backdrop{background:rgba(0,0,0,.45)}
dialog img{max-width:100%;max-height:60vh;display:block;margin:0 auto;background:#fff}dialog .p{padding:16px}dialog dl{display:grid;grid-template-columns:110px 1fr;gap:4px 10px;font-size:13px}
dialog dt{color:var(--mut)}dialog .acts{display:flex;gap:10px;margin-top:12px}dialog .acts a{background:var(--acc);color:#fff;padding:7px 12px;border-radius:6px;text-decoration:none;font-size:13px}
dialog .acts a.sec{background:#eef1f6;color:var(--fg)}
@media (max-width:760px){main{grid-template-columns:1fr}aside{position:static;height:auto;border-right:0;border-bottom:1px solid var(--line)}}
</style></head><body>
<header><h1>Design reference library</h1><input id="q" placeholder="search title, notes, author…"><button id="clear">Clear filters</button><span id="count"></span></header>
<main><aside id="facets"></aside><section id="grid"></section></main>
<dialog id="dlg"></dialog>
<script id="data" type="application/json">__DATA__</script>
<script>
const items=JSON.parse(document.getElementById('data').textContent);
const FACETS=[['domain','Domain'],['subtype','Subtype'],['pattern','Pattern'],['scale','Scale'],['applies_to','Applies to'],['license','License'],['format','Format'],['source_name','Source']];
const state={q:''};FACETS.forEach(([k])=>state[k]=new Set());
const vals=it=>k=>k==='applies_to'?(it.applies_to?it.applies_to.split(';'):[]):[it[k]];
function match(it){if(state.q){const h=(it.title+' '+it.notes+' '+it.author+' '+it.subtype).toLowerCase();if(!h.includes(state.q))return false}
 for(const [k] of FACETS){const s=state[k];if(s.size&&!vals(it)(k).some(v=>s.has(v)))return false}return true}
function esc(s){return String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))}
function render(){const vis=items.filter(match);document.getElementById('count').textContent=vis.length+' / '+items.length+' items';
 const g=document.getElementById('grid');g.innerHTML=vis.map((it,i)=>{const file=it.path||it.file_url;const th=it.thumb?`<img loading="lazy" src="${esc(it.thumb)}" alt="">`:`<div class="nothumb">no preview</div>`;
  return `<div class="card" data-id="${esc(it.id)}"><a class="th" href="${esc(file)}" target="_blank" rel="noopener" title="Open original file">${th}</a>
  <div class="b"><div class="t">${esc(it.title)}</div><div class="m">${esc(it.domain)} · ${esc(it.subtype)} · ${esc(it.pattern)} · ${esc(it.scale)}</div>
  <div>${(it.applies_to||'').split(';').filter(Boolean).map(t=>`<span class="tag">${esc(t)}</span>`).join('')}</div>
  <div class="l"><a href="${esc(it.source_url)}" target="_blank" rel="noopener">source ↗</a><a href="#" class="info">details</a><span class="m" style="margin-left:auto">${esc(it.license)}</span></div></div></div>`}).join('');
 renderFacets(vis)}
function renderFacets(vis){const a=document.getElementById('facets');a.innerHTML=FACETS.map(([k,label])=>{const counts={};items.forEach(it=>vals(it)(k).forEach(v=>{if(v)counts[v]=counts[v]||{all:0,vis:0}}));
  items.forEach(it=>vals(it)(k).forEach(v=>{if(v)counts[v].all++}));vis.forEach(it=>vals(it)(k).forEach(v=>{if(v)counts[v].vis++}));
  const keys=Object.keys(counts).sort((x,y)=>counts[y].all-counts[x].all||x.localeCompare(y));
  return `<h3>${label}</h3>`+keys.map(v=>`<span class="chip ${state[k].has(v)?'on':''}" data-k="${esc(k)}" data-v="${esc(v)}">${esc(v)} <small>${counts[v].vis}</small></span>`).join('')}).join('')}
document.getElementById('facets').addEventListener('click',e=>{const c=e.target.closest('.chip');if(!c)return;const s=state[c.dataset.k];s.has(c.dataset.v)?s.delete(c.dataset.v):s.add(c.dataset.v);render()});
document.getElementById('q').addEventListener('input',e=>{state.q=e.target.value.trim().toLowerCase();render()});
document.getElementById('clear').addEventListener('click',()=>{state.q='';document.getElementById('q').value='';FACETS.forEach(([k])=>state[k].clear());render()});
document.getElementById('grid').addEventListener('click',e=>{const a=e.target.closest('a.info');if(!a)return;e.preventDefault();const it=items.find(x=>x.id===a.closest('.card').dataset.id);
 const d=document.getElementById('dlg');const file=it.path||it.file_url;
 d.innerHTML=`${it.thumb?`<img src="${esc(it.thumb)}" alt="">`:''}<div class="p"><h2 style="margin:0 0 8px;font-size:16px">${esc(it.title)}</h2>
 <dl><dt>Why</dt><dd>${esc(it.notes)}</dd><dt>Domain</dt><dd>${esc(it.domain)} / ${esc(it.subtype)}</dd><dt>Pattern / scale</dt><dd>${esc(it.pattern)} · ${esc(it.scale)}</dd>
 <dt>Applies to</dt><dd>${esc((it.applies_to||'').replace(/;/g,', '))}</dd><dt>Author</dt><dd>${esc(it.author)}</dd><dt>License</dt><dd><a href="${esc(it.license_url)}" target="_blank" rel="noopener">${esc(it.license)}</a></dd>
 <dt>Attribution</dt><dd>${esc(it.attribution_text)}</dd><dt>Format</dt><dd>${esc(it.format)} · ${it.link_only?'link only (large or web-only)':(it.file_size/1024).toFixed(0)+' KB'}</dd><dt>Retrieved</dt><dd>${esc(it.retrieved_at)}</dd></dl>
 <div class="acts"><a href="${esc(file)}" target="_blank" rel="noopener">Open file</a><a class="sec" href="${esc(it.source_url)}" target="_blank" rel="noopener">Source page</a><a class="sec" href="#" onclick="document.getElementById('dlg').close();return false">Close</a></div></div>`;d.showModal()});
render();
</script></body></html>
"""


def build_gallery(items, out_dir: Path) -> Path:
    rows = [asdict(i) for i in items]
    data = json.dumps(rows, ensure_ascii=False).replace("</", "<\\/")
    p = out_dir / "index.html"
    p.write_text(TEMPLATE.replace("__DATA__", data), encoding="utf-8")
    return p
