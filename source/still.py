import re,subprocess,os
OUT=os.environ.get('OUT','site_out/')
os.makedirs('dist',exist_ok=True)
from playwright.sync_api import sync_playwright
from urllib.parse import quote
subprocess.run('npx esbuild src/still.js --bundle --minify --format=esm --charset=utf8 --outfile=dist/still.js --log-level=warning',shell=True,check=True)
css=open('src/style.css').read(); city=''.join(re.findall(r'^\.(?:cit|live)[^\n]*',css.split('@media (min-width:640px)')[0],re.M))
ff=open(OUT+'index.html').read(); ff=''.join(re.findall(r'@font-face\{.*?\}',ff))
open(OUT+'_still.html','w').write(open('src/still.html').read().replace('/*FONTS*/',ff).replace('/*CITY*/',city).replace('still.js','_still.js')); open(OUT+'_still.js','w').write(open('dist/still.js').read())
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox','--no-proxy-server'])
    for W in(780,1400):
     pg=b.new_page(viewport={'width':W,'height':W*3//4}); pg.on('pageerror',lambda e:print('ERR',e))
     for k,a,c in(('ashdod-yavne-gderot','אשדוד','יבנה'),('tel-aviv-hasharon','נתניה','תל אביב'),('darom','תל אביב','באר שבע')):
        pg.goto(f'http://127.0.0.1:8765/_still.html?a={quote(a)}&b={quote(c)}');pg.wait_for_function('document.title=="ok"',timeout=90000);pg.wait_for_timeout(400);pg.screenshot(path=f'r3d/map-{k}-{W}.png')
    b.close()
