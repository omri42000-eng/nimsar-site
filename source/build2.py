# builds everything into site_out/ : home, article pages, share pages, styles, scripts, images
import subprocess,re,os,json,shutil,hashlib,html,glob
from urllib.parse import quote
NM='node_modules/'
def ico(n):
    s=open(NM+f'@phosphor-icons/core/assets/fill/{n}-fill.svg').read(); return re.sub(r'<svg [^>]*>','<svg viewBox="0 0 256 256" fill="currentColor" aria-hidden="true">',s)
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
def word(txt,fill,x0=74,w=142,base=59):
    f=TTFont(NM+'@fontsource/miriam-libre/files/miriam-libre-hebrew-700-normal.woff2');gs=f.getGlyphSet();cm=f.getBestCmap();p=SVGPathPen(gs,ntos=lambda v:('%.1f'%v).rstrip('0').rstrip('.'))
    k0=142/sum(gs[cm[ord(c)]].width for c in 'נמסר'); tot=sum(gs[cm[ord(c)]].width for c in txt)*k0; xx=x0+(w-tot)/2
    for c in reversed(txt): g=gs[cm[ord(c)]]; g.draw(TransformPen(p,(k0,0,0,-k0,xx,base)));xx+=g.width*k0
    return f'<path d="{p.getCommands()}" fill="{fill}"/>'
def sign(txt,fill,ink,brd,chk,mark='M29 41.500l8.500 8.500 17-18',cls=''):
    return f'<svg viewBox="0 0 236 80"{cls}><path d="M34 0H228a8 8 0 0 1 8 8V72a8 8 0 0 1-8 8H34a8 8 0 0 1-6.300-3L1.600 44a6.500 6.500 0 0 1 0-8L27.700 3A8 8 0 0 1 34 0Z" fill="{fill}"/><path d="M36.500 6H226a4 4 0 0 1 4 4V70a4 4 0 0 1-4 4H36.500a5 5 0 0 1-3.900-1.900L9 42a3.200 3.200 0 0 1 0-4L32.600 7.900A5 5 0 0 1 36.500 6Z" fill="none" stroke="{brd}" stroke-width="3"/>{word(txt,ink)}<path d="{mark}" fill="none" stroke="{chk}" stroke-width="7"/></svg>'
done=sign('נמסר','#ffc61a','#14211d','#14211d','#14211d'); going=sign('בדרך','#00593f','#fff','#fff','#ffc61a','M58 40H30M41 28L29 40l12 12')
logo=sign('נמסר','#00593f','#fff','#fff','#ffc61a').replace('<svg ','<svg role="img" aria-label="נמסר" ')
arr=done.replace('<svg ','<svg class="arr" role="img" aria-label="נמסר" ')
tick='<svg viewBox="0 0 28 24" aria-hidden="true"><path d="M3 12l8 8L25 4" fill="none" stroke="currentColor" stroke-width="5"/></svg>'
goarrow='<svg viewBox="0 0 40 28" aria-hidden="true"><path d="M38 14H5M16 3L5 14l11 11" fill="none" stroke="currentColor" stroke-width="5"/></svg>'
OUT=os.environ.get('OUT','site_out/')
os.makedirs(OUT+'f',exist_ok=True);os.makedirs(OUT+'img',exist_ok=True)
F={'m':('Miriam Libre',700,'@fontsource/miriam-libre/files/miriam-libre-%s-700-normal.woff2'),'p4':('IBM Plex Sans Hebrew',400,'@fontsource/ibm-plex-sans-hebrew/files/ibm-plex-sans-hebrew-%s-400-normal.woff2'),'p6':('IBM Plex Sans Hebrew',600,'@fontsource/ibm-plex-sans-hebrew/files/ibm-plex-sans-hebrew-%s-600-normal.woff2')}
ff=''
for k,(fam,w,p) in F.items():
    for s,r in (('hebrew','U+0307-0308,U+0590-05FF,U+200C-2010,U+20AA,U+25CC,U+FB1D-FB4F'),('latin','U+0000-00FF,U+2013-2026,U+20AC,U+2122')):
        shutil.copy(NM+p%s,f'{OUT}f/{k}-{s}.woff2'); ff+=f"@font-face{{font-family:'{fam}';font-weight:{w};font-display:swap;src:url(/f/{k}-{s}.woff2) format('woff2');unicode-range:{r}}}\n"
# ---- pictures: rendered PNG -> webp at two widths + jpg fallback
from PIL import Image
import grade
def pic(name,w,h,sizes,alt,eager=False,cls=''):
    ws=sorted({min(w,x) for x in (720,w)}); sp=grade.path(name)
    if sp: im=grade.load(name); st=os.path.getmtime(sp)
    for x in ws if sp else ():
        o=f'{OUT}img/{name}-{x}.webp'
        if not os.path.exists(o) or os.path.getmtime(o)<st: im.resize((x,round(x*h/w)),Image.LANCZOS).save(o,quality=80,method=6)
    v=hashlib.md5(open(f'{OUT}img/{name}-{ws[-1]}.webp','rb').read()).hexdigest()[:6]
    return f'<img src="/img/{name}-{ws[-1]}.webp?{v}" srcset="'+', '.join(f'/img/{name}-{x}.webp?{v} {x}w' for x in ws)+f'" sizes="{sizes}" width="{w}" height="{h}" alt="{alt}"'+('' if eager else ' loading="lazy" decoding="async"')+'>'
def srcset(name,w,h):
    t=pic(name,w,h,'100vw','');return re.search(r'srcset="([^"]+)"',t).group(1)
