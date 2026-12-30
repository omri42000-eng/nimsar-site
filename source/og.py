# link-preview pictures, 1200x630
import re
from playwright.sync_api import sync_playwright
from pages_content import P,ORDER,IMG
import os
exec(open('build2.py').read().split("OUT=os.environ")[0])
OUT=os.environ.get('OUT','site_out/')
ff=''.join(re.findall(r'@font-face\{.*?\}',open(OUT+'index.html').read()))
pos={'law_w':('auto 100%','0 100%'),'biz':('100% auto','50% 96%'),'priv':('100% auto','50% 96%'),'moto':('100% auto','50% 74%'),'van':('100% auto','50% 60%'),'road_w':('auto 118%','18% 60%')}
from PIL import Image
import os,grade
def page(t,sub,img,m=False):
    if m: st=f"background:url(/_og/{img}.jpg) {"72%" if img=="darom" else "46%"} 50%/cover"
    else: st=f"background:url(/_og/{img}.jpg) {pos[img][1]}/{pos[img][0]} no-repeat #0e6145"
    return f'''<!doctype html><html dir=rtl><meta charset=utf8><style>{ff}*{{margin:0;box-sizing:border-box}}body{{width:1200px;height:630px;display:grid;grid-template-columns:640px 560px;background:#00593f;color:#fff;overflow:hidden}}.t{{padding:46px 56px 44px 30px;display:flex;flex-direction:column}}svg{{height:92px;width:auto;align-self:flex-start}}h1{{font:700 78px/1.04 "Miriam Libre";margin-top:auto;text-wrap:balance}}p{{font:600 32px/1.35 "IBM Plex Sans Hebrew";margin-top:22px;color:#e3efe9}}.i{{{st}}}</style><div class=t>{done}<h1>{t}</h1><p>{sub}</p></div><div class=i></div>'''
def wide(t,sub): return f'''<!doctype html><html dir=rtl><meta charset=utf8><style>{ff}*{{margin:0;box-sizing:border-box}}body{{width:1200px;height:630px;background:url(/_og/road_w.jpg) 8% 78%/auto 112%;color:#fff;padding:64px 60px}}h1{{font:700 118px/1 "Miriam Libre"}}p{{font:600 36px/1.35 "IBM Plex Sans Hebrew";margin-top:20px;text-shadow:0 1px 14px rgb(40 55 85/.8)}}</style><h1>{t}</h1><p>{sub}</p>'''
import shutil;shutil.rmtree(OUT+'_og',ignore_errors=True);os.makedirs(OUT+'_og',exist_ok=True)
for n in pos: grade.load(n).save(OUT+f'_og/{n}.jpg',quality=93)
for k in ORDER:
    if IMG[k]=='map': Image.open(f'r3d/map-{k}-780.png').convert('RGB').save(OUT+f'_og/{k}.jpg',quality=93)
Z='אשדוד, יבנה, גדרה, המרכז והדרום'
J={'og.jpg':wide('שלחתם? נמסר.','משלוחי אקספרס במרכז ובדרום'),'og-offices.jpg':page('מסמך שחייב להגיע? שליח מוסר ישר לידיים',Z+'. <span style="white-space:nowrap">050-833-3003</span>','law_w'),'og-business.jpg':page('הלקוח רוצה היום? תגידו כן.',Z+'. <span style="white-space:nowrap">050-833-3003</span>','biz'),'og-people.jpg':page('המפתח נשאר אצל ההורים?','שליח יביא אותו. <span style="white-space:nowrap">050-833-3003</span>','priv')}
for k in ORDER: J[f'img/{k}.jpg']=page(P[k][2],'נמסר שליחויות. <span style="white-space:nowrap">050-833-3003</span>',k if IMG[k]=='map' else IMG[k],IMG[k]=='map')
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--no-proxy-server']);pg=b.new_page(viewport={'width':1200,'height':630})
    for f,h in J.items():
        h=h.replace('.jpg)','.jpg?1)')
        open(OUT+'_t.html','w').write(h);pg.goto('http://127.0.0.1:8765/_t.html?'+str(hash(h)));pg.evaluate('document.fonts.ready');pg.wait_for_timeout(250);pg.screenshot(path=OUT+f,type='jpeg',quality=86)
    b.close()
os.remove(OUT+'_t.html');import shutil;shutil.rmtree(OUT+'_og')
