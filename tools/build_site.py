"""Build the public website copy of Orbit Hop into docs/ (served by GitHub Pages),
and an upload-ready zip for itch.io into itch/orbit-hop-itch.zip.

index.html at the repo root is the source (it is also published as a Claude artifact,
which adds its own page skeleton). This script wraps it in a full HTML document and adds
the web-app manifest, icons and an offline service worker.
Run: python3 tools/build_site.py   (icons are rendered with Playwright from tools/icon.svg)
"""
import hashlib, json, pathlib, subprocess, zipfile

root = pathlib.Path(__file__).resolve().parent.parent
out = root / "docs"
out.mkdir(exist_ok=True)
src = (root / "index.html").read_text()
# Online leaderboard settings (public by design: Supabase's anon key is meant to ship in web pages).
cfg = root / "tools/leaderboard.json"
if cfg.exists():
    lb = json.loads(cfg.read_text())
    marker = "const LB={url:'',key:''};"
    assert marker in src, "leaderboard marker missing from index.html"
    src = src.replace(marker, "const LB=" + json.dumps({"url": lb["url"].rstrip("/"), "key": lb["key"]}) + ";")
ver = hashlib.sha1(src.encode()).hexdigest()[:8]

head = """<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="description" content="Orbit Hop: a one-thumb arcade game. Fling your comet between cartoon planets, dodge black holes and unlock boosts.">
<meta name="theme-color" content="#140a2e">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="apple-mobile-web-app-title" content="Orbit Hop">
<link rel="manifest" href="manifest.webmanifest">
<link rel="icon" type="image/png" href="icon-192.png">
<link rel="apple-touch-icon" href="apple-touch-icon.png">
"""
tail = """
<script>if('serviceWorker' in navigator)addEventListener('load',()=>navigator.serviceWorker.register('sw.js').catch(()=>{}));</script>
</html>
"""
(out / "index.html").write_text(head + src + tail)

(out / "manifest.webmanifest").write_text(json.dumps({
    "name": "Orbit Hop", "short_name": "Orbit Hop",
    "description": "Fling your comet between cartoon planets.",
    "start_url": "./", "scope": "./", "display": "fullscreen", "orientation": "portrait",
    "background_color": "#140a2e", "theme_color": "#140a2e",
    "icons": [
        {"src": "icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any maskable"},
        {"src": "icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any maskable"},
    ],
}, indent=2))

(out / "sw.js").write_text(f"""const C='orbit-hop-{ver}';
const FILES=['./','index.html','manifest.webmanifest','icon-192.png','icon-512.png','apple-touch-icon.png'];
self.addEventListener('install',e=>{{e.waitUntil(caches.open(C).then(c=>c.addAll(FILES)));self.skipWaiting()}});
self.addEventListener('activate',e=>{{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==C).map(x=>caches.delete(x)))));self.clients.claim()}});
self.addEventListener('fetch',e=>{{
  if(e.request.method!=='GET')return;
  e.respondWith(fetch(e.request).then(r=>{{const cp=r.clone();caches.open(C).then(c=>c.put(e.request,cp));return r}}).catch(()=>caches.match(e.request).then(m=>m||caches.match('./'))));
}});
""")
(out / ".nojekyll").write_text("")

# itch.io build: same game, no service worker or install files (itch hosts it in a frame).
itch = root / "itch"
itch.mkdir(exist_ok=True)
with zipfile.ZipFile(itch / "orbit-hop-itch.zip", "w", zipfile.ZIP_DEFLATED) as z:
    z.writestr("index.html", '<!doctype html>\n<html lang="en">\n<meta charset="utf-8">\n' + src + "\n</html>\n")

js = """
const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage();
const svg=require('fs').readFileSync('%s','utf8');
for(const [n,s] of [['icon-512.png',512],['icon-192.png',192],['apple-touch-icon.png',180]]){await p.setViewportSize({width:s,height:s});await p.setContent('<body style="margin:0">'+svg.replace('<svg ','<svg width="'+s+'" height="'+s+'" ')+'</body>');await p.screenshot({path:'%s/'+n});}
await b.close()})();""" % (root / "tools/icon.svg", out)
subprocess.run(["node", "-e", js], check=True)
print("built docs/ version", ver)
