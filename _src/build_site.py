"""Builds the static pages of games.codingcush.com into ../games-site.
Usage: python3 build_site.py     (edit GAMES below to add a game, then run again)"""
import json
import re
from datetime import date
from pathlib import Path

SITE = "https://games.codingcush.com"
OUT = Path(__file__).resolve().parent.parent
TODAY = date.today().isoformat()

CSS = """
.notice{display:block;position:relative;z-index:3;text-align:center;padding:10px 16px;font:600 14px/1.4 system-ui,sans-serif;color:#06131f;text-decoration:none}
.notice-info{background:#6fd8ff}.notice-good{background:#7ef0b0}.notice-warn{background:#ffcf5a}
a.notice:hover{text-decoration:underline}
:root{--bg:#070b1a;--panel:rgba(14,21,48,.82);--line:#26335f;--text:#eef2ff;--muted:#b4bfdf;--accent:#6fd8ff;--gold:#ffd166;--radius:18px}
*{box-sizing:border-box}
#sky{position:fixed;inset:0;width:100%;height:100%;z-index:-1;pointer-events:none;opacity:0;transition:opacity 1.2s}
html{scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--text);font:17px/1.65 system-ui,-apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;-webkit-font-smoothing:antialiased;
 background-image:radial-gradient(900px 500px at 85% -10%,rgba(95,212,255,.15),transparent 60%),radial-gradient(700px 500px at -10% 30%,rgba(140,90,255,.13),transparent 60%);background-repeat:no-repeat}
a{color:var(--accent)}
img{max-width:100%;height:auto;display:block}
.skip{position:absolute;left:-999px}.skip:focus{left:12px;top:12px;background:#fff;color:#000;padding:8px 12px;border-radius:8px;z-index:9}
:focus-visible{outline:3px solid var(--gold);outline-offset:3px;border-radius:6px}
.wrap{max-width:1120px;margin:0 auto;padding:0 22px}
header.top{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:18px 0}
.brand{font-weight:800;font-size:19px;letter-spacing:.06em;text-decoration:none;color:var(--text)}
.brand span{color:var(--accent)}
nav a{color:var(--muted);text-decoration:none;margin-left:20px;font-weight:600;font-size:15px;padding:8px 0;display:inline-block}
nav a:hover{color:var(--text)}
h1,h2,h3{line-height:1.15;margin:0;letter-spacing:.01em;text-shadow:0 2px 18px rgba(4,8,24,.9)}
.lead,.prose p,.crumbs{text-shadow:0 1px 10px rgba(4,8,24,.95)}
h1{font-size:clamp(34px,5.6vw,60px);font-weight:800}
h2{font-size:clamp(24px,3vw,30px);margin-bottom:16px}
h3{font-size:20px}
.hero{display:grid;grid-template-columns:1.05fr 1fr;gap:36px;align-items:center;padding:26px 0 48px}
.tag{display:inline-block;font-size:13px;font-weight:700;letter-spacing:.12em;text-transform:uppercase;color:var(--accent);border:1px solid var(--line);border-radius:99px;padding:5px 12px;margin-bottom:14px}
.lead{color:var(--muted);font-size:19px;max-width:48ch;margin:14px 0 24px}
.btn{display:inline-flex;align-items:center;gap:10px;background:linear-gradient(180deg,#8fe4ff,#45b4ee);color:#04121f;font-weight:800;text-decoration:none;padding:15px 28px;border-radius:14px;box-shadow:0 10px 30px rgba(63,180,240,.3);transition:transform .15s}
.btn:hover{transform:translateY(-2px)}
.btn.ghost{background:none;color:var(--text);border:1px solid var(--line);box-shadow:none;margin-left:10px}
.shot{position:relative;border-radius:var(--radius);overflow:hidden;border:1px solid var(--line);box-shadow:0 30px 80px rgba(0,0,0,.5);display:block;aspect-ratio:1366/768;background:#050816}
.shot .badge{position:absolute;right:14px;bottom:14px;background:rgba(7,11,26,.85);border:1px solid var(--line);padding:8px 14px;border-radius:10px;font-weight:800;font-size:14px;letter-spacing:.1em;color:var(--text)}
section{padding:22px 0 40px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:22px}
.card{background:var(--panel);border:1px solid var(--line);border-radius:var(--radius);overflow:hidden;text-decoration:none;color:var(--text);display:flex;flex-direction:column;transition:transform .18s,border-color .18s}
a.card:hover{transform:translateY(-4px);border-color:var(--accent)}
.card .body{padding:16px 18px 20px}
.card p{color:var(--muted);margin:6px 0 12px;font-size:15.5px}
.chips{display:flex;flex-wrap:wrap;gap:6px;padding:0;margin:0;list-style:none}
.chips li{font-size:13px;color:var(--muted);border:1px solid var(--line);border-radius:99px;padding:3px 10px}
.card.soon{align-items:center;justify-content:center;text-align:center;min-height:280px;border-style:dashed;color:var(--muted);padding:24px}
.cols{display:grid;grid-template-columns:1fr 1fr;gap:22px}
.panel{background:var(--panel);border:1px solid var(--line);border-radius:var(--radius);padding:22px}
.panel h3{margin-bottom:12px}
.board{list-style:none;margin:0;padding:0;min-height:200px}
.board li{display:flex;gap:12px;padding:9px 0;border-bottom:1px solid var(--line)}
.board li:last-child{border:0}
.board .place{width:26px;color:var(--muted);font-weight:700}
.board li:first-child .place,.board li:first-child .score{color:var(--gold)}
.board .name{flex:1}
.board .score{font-variant-numeric:tabular-nums;font-weight:700}
.steps{margin:0;padding-left:22px;color:var(--muted)}
.steps li{margin-bottom:8px}
.steps b,.prose b{color:var(--text)}
.prose{max-width:72ch}
.prose p,.prose li{color:var(--muted)}
.prose p{margin:0 0 14px}
table{width:100%;border-collapse:collapse;font-size:15.5px}
caption{text-align:left;color:var(--muted);padding-bottom:8px}
th,td{text-align:left;padding:10px 12px;border-bottom:1px solid var(--line)}
th{color:var(--muted);font-weight:700;font-size:13px;letter-spacing:.06em;text-transform:uppercase}
.scroll{overflow-x:auto}
kbd{background:#182247;border:1px solid var(--line);border-bottom-width:3px;border-radius:7px;padding:1px 8px;font:600 14px ui-monospace,Menlo,Consolas,monospace;color:var(--text)}
.shots{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,250px));gap:16px}
.shots img{border-radius:14px;border:1px solid var(--line);width:100%}
details{background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:4px 18px;margin-bottom:10px}
summary{cursor:pointer;font-weight:700;padding:12px 0;font-size:17px}
details p{color:var(--muted);margin:0 0 14px}
.crumbs{color:var(--muted);font-size:14px;padding:4px 0 0}
.crumbs a{color:var(--muted)}
.note{border-left:3px solid var(--gold);padding:6px 14px;color:var(--muted);margin:0 0 18px}
footer{border-top:1px solid var(--line);color:var(--muted);padding:22px 0 40px;font-size:14.5px;display:flex;justify-content:space-between;flex-wrap:wrap;gap:10px}
footer a{color:var(--muted)}
/* Downloads box on a game page */
.dl{position:relative;margin:0 0 46px;padding:30px 30px 26px;border-radius:24px;background:linear-gradient(160deg,rgba(24,38,84,.92),rgba(10,15,36,.92));border:1px solid transparent;background-clip:padding-box;box-shadow:0 20px 60px rgba(3,6,20,.55)}
.dl::before{content:"";position:absolute;inset:-1px;z-index:-1;border-radius:25px;background:linear-gradient(135deg,rgba(111,216,255,.75),rgba(140,90,255,.45) 45%,rgba(255,209,102,.6))}
.dl-head{display:flex;flex-wrap:wrap;align-items:flex-end;justify-content:space-between;gap:10px 24px;margin-bottom:22px}
.dl-head h2{margin:6px 0 0}
.dl-head p{margin:0;color:var(--muted);max-width:520px}
.dl-grid{display:grid;grid-template-columns:1fr 1fr;gap:18px}
.dl-card{display:flex;flex-direction:column;gap:12px;padding:22px;border-radius:18px;background:rgba(7,11,26,.62);border:1px solid var(--line);transition:border-color .2s,transform .2s}
.dl-card:hover{border-color:rgba(111,216,255,.6);transform:translateY(-2px)}
.dl-top{display:flex;align-items:center;gap:14px}
.dl-icon{flex:none;width:52px;height:52px;border-radius:14px;display:grid;place-items:center;background:linear-gradient(180deg,rgba(111,216,255,.22),rgba(111,216,255,.06));border:1px solid rgba(111,216,255,.35);color:var(--accent)}
.dl-top h3{margin:0;font-size:22px}
.dl-top small{display:block;color:var(--muted);font-size:14px;margin-top:2px}
.dl-meta{display:flex;flex-wrap:wrap;gap:8px;margin:0;padding:0;list-style:none}
.dl-meta li{font-size:13px;font-weight:600;color:var(--muted);border:1px solid var(--line);border-radius:99px;padding:4px 10px}
.dl-card .btn{justify-content:center;margin:4px 0 0}
.dl-card details{color:var(--muted);font-size:14.5px}
.dl-card summary{cursor:pointer;color:var(--text);font-weight:600}
.dl-card details ol{margin:8px 0 0;padding-left:20px}
.dl-card details li{margin-bottom:4px}
.dl-perks{display:flex;flex-wrap:wrap;gap:10px 26px;margin:22px 0 0;padding:16px 0 0;border-top:1px solid var(--line);list-style:none;color:var(--muted);font-size:15px}
.dl-perks li::before{content:"✓";color:#7ef0b0;font-weight:800;margin-right:8px}
@media (max-width:820px){.dl{padding:22px 18px}.dl-grid{grid-template-columns:1fr}.dl-card .btn{padding:14px 16px;font-size:16px}}
/* Devbhoomi Drive page */
.dl-grid.three{grid-template-columns:repeat(3,1fr)}
.dl-grid.three .dl-card .btn{margin-top:auto}
.dl-card.mine{border-color:rgba(255,209,102,.7)}
@media (max-width:1000px){.dl-grid.three{grid-template-columns:1fr}}
.facts{display:grid;grid-template-columns:repeat(6,1fr);gap:12px;list-style:none;margin:0 0 40px;padding:0}
.facts li{background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:12px 14px;text-align:center}
.facts b{display:block;font-size:24px;color:var(--gold);line-height:1.2}
.facts span{font-size:13.5px;color:var(--muted)}
@media (max-width:820px){.facts{grid-template-columns:repeat(3,1fr)}.facts b{font-size:18px;white-space:nowrap}.facts span{font-size:12.5px}.facts li{padding:10px 6px}}
.feats{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(320px,100%),1fr));gap:18px}
.feat{background:var(--panel);border:1px solid var(--line);border-radius:var(--radius);padding:18px 20px}
.feat h3{font-size:18.5px;margin-bottom:8px;color:var(--text)}
.feat p{margin:0;color:var(--muted);font-size:15.5px}
.gallery{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(340px,100%),1fr));gap:16px}
.gallery figure{margin:0}
.gallery img{border-radius:14px;border:1px solid var(--line);width:100%;aspect-ratio:16/9;object-fit:cover}
.gallery figcaption{color:var(--muted);font-size:14px;margin-top:6px}
@media (max-width:820px){.hero,.cols{grid-template-columns:1fr}.hero{padding-top:8px}nav a{margin-left:14px}.btn.ghost{margin:10px 0 0}}
@media (prefers-reduced-motion:reduce){*{transition:none!important;scroll-behavior:auto}}
"""

