#!/usr/bin/env python3
"""md_reader: turn one Markdown file into a self-contained, clickable HTML reader.

Usage:
  python3 ~/.claude/scripts/md_reader.py <file.md> [-o out.html] [--title "Title"]

Default output: <file>.html next to the input (use -o for frozen or read-only folders).
Needs pandoc (brew install pandoc). Cross-platform: pathlib + subprocess, no shell.

The page has: an outline sidebar that tracks your position, an overview map of the
top-level sections (click to jump), collapsible sections, search with match count
(Enter = next match), sortable tables, copy buttons on code blocks, a reading
progress bar, light/dark themes, and Mermaid diagrams (```mermaid blocks render
when the browser can load mermaid from a CDN; otherwise they stay as code).
"""
from __future__ import annotations

import argparse
import html
import re
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

CSS = r"""
:root{--bg:#fbfaf7;--fg:#1f2328;--muted:#656d76;--line:#e3e0d8;--card:#fff;--accent:#2f6fde;--mark:#ffe58a;--code:#f3f1ec;--side:#f4f2ed}
@media (prefers-color-scheme:dark){:root{--bg:#16181c;--fg:#e6e6e6;--muted:#9aa4b2;--line:#2c3139;--card:#1d2026;--accent:#7aa7ff;--mark:#6b5a12;--code:#22262d;--side:#1a1d22}}
:root[data-theme=light]{--bg:#fbfaf7;--fg:#1f2328;--muted:#656d76;--line:#e3e0d8;--card:#fff;--accent:#2f6fde;--mark:#ffe58a;--code:#f3f1ec;--side:#f4f2ed}
:root[data-theme=dark]{--bg:#16181c;--fg:#e6e6e6;--muted:#9aa4b2;--line:#2c3139;--card:#1d2026;--accent:#7aa7ff;--mark:#6b5a12;--code:#22262d;--side:#1a1d22}
*{box-sizing:border-box}html{scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.6 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}
#progress{position:fixed;top:0;left:0;height:3px;background:var(--accent);width:0;z-index:20}
#side{position:fixed;top:0;bottom:0;left:0;width:300px;overflow:auto;background:var(--side);border-right:1px solid var(--line);padding:14px 12px 40px;font-size:14px}
#side h2{font-size:13px;text-transform:uppercase;letter-spacing:.06em;color:var(--muted);margin:14px 4px 6px}
#side ul{list-style:none;margin:0;padding-left:12px}#side>nav>ul{padding-left:0}
#side a{display:block;color:var(--fg);text-decoration:none;padding:2px 6px;border-radius:5px;line-height:1.35}
#side a:hover{background:var(--line)}#side a.active{background:var(--accent);color:#fff}
#side .l1>a{font-weight:600}#side .l3>a{color:var(--muted);font-size:13px}
#tools{display:flex;gap:6px;flex-wrap:wrap;margin-bottom:8px}
#tools button,#tools input{font:inherit;font-size:13px;border:1px solid var(--line);background:var(--card);color:var(--fg);border-radius:6px;padding:4px 8px;cursor:pointer}
#q{width:100%;cursor:text}#hits{font-size:12px;color:var(--muted);margin:4px 2px}
main{margin-left:300px;padding:28px 48px 120px;max-width:1100px}
header.meta{color:var(--muted);font-size:13px;border-bottom:1px solid var(--line);padding-bottom:10px;margin-bottom:18px}
header.meta b{color:var(--fg)}
#overview{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:12px;margin:10px 0 28px}
.card{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:12px 14px;cursor:pointer;transition:transform .08s}
.card:hover{transform:translateY(-2px);border-color:var(--accent)}
.card h4{margin:0 0 6px;font-size:15px}.card p{margin:0 0 8px;font-size:13px;color:var(--muted)}
.badge{display:inline-block;font-size:11px;border:1px solid var(--line);border-radius:999px;padding:0 7px;margin:0 4px 2px 0;color:var(--muted)}
h1,h2,h3,h4{line-height:1.25;scroll-margin-top:12px}
h1{font-size:30px;border-bottom:2px solid var(--line);padding-bottom:6px}h2{font-size:23px;border-bottom:1px solid var(--line);padding-bottom:4px;margin-top:34px}
h3{font-size:19px;margin-top:26px}
.toggle{cursor:pointer;user-select:none;color:var(--muted);font-size:.7em;margin-right:6px;display:inline-block;width:1em;transition:transform .1s}
section.collapsed>*:not(h1):not(h2):not(h3):not(h4):not(h5):not(h6){display:none}
section.collapsed>.toggle-host .toggle,section.collapsed>h1 .toggle,section.collapsed>h2 .toggle,section.collapsed>h3 .toggle{transform:rotate(-90deg)}
table{border-collapse:collapse;margin:14px 0;font-size:14px;display:block;overflow-x:auto;max-width:100%}
th,td{border:1px solid var(--line);padding:6px 10px;vertical-align:top;text-align:left}
th{background:var(--code);cursor:pointer;position:sticky;top:0}th:hover{color:var(--accent)}
tbody tr:nth-child(even){background:color-mix(in srgb,var(--code) 45%,transparent)}
pre{background:var(--code);border:1px solid var(--line);border-radius:8px;padding:12px 14px;overflow:auto;position:relative;font-size:13px;line-height:1.45}
code{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;font-size:.92em}
:not(pre)>code{background:var(--code);padding:1px 5px;border-radius:4px}
.copy{position:absolute;top:6px;right:6px;font-size:12px;border:1px solid var(--line);background:var(--card);color:var(--muted);border-radius:5px;padding:1px 7px;cursor:pointer;opacity:.7}
.copy:hover{opacity:1}
blockquote{margin:12px 0;padding:6px 14px;border-left:4px solid var(--accent);background:var(--card);color:var(--fg)}
mark{background:var(--mark);color:inherit;border-radius:2px}mark.cur{outline:2px solid var(--accent)}
.mermaid{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:10px;text-align:center;overflow-x:auto}
a{color:var(--accent)}img{max-width:100%}
@media (max-width:900px){#side{position:static;width:auto;max-height:45vh;border-right:0;border-bottom:1px solid var(--line)}main{margin-left:0;padding:20px}}
"""

