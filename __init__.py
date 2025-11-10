
import os
from pathlib import Path
from typing import List, Optional

from aiohttp import web

try:
    from server import PromptServer
except Exception:
    from comfy.server import PromptServer  # type: ignore

from folder_paths import get_folder_paths

ALLOWED_EXTS = {".safetensors", ".pt", ".ckpt", ".bin", ".gguf"}

_cached_index = {"items": [], "mtime": 0.0}

def _collect_lora_dirs() -> List[Path]:
    try:
        paths = get_folder_paths("loras")
    except Exception:
        paths = []
    out = []
    for p in paths:
        if p and os.path.isdir(p):
            out.append(Path(p).resolve())
    return out

def _is_allowed_file(p: Path) -> bool:
    return p.is_file() and p.suffix.lower() in ALLOWED_EXTS

def _index_items(refresh: bool = False):
    import time
    global _cached_index
    now = time.time()
    if (not _cached_index["items"]) or refresh or (now - _cached_index["mtime"] > 30):
        items = []
        for base in _collect_lora_dirs():
            for root, dirs, files in os.walk(base):
                for name in files:
                    fp = Path(root) / name
                    if _is_allowed_file(fp):
                        rel = str(fp.relative_to(base))
                        items.append({
                            "name": name,
                            "rel": rel.replace("\\\\", "/"),
                            "base": str(base),
                            "size": fp.stat().st_size,
                            "mtime": int(fp.stat().st_mtime),
                        })
        _cached_index = {"items": items, "mtime": now}
    return _cached_index["items"]

def _safe_find_by_name(name: str) -> Optional[Path]:
    if "/" in name or "\\" in name:
        return None
    for base in _collect_lora_dirs():
        for root, _, files in os.walk(base):
            for fname in files:
                if fname == name:
                    candidate = Path(root) / fname
                    try:
                        candidate_resolved = candidate.resolve()
                        candidate_resolved.relative_to(base)
                    except Exception:
                        continue
                    if _is_allowed_file(candidate_resolved):
                        return candidate_resolved
    return None

async def handle_ui(request: web.Request):
    html = '''
<!doctype html>
<meta charset="utf-8">
<title>LoRA Exporter</title>
<style>
body{font-family:system-ui,Segoe UI,Roboto,Helvetica,Arial,sans-serif;margin:24px;line-height:1.45;}
h1{margin:0 0 12px 0;font-size:20px}
#search{padding:8px;width:360px;max-width:90%}
table{border-collapse:collapse;width:100%;margin-top:12px}
th,td{padding:8px;border-bottom:1px solid #eee;text-align:left;font-size:14px}
small{color:#666}
button{padding:6px 10px;border:1px solid #bbb;background:#fafafa;border-radius:6px;cursor:pointer}
button:hover{background:#f0f0f0}
.footer{margin-top:16px;font-size:12px;color:#666}
</style>
<h1>ComfyUI LoRA Exporter</h1>
<input id="search" placeholder="Search by filename (supports lowercase contains)..."/>
<span id="count"></span>
<table id="tbl"><thead><tr><th>Filename</th><th>Size</th><th>Modified</th><th>Action</th></tr></thead><tbody></tbody></table>
<div class="footer">Open this page at <code>/loradl/ui</code>. Only files in LoRA folders are visible.</div>
<script>
function fmtSize(bytes){
  const u=['B','KB','MB','GB','TB']; let i=0, n=bytes;
  while(n>=1024 && i<u.length-1){n/=1024;i++} return n.toFixed(1)+' '+u[i]
}
function fmtDate(ts){return new Date(ts*1000).toLocaleString()}
async function load(){
  const res = await fetch('/loradl/list');
  const data = await res.json();
  window._items = data.items || [];
  render();
}
function render(){
  const q = (document.getElementById('search').value||'').trim().toLowerCase();
  const body = document.querySelector('#tbl tbody');
  body.innerHTML='';
  let shown=0;
  (window._items||[]).forEach(it=>{
    if(q && !it.name.toLowerCase().includes(q)) return;
    const tr = document.createElement('tr');
    tr.innerHTML = '<td><strong>'+it.name+'</strong><br><small>'+it.rel+'</small></td>' +
      '<td>'+fmtSize(it.size)+'</td>' +
      '<td>'+fmtDate(it.mtime)+'</td>' +
      '<td><a href="/loradl/get?name='+encodeURIComponent(it.name)+'"><button>Download</button></a></td>';
    body.appendChild(tr); shown++;
  });
  document.getElementById('count').textContent = 'Showing '+shown+' of '+((window._items||[]).length);
}
document.getElementById('search').addEventListener('input', render);
load();
</script>
'''
    return web.Response(text=html, content_type="text/html")

async def handle_list(request: web.Request):
    items = _index_items(refresh=bool(request.query.get("refresh")))
    return web.json_response({"items": items})

async def handle_get(request: web.Request):
    name = request.query.get("name", "")
    if not name:
        return web.Response(status=400, text="Missing ?name=")
    p = _safe_find_by_name(name)
    if not p:
        return web.Response(status=404, text="File not found or not allowed.")
    return web.FileResponse(path=str(p), headers={
        "Content-Disposition": f'attachment; filename="{p.name}"'
    })

def setup_routes():
    app = PromptServer.instance.app
    app.router.add_get("/loradl/ui", handle_ui)
    app.router.add_get("/loradl/list", handle_list)
    app.router.add_get("/loradl/get", handle_get)

setup_routes()