BOARD_JS = """
(async function(){const b=document.getElementById("board");if(!b)return;
const one=(t)=>{b.textContent="";const li=document.createElement("li"),s=document.createElement("span");s.className="name";s.textContent=t;li.append(s);b.append(li)};
try{const r=await fetch("/api/index.php?action=scores&game=%s&level=1&limit=8");const rows=(await r.json()).scores||[];
if(!rows.length){one("No scores yet. Be the first!");return}
b.textContent="";rows.forEach((x,i)=>{const li=document.createElement("li");[["place",i+1],["name",x.name],["score",Number(x.score).toLocaleString("en")]].forEach(([c,t])=>{const s=document.createElement("span");s.className=c;s.textContent=t;li.append(s)});b.append(li)})}
catch(e){one("The leaderboard is unavailable right now.")}})();
"""


SKY_JS = r"""
(function(){
var c=document.getElementById("sky");if(!c||!c.getContext)return;
var still=matchMedia("(prefers-reduced-motion: reduce)").matches,x=c.getContext("2d"),W,H,D,stars=[],gal,gs,left=0,clouds=0,t=0,mx=0,my=0,px=0,py=0,cx=-999,cy=-999,run=true;
function rnd(a,b){return a+Math.random()*(b-a)}
function galaxy(){ // drawn once into its own canvas, then only rotated: cheap on every frame
 gs=Math.round(Math.min(Math.max(W,H)*1.15,1500)*D);gal=document.createElement("canvas");gal.width=gal.height=gs;
 var g=gal.getContext("2d"),m=gs/2;
 var core=g.createRadialGradient(m,m,0,m,m,m*.55);core.addColorStop(0,"rgba(255,240,215,.9)");core.addColorStop(.06,"rgba(255,205,160,.42)");core.addColorStop(.25,"rgba(130,110,255,.16)");core.addColorStop(.6,"rgba(70,100,255,.05)");core.addColorStop(1,"rgba(60,90,255,0)");
 g.fillStyle=core;g.fillRect(0,0,gs,gs);g.globalCompositeOperation="lighter";left=W<700?3600:9000;clouds=70;paint();
}
function paint(){ // a slice per frame, so building the picture never makes the page stutter
 var g=gal.getContext("2d"),m=gs/2,i,r,a,k,n=Math.min(left,500);
 for(i=0;i<n;i++){k=Math.pow(Math.random(),.62);r=k*m*.96;a=(left-i)%2*3.1416+k*5.6+rnd(-.26,.26)*(1.15-k)+(Math.random()<.18?rnd(-1.2,1.2):0);
  g.fillStyle="rgba("+Math.round(150+105*(1-k))+","+Math.round(170+50*(1-k))+",255,"+(0.3+Math.random()*.65).toFixed(2)+")";
  var s=(Math.random()<.05?2.8:rnd(.8,1.9))*D;g.fillRect(m+Math.cos(a)*r+rnd(-9,9)*D*k,m+Math.sin(a)*r+rnd(-9,9)*D*k,s,s);}
 left-=n;
 for(i=0;i<6&&clouds>0;i++,clouds--){k=Math.pow(Math.random(),.7);r=k*m*.85;a=(clouds%2)*3.1416+k*5.6+rnd(-.15,.15);var bx=m+Math.cos(a)*r,by=m+Math.sin(a)*r,br=rnd(30,80)*D,c2=g.createRadialGradient(bx,by,0,bx,by,br);c2.addColorStop(0,clouds%3?"rgba(90,160,255,.16)":"rgba(255,110,190,.14)");c2.addColorStop(1,"rgba(0,0,0,0)");g.fillStyle=c2;g.fillRect(bx-br,by-br,br*2,br*2);}
 if(left>0||clouds>0){if(still)draw();requestAnimationFrame(paint)}else if(still)draw();
}
function size(){D=Math.min(window.devicePixelRatio||1,1.5);W=innerWidth;H=innerHeight;c.width=W*D;c.height=H*D;
 stars=[];var n=Math.min(260,Math.round(W*H/5200)),i;for(i=0;i<n;i++)stars.push({x:Math.random(),y:Math.random(),z:rnd(.2,1),p:rnd(0,6.3),s:rnd(.6,1.7)});galaxy();draw();}
function draw(){
 x.setTransform(1,0,0,1,0,0);x.clearRect(0,0,c.width,c.height);
 px+=(mx-px)*.05;py+=(my-py)*.05;
 var gx=(W*(W<700?.5:.56)+px*-46)*D,gy=(H*.46+py*-32-scrollY*.1)*D,i,s,sx,sy,d,b;
 x.save();x.translate(gx,gy);x.rotate(-.35);x.scale(1,.5);x.rotate(t*.03);x.globalAlpha=W<700?.6:.95;x.drawImage(gal,-gs/2,-gs/2);x.restore();
 for(i=0;i<stars.length;i++){s=stars[i];
  sx=((s.x*W+px*-70*s.z)%W+W)%W;sy=((s.y*H+py*-50*s.z-scrollY*.25*s.z)%H+H)%H;
  d=Math.hypot(sx-cx,sy-cy);b=.35+.3*Math.sin(t*1.6+s.p)+(d<150?(1-d/150)*.9:0);
  if(d<150){sx+=(sx-cx)/d*(150-d)*.12;sy+=(sy-cy)/d*(150-d)*.12}
  x.globalAlpha=Math.min(1,b*s.z+.15);x.fillStyle=d<150?"#bfeaff":"#fff";var r=s.s*s.z*D*(d<150?1.5:1);x.fillRect(sx*D,sy*D,r,r);}
 if(cx>-900){var h=x.createRadialGradient(cx*D,cy*D,0,cx*D,cy*D,190*D);h.addColorStop(0,"rgba(111,216,255,.11)");h.addColorStop(1,"rgba(111,216,255,0)");x.globalAlpha=1;x.fillStyle=h;x.fillRect((cx-190)*D,(cy-190)*D,380*D,380*D);}
}
function loop(){if(!run)return;t+=1/60;draw();requestAnimationFrame(loop)}
function point(e){var p=e.touches?e.touches[0]:e;if(!p)return;cx=p.clientX;cy=p.clientY;mx=cx/W*2-1;my=cy/H*2-1;if(still)draw()}
function start(){size();c.style.opacity=1;if(!still)requestAnimationFrame(loop);
 addEventListener("pointermove",point,{passive:true});addEventListener("touchmove",point,{passive:true});
 addEventListener("pointerleave",function(){cx=cy=-999});
 var rt;addEventListener("resize",function(){clearTimeout(rt);rt=setTimeout(size,160)});
 addEventListener("scroll",function(){if(still)draw()},{passive:true});
 document.addEventListener("visibilitychange",function(){var was=run;run=!document.hidden;if(run&&!was&&!still)requestAnimationFrame(loop)});}
// Wait until the page itself has finished loading, so the animation never delays the content.
function later(){setTimeout(function(){(window.requestIdleCallback||function(f){setTimeout(f,1)})(start)},600)}
if(document.readyState==="complete")later();else addEventListener("load",later);
})();
"""

ORG = {"@type": "Organization", "@id": "https://codingcush.com/#org", "name": "CodingCush", "url": "https://codingcush.com/"}


# Every page: counts the visit (anonymous, once per page per browser tab), counts clicks on
# Play and app installs, and shows the notice or maintenance message set in Admin > Games.
LIVE_JS = r"""
(function () {
  var where = location.pathname.replace(/^\/|\/$/g, '').replace(/[^a-z0-9]+/gi, '_').toLowerCase().slice(0, 16) || 'home';
  function send(name, detail) {
    try {
      var body = JSON.stringify({ game: 'hub', name: name, level: 0, detail: detail });
      if (navigator.sendBeacon) { navigator.sendBeacon('/api/index.php?action=event', new Blob([body], { type: 'text/plain' })); }
    } catch (e) { /* counting must never get in the way */ }
  }
  try {
    if (!sessionStorage.getItem('vy_seen_' + where)) { sessionStorage.setItem('vy_seen_' + where, '1'); send('page_view', where); }
  } catch (e) { send('page_view', where); }
  document.addEventListener('click', function (e) {
    var link = e.target.closest && e.target.closest('a[href*="/play/"]');
    if (link) { send('play_click', where); }
    var file = e.target.closest && e.target.closest('a[data-download]');
    if (file) { send('download', file.getAttribute('data-download')); }
  });
  window.addEventListener('appinstalled', function () { send('install', 'hub'); });
  fetch('/api/index.php?action=site_config').then(function (r) { return r.json(); }).then(function (c) {
    var text = '', link = '', tone = 'info';
    if (c.maintenance && c.maintenance.on) { text = c.maintenance.message || 'The games are being updated. Please check back in a little while.'; tone = 'warn'; }
    else if (c.notice && c.notice.text) { text = c.notice.text; link = c.notice.link || ''; tone = c.notice.tone || 'info'; }
    if (!text) { return; }
    var bar = document.createElement(link ? 'a' : 'div');
    bar.className = 'notice notice-' + (/^(info|good|warn)$/.test(tone) ? tone : 'info');
    bar.textContent = text;
    if (link && /^(https?:)?\//.test(link)) { bar.href = link; }
    document.body.insertBefore(bar, document.body.firstChild.nextSibling);
  }).catch(function () {});
})();
"""


