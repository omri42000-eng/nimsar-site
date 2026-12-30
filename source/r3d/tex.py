# flat artwork for the 3D scenes, drawn in Chrome so Hebrew sets correctly
import re,random,io
from playwright.sync_api import sync_playwright
from PIL import Image,ImageFilter
import numpy as np
src=open('/home/claude/site/dist/index.html').read()
fonts=''.join(re.findall(r'@font-face\{.*?\}',src))
import importlib.util,sys
logo=re.search(r'<a class="logo"[^>]*>(<svg.*?</svg>)</a>',src,re.S).group(1)
def recol(s,fill,txt,brd,chk):
    p=re.split(r'(<path )',s); return s
word=re.search(r'stroke-width="3"/>(<path d="[^"]+") fill',logo).group(1)
BOARD='M34 0H228a8 8 0 0 1 8 8V72a8 8 0 0 1-8 8H34a8 8 0 0 1-6.3-3L1.600 44a6.500 6.500 0 0 1 0-8L27.700 3A8 8 0 0 1 34 0Z'
INNER='M36.500 6H226a4 4 0 0 1 4 4V70a4 4 0 0 1-4 4H36.500a5 5 0 0 1-3.900-1.900L9 42a3.200 3.200 0 0 1 0-4L32.600 7.900A5 5 0 0 1 36.500 6Z'
def sign(f,t,b,c): return f'<svg viewBox="0 0 236 80"><path d="{BOARD}" fill="{f}"/><path d="{INNER}" fill="none" stroke="{b}" stroke-width="3"/>{word} fill="{t}"/><path d="M29 41.500l8.500 8.500 17-18" fill="none" stroke="{c}" stroke-width="7"/></svg>'
random.seed(4)
bars=''.join(f'<i style="width:{random.choice([2,3,4,6])*2}px;margin-left:{random.choice([2,3,5])*2}px"></i>' for _ in range(44))
def doc(body,css): return f'<!doctype html><html dir="rtl"><meta charset=utf8><style>{fonts}*{{box-sizing:border-box;margin:0}}body{{font-family:"IBM Plex Sans Hebrew";color:#14211d}}h1,h2,b.d{{font-family:"Miriam Libre"}}{css}</style>{body}'
para='הצדדים מסכימים כי ההסכם ייכנס לתוקף במועד החתימה, וכי כל שינוי בו ייעשה בכתב ובחתימת שני הצדדים. '
J={
'label':(900,600,doc(f'''<div class=l><div class=t>{sign('#00593f','#fff','#fff','#ffc61a')}<b class=d>אקספרס</b></div><div class=r><p>מ<b class=d>תל אביב</b></p><p>אל<b class=d>באר שבע</b></p></div><div class=b>{bars}</div></div>''','''.l{width:900px;height:600px;background:#fff;border:8px solid #14211d;border-radius:14px;overflow:hidden}.t{display:flex;justify-content:space-between;align-items:center;padding:22px 34px;border-bottom:8px solid #14211d}.t svg{height:104px}.t b{font-size:64px}.r{display:flex;border-bottom:8px solid #14211d}.r p{flex:1;padding:18px 34px 22px;font-size:32px}.r p+p{border-right:8px solid #14211d}.r b{display:block;font-size:76px;line-height:1.05}.b{height:190px;padding:26px 34px;display:flex;direction:ltr}.b i{background:#14211d;display:block;flex:none;margin-right:0}''')),
'sign_y':(2360,800,doc(sign('#ffc61a','#14211d','#14211d','#14211d'),'svg{width:2360px;display:block}')),
'sign_g':(2360,800,doc(sign('#00593f','#ffffff','#ffffff','#ffc61a'),'svg{width:2360px;display:block}')),
'plate1':(2100,480,doc('<div class=p><b class=d>מרכז ודרום</b></div>','.p{width:2100px;height:480px;background:#00593f;border-radius:60px;padding:32px}.p b{display:flex;align-items:center;justify-content:center;height:100%;border:18px solid #fff;border-radius:34px;color:#fff;font-size:250px}')),
'plate2':(2100,480,doc('<div class=p><b class=d>א׳ עד ה׳, עד 20:00</b></div>','.p{width:2100px;height:480px;background:#00593f;border-radius:60px;padding:32px}.p b{display:flex;align-items:center;justify-content:center;height:100%;border:18px solid #fff;border-radius:34px;color:#fff;font-size:200px}')),
'contract':(1240,1754,doc('<div class=c><h1>הסכם</h1>'+''.join(f'<h2>{i}.</h2><p>{para*(2 if i%2 else 3)}</p>' for i in range(1,6))+'<div class=s><span>חתימה</span><span>תאריך</span></div></div>','.c{width:1240px;height:1754px;background:#fff;padding:130px 140px}h1{font-size:92px;text-align:center;margin-bottom:50px}h2{font-size:34px;margin:26px 0 4px}p{font-size:31px;line-height:1.55}.s{display:flex;justify-content:space-between;margin-top:150px;font-size:30px}.s span{border-top:4px solid #14211d;width:400px;padding-top:12px;text-align:center}')),
}
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    for k,(w,h,d) in J.items():
        pg=b.new_page(viewport={'width':w,'height':h});pg.set_content(d);pg.evaluate('document.fonts.ready');pg.wait_for_timeout(300);pg.screenshot(path=f'tex/{k}.png',omit_background=True);pg.close()
    b.close()
# cardboard: long horizontal fibres, faint flute lines, soft stains
rng=np.random.default_rng(3);N=2048
def blur(a,sx,sy): 
    from scipy.ndimage import gaussian_filter; return gaussian_filter(a,(sy,sx),mode='wrap')
def n(sx,sy): a=blur(rng.standard_normal((N,N)),sx,sy); return a/a.std()
y=np.arange(N)[:,None]
f=.35*n(26,.8)+.3*n(6,1.2)+.35*n(180,160)+.2*np.sin(y/N*2*np.pi*90)
fle=(n(3,1)>3.1)*-1.4
base=np.array([176,132,86],float);im=base+ (f+fle)[...,None]*np.array([9,8.500,8])
Image.fromarray(np.clip(im,0,255).astype('uint8')).save('tex/card.png')
f=.5*n(1.500,1.500)+.45*n(20,20)+.4*n(200,200);fl=(n(5,.9)>3)*-1.500
im=np.array([190,146,96],float)+(f+fl)[...,None]*7
Image.fromarray(np.clip(im,0,255).astype('uint8')).save('tex/kraft.png')