JS = r"""
(function(){
const main=document.querySelector('main'), content=document.getElementById('content');
// headings, outline, toggles
const heads=[...content.querySelectorAll('h1,h2,h3')];
const levels=heads.map(h=>+h.tagName[1]); const base=Math.min(...levels, 6);
const nav=document.querySelector('#side nav'); const root=document.createElement('ul'); nav.appendChild(root);
const stack=[{lvl:base-1,ul:root}];
heads.forEach(h=>{
  const own=h.parentElement; if(!h.id){h.id=(own && own.tagName==='SECTION' && own.id)?own.id+'-h':'h-'+heads.indexOf(h);}
  const lvl=+h.tagName[1]; while(stack.length>1 && stack[stack.length-1].lvl>=lvl) stack.pop();
  const li=document.createElement('li'); li.className='l'+(lvl-base+1);
  const a=document.createElement('a'); a.href='#'+h.id; a.textContent=h.textContent; li.appendChild(a);
  stack[stack.length-1].ul.appendChild(li); const ul=document.createElement('ul'); li.appendChild(ul); stack.push({lvl,ul});
  a.addEventListener('click',()=>{let s=h.closest('section'); while(s){s.classList.remove('collapsed'); s=s.parentElement.closest('section');}});
  const sec=h.parentElement; if(sec && sec.tagName==='SECTION'){const t=document.createElement('span'); t.className='toggle'; t.textContent='▾'; t.title='collapse / expand'; h.prepend(t);
    t.addEventListener('click',e=>{e.preventDefault(); sec.classList.toggle('collapsed');});}
});
nav.querySelectorAll('ul:empty').forEach(u=>u.remove());
// active heading tracking
const links=new Map([...nav.querySelectorAll('a')].map(a=>[a.getAttribute('href').slice(1),a]));
const io=new IntersectionObserver(es=>{es.forEach(e=>{if(e.isIntersecting){nav.querySelectorAll('a.active').forEach(x=>x.classList.remove('active')); const a=links.get(e.target.id); if(a){a.classList.add('active'); const sd=document.getElementById('side'); if(getComputedStyle(sd).position==='fixed'){const r=a.getBoundingClientRect(), q=sd.getBoundingClientRect(); if(r.top<q.top+60||r.bottom>q.bottom-20) sd.scrollTop+=r.top-q.top-q.height/3;}}}});},{rootMargin:'0px 0px -75% 0px'});
heads.forEach(h=>io.observe(h));
// overview cards for top-level sections
const MM='pre.mermaid, pre:has(>code.language-mermaid)';
const tops=heads.filter(h=>+h.tagName[1]===(levels.filter(l=>l===base).length===1 && levels.some(l=>l===base+1)?base+1:base));
const ov=document.getElementById('overview');
tops.forEach(h=>{const sec=h.parentElement.tagName==='SECTION'?h.parentElement:null; if(!sec) return;
  const p=sec.querySelector('p'); const words=(sec.innerText||'').split(/\s+/).length;
  const c=document.createElement('div'); c.className='card';
  c.innerHTML='<h4></h4><p></p>'; c.querySelector('h4').textContent=h.textContent.replace('▾','').trim();
  c.querySelector('p').textContent=p?(p.textContent.slice(0,170)+(p.textContent.length>170?'…':'')):'';
  const b=(n,t)=>n?`<span class="badge">${n} ${t}</span>`:'';
  c.insertAdjacentHTML('beforeend',b(sec.querySelectorAll('section').length,'subsections')+b(sec.querySelectorAll('table').length,'tables')+b(sec.querySelectorAll(MM).length,'diagrams')+b(sec.querySelectorAll('pre').length-sec.querySelectorAll(MM).length,'code')+b(words,'words'));
  c.addEventListener('click',()=>{sec.classList.remove('collapsed'); h.scrollIntoView();}); ov.appendChild(c);});
if(!ov.children.length) ov.remove();
// buttons
document.getElementById('expand').onclick=()=>content.querySelectorAll('section').forEach(s=>s.classList.remove('collapsed'));
document.getElementById('collapse').onclick=()=>content.querySelectorAll('section').forEach(s=>s.classList.add('collapsed'));
document.getElementById('theme').onclick=()=>{const r=document.documentElement; r.dataset.theme=(r.dataset.theme==='dark'||(!r.dataset.theme&&matchMedia('(prefers-color-scheme: dark)').matches))?'light':'dark';};
// copy buttons
content.querySelectorAll('pre').forEach(pre=>{const b=document.createElement('button'); b.className='copy'; b.textContent='copy'; b.onclick=()=>{navigator.clipboard.writeText(pre.innerText.replace(/copy$/,'')); b.textContent='copied'; setTimeout(()=>b.textContent='copy',1200);}; pre.appendChild(b);});
// sortable tables
content.querySelectorAll('table').forEach(t=>{const ths=t.querySelectorAll('thead th'); ths.forEach((th,i)=>{let asc=true; th.title='sort'; th.onclick=()=>{const tb=t.tBodies[0]; if(!tb) return; const rows=[...tb.rows];
  const v=r=>(r.cells[i]?r.cells[i].innerText.trim():''); const num=rows.every(r=>v(r)===''||!isNaN(parseFloat(v(r).replace(/[,%]/g,''))));
  rows.sort((a,b)=>{const x=v(a),y=v(b); const c=num?(parseFloat(x.replace(/[,%]/g,''))||0)-(parseFloat(y.replace(/[,%]/g,''))||0):x.localeCompare(y,undefined,{numeric:true}); return asc?c:-c;});
  asc=!asc; rows.forEach(r=>tb.appendChild(r));};});});
// search
const q=document.getElementById('q'), hits=document.getElementById('hits'); let marks=[], cur=-1, timer;
function clear(){marks.forEach(m=>{const t=document.createTextNode(m.textContent); m.replaceWith(t); t.parentNode.normalize();}); marks=[]; cur=-1;}
function search(term){clear(); if(term.length<2){hits.textContent=''; return;}
  const re=new RegExp(term.replace(/[.*+?^${}()|[\]\\]/g,'\\$&'),'gi');
  const walker=document.createTreeWalker(content,NodeFilter.SHOW_TEXT,{acceptNode:n=>n.parentElement.closest('script,style,.copy,.toggle')?NodeFilter.FILTER_REJECT:NodeFilter.FILTER_ACCEPT});
  const nodes=[]; while(walker.nextNode()) nodes.push(walker.currentNode);
  for(const n of nodes){ if(marks.length>800) break; const s=n.nodeValue; let m, last=0, frag=null; re.lastIndex=0;
    while((m=re.exec(s))){ frag=frag||document.createDocumentFragment(); frag.appendChild(document.createTextNode(s.slice(last,m.index))); const mk=document.createElement('mark'); mk.textContent=m[0]; frag.appendChild(mk); marks.push(mk); last=m.index+m[0].length; }
    if(frag){frag.appendChild(document.createTextNode(s.slice(last))); n.replaceWith(frag);} }
  hits.textContent=marks.length+(marks.length>800?'+':'')+' matches · Enter = next'; if(marks.length) next();}
function next(){ if(!marks.length) return; if(cur>=0) marks[cur].classList.remove('cur'); cur=(cur+1)%marks.length; const m=marks[cur]; let s=m.closest('section'); while(s){s.classList.remove('collapsed'); s=s.parentElement.closest('section');} m.classList.add('cur'); m.scrollIntoView({block:'center'});}
q.addEventListener('input',()=>{clearTimeout(timer); timer=setTimeout(()=>search(q.value.trim()),200);});
q.addEventListener('keydown',e=>{if(e.key==='Enter'){e.preventDefault(); next();}});
// progress
addEventListener('scroll',()=>{const h=document.documentElement; document.getElementById('progress').style.width=(100*h.scrollTop/Math.max(1,h.scrollHeight-h.clientHeight))+'%';});
// mermaid
const mm=[...content.querySelectorAll('pre.mermaid, code.language-mermaid')].map(el=>el.tagName==='CODE'?el.parentElement:el);
if(mm.length){ mm.forEach(pre=>{const d=document.createElement('div'); d.className='mermaid'; d.textContent=pre.querySelector('code')?pre.querySelector('code').textContent:pre.textContent; d.dataset.src=d.textContent; pre.replaceWith(d);});
  const s=document.createElement('script'); s.src='https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.min.js';
  s.onload=()=>{mermaid.initialize({startOnLoad:false,theme:matchMedia('(prefers-color-scheme: dark)').matches?'dark':'default',flowchart:{useMaxWidth:false},sequence:{useMaxWidth:false},state:{useMaxWidth:false}}); mermaid.run({querySelector:'.mermaid'});};
  s.onerror=()=>document.querySelectorAll('.mermaid').forEach(d=>{d.style.textAlign='left'; d.style.whiteSpace='pre'; d.style.fontFamily='monospace';});
  document.head.appendChild(s);}
})();
"""


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("src")
    ap.add_argument("-o", "--out")
    ap.add_argument("--title")
    a = ap.parse_args()
    src = Path(a.src).expanduser().resolve()
    if shutil.which("pandoc") is None:
        sys.exit("md_reader: pandoc not found (macOS: brew install pandoc; Linux: apt install pandoc; Windows: winget install pandoc)")
    out = Path(a.out).expanduser().resolve() if a.out else src.with_suffix(".html")
    text = src.read_text(encoding="utf-8")
    body = subprocess.run(["pandoc", "-f", "gfm", "-t", "html5", "--section-divs", "--wrap=none"],
                          input=text, capture_output=True, text=True, check=True).stdout
    m = re.search(r"^#\s+(.+)$", text, re.M) or re.search(r"^#{2,6}\s+(.+)$", text, re.M)
    title = a.title or (re.sub(r"[*_`]+", "", m.group(1)).strip() if m else src.stem)
    words = len(re.findall(r"\w+", text))
    meta = (f"<b>{html.escape(src.name)}</b> · {words:,} words · about {max(1, round(words / 230))} min read · "
            f"source <code>{html.escape(str(src))}</code> · built {datetime.now():%Y-%m-%d %H:%M}")
    page = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title><style>{CSS}</style></head>
<body><div id="progress"></div>
<aside id="side"><div id="tools"><input id="q" type="search" placeholder="Search… (Enter = next)">
<button id="expand">Expand all</button><button id="collapse">Collapse</button><button id="theme">Theme</button></div>
<div id="hits"></div><h2>Outline</h2><nav></nav></aside>
<main><header class="meta">{meta}</header><div id="overview"></div><article id="content">
{body}
</article></main><script>{JS}</script></body></html>"""
    out.write_text(page, encoding="utf-8")
    print(out)


if __name__ == "__main__":
    main()
