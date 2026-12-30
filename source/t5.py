import urllib.parse as u,time
from playwright.sync_api import sync_playwright
B='http://127.0.0.1:8765/'
INIT="document.addEventListener('click',e=>{const a=e.target.closest('a[target=_blank]');if(a){window.__o=a.href;e.preventDefault()}},true)"
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox','--no-proxy-server'])
    errs=[]
    for w,h in((390,844),(1280,860)):
        c=b.new_context(viewport={'width':w,'height':h},has_touch=w<700,is_mobile=w<700);pg=c.new_page();pg.set_default_timeout(15000);pg.on('pageerror',lambda e:errs.append(str(e)));pg.add_init_script(INIT)
        pg.goto(B);pg.wait_for_function('window.__map');pg.wait_for_timeout(300);print(w,'start going:',pg.evaluate("document.querySelector('h1').classList.contains('going')"))
        pg.wait_for_function("!document.querySelector('h1').classList.contains('going')",timeout=60000);print(' arrived; on:',pg.evaluate("[...document.querySelectorAll('.city.on')].map(e=>e.innerText+(e.classList.contains('done')?'*':''))"))
        pg.select_option('#pFrom','גן יבנה');pg.select_option('#pTo','יישובי גדרות');pg.wait_for_timeout(200);print(' alias:',pg.evaluate("[...document.querySelectorAll('.city.on')].map(e=>e.innerText)"))
        pg.select_option('#pTo','גן יבנה');print(' same:',pg.inner_text('#pickErr'))
        pg.select_option('#pFrom','יבנה');pg.select_option('#pTo','באר שבע');pg.click('#pick button');pg.wait_for_timeout(1500)
        print(' prefill',pg.input_value('#fFrom'),'|',pg.input_value('#fTo'),'|',pg.inner_text('#routeOut'),'| focus',pg.evaluate('document.activeElement.id'),'| bar up in form:',pg.evaluate("document.querySelector('#bar').classList.contains('up')"))
        pg.click('#form button[value=wa]');print(' errors',pg.locator('.err').all_inner_texts())
        for k,v in {'#fFrom':'יבנה, הדוגית 1','#fTo':'באר שבע, רגר 5','#fWhat':'מעטפה','#fName':'דנה','#fTel':'050-1234567'}.items(): pg.fill(k,v)
        pg.click('#form button[value=wa]');print(' WA:',u.unquote(pg.evaluate('window.__o')).replace('\n',' / '));pg.click('#form button[value=mail]');print(' MAIL:',u.unquote(pg.evaluate('window.__o'))[:90].replace('\n',' / '))
        pg.evaluate("document.querySelector('.road').scrollIntoView()");pg.wait_for_timeout(900);print(' bar mid-page:',pg.evaluate("[document.querySelector('#bar').classList.contains('up'),getComputedStyle(document.querySelector('#bar')).display]"))
        pg.click('[data-from=\"כפר אביב\"]');pg.wait_for_timeout(900);print(' village:',pg.input_value('#fFrom'))
        print(' wa links',set(pg.evaluate("[...document.querySelectorAll('a[data-wa]')].map(a=>a.href.split('?')[0])")),'tel',set(pg.evaluate("[...document.querySelectorAll('a[href^=tel]')].map(a=>a.href)")))
        small=pg.evaluate("[...document.querySelectorAll('a,button,select,input,summary')].filter(e=>{const r=e.getBoundingClientRect();return r.width&&r.height<40&&!e.closest('.opts')&&getComputedStyle(e).position!=='absolute'}).map(e=>[e.innerText||e.id,Math.round(e.getBoundingClientRect().height)])");print(' small targets',small);c.close()
    S=['','ashdod-yavne-gderot','orchei-din','kama-ole-shaliach','shaliach-baerev','asakim-vechanuyot','eich-orzim','tel-aviv-hasharon','darom'];bad=[]
    for w in(320,390,768,1280,1920):
        pg=b.new_page(viewport={'width':w,'height':800});pg.on('response',lambda r:bad.append((r.status,r.url)) if r.status>=400 else None);pg.on('pageerror',lambda e:errs.append(str(e)))
        for s in S:
            pg.goto(B+s);pg.wait_for_timeout(150);o=pg.evaluate('document.documentElement.scrollWidth-innerWidth');ls=pg.evaluate("[...document.querySelectorAll('a[href^=\"/\"]')].map(a=>a.pathname)")
            x=[l for l in set(ls) if l.strip('/') not in S]
            if o>0 or x or pg.locator('h1').count()!=1: print('PROBLEM',w,s,o,x)
        pg.close()
    print('bad',bad,'errs',errs)
    c=b.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True);pg=c.new_page();cd=c.new_cdp_session(pg);cd.send('Emulation.setCPUThrottlingRate',{'rate':4})
    pg.add_init_script("new PerformanceObserver(l=>l.getEntries().forEach(e=>{(window.__lt??=[]).push([Math.round(e.startTime),Math.round(e.duration)])})).observe({type:'longtask',buffered:true})")
    pg.goto(B);pg.wait_for_function('window.__map',timeout=60000);pg.wait_for_timeout(500);print('4x slower phone: map ready',round(pg.evaluate('performance.now()')),'paint',pg.evaluate("performance.getEntriesByType('paint').map(e=>[e.name,Math.round(e.startTime)])"),'long',pg.evaluate('window.__lt'))
    b.close()