B='https://nimsarexpress.netlify.app/'
AREAS=["אשדוד","יבנה","גדרה","גן יבנה","עשרת","כפר אביב","כפר מרדכי","מישר","משגב דב","שדמה","גן הדרום","רחובות","ראשון לציון","תל אביב","רמת גן","חולון","פתח תקווה","הרצליה","נתניה","אשקלון","קריית גת","באר שבע"]
biz={"@type":"LocalBusiness","@id":B+"#business","name":"נמסר שליחויות","description":"משלוחי אקספרס באופנוע או ברכב, במרכז ובדרום","url":B,"image":B+"og.jpg","telephone":"+972508333003","openingHoursSpecification":[{"@type":"OpeningHoursSpecification","dayOfWeek":["Sunday","Monday","Tuesday","Wednesday","Thursday"],"opens":"11:00","closes":"20:00"}],"areaServed":AREAS}
FAQ=[('כמה זה עולה?','בוחרים בראש הדף מאיפה ולאן, ורואים מיד מחיר משוער. המחיר הסופי תלוי גם בגודל ובכמה זה דחוף, ואנחנו סוגרים אותו איתכם בהודעה לפני שהשליח יוצא. <a href="/kama-ole-shaliach">כמה עולה שליח אקספרס</a>'),
('תוך כמה זמן מגיע שליח?','תלוי איפה אתם ומה השעה. כתבו לנו עד מתי זה חייב להגיע, ונגיד לכם ביושר אם זה אפשרי, לפני שאתם מזמינים.'),
('איך אדע שהחבילה הגיעה?','אנחנו כותבים לכם כשהיא נמסרה, ולמי.'),
('מה צריך להכין?','חבילה סגורה, כתובת עם קומה וקוד כניסה, וטלפון של מי שמקבל. <a href="/eich-orzim">איך אורזים כך שהכול יגיע שלם</a>'),
('מה אי אפשר לשלוח?','מזומן, חומרים דליקים או מסוכנים, וכל דבר שאסור להחזיק. לא בטוחים? שאלו לפני ההזמנה.'),
('עובדים גם בשישי?','כרגע עובדים בימים א׳ עד ה׳, מ־11:00 עד 20:00. אפשר לכתוב בכל שעה, ונענה כשנפתח.')]
from pages_content import P,ORDER,HOOK
strip=lambda s:re.sub(r'<a .*?</a>','',re.sub(r'<(?!a |/a).*?>','',s)).strip()
subprocess.run(f'rm -f {OUT}app.js {OUT}map*.js {OUT}chunk*.js; npx esbuild src/app.js src/map.js --bundle --splitting --minify --format=esm --charset=utf8 --legal-comments=none --outdir={OUT} --log-level=warning',shell=True,check=True)
for f in glob.glob(OUT+'*.js'): pass
V=hashlib.md5(b''.join(open(f,'rb').read() for f in sorted(glob.glob(OUT+'*.js')))).hexdigest()[:8]
a=open(OUT+'app.js').read(); a=re.sub(r'(["\'])\./map\.js\1',f'"./map.js?v={V}"',a); open(OUT+'app.js','w').write(a)
css=open('src/style.css').read()
def cmin(c): c=re.sub(r'/\*.*?\*/','',c,flags=re.S); return re.sub(r'\s*\n\s*','',c)
h=open('src/index.html').read()
law=f'<picture><source media="(min-width:901px)" srcset="{srcset("law_w",1500,1620)}" sizes="50vw">'+pic('law',1080,1620,'100vw','מעטפה חומה עם תווית של נמסר, הסכם ועט')+'</picture>'
end=f'<picture><source media="(min-width:760px)" srcset="{srcset("road_w",2200,1100)}" sizes="100vw">'+pic('road_p',1080,1620,'100vw','כביש בין שדות בשקיעה, ולידו שלט צהוב שכתוב עליו נמסר')+'</picture>'
h=re.sub(r'<!--IMG (\w+) (\d+) (\d+) (.*?)\|(.*?)-->',lambda m:pic(m[1],int(m[2]),int(m[3]),m[4],m[5]),h)
ld={"@context":"https://schema.org","@graph":[biz,{"@type":"WebSite","name":"נמסר שליחויות","url":B,"inLanguage":"he"},{"@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":strip(x)}} for q,x in FAQ]}]}
R={'/*FONTS*/':ff,'/*CSS*/':cmin(css),'/*LD*/':json.dumps(ld,ensure_ascii=False),'/*V*/':V,'<!--SIGN-DONE-->':done,'<!--SIGN-GO-->':going,'<!--ARR-->':arr,'<!--TICK-->':tick,'<!--GO-->':goarrow,'<!--WA-->':ico('whatsapp-logo'),'<!--MAIL-->':ico('envelope-simple'),'<!--TEL-->':ico('phone'),'<!--IMGLAW-->':law,'<!--IMGEND-->':end,
 '<!--FAQ-->':''.join(f'<details{" open" if i==0 else ""}><summary>{q}</summary><p>{x}</p></details>' for i,(q,x) in enumerate(FAQ)),
 '<!--GUIDES-->':''.join(f'<li><a href="/{k}"><b>{P[k][2]}</b><span>{HOOK[k]}</span></a></li>' for k in ORDER)}
for k,v in R.items(): h=h.replace(k,v)
left=re.findall(r'<!--[A-Z][^>]*-->',h); assert not left,left
open(OUT+'index.html','w').write(h)
exec(open('pages2.py').read())
print('built',len(h)//1024,'KB html',{f:os.path.getsize(f)//1024 for f in glob.glob(OUT+'*.js')})