def page(path, title, description, body, schema, preload="", og="/assets/vyomastra-og.jpg", og_alt=""):
    url = SITE + path
    graph = json.dumps({"@context": "https://schema.org", "@graph": schema}, ensure_ascii=False, separators=(",", ":"))
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{description}">
<link rel="canonical" href="{url}">
<meta name="robots" content="index, follow, max-image-preview:large">
<meta property="og:type" content="website">
<meta property="og:site_name" content="CodingCush Games">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{description}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}{og}">{f'''
<meta property="og:image:alt" content="{og_alt}">''' if og_alt else ""}
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="{SITE}{og}">
<meta name="theme-color" content="#070b1a">
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="icon" href="/favicon.png" type="image/png" sizes="64x64">
<link rel="icon" href="/icon-192.png" type="image/png" sizes="192x192">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
{preload}<style>{CSS.strip()}</style>
<script type="application/ld+json">{graph}</script>
</head>
<body>
<canvas id="sky" aria-hidden="true"></canvas>
<a class="skip" href="#main">Skip to content</a>
<div class="wrap">
<header class="top">
  <a class="brand" href="/">CODING<span>CUSH</span> GAMES</a>
  <nav aria-label="Main"><a href="/#games">Games</a><a href="/#apps">Apps</a><a href="/#leaderboard">Leaderboard</a><a href="https://codingcush.com/">Tutorials</a></nav>
</header>
<main id="main">
{body}
</main>
<footer><span>© {date.today().year} CodingCush. Free browser games made with the Godot engine.</span><span><a href="/">All games</a> · <a href="/privacy/">Privacy</a> · <a href="/delete-account/">Delete account</a> · <a href="https://codingcush.com/">codingcush.com</a></span></footer>
</div>
<script>{SKY_JS.strip()}</script>
<script>{LIVE_JS.strip()}</script>
</body>
</html>
"""


HERO_IMG = """<img src="/assets/vyomastra-800.webp" srcset="/assets/vyomastra-480.webp 480w, /assets/vyomastra-800.webp 800w, /assets/vyomastra-1280.webp 1280w" sizes="(max-width: 820px) 94vw, 540px" width="1366" height="768" alt="Vyomastra gameplay: a blue fighter above Earth shooting at enemy ships near a spiral galaxy" fetchpriority="high" decoding="async">"""
PRELOAD = '<link rel="preload" as="image" href="/assets/vyomastra-800.webp" imagesrcset="/assets/vyomastra-480.webp 480w, /assets/vyomastra-800.webp 800w, /assets/vyomastra-1280.webp 1280w" imagesizes="(max-width: 820px) 94vw, 540px" fetchpriority="high">\n'

HOME_FAQ = [
    ("Are the games on CodingCush Games free?", "Yes. Every game on CodingCush Games is free. Play in the browser with nothing to install, or download Vyomastra or Devbhoomi Drive for Android, Windows or macOS. An account is optional."),
    ("Do I need an account to play?", "No. You can play as a guest and your progress is saved in that browser. A free account saves your progress online, so it follows you to another device, and puts your best scores on the global leaderboard."),
    ("Which devices can run the games?", "The games run in a current version of Chrome, Edge, Firefox or Safari on a phone, tablet, laptop or desktop computer. You can play with touch, a keyboard or a gamepad."),
    ("What are the games made with?", "The games are made with Godot 4, a free and open-source game engine, and exported to WebAssembly so they run inside the browser."),
]

home_body = f"""
<div class="hero">
  <div>
    <span class="tag">Free · Browser, Android, Windows &amp; Mac</span>
    <h1>Free browser games with saved progress</h1>
    <p class="lead">CodingCush Games is a collection of free games that run in your browser, from the space shooter Vyomastra to Devbhoomi Drive, a 3D drive up the real road to Nainital. They are built with the Godot engine, and a free account keeps your coins, unlocks and scores online.</p>
    <a class="btn" href="/vyomastra/play/">▶ Play Vyomastra</a><a class="btn ghost" href="#games">All games</a>
  </div>
  <a class="shot" href="/vyomastra/" aria-label="Vyomastra: game details and how to play">{HERO_IMG}<span class="badge">▶ PLAY</span></a>
</div>

<section id="games" aria-labelledby="games-h">
  <h2 id="games-h">Games</h2>
  <div class="grid">
    <a class="card" href="/devbhoomi-drive/">
      <img src="/assets/devbhoomi-480.webp" width="480" height="270" alt="" loading="lazy" decoding="async">
      <div class="body">
        <h3>Devbhoomi Drive</h3>
        <p>A 3D driving game on the real mountain road from Kathgodam to Nainital: a 4x4 and a bike, Naini Lake, hill villages and rides with friends.</p>
        <ul class="chips"><li>Driving</li><li>Browser · Android · Windows · Mac</li><li>Online rooms</li></ul>
      </div>
    </a>
    <a class="card" href="/vyomastra/">
      <img src="/assets/vyomastra-480.webp" width="480" height="270" alt="" loading="lazy" decoding="async">
      <div class="body">
        <h3>Vyomastra</h3>
        <p>A space shooter with fourteen missions, five weapons, boss fights, six ships to unlock and upgrade, and paint jobs to buy.</p>
        <ul class="chips"><li>Shooter</li><li>Browser · Android · Windows · Mac</li><li>Leaderboard</li></ul>
      </div>
    </a>
    <a class="card" href="/ludo-3d/">
      <img src="/assets/ludo3d-480.webp" width="480" height="270" alt="" loading="lazy" decoding="async">
      <div class="body">
        <h3>Ludo 3D</h3>
        <p>Classic Ludo with a real physics dice you tap or swipe, easy and smart computer players, and up to four players on one device. Free to download, works offline.</p>
        <ul class="chips"><li>Board game</li><li>Android · Windows</li><li>1 to 4 players</li></ul>
      </div>
    </a>
    <a class="card" href="/typemaster/">
      <img src="/assets/typemaster-480.webp" width="480" height="270" alt="" loading="lazy" decoding="async">
      <div class="body">
        <h3>CodingCush Type Master</h3>
        <p>A typing game that builds real speed: short lessons on a winding path, a streak to keep alive every day, weekly leagues and CC Coins for finishing lessons.</p>
        <ul class="chips"><li>Typing</li><li>Browser</li><li>Streaks &amp; leagues</li></ul>
      </div>
    </a>
    <a class="card" href="/mindquiver/">
      <img src="/assets/mindquiver-480.webp" width="480" height="270" alt="" loading="lazy" decoding="async">
      <div class="body">
        <h3>Mindquiver</h3>
        <p>An arrow puzzle: tap the arrows out in the right order. 165 levels, each on its own picture (a heart, a fox, a cottage), a Mind Map that lights up as you go, and a calm Zen mode. Early test build.</p>
        <ul class="chips"><li>Puzzle</li><li>Browser</li><li>165 levels</li></ul>
      </div>
    </a>
    <div class="card soon"><div><h3>More games on the way</h3><p>New games appear here as they are finished.</p></div></div>
  </div>
</section>

<section id="apps" aria-labelledby="apps-h">
  <h2 id="apps-h">Apps</h2>
  <div class="grid">
    <a class="card" href="https://play.google.com/store/apps/details?id=com.w3converter.app" rel="noopener">
      <img src="/assets/w3converter-480.webp" width="480" height="270" alt="" loading="lazy" decoding="async">
      <div class="body">
        <h3>W3Converter: Offline PDF Tools</h3>
        <p>Scan documents, turn photos into PDFs, merge, split, organise, compress, sign and lock PDFs. Everything happens on your phone: no upload, no account.</p>
        <ul class="chips"><li>PDF tools</li><li>Android · Google Play</li><li>Works offline</li></ul>
      </div>
    </a>
  </div>
</section>

<section id="leaderboard" aria-labelledby="board-h">
  <h2 id="board-h">Leaderboard</h2>
  <div class="cols">
    <div class="panel">
      <h3>Vyomastra · Level 1 top pilots</h3>
      <ol class="board" id="board" aria-live="polite"><li><span class="name">Loading…</span></li></ol>
    </div>
    <div class="panel">
      <h3>How to get on the leaderboard</h3>
      <ol class="steps">
        <li><b>Open a game</b> and choose <b>Account</b> in its menu.</li>
        <li><b>Create a free account</b> with an email and a password.</li>
        <li><b>Finish a run.</b> Your best score for each level is posted automatically.</li>
      </ol>
    </div>
  </div>
</section>

<section aria-labelledby="faq-h">
  <h2 id="faq-h">Questions and answers</h2>
  {''.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q, a in HOME_FAQ)}
</section>
<script>{BOARD_JS.strip() % 'vyomastra'}</script>
"""

home_schema = [
    {"@type": "WebSite", "@id": SITE + "/#site", "url": SITE + "/", "name": "CodingCush Games", "description": "Free browser games made with the Godot engine.", "publisher": {"@id": ORG["@id"]}, "inLanguage": "en"},
    ORG,
    {"@type": "ItemList", "name": "Games", "itemListElement": [{"@type": "ListItem", "position": 1, "url": SITE + "/devbhoomi-drive/", "name": "Devbhoomi Drive"}, {"@type": "ListItem", "position": 2, "url": SITE + "/vyomastra/", "name": "Vyomastra"}, {"@type": "ListItem", "position": 3, "url": SITE + "/typemaster/", "name": "CodingCush Type Master"}, {"@type": "ListItem", "position": 4, "url": SITE + "/mindquiver/", "name": "Mindquiver"}, {"@type": "ListItem", "position": 5, "url": SITE + "/ludo-3d/", "name": "Ludo 3D"}]},
    {"@type": "MobileApplication", "name": "W3Converter: Offline PDF Tools", "operatingSystem": "Android", "applicationCategory": "UtilitiesApplication", "url": "https://play.google.com/store/apps/details?id=com.w3converter.app", "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"}, "publisher": {"@type": "Organization", "name": "Evolvcode Solutions"}},
    {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in HOME_FAQ]},
]

GAME_FAQ = [
    ("What is Vyomastra?", "Vyomastra is a free vertical space shooter that runs in the browser. You fly a fighter up the screen, shoot waves of enemy ships, collect weapon pick-ups, coins and diamonds, and fight a boss at the end of the level."),
    ("Is Vyomastra free?", "Yes. Vyomastra is free to play and has no purchases with real money. Coins and diamonds are earned only by playing."),
    ("Do my coins work in other CodingCush games?", "Yes. CC coins and diamonds belong to your CodingCush account, not to one game: sign in with the same email in Vyomastra and in Devbhoomi Drive and you see one balance in both. Coins you earned as a guest join your account the first time you sign in on that device."),
    ("How do I play Vyomastra?", "On a phone, drag a finger to move and the ship fires by itself. On a computer, move the mouse and the ship follows it, and hold the left button to fire; or move with the arrow keys or W A S D, hold Space or J to fire, and press Esc or P to pause. A gamepad also works: left stick or D-pad to move and the A button to fire."),
    ("Can I play Vyomastra offline?", "Yes. Download Vyomastra for Android, Windows or macOS from the game page. It needs no internet once downloaded and saves your progress on the device. Sign in with Google or your email in the game to keep that progress in the cloud and share it with the browser version."),
    ("How do I save my progress in Vyomastra?", "Progress saves automatically in your browser. To keep it online and use it on another device, open Account in the game menu and sign in with Google, or create a free account with an email and password."),
    ("How do I unlock new ships in Vyomastra?", "Open Hangar in the game menu. Bulwark costs 2,500 coins, Garuda 9,000 coins and Vajra 16,000 coins; Wisp costs 40 diamonds and Agni 120 diamonds. Each ship can then be upgraded. Coins drop from every enemy you destroy; diamonds come from bosses and from clearing a level for the first time."),
    ("Can I play Vyomastra on a phone?", "Yes. Play it in the phone's browser, or download the Android app (APK) from the game page. Drag a finger anywhere on the screen to move the ship; it fires automatically while your finger is down. Tap the pause button at the top, or the phone's back button, to pause."),
    ("Which languages is Vyomastra in?", "Ten: English, Chinese (Simplified), Hindi, Spanish, French, Arabic, Bengali, Portuguese, Russian and Urdu. The game starts in your device's language when it has it; change it any time with the globe button on the title screen or under Settings, Language."),
    ("How many levels does Vyomastra have?", "All fourteen levels are playable: Low Orbit, with the Gatekeeper boss; Rock Belt, an asteroid field with the Crusher boss; Ice Moon, where frost shots freeze your ship, with the Frost Manta boss; Storm Giant, with wind that pushes your ship and lightning to dodge, with the Storm Eye boss; The Hive, where you free captured pilots from webs while swarms of mites chase you, with the Hive Queen boss; Scrap Sea, an escort mission where you protect a cargo ship from raiders, with the Junk Titan boss; Armada, where you and two wingmen hold a line that enemies must not cross, with the Dreadnought boss; The Core, whose boss hides behind a shield until you destroy the nodes circling it; and Black Sun, where stealth phantoms can only be hit while visible, lancers fire beams along a red warning line and gravity pulls you toward an eclipsed sun guarded by the serpent boss Rahu; Prism Nebula, where reflectors throw your shots back while their mirror is shut and the illusionist Mayavi hides among copies of itself; Warp Rift, where ambushers come up from behind after a red arrow, blinkers jump to a marked ring, and the clock-wheel Kaal Chakra sweeps its hands and slows time in bubbles; Leviathan Reef, where spore pods burst into seedlings, jellies split in two, and the sea-dragon Makara's head stays armoured until you break its body; Iron Citadel, with tracking bastions, minelayers and the fortress Tripura, shielded until its three flying cities fall; and Brahmand Gate, where tether pairs string a burning beam between them and the final boss Mahasura mirrors your moves and uses the weapons of every boss before it. Each level unlocks when you beat the one before it."),
]

WEAPONS = [("Blaster", "Blue", "Starting weapon. Balanced speed and fire rate."), ("Rapid", "Green", "Fastest shots and fire rate, low damage per shot."),
           ("Heavy", "Red", "Slow, large shots that do four times the damage."), ("Wide", "Purple", "A fan of three, five or seven shots."),
           ("Pierce", "Cyan", "Shots pass through enemies and hit everything in line.")]
SHIPS = [("Arrow", "Free", "Balanced all-rounder."), ("Bulwark", "2,500 coins", "One extra life, but slower."), ("Wisp", "40 diamonds", "Fastest ship with the smallest hit area."),
         ("Garuda", "9,000 coins", "Striker: fires 15% faster and turns quickly."), ("Vajra", "16,000 coins", "Gunship: one extra life and 15% heavy shots."),
         ("Agni", "120 diamonds", "Flagship: fast fire, heavy shots and a shield at every start.")]

# Builds kept in /downloads/ (named Vyomastra-<version>-Windows.zip / -macOS.zip / -Android.apk).
def find_download(platform, ext="zip"):
    found = sorted((OUT / "downloads").glob(f"Vyomastra-*-{platform}.{ext}"))
    if not found:
        return None
    f = found[-1]
    return {"href": "/downloads/" + f.name, "version": f.name.split("-")[1], "mb": round(f.stat().st_size / 1048576)}


WIN_DL, MAC_DL, AND_DL = find_download("Windows"), find_download("macOS"), find_download("Android", "apk")
ICON_PHONE = '<svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="6.5" y="2.5" width="11" height="19" rx="2.2"/><path d="M10.5 18.5h3"/></svg>'
ICON_PC = '<svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="2.5" y="3.5" width="19" height="13" rx="2"/><path d="M8 20.5h8M12 16.5v4"/></svg>'
ICON_LAPTOP = '<svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="4" y="4.5" width="16" height="11" rx="1.6"/><path d="M2 19.5h20l-1.6-4H3.6z"/></svg>'


def download_card(info, key, name, needs, icon, steps, kind="No installer", summary="First time opening it"):
    if not info:
        return ""
    items = "".join(f"<li>{x}</li>" for x in steps)
    return f"""<article class="dl-card">
      <div class="dl-top"><span class="dl-icon">{icon}</span><div><h3>{name}</h3><small>{needs}</small></div></div>
      <ul class="dl-meta"><li>Version {info['version']}</li><li>{info['mb']} MB</li><li>{kind}</li></ul>
      <a class="btn" href="{info['href']}" download data-download="{key}">⬇ Download for {name}</a>
      <details><summary>{summary}</summary><ol>{items}</ol></details>
    </article>"""


DOWNLOAD_BOX = "" if not (WIN_DL or MAC_DL or AND_DL) else f"""
<section class="dl" id="download" aria-labelledby="dl-h">
  <div class="dl-head">
    <div><span class="tag">Play offline</span><h2 id="dl-h">Download Vyomastra for your phone or computer</h2></div>
    <p>The same game as in the browser, as an app for Android, Windows or Mac. It runs full screen and needs no internet once downloaded.</p>
  </div>
  <div class="dl-grid{' three' if AND_DL else ''}">
    {download_card(AND_DL, "android", "Android", "Android 7 or newer, 64-bit phone or tablet", ICON_PHONE, [
        "Tap <b>Download for Android</b>. If Chrome asks whether to keep the file, tap <b>Download anyway</b>.",
        "Open the downloaded <b>Vyomastra</b> APK from your notifications or the Downloads folder.",
        "If Android asks, allow <b>Install unknown apps</b> for your browser or file manager, then go back and tap <b>Install</b>.",
        "Open <b>Vyomastra</b>. Sign in with Google from <b>Account</b> to bring your browser progress along."], "APK", "How to install")}
    {download_card(WIN_DL, "win", "Windows", "Windows 10 or 11, 64-bit", ICON_PC, [
        "Open the downloaded zip and drag the <b>Vyomastra</b> folder out, for example to your Desktop.",
        "Double-click <b>Vyomastra.exe</b>.",
        "If Windows says <b>&ldquo;Windows protected your PC&rdquo;</b>, click <b>More info</b>, then <b>Run anyway</b>. This shows for new games that are not yet known to Windows."])}
    {download_card(MAC_DL, "mac", "macOS", "macOS 11 or newer, Apple silicon and Intel", ICON_LAPTOP, [
        "Double-click the downloaded zip, then drag <b>Vyomastra</b> into your <b>Applications</b> folder.",
        "The first time, <b>right-click</b> (or Control-click) Vyomastra and choose <b>Open</b>, then <b>Open</b> again.",
        "If the Mac still refuses, open <b>System Settings &rsaquo; Privacy &amp; Security</b>, scroll down and click <b>Open Anyway</b>. Later it opens with a normal double-click."])}
  </div>
  <ul class="dl-perks"><li>Works without internet</li><li>Progress saved on the device</li><li>Sign in with Google or email to share progress with the browser game</li><li>Touch, keyboard, mouse or gamepad</li></ul>
</section>
"""

game_body = f"""
<p class="crumbs"><a href="/">Games</a> › Vyomastra</p>
<div class="hero">
  <div>
    <span class="tag">Space shooter · Free</span>
    <h1>Vyomastra</h1>
    <p class="lead">Vyomastra is a free space shooter you play in your browser. Fly up from Earth orbit, switch between five weapons, collect coins and diamonds, and beat the boss to unlock the next level. It plays on phones, tablets and computers.</p>
    <a class="btn" href="/vyomastra/play/">▶ Play now</a><a class="btn ghost" href="#download">⬇ Download</a>
  </div>
  <a class="shot" href="/vyomastra/play/" aria-label="Play Vyomastra">{HERO_IMG}<span class="badge">▶ PLAY</span></a>
</div>
{DOWNLOAD_BOX}
<section id="how" aria-labelledby="how-h">
  <h2 id="how-h">How to play Vyomastra</h2>
  <div class="scroll"><table>
    <caption>Controls</caption>
    <thead><tr><th scope="col">Action</th><th scope="col">Touch</th><th scope="col">Mouse</th><th scope="col">Keyboard</th><th scope="col">Gamepad</th></tr></thead>
    <tbody>
      <tr><th scope="row">Move</th><td>Drag a finger</td><td>Move the mouse</td><td><kbd>←</kbd> <kbd>↑</kbd> <kbd>↓</kbd> <kbd>→</kbd> or <kbd>W</kbd> <kbd>A</kbd> <kbd>S</kbd> <kbd>D</kbd></td><td>Left stick or D-pad</td></tr>
      <tr><th scope="row">Fire</th><td>Automatic while touching</td><td>Hold left button</td><td>Hold <kbd>Space</kbd> or <kbd>J</kbd></td><td>A button</td></tr>
      <tr><th scope="row">Pause</th><td>Pause button</td><td>Pause button</td><td><kbd>Esc</kbd> or <kbd>P</kbd></td><td>Start</td></tr>
      <tr><th scope="row">Fullscreen</th><td>—</td><td>—</td><td><kbd>F11</kbd> in the browser</td><td>—</td></tr>
    </tbody>
  </table></div>
</section>

<section aria-labelledby="weapons-h">
  <h2 id="weapons-h">Weapons and pick-ups</h2>
  <div class="prose"><p>Destroyed enemies drop pick-ups. A weapon pick-up switches your weapon; picking up the weapon you already hold raises its power level, up to level 3. A <b>P</b> pick-up also raises the power level and a <b>+</b> pick-up gives an extra life. Getting hit costs a life and one power level.</p></div>
  <div class="scroll"><table>
    <caption>The five weapons</caption>
    <thead><tr><th scope="col">Weapon</th><th scope="col">Shot colour</th><th scope="col">What it does</th></tr></thead>
    <tbody>{''.join(f'<tr><th scope="row">{n}</th><td>{c}</td><td>{d}</td></tr>' for n, c, d in WEAPONS)}</tbody>
  </table></div>
</section>

<section aria-labelledby="ships-h">
  <h2 id="ships-h">Ships, coins and diamonds</h2>
  <div class="prose"><p>Every enemy drops <b>coins</b>. Bosses drop <b>diamonds</b>, and clearing a level for the first time pays a diamond bonus. Spend them in the Hangar on ships and on eight paint colours. Signed in, they are CC coins: one wallet for every CodingCush game, so coins earned here can be spent in Devbhoomi Drive too. Nothing is sold for real money.</p></div>
  <div class="scroll"><table>
    <caption>Ships in the Hangar</caption>
    <thead><tr><th scope="col">Ship</th><th scope="col">Price</th><th scope="col">Strength</th></tr></thead>
    <tbody>{''.join(f'<tr><th scope="row">{n}</th><td>{p}</td><td>{d}</td></tr>' for n, p, d in SHIPS)}</tbody>
  </table></div>
  <div class="shots" style="margin-top:20px">
    <img src="/assets/vyomastra-boss.webp" width="405" height="720" loading="lazy" decoding="async" alt="Vyomastra boss fight against the Gatekeeper, with its health bar at the top">
    <img src="/assets/vyomastra-hangar.webp" width="405" height="720" loading="lazy" decoding="async" alt="Vyomastra Hangar screen showing a ship, its stats and paint colours">
  </div>
</section>

<section id="leaderboard" aria-labelledby="board-h">
  <h2 id="board-h">Leaderboard and saved progress</h2>
  <div class="cols">
    <div class="panel"><h3>Level 1 top pilots</h3><ol class="board" id="board" aria-live="polite"><li><span class="name">Loading…</span></li></ol></div>
    <div class="panel"><h3>Save progress and post scores</h3>
      <ol class="steps"><li>Open <b>Account</b> in the game menu.</li><li><b>Create a free account</b> with an email and a password.</li><li><b>Finish a run.</b> Your best score per level goes on the global leaderboard, and your ships and unlocked levels are saved online. Your CC coins and diamonds are one wallet for every CodingCush game.</li></ol>
    </div>
  </div>
</section>

<section aria-labelledby="faq-h">
  <h2 id="faq-h">Vyomastra questions and answers</h2>
  {''.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q, a in GAME_FAQ)}
  <p style="margin-top:22px"><a class="btn" href="/vyomastra/play/">▶ Play Vyomastra</a></p>
</section>
<script>{BOARD_JS.strip() % 'vyomastra'}</script>
"""

game_schema = [
    {"@type": ["VideoGame", "WebApplication"], "@id": SITE + "/vyomastra/#game", "name": "Vyomastra", "url": SITE + "/vyomastra/",
     "description": "Vyomastra is a free vertical space shooter that runs in the browser, with five weapons, boss fights, unlockable ships and a global leaderboard.",
     "genre": ["Shoot 'em up", "Arcade"], "gamePlatform": ["Web browser", "Android", "Windows", "macOS"], "applicationCategory": "GameApplication", "operatingSystem": "Web browser, Android 7 or newer, Windows 10 or 11, macOS 11 or newer",
     "playMode": "SinglePlayer", "inLanguage": "en", "image": SITE + "/assets/vyomastra-og.jpg", "isAccessibleForFree": True,
     "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"}, "author": {"@id": ORG["@id"]}, "publisher": {"@id": ORG["@id"]}, "dateModified": TODAY},
    ORG,
    {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Games", "item": SITE + "/"}, {"@type": "ListItem", "position": 2, "name": "Vyomastra", "item": SITE + "/vyomastra/"}]},
    {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in GAME_FAQ]},
]

(OUT / "vyomastra").mkdir(parents=True, exist_ok=True)
(OUT / "index.html").write_text(page("/", "CodingCush Games: free browser games with saved progress",
    "Play free games in your browser, or download them for Android, Windows and macOS. Made with the Godot engine by CodingCush. A free account saves your progress and posts your scores to the global leaderboard.",
    home_body, home_schema, PRELOAD))
(OUT / "vyomastra" / "index.html").write_text(page("/vyomastra/", "Vyomastra: free space shooter to play in your browser",
    "Vyomastra is a free browser space shooter with five weapons, boss fights, ships to unlock and a global leaderboard. Play in your browser or download it for Android, Windows and macOS.",
    game_body, game_schema, PRELOAD))

PRIVACY_BODY = """<nav class="crumbs" aria-label="Breadcrumb"><a href="/">Games</a> / Privacy policy</nav>
<section class="prose" aria-labelledby="pp-h">
  <h1 id="pp-h">Privacy policy: Vyomastra, Type Master, W3Converter and CodingCush Games</h1>
  <p class="lead">What CodingCush Games stores about you, why, and how to delete it. Last updated __TODAY__.</p>
  <p>This privacy policy is for the games and apps made by <b>CodingCush</b> and published by <b>Evolvcode Solutions</b> (Evolvcode Solutions Pvt. Ltd., India), the developer named on Google Play. It covers:</p>
  <ul>
    <li><b>Vyomastra: Space Shooter</b>, the Android app on Google Play (package com.codingcush.vyomastra), and Vyomastra in your browser and for Windows and macOS;</li>
    <li><b>CodingCush Type Master</b>, the typing tutor: the Android app on Google Play (package com.codingcush.typemaster) and Type Master in your browser;</li>
    <li><b>Mindquiver</b>, the arrow puzzle: the Android app on Google Play (package com.codingcush.mindquiver) and Mindquiver in your browser;</li>
    <li><b>W3Converter: Offline PDF Tools</b>, the Android app on Google Play (package com.w3converter.app);</li>
    <li><b>Devbhoomi Drive</b>, in your browser and as a download;</li>
    <li>the website games.codingcush.com, where these games are played and accounts are kept.</li>
  </ul>
  <p>All of them share one optional CodingCush Games account. You can use every game and app as a guest without giving any personal information. The main site codingcush.com has its own policy. Contact: <a href="mailto:evolvcode@gmail.com">evolvcode@gmail.com</a> or the <a href="https://codingcush.com/contact">CodingCush contact page</a>.</p>

  <h2>If you play as a guest</h2>
  <p>Your progress, coins, settings, local scores and any profile details you add are saved only on your device (in your browser, or inside the app). They are not sent to us. Clearing the site data, or uninstalling the app, removes them.</p>

  <h2>If you create an account</h2>
  <p>An account is optional. It saves your progress online and puts your best scores on the global leaderboard. We store:</p>
  <ul>
    <li><b>Your email address</b>, to identify your account. It is never shown to other players.</li>
    <li><b>Your password</b>, only as a one-way hash. We cannot read it. If you sign in with Google or Facebook, we never receive a password.</li>
    <li><b>Your pilot name</b> (up to 12 characters) and your <b>username</b> (a unique handle such as @sky_rider7, which you can change), which are shown on the public leaderboard next to your scores.</li>
    <li><b>Your game progress</b>: unlocked levels, ships, paints and best scores in each game.</li>
    <li><b>Your CodingCush wallet</b>: one balance of CC coins and diamonds for all CodingCush games, and a list of each change to it (which game, how much, when), so a change is never counted twice. Coins and diamonds are earned by playing; they cannot be bought, sold or exchanged for money.</li>
    <li><b>An optional profile photo</b>, stored as a small picture. If you add one, it is shown next to your scores on the leaderboard inside the game. You can remove it at any time under Profile.</li>
    <li><b>Optional city, country and age</b>, if you choose to add them. These are shown only to you, never to other players.</li>
    <li><b>A sign-in token</b>, stored as a hash, so you stay signed in. It expires on its own.</li>
  </ul>

  <h2>Sign in with Google or Facebook</h2>
  <p>If you choose "Continue with Google" or "Continue with Facebook", that company asks your permission and then gives us your <b>email address</b>, your <b>name</b> and your <b>profile picture</b>. We use the email to find or create your account. The name and a small copy of the picture fill in your game profile while it is still empty, and the picture shows next to your scores on the leaderboard; you can change or remove both in the game at any time. We do not receive your password, friends list, other photos or posts, and we never post anything on your behalf. Signing in with the same email by another method opens the same account.</p>

  <h2 id="mindquiver">Mindquiver</h2>
  <p>Mindquiver, the arrow puzzle (the Android app on Google Play, package com.codingcush.mindquiver, and Mindquiver in your browser), has no accounts and sends nothing to us. Your stars, Brain Power and settings are kept only on your device, and they are gone when you uninstall the app or clear the site data. Mindquiver shows no ads, has no purchases, uses no analytics, does not use the internet while you play the app, and asks for no permission other than vibration. If accounts, a leaderboard or ads are added later, this page will say so before they are switched on.</p>

  <h2 id="w3converter">W3Converter: Offline PDF Tools</h2>
  <p>W3Converter (the Android app on Google Play, package com.w3converter.app) works entirely on your phone. It has no accounts, and it does not have the internet permission, so it cannot send your documents, photos, signature or anything else to us or to anyone. Nothing you open, scan or make in it is collected.</p>
  <ul>
    <li><b>Files you open or share into the app</b> are copied into the app's private storage so the tools can work on them. These copies are removed automatically after a day.</li>
    <li><b>Files you make</b> (merged, compressed, signed and so on) stay in the app's Files tab until you delete them or uninstall the app. They leave the app only when you choose Share, Open in another app or Save to phone.</li>
    <li><b>Your signature</b>, if you create one, is saved inside the app so you can use it again. It is never shared on its own.</li>
    <li><b>Passwords</b> you type to lock or unlock a PDF are used only for that file and are never saved.</li>
    <li><b>The document scanner</b> is provided by Google Play services (Google ML Kit). It runs on your phone and gives the app only the finished PDF; Google's own <a href="https://policies.google.com/privacy">privacy policy</a> covers Google Play services.</li>
    <li><b>Update checks</b> ask the Google Play Store app on your phone whether a newer version exists. Nothing about you or your files is part of that check.</li>
    <li>The app is excluded from cloud backups and phone-to-phone transfer, so your documents are not copied off the phone that way either.</li>
  </ul>
  <p>W3Converter shows no ads, has no purchases and uses no analytics in this version. If ads are added later, this page will say so, and the app will ask for your consent where the law requires it, before they are switched on. To remove everything W3Converter keeps, delete files in its Files tab or uninstall the app.</p>

  <h2 id="typemaster">CodingCush Type Master</h2>
  <p>Type Master works fully as a guest: lessons, streak, games and coins are then kept only on your device. If you sign in with Google, we store with your account:</p>
  <ul>
    <li><b>Your typing progress</b>: finished lessons and their stars, total XP, best typing speed, streak and practice days, daily quests, game best scores, items bought with coins, the avatar you built and your settings (sound, daily goal and the like), so they follow you to another device.</li>
    <li><b>Your weekly league XP</b>. Other learners in your league group see your first name (or username), your avatar and your XP for the week. Nothing else about you is shown.</li>
    <li><b>Your CodingCush wallet</b>, the same one as in the games.</li>
  </ul>
  <p>What you type in lessons is checked on your device and is not sent to us; only the results (XP, accuracy, speed) are. Type Master shows no ads, has no purchases, uses no third-party analytics, and does not ask for your contacts, location, camera or microphone. You can delete your account inside the app: <b>Profile, Settings, Delete my account</b>.</p>

  <h2>Devbhoomi Drive: online rooms, travel log and updates</h2>
  <p>In Devbhoomi Drive's online rooms, the other players in your room see your name, character and vehicle, and where you are driving. Text chat and voice chat (only when you switch your microphone on) are passed live through our game server to the players in the same room; the server does not record or keep them. If you sign in, your travel log (places reached, best times, coins and items) is saved with your account. The downloaded app checks this site for a new version when it starts; that check sends no personal information.</p>

  <h2>Backups</h2>
  <p>We also note when an account was last used (to the hour), so inactive accounts can be told apart.</p>
  <p>Once a day we keep a copy of the database so that accounts and progress can be restored after a fault. Copies are kept for 14 days and then deleted, so a deleted account can remain in a backup for up to 14 days.</p>

  <h2>Security records</h2>
  <p>When someone tries to sign in or create an account, we keep the IP address of that attempt for 15 minutes to block password guessing. Our hosting company, Hostinger, also keeps standard server logs.</p>

  <h2>Cookies and browser storage</h2>
  <p>The website does not use advertising or tracking cookies. During a Google or Facebook sign-in, one short-lived cookie (about 10 minutes) checks that the reply really belongs to your sign-in. Games keep their save data and your sign-in in your browser's storage.</p>

  <h2>Usage counts and error reports</h2>
  <p>To see which missions are too hard and to fix bugs, the games send us two kinds of anonymous information. First, <b>counts</b>: that a page or a game was opened (and whether in a browser or as an installed app, and whether signed in), that Play was pressed, that the game was installed, that someone signed in (and with which method), or that a mission was started, won or lost (and roughly when), or a continue was used. These are added to a daily total and are not linked to your account, device or IP address. Second, <b>error reports</b>: if the game hits an error in your browser, the text of the error, the file and line it came from and the game version are sent. Neither contains your name, email or progress.</p>

  <h2>Advertising and third-party analytics</h2>
  <p>The website and the browser, Windows and macOS versions of the games show no ads and use no third-party analytics or tracking scripts.</p>
  <p><b>Vyomastra's Android app</b> can show <b>rewarded video ads</b> from <b>Google AdMob</b>, and only when you choose to watch one: for one more life after your last one is lost, or for an extra spin of the daily wheel. There are no banners and no ads that interrupt play. When an ad is shown, Google receives information from your device, such as the advertising ID, IP address, device and app details and how you interact with the ad, to show and measure ads and to prevent fraud. Google's use of this information is described at <a href="https://policies.google.com/technologies/partner-sites">How Google uses information from sites or apps that use its services</a>.</p>
  <p>In the European Economic Area, the United Kingdom and Switzerland, the app first asks for your consent with Google's consent form. You can choose <b>Consent</b>, <b>Do not consent</b> or <b>Manage options</b>, and change your choice at any time under Settings, <b>Ad privacy options</b>. Anywhere, you can reset or delete your advertising ID, or turn off ad personalisation, in your phone's settings (Settings, Google, Ads, or Settings, Privacy, Ads).</p>
  <p>We never pass your account details (email, name, photo, scores) to Google AdMob.</p>

  <h2>Sharing</h2>
  <p>We do not sell or rent your information. It is stored on our hosting account with Hostinger. The only information visible to others is your pilot name, username, profile photo (if you added one), ship and scores on the leaderboard, and in Type Master your first name or username, avatar and weekly XP in your league group.</p>

  <h2 id="delete">How to delete your account and data</h2>
  <p>The full steps for Vyomastra and the other games, including how to ask without the app, are on the <a href="/delete-account/">delete your account</a> page. In short:</p>
  <ol>
    <li>Open the game (the Vyomastra app, or the game on this site) and choose <b>Account</b> from the main menu.</li>
    <li>Sign in, then choose <b>Delete my account</b> and confirm.</li>
  </ol>
  <p>In <b>CodingCush Type Master</b>: open <b>Profile</b>, then <b>Settings</b>, then <b>Delete my account</b>.</p>
  <p>This removes your email, password hash, online save, sign-in tokens and all your leaderboard scores from our server straight away. Progress saved in your browser stays until you clear the site data. If you cannot sign in, email <a href="mailto:evolvcode@gmail.com">evolvcode@gmail.com</a> from the email address of the account, and we will delete it within 7 days. To also remove this site from your Google or Facebook account, use the "apps with access" page in that account's settings.</p>

  <h2>Children</h2>
  <p>The games are suitable for a general audience, but accounts are not meant for children under 13. Younger players can play as guests.</p>

  <h2>Changes and contact</h2>
  <p>If this policy changes, the date at the top changes with it. Questions: Evolvcode Solutions, <a href="mailto:evolvcode@gmail.com">evolvcode@gmail.com</a>, or the <a href="https://codingcush.com/contact">CodingCush contact page</a>.</p>
</section>""".replace("__TODAY__", date.today().strftime("%-d %B %Y"))

(OUT / "privacy").mkdir(parents=True, exist_ok=True)
(OUT / "privacy" / "index.html").write_text(page("/privacy/", "Privacy policy | Vyomastra and CodingCush Games by Evolvcode Solutions",
    "Privacy policy for Vyomastra: Space Shooter and the other CodingCush games by Evolvcode Solutions. What CodingCush Games stores when you play as a guest or with an account, how Google and Facebook sign-in is used, and how to delete your account and data.",
    PRIVACY_BODY, [ORG, {"@type": "WebPage", "@id": SITE + "/privacy/", "url": SITE + "/privacy/", "name": "Privacy policy", "isPartOf": {"@id": SITE + "/#website"}, "dateModified": TODAY}]))


DELETE_BODY = """<nav class="crumbs" aria-label="Breadcrumb"><a href="/">Games</a> / Delete your account</nav>
<section class="prose" aria-labelledby="del-h">
  <h1 id="del-h">Delete your Vyomastra or Type Master account and data</h1>
  <p class="lead">For <b>Vyomastra: Space Shooter</b> (Google Play app com.codingcush.vyomastra), <b>CodingCush Type Master</b> (Google Play app com.codingcush.typemaster) and the other CodingCush games, by <b>Evolvcode Solutions</b> (Evolvcode Solutions Pvt. Ltd.), the developer named on Google Play. Last updated __TODAY__.</p>
  <p>Vyomastra, Type Master and the other CodingCush games share one optional account. Deleting it deletes it for every game. If you only ever played as a guest, nothing about you is on our server: uninstall the app or clear the site data and it is all gone.</p>

  <h2>Delete it yourself (straight away)</h2>
  <ol>
    <li>Open Vyomastra, in the app or at <a href="/vyomastra/">games.codingcush.com/vyomastra</a> in any browser (you do not need the app installed).</li>
    <li>Choose <b>Account</b> from the main menu and sign in.</li>
    <li>Choose <b>Delete my account</b> and confirm.</li>
  </ol>
  <p><b>In CodingCush Type Master</b> (the app, or <a href="/typemaster/">games.codingcush.com/typemaster</a> in any browser): sign in, open <b>Profile</b>, then <b>Settings</b>, then <b>Delete my account</b>, and confirm.</p>

  <h2>Or ask us to delete it</h2>
  <p>If you cannot sign in, email <a href="mailto:evolvcode@gmail.com?subject=Delete%20my%20Vyomastra%20account">evolvcode@gmail.com</a> from the email address of the account, with the subject "Delete my Vyomastra account" (or "Delete my Type Master account"). We delete it within 7 days and reply to confirm. You can also ask us to delete only some data (for example your profile photo, city, country and age, or your leaderboard scores) and keep the account.</p>

  <h2>What is deleted</h2>
  <ul>
    <li>Your email address, password hash and sign-in tokens.</li>
    <li>Your pilot name, username, profile photo, city, country and age.</li>
    <li>Your online save: progress, unlocked ships and paints, medals and best scores.</li>
    <li>Your Type Master progress: lessons, stars, XP, streak, avatar, settings and your place in the weekly league.</li>
    <li>All your scores on the leaderboards.</li>
    <li>Your CodingCush wallet (CC coins and diamonds) and its history.</li>
  </ul>

  <h2>What is kept, and for how long</h2>
  <ul>
    <li>Daily database backups are kept for 14 days, so your data can remain in a backup for up to 14 days after deletion, and is then gone.</li>
    <li>Anonymous daily counts (such as how many missions were played) and error reports stay, because they contain nothing that identifies you.</li>
    <li>Progress saved on your device stays until you uninstall the app or clear the site data.</li>
  </ul>
  <p>To also remove our access from your Google or Facebook account, use the "apps with access" page in that account's settings. More detail is in the <a href="/privacy/">privacy policy</a>.</p>
</section>""".replace("__TODAY__", date.today().strftime("%-d %B %Y"))

(OUT / "delete-account").mkdir(parents=True, exist_ok=True)
(OUT / "delete-account" / "index.html").write_text(page("/delete-account/", "Delete your Vyomastra account and data | Evolvcode Solutions",
    "How to delete your Vyomastra: Space Shooter account and data (and your CodingCush Games account), by Evolvcode Solutions: in the app, in a browser, or by email.",
    DELETE_BODY, [ORG, {"@type": "WebPage", "@id": SITE + "/delete-account/", "url": SITE + "/delete-account/", "name": "Delete your Vyomastra account and data", "isPartOf": {"@id": SITE + "/#website"}, "dateModified": TODAY}]))


# ---------------------------------------------------------------- Vyomastra Mini (Chrome extension)
MINI_STORE = ""  # Chrome Web Store link, filled in once the listing is approved
MINI_BTN = (f'<a class="btn" href="{MINI_STORE}" rel="noopener">Add to Chrome, it\'s free</a>' if MINI_STORE
            else '<span class="btn" aria-disabled="true">Coming soon to the Chrome Web Store</span>')
MINI_SHOTS = [("Gameplay above the moon with power-ups", 1), ("Boss fight against the Hive Queen", 2), ("Weapons at full power in Scrap Sea", 3), ("Main menu with the daily challenge", 4), ("Hangar with three ships", 5)]
mini_body = f"""
<p class="crumbs"><a href="/">Games</a> › <a href="/vyomastra/">Vyomastra</a> › Vyomastra Mini</p>
<div class="hero">
  <div>
    <span class="tag">Chrome extension · Free</span>
    <h1>Vyomastra Mini</h1>
    <p class="lead">A pocket version of Vyomastra that lives in your Chrome toolbar. Click the icon and you are flying in a second: blast enemy waves, grab power-ups and beat 8 bosses. It works offline, needs no account and shows no ads.</p>
    {MINI_BTN}<a class="btn ghost" href="/vyomastra/play/">▶ Play the full game</a>
  </div>
  <div class="shot" style="aspect-ratio:1280/800"><img src="/assets/vyomastra-mini-1.webp" width="1280" height="800" alt="Vyomastra Mini gameplay: a blue fighter firing at enemies above a moon" fetchpriority="high"></div>
</div>

<section aria-labelledby="mini-shots-h">
  <h2 id="mini-shots-h">Screenshots</h2>
  <div class="grid" style="grid-template-columns:repeat(auto-fill,minmax(min(400px,100%),1fr))">{"".join(f'<img src="/assets/vyomastra-mini-{n}.webp" width="1280" height="800" alt="{a}" loading="lazy" style="border-radius:14px;border:1px solid var(--line)">' for a, n in MINI_SHOTS[1:])}</div>
</section>

<section class="cols" aria-label="Install and play">
  <div class="panel">
    <h3>How to install</h3>
    <ol class="steps">
      <li>Open Vyomastra Mini on the Chrome Web Store and choose <b>Add to Chrome</b>.</li>
      <li>Click the puzzle icon in the toolbar and <b>pin</b> Vyomastra Mini so it is always one click away.</li>
      <li>Click the ship icon (or press <kbd>Alt</kbd> + <kbd>Shift</kbd> + <kbd>V</kbd>) to play.</li>
    </ol>
  </div>
  <div class="panel">
    <h3>How to play</h3>
    <ol class="steps">
      <li><b>Move</b> with the arrow keys or <kbd>W</kbd> <kbd>A</kbd> <kbd>S</kbd> <kbd>D</kbd>, or drag with the mouse. Your ship fires on its own.</li>
      <li>Collect <b>P</b> for more guns, <b>S</b> for a shield, <b>M</b> for homing missiles and <b>+</b> for an extra life.</li>
      <li>Survive each sector, then beat its boss. <kbd>P</kbd> pauses, <kbd>M</kbd> mutes, and the expand button opens a bigger window in a tab.</li>
    </ol>
  </div>
</section>

<section class="prose" aria-labelledby="mini-faq-h">
  <h2 id="mini-faq-h">Questions</h2>
  <details><summary>Is it free?</summary><p>Yes. There are no ads, no purchases and no account.</p></details>
  <details><summary>What does it need access to?</summary><p>Only Chrome's storage, to keep your best score, unlocked ships and settings on your computer. It cannot read the websites you visit.</p></details>
  <details><summary>If I close the popup, do I lose my run?</summary><p>No. The game saves your run as you play, and <b>Continue</b> on the menu picks it up from the start of the sector you were in.</p></details>
  <details><summary>How is it different from the full Vyomastra?</summary><p>Vyomastra Mini is a quick endless mode made for short breaks. The <a href="/vyomastra/">full game</a> has fourteen designed missions, five weapons, paints, cloud saves and a global leaderboard.</p></details>
  <p>Privacy: <a href="/vyomastra-mini/privacy/">Vyomastra Mini privacy policy</a>.</p>
</section>
"""
(OUT / "vyomastra-mini").mkdir(parents=True, exist_ok=True)
(OUT / "vyomastra-mini" / "index.html").write_text(page("/vyomastra-mini/", "Vyomastra Mini: free space shooter Chrome extension",
    "Vyomastra Mini is a free arcade space shooter that lives in your Chrome toolbar. Blast enemy waves, grab power-ups and beat 8 bosses. Works offline, no account, no ads.",
    mini_body, [ORG, {"@type": "SoftwareApplication", "name": "Vyomastra Mini", "applicationCategory": "GameApplication", "operatingSystem": "Chrome",
    "url": SITE + "/vyomastra-mini/", "image": SITE + "/assets/vyomastra-mini-1.webp", "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"}, "publisher": {"@id": "https://codingcush.com/#org"}}]))

MINI_PRIVACY = """<nav class="crumbs" aria-label="Breadcrumb"><a href="/">Games</a> / <a href="/vyomastra-mini/">Vyomastra Mini</a> / Privacy policy</nav>
<section class="prose" aria-labelledby="mpp-h">
  <h1 id="mpp-h">Vyomastra Mini privacy policy</h1>
  <p class="lead">Vyomastra Mini does not collect, send or share any personal data. Last updated __TODAY__.</p>
  <p>Vyomastra Mini is a free Chrome extension made by CodingCush. This policy covers only the extension. The website games.codingcush.com has its own <a href="/privacy/">privacy policy</a>.</p>
  <h2>What the extension stores</h2>
  <p>The extension saves the following <b>only on your own computer</b>, in Chrome's extension storage:</p>
  <ul>
    <li>Your best score and your best score in today's daily challenge.</li>
    <li>Simple totals: runs played, enemies destroyed and bosses beaten.</li>
    <li>Your chosen ship and your settings (sound, music, auto-fire, screen shake).</li>
    <li>While you play, a snapshot of the current run (score, sector, lives and power level), so you can continue after the popup closes. It is removed when the run ends or Chrome closes.</li>
  </ul>
  <p>None of this is sent to us or to anyone else. You can erase it any time with <b>Settings → Reset progress</b>, or by removing the extension.</p>
  <h2>What the extension does not do</h2>
  <ul>
    <li>It does not collect your name, email, location, browsing history or any other personal information.</li>
    <li>It does not read or change the websites you visit. Its only permission is <b>storage</b>.</li>
    <li>It has no ads, no analytics, no tracking and no remote code. All game files are inside the extension and it works offline.</li>
    <li>It does not sell or transfer any data, because it has none to give.</li>
  </ul>
  <h2>Links</h2>
  <p>The menu has a link to the full Vyomastra game on games.codingcush.com. It opens only if you click it, and that site's <a href="/privacy/">privacy policy</a> then applies.</p>
  <h2>Changes and contact</h2>
  <p>If this policy changes, the date at the top changes with it. Questions: Evolvcode Solutions, <a href="mailto:evolvcode@gmail.com">evolvcode@gmail.com</a>, or the <a href="https://codingcush.com/contact">CodingCush contact page</a>.</p>
</section>""".replace("__TODAY__", date.today().strftime("%-d %B %Y"))
(OUT / "vyomastra-mini" / "privacy").mkdir(parents=True, exist_ok=True)
(OUT / "vyomastra-mini" / "privacy" / "index.html").write_text(page("/vyomastra-mini/privacy/", "Privacy policy | Vyomastra Mini Chrome extension",
    "Vyomastra Mini stores your scores and settings only on your own computer. It collects no personal data, has no tracking and its only permission is storage.",
    MINI_PRIVACY, [ORG, {"@type": "WebPage", "@id": SITE + "/vyomastra-mini/privacy/", "url": SITE + "/vyomastra-mini/privacy/", "name": "Vyomastra Mini privacy policy", "dateModified": TODAY}]))

# ---------------------------------------------------------------- Devbhoomi Drive (/devbhoomi-drive/)
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import devbhoomi_page
DD = devbhoomi_page.build(page, SITE, ORG, TODAY, OUT)
import ludo_page
LUDO = ludo_page.build(page, SITE, ORG, TODAY, OUT, download_card, ICON_PHONE, ICON_PC)

(OUT / "admin").mkdir(parents=True, exist_ok=True)
# The admin tools now live in the CodingCush admin panel (Admin > Games); this address points there.
ADMIN_HOME = "https://codingcush.com/admin/games"
(OUT / "admin" / "index.html").write_text(f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="robots" content="noindex, nofollow">
<meta http-equiv="refresh" content="0; url={ADMIN_HOME}"><title>Admin moved | CodingCush Games</title></head>
<body><p>The games admin is now in the CodingCush admin panel: <a href="{ADMIN_HOME}">{ADMIN_HOME}</a></p></body></html>
""")

(OUT / "404.html").write_text(page("/404.html", "Page not found | CodingCush Games", "This page does not exist.",
    '<section><h1>Page not found</h1><p class="lead">That page does not exist. The games are on the home page.</p><a class="btn" href="/">All games</a></section>', [ORG]).replace("index, follow, max-image-preview:large", "noindex"))

(OUT / "site.webmanifest").write_text(json.dumps({"name": "CodingCush Games", "short_name": "CC Games", "start_url": "/", "display": "browser",
    "background_color": "#070b1a", "theme_color": "#070b1a",
    "icons": [{"src": "/icon-192.png", "sizes": "192x192", "type": "image/png"}, {"src": "/icon-512.png", "sizes": "512x512", "type": "image/png"}]}, indent=1))
(OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nDisallow: /api/\nDisallow: /admin/\n\nSitemap: {SITE}/sitemap.xml\n")
urls = ["/", "/devbhoomi-drive/", "/vyomastra/", "/privacy/", "/delete-account/", "/vyomastra-mini/", "/vyomastra-mini/privacy/", "/mindquiver/", "/ludo-3d/"]
(OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + "".join(f"  <url><loc>{SITE}{u}</loc><lastmod>{TODAY}</lastmod></url>\n" for u in urls) + "</urlset>\n")
(OUT / "llms.txt").write_text(f"""# CodingCush Games

> Free games that run in the web browser, made with the Godot 4 engine by CodingCush (codingcush.com). Playable in the browser with nothing to install, or downloadable for Android, Windows and macOS to play offline. No real-money purchases. A free account saves progress online and posts scores to a global leaderboard.

## Games

- [Devbhoomi Drive]({SITE}/devbhoomi-drive/): free 3D driving game on the real mountain road from Kathgodam to Nainital (National Highway 109, 33.9 km, 14 hairpin bends) in Uttarakhand, India, built from SRTM elevation data and OpenStreetMap. Play it in the browser at {SITE}/devbhoomi/ or download it for Android (APK), Windows and macOS (version {DD["version"]}; the apps update themselves). Not a race: drive at your own pace. {" ".join(t + ": " + re.sub("<[^>]+>", "", d) for t, d in DD["features"])}
- [Vyomastra]({SITE}/vyomastra/): free vertical space shooter. Five weapons (Blaster, Rapid, Heavy, Wide, Pierce), boss fights, six ships (Arrow, Bulwark, Wisp, Garuda, Vajra, Agni) each with five upgrades (fire rate, firepower, shield, magnet, engine), 14 paint colours, a daily reward wheel, coins and diamonds, global leaderboard. Plays with touch, mouse, keyboard or gamepad. Fourteen levels are playable (Low Orbit, Rock Belt, Ice Moon, Storm Giant, The Hive, Scrap Sea, Armada, The Core, Black Sun, Prism Nebula, Warp Rift, Leviathan Reef, Iron Citadel and Brahmand Gate). In Rock Belt, large asteroids cannot be destroyed and must be dodged. In Ice Moon, frost shots freeze the ship (slower movement and firing) instead of costing a life; a second freeze while frozen costs a life. In Storm Giant, gusts of wind push the ship sideways and lightning strikes a column of the screen about a second after a flickering warning line appears. In The Hive, captured pilots drift down wrapped in green webs: shooting or touching the web frees them for score and coins, and every third rescue drops an extra life. In Scrap Sea, a cargo ship flies ahead of the player: raiders line up above it and dive, scrap dents it and snipers fire yellow shots at it; if its hull reaches zero the mission is lost, and the hull slowly repairs itself when left alone. In Armada, every enemy that leaves the bottom of the screen alive weakens a defence line of 12 points (a frigate costs 3); at zero the mission is lost. Two computer-flown wingmen fly beside the player and fire with them. In The Core, the final boss cannot be damaged while shield nodes circle it; destroying every node opens it for about eight seconds, after which the nodes return, one more each time (up to five). It has three stages that add frost, lightning, spiral fire, wind and mites. In Black Sun, phantoms fade out of sight and cannot be hit while cloaked, lancers stop and fire a beam straight down after a red warning line, gravity pulls the ship toward the eclipsed sun, and the boss Rahu adds rings, summoned phantoms and three-way beam sweeps in its last stage. In Prism Nebula, reflectors bounce shots back while their mirror is shut, and the boss Mayavi hides among copies of itself; only the real one glows, and a copy shatters into a ring of shots when hit. In Warp Rift, a red arrow at the bottom edge warns of an ambusher coming up from behind, blinkers jump to a marked ring, and the boss Kaal Chakra sweeps clock hands of fire, makes bubbles of slow time and fires rings that rewind back to it. In Leviathan Reef, spore pods burst into seeking seedlings, jellies split in two, and the sea-dragon boss Makara's head is armoured while more than two of its seven body segments live. In Iron Citadel, bastions track the ship with twin cannon, minelayers drop mines that blink red and burst, and the boss Tripura is shielded until its three flying cities are destroyed. In Brahmand Gate, tether pairs carry a beam between them that hurts once it glows, guardians are shielded by orbiting orbs, and the final boss Mahasura mirrors the ship's position and uses the attacks of earlier bosses.
- [Mindquiver]({SITE}/mindquiver/): free arrow puzzle (early test build, browser). Every arrow leaves the board in the direction it points if its way is clear; tap them out in the right order with three lives. 165 levels, 10 puzzles each, every level on a board cut to its own picture; a Mind Map of 33 zones, stars and Brain Power ranks, a time to beat for the third star, pinch to zoom, a Zen mode with no lives, and settings for sound, vibration, theme and language (English, Hinglish, Spanish, French, German). Progress is saved in the browser; no account yet.
- [Ludo 3D]({SITE}/ludo-3d/): free Ludo board game for Android (APK) and Windows, download only, works offline, no ads and no account. A real physics dice (tap to roll, or hold and swipe to throw), easy and smart computer players, 1 to 4 players on one device, automatic save and Continue. Rules: leave the yard on a six; captures; eight safe squares; an extra turn for a six, a capture or reaching home; three sixes end the turn; exact number to reach home. Built from scratch in a free Godot 4 course in Hindi (English audio track and subtitles) with full source code: https://codingcush.com/ludo-game-godot-4-full-course-hindi

## Apps

- [W3Converter: Offline PDF Tools](https://play.google.com/store/apps/details?id=com.w3converter.app): free Android app (Google Play, package com.w3converter.app) by Evolvcode Solutions. Scan documents with the camera, images to PDF, merge, split, organise (reorder, rotate, delete pages), compress, sign, password-protect (AES-256) and unlock PDFs. Works fully offline: it has no internet permission and no account, so files never leave the phone. Privacy: {SITE}/privacy/#w3converter

## Facts

- Price: free. Coins and diamonds are earned only by playing.
- Platform: current Chrome, Edge, Firefox or Safari on a phone, tablet, laptop or desktop computer.
- Controls (Devbhoomi Drive): W A S D or arrow keys to drive, Shift turbo, Q auto drive, V switch between the 4x4 and the bike, F get out or in, R back to the road, C camera view, E viewpoint, P photo mode, Esc pause; on touch screens arrow and brake buttons, a thumb stick or tilt steering, and an AUTO button.
- Controls (Vyomastra): on touch screens drag to move (fires automatically); with a mouse the ship follows the cursor and the left button fires; arrow keys or WASD to move, Space or J to fire, Esc or P to pause; gamepad supported.
- Accounts: optional; email and password, or Google or Facebook sign-in, inside each game under Account. Accounts can be deleted there too.
- Privacy policy: {SITE}/privacy/
- Publisher: CodingCush, https://codingcush.com/
""")
print("built", sorted(p.name for p in OUT.iterdir()))
