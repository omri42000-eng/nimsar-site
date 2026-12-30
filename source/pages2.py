# article pages, share pages, sitemap. Runs inside build2.py
from pages_content import IMG
acss=ff+cmin('''*{box-sizing:border-box;margin:0}
:root{--sign:#00593f;--sea:#003f3a;--line:#ffc61a;--ink:#14211d;--mute:#4d5f58;--paper:#edf1ee;--rule:#c6d1cb;--disp:"Miriam Libre",Arial,sans-serif}
html{-webkit-text-size-adjust:100%}
body{background:#fff;color:var(--ink);font:400 18px/1.7 "IBM Plex Sans Hebrew",Arial,sans-serif;text-align:right;-webkit-tap-highlight-color:transparent}
h1,h2,h3{font-family:var(--disp);font-weight:700;line-height:1.12;text-wrap:balance}img,svg{display:block}
a{color:var(--sign);text-underline-offset:4px}:focus-visible{outline:3px solid var(--line);outline-offset:3px}
.w{max-width:1180px;margin-inline:auto;padding-inline:clamp(20px,5vw,48px)}
header{color:#fff;background:var(--sign)}
.top{display:flex;justify-content:space-between;align-items:center;padding-block:14px;min-height:66px}
.top .lg svg{height:44px;width:auto}
.tel{display:flex;align-items:center;gap:9px;color:#fff;font-weight:600;font-size:18px;text-decoration:none;min-height:44px}.tel svg{width:22px;height:22px;color:var(--line)}
.head{padding-block:18px 30px}
h1{font-size:clamp(39px,6vw,72px);line-height:1.04}.lead{margin-top:16px;font-size:clamp(18px,2vw,22px);line-height:1.5;color:#e3efe9;max-width:32em}
.shot{background:var(--sea);overflow:hidden}.shot img{width:100%;height:auto;aspect-ratio:4/3;object-fit:cover;object-position:50% 78%}
main{display:grid;gap:40px;padding-block:40px 56px}
article{max-width:680px}article h2{font-size:clamp(28px,3.2vw,38px);margin:52px 0 14px}article h2:first-child{margin-top:0}
article p{margin-block:14px}article ul,article ol{padding:0 22px 0 0;margin-block:16px}article li{margin-block:10px;padding-inline-start:4px}article li::marker{color:var(--sign);font-weight:600}
.tbl{margin-block:20px;border:3px solid var(--ink);border-radius:12px;overflow:hidden;overflow-x:auto}table{border-collapse:collapse;width:100%;font-size:17px;line-height:1.45}th,td{text-align:right;padding:13px 16px;vertical-align:top}td+td,th+th{border-inline-start:1px solid var(--rule)}tbody tr+tr td{border-top:1px solid var(--rule)}thead th{background:var(--ink);color:#fff;font-weight:600}tbody td:first-child{font-weight:600}
blockquote{background:#dff3e6;border-radius:3px 16px 16px 16px;border-start-start-radius:3px;border-start-end-radius:16px;padding:16px 20px;margin-block:18px}.note{color:var(--mute);font-size:16px}
article .deal{background:var(--line);border-radius:14px;padding:22px 24px 24px;margin:0 0 44px;font-size:19px;line-height:1.5}.deal b{display:block;font:700 clamp(27px,3vw,34px)/1.15 var(--disp);margin-bottom:8px}
.cta{background:var(--sign);color:#fff;border-radius:18px;padding:10px;margin-block:44px}
.cta>div{border:3px solid #fff;border-radius:10px;padding:22px 20px}.cta b{font:700 28px/1.12 var(--disp);display:block}.cta p{margin:10px 0 0;font-size:17px;line-height:1.5}
.btn{display:flex;align-items:center;justify-content:center;gap:10px;background:var(--line);color:var(--ink);font-weight:600;font-size:18px;line-height:1.2;text-decoration:none;border-radius:8px;min-height:54px;padding:10px 16px}.btn svg{width:24px;height:24px;flex:none}.cta .btn{margin-top:18px}.btn.g{background:var(--sign);color:#fff}
aside{display:none}
nav.more{background:var(--paper);padding-block:52px}nav.more h2{font-size:clamp(30px,3.6vw,44px)}nav.more ul{list-style:none;padding:0;margin-top:24px}nav.more a{display:block;border-top:2px solid var(--ink);padding:16px 0 17px;text-decoration:none;color:inherit}nav.more b{display:block;font:700 clamp(21px,2vw,25px)/1.25 var(--disp)}nav.more span{display:block;margin-top:3px;font-size:17px;line-height:1.5;color:var(--mute)}
footer{background:#1b1f1e;color:#c6cfca;padding-block:28px 104px;font-size:16px}footer a{color:#fff}
.bar{display:grid;grid-template-columns:1fr 1fr;gap:10px;position:fixed;inset:auto 0 0;padding:10px 14px calc(10px + env(safe-area-inset-bottom));background:#fff;box-shadow:0 -1px 0 var(--rule),0 -12px 30px -18px rgb(0 0 0/.4);z-index:9}.bar .btn{min-height:52px;padding:8px}
@media (hover:hover){.btn:hover{background:#ffd552}.btn.g:hover{background:#00704f}nav.more a:hover b{color:var(--sign);text-decoration:underline;text-underline-offset:5px}}
@media(min-width:901px){
header{position:relative;overflow:hidden}.hd{display:grid;grid-template-columns:minmax(0,1.02fr) minmax(0,1fr);min-height:min(600px,46vw)}.hd .in{padding-inline:max(48px,calc((100vw - 1180px)/2 + 48px)) 40px;display:flex;flex-direction:column}.hd .in .w{padding:0;margin:0;width:100%}.hd .in .head{margin-block:auto;padding-block:24px 56px}.top{padding-block:22px}.tel{font-size:20px}.top .lg svg{height:54px}
.shot img{height:100%;aspect-ratio:auto}
main{grid-template-columns:minmax(0,1fr) 310px;gap:clamp(48px,7vw,96px);padding-block:76px 90px;align-items:start}aside{display:block;position:sticky;top:24px}aside .cta{margin:0}article>.cta{display:none}
nav.more ul{columns:2;column-gap:56px}nav.more li{break-inside:avoid}.bar{display:none}footer{padding-bottom:28px}}
@media print{header .shot,aside,nav,footer,.cta{display:none}}''')
AV=hashlib.md5(acss.encode()).hexdigest()[:8]; open(OUT+'s.css','w').write(acss)
wa='https://wa.me/972508333003?text='+quote('היי נמסר, אני רוצה להזמין משלוח.\nמאיפה: \nלאן: \nמה שולחים: ')
W,T=ico('whatsapp-logo'),ico('phone')
cta=f'<div class="cta"><div><b>צריכים שליח?</b><p>כתבו מאיפה, לאן ומה שולחים. מחיר לפני שהשליח יוצא. ימים א׳ עד ה׳, 11:00 עד 20:00.</p><a class="btn" href="{wa}" target="_blank" rel="noopener">{W}לכתוב בוואטסאפ</a></div></div>'
ALT={'law_w':'מעטפה חומה עם תווית של נמסר, הסכם ועט','moto':'חבילות קטנות בתוך ריבוע צהוב שמסומן על הכביש','road_w':'כביש בשקיעה ולידו שלט צהוב שכתוב עליו נמסר','biz':'קרטונים ושני דיסקי בלם','priv':'חבילה עם סרט ירוק וצרור מפתחות'}
SZ={'law_w':(1500,1620),'moto':(1080,1350),'biz':(1080,1620),'priv':(1080,1620),'road_w':(2200,1100)}
SERV={'orchei-din','tel-aviv-hasharon','darom','asakim-vechanuyot','shaliach-baerev','ashdod-yavne-gderot'}
for k in ORDER:
    t,d,h1,lead,a_,b_,body=P[k]; im=IMG[k]
    if im=='map':
        for x in(780,1400):
            sp=f'r3d/map-{k}-{x}.png'; o=f'{OUT}img/{k}-{x}.webp'
            if os.path.exists(sp): i=Image.open(sp).convert('RGB'); i.resize((x,round(x*i.height/i.width)),Image.LANCZOS).save(o,quality=82,method=6)
        shot=f'<img src="/img/{k}-1400.webp" srcset="/img/{k}-780.webp 780w, /img/{k}-1400.webp 1400w" sizes="(min-width:901px) 50vw, 100vw" width="1400" height="1050" alt="מפה עם המסלול בין {a_} ל{b_}" fetchpriority="high">'
    else: shot=pic(im,*SZ[im],'(min-width:901px) 50vw, 100vw',ALT[im],True)
    parts=body.split('<h2>'); mid=min(3,len(parts)-1); body='<h2>'.join(parts[:mid])+cta+'<h2>'+'<h2>'.join(parts[mid:])
    more=''.join(f'<li><a href="/{o}"><b>{P[o][2]}</b><span>{HOOK[o]}</span></a></li>' for o in ORDER if o!=k)
    node={"@type":"Service","name":h1,"provider":{"@id":B+"#business"},"description":d,"areaServed":AREAS} if k in SERV else {"@type":"Article","headline":h1,"description":d,"datePublished":"2026-12-30","author":{"@id":B+"#business"},"image":B+f"img/{k}.jpg"}
    j={"@context":"https://schema.org","@graph":[biz,{"@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1,"name":"נמסר שליחויות","item":B},{"@type":"ListItem","position":2,"name":h1,"item":B+k}]},node]}
    open(OUT+k+'.html','w').write(f'''<!doctype html>
<html lang="he" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{t} | נמסר שליחויות</title><meta name="description" content="{html.escape(d)}"><link rel="canonical" href="{B}{k}">
<meta property="og:type" content="article"><meta property="og:locale" content="he_IL"><meta property="og:url" content="{B}{k}"><meta property="og:title" content="{t}"><meta property="og:description" content="{html.escape(d)}"><meta property="og:image" content="{B}img/{k}.jpg?2"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="theme-color" content="#00593f"><link rel="preload" href="/f/m-hebrew.woff2" as="font" type="font/woff2" crossorigin><link rel="stylesheet" href="/s.css?{AV}"><script type="application/ld+json">{json.dumps(j,ensure_ascii=False)}</script></head><body>
<header class="hd"><div class="in"><div class="w top"><a class="lg" href="/" aria-label="נמסר, לדף הבית">{logo}</a><a class="tel" href="tel:0508333003">{T}<span dir="ltr">050-833-3003</span></a></div>
<div class="w head"><h1>{h1}</h1><p class="lead">{lead}</p></div></div><div class="shot">{shot}</div></header>
<main class="w"><article>{body}</article><aside>{cta}</aside></main>
<nav class="more" aria-label="עוד באתר"><div class="w"><h2>כדאי לדעת לפני ששולחים</h2><ul>{more}</ul></div></nav>
<footer><div class="w">נמסר שליחויות, משלוחי אקספרס במרכז ובדרום. <a href="/">לדף הבית</a></div></footer>
<nav class="bar" aria-label="הזמנה מהירה"><a class="btn" href="{wa}" target="_blank" rel="noopener">{W}וואטסאפ</a><a class="btn g" href="tel:0508333003">{T}להתקשר</a></nav></body></html>''')
SH={'offices':('מסמך שחייב להגיע? שליח מוסר ישר לידיים','משלוחי אקספרס למשרדים, עד 20:00'),'business':('הלקוח רוצה היום? תגידו כן','משלוחי אקספרס לעסקים ולחנויות, עד 20:00'),'people':('המפתח נשאר אצל ההורים? שליח יביא אותו','משלוחי אקספרס מדלת לדלת, עד 20:00')}
for k,(t,d) in SH.items():
    open(OUT+k+'.html','w').write(f'<!doctype html><html lang="he" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{t} | נמסר</title><meta name="robots" content="noindex"><meta name="description" content="{d}"><meta property="og:type" content="website"><meta property="og:locale" content="he_IL"><meta property="og:url" content="{B}{k}"><meta property="og:title" content="{t}"><meta property="og:description" content="{d}"><meta property="og:image" content="{B}og-{k}.jpg?2"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta http-equiv="refresh" content="0;url=/"></head><body><p>עוברים לאתר. <a href="/">נמסר שליחויות</a></p></body></html>')
open(OUT+'sitemap.xml','w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'<url><loc>{B}{u}</loc><lastmod>2026-12-30</lastmod></url>\n' for u in ['']+ORDER)+'</urlset>\n')
open(OUT+'robots.txt','w').write(f'User-agent: *\nAllow: /\nSitemap: {B}sitemap.xml\n')
open(OUT+'google56180aa3e518b028.html','w').write('google-site-verification: google56180aa3e518b028.html')
