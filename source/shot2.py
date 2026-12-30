import sys
from playwright.sync_api import sync_playwright
path,w,h,out,mode=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4],sys.argv[5]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox','--no-proxy-server'])
    c=b.new_context(viewport={'width':w,'height':h},reduced_motion='reduce',has_touch=w<760,is_mobile=w<760,device_scale_factor=1);pg=c.new_page();pg.on('pageerror',lambda e:print('ERR',e));pg.on('response',lambda r:print(r.status,r.url) if r.status>=400 else None)
    pg.goto('http://127.0.0.1:8765/'+path);pg.wait_for_timeout(3500 if path in('','index.html') else 700)
    H=pg.evaluate('document.documentElement.scrollHeight');print('h',H,'overflow',pg.evaluate('document.documentElement.scrollWidth-innerWidth'))
    if mode=='full':
        for y in range(0,H,600): pg.evaluate(f'scrollTo(0,{y})');pg.wait_for_timeout(60)
        pg.evaluate('scrollTo(0,0)');pg.wait_for_timeout(400);pg.screenshot(path=out,full_page=True)
    else: pg.screenshot(path=out)
    b.close()
