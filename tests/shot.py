import sys,asyncio,mimetypes,base64
from playwright.sync_api import sync_playwright
def route(r):
    u=r.request.url
    if 'three@0.160.0/' in u: r.fulfill(path='../node_modules/three/'+u.split('three@0.160.0/')[1],content_type='text/javascript',headers={'access-control-allow-origin':'*'})
    elif 'http://g/' in u: r.fulfill(path='../game/'+(u.split('g/')[1].split('?')[0] or 'index.html'),content_type=mimetypes.guess_type(u.split('?')[0])[0] or 'text/html')
    else: r.abort()
def open_(w=960,h=540,q='?t'):
    p=sync_playwright().start(); b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    pg=b.new_page(viewport={'width':w,'height':h}); pg.set_default_timeout(240000)
    pg.on('console',lambda m:print('C',m.text[:400])if m.type in('error','warning') and 'GPU stall' not in m.text else None); pg.on('pageerror',lambda e:print('E',str(e)[:600]))
    pg.route('**/*',route); pg.goto('http://g/index.html'+q); return pg
def grab(pg,js,out):
    d=pg.evaluate("()=>{%s;return document.getElementById('c').toDataURL('image/jpeg',.88)}"%js); open(out,'wb').write(base64.b64decode(d.split(',')[1]))
