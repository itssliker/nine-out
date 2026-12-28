import time,json,mimetypes
from playwright.sync_api import sync_playwright
def route(r):
    u=r.request.url
    if 'three@0.160.0/' in u: r.fulfill(path='../node_modules/three/'+u.split('three@0.160.0/')[1],content_type='text/javascript',headers={'access-control-allow-origin':'*'})
    elif 'localhost:8123' in u or 'localhost:9123' in u: r.continue_()
    else: r.abort()
import subprocess; ps=subprocess.Popen(['npx','peerjs','--host','127.0.0.1','--port','9123','--path','/pj'],cwd='..',stdout=subprocess.DEVNULL); time.sleep(4); sv=subprocess.Popen(['python3','-m','http.server','8123','-d','../dist'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1)
p=sync_playwright().start(); b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--disable-features=WebRtcHideLocalIpsWithMdns'])
H=open('helpers.py').read(); H=H[H.index('"""()=>{')+3:H.index('""")')]; pg=[]
try:
    for i in range(3):
        c=b.new_context(viewport={'width':800,'height':480}); q=c.new_page(); q.set_default_timeout(120000); q.on('console',lambda m,i=i:print('C',i,m.text[:160]) if m.type=='error' and 'ERR_FAILED' not in m.text else None); q.on('pageerror',lambda e,i=i:print('E',i,str(e)[:400])); q.route('**/*',route)
        q.add_init_script("window.PEER_OPTS={host:'localhost',port:9123,path:'/pj',secure:false,config:{iceServers:[]}}"); q.goto('http://localhost:8123/index.html'+('?team=hawk-7' if i else '')+'#hold'); q.wait_for_function("!document.getElementById('btns').hidden"); q.evaluate(H); pg.append(q)
    def e(i,j):
        v=pg[i].evaluate(j); print(i,json.dumps(v)[:230],flush=True); return v
    e(0,"document.getElementById('teamb').click();document.getElementById('code').value='hawk-7'"); e(1,"[document.getElementById('lobby').hidden,document.getElementById('code').value,document.getElementById('inv8').textContent]")
    for i in range(3): pg[i].evaluate(f"document.getElementById('nick').value='P{i}';document.getElementById('joinb').click()"); pg[i].wait_for_function("NO.N.net.on||NO.N.net.err"); time.sleep(.6)
    time.sleep(1); [e(i,"[document.getElementById('lmsg').textContent,NO.N.net.err]") for i in range(3)]
    e(0,"document.getElementById('go').click()")
    def both(n):
        for _ in range(n): [q.evaluate("R(.24)") for q in pg]; time.sleep(.09)
    e(0,"NO.intro.skip()"); both(2); [e(i,"document.getElementById('go').click()") for i in (1,2)]; both(8); [e(i,"[NO.N.net.isHost,NO.guards.length,NO.ghosts.length,NO.TS.seed,NO.pl.p.x]") for i in range(3)]
    e(0,"[NO.TS.z,NO.Z.a.length,NO.act&&NO.act[1]]"); both(6); e(0,"[(NO.N.net.peers.find(p=>p.me).raw.zz||'').length,NO.Z.on,NO.playing,NO.TS.t]"); e(1,"[(NO.N.net.host.raw.zz||'').length,NO.N.net.host.name,NO.Z.a.length,Object.keys(NO.N.net.host.raw).join()]"); e(1,"[NO.Z.a.length,NO.Z.a.filter(q=>q.st<5).length,NO.playing,+NO.Z.a[3].x.toFixed(1)]"); e(0,"[+NO.Z.a[3].x.toFixed(1),JSON.stringify(NO.N.net.peers.find(p=>p.me).raw).length]")
    calm="NO.Z.a.forEach(q=>{if(q.i>9)q.st=6;else{q.x=60;q.z=10}});NO.Z.on"
    e(0,calm); e(0,"NO.place(-10,0,0)"); e(1,"NO.place(-9,.5,0)"); e(2,"NO.place(-3,2,0)"); both(8); e(0,"NO.ghosts.map(g=>[g.name,+g.p.x.toFixed(1),+g.p.z.toFixed(1)])")
    e(1,"document.dispatchEvent(new KeyboardEvent('keydown',{code:'KeyB',bubbles:true}));document.getElementById('toast').textContent"); both(4); e(0,"[NO.TS.ask,NO.act&&NO.act[1]]"); e(0,"use(.5)"); both(3); [e(i,"[NO.TS.dn&&NO.TS.dn.t>0,NO.TS.dn&&[NO.TS.dn.a,NO.TS.dn.b],!!document.querySelector('#song iframe')]") for i in range(3)]
    e(1,"NO.inf=99.9;1"); both(8); e(1,"[NO.turned,NO.playing]"); e(0,"[NO.TS.tn,NO.ghosts.map(g=>[g.name,g.d.zb])]"); id2=pg[2].evaluate("NO.N.net.me"); e(1,"NO.place(-3.6,2,0)"); both(5); e(2,"NO.life.hp"); e(1,"document.dispatchEvent(new KeyboardEvent('keydown',{code:'KeyF',bubbles:true}));1"); both(8); e(2,"[NO.life.hp,NO.inf]")
    e(0,"document.dispatchEvent(new KeyboardEvent('keydown',{code:'Tab',bubbles:true}));document.querySelector('#crew ul').innerText"); pg[0].screenshot(path='kick.png'); e(1,"document.dispatchEvent(new KeyboardEvent('keydown',{code:'Tab',bubbles:true}));document.querySelector('#crew ul').innerText"); e(0,"(()=>{const b=[...document.querySelectorAll('.pb button')].filter(b=>b.textContent==='Kick').pop();b.click();const t=b.textContent;b.click();return [t,document.getElementById('toast').textContent]})()"); e(0,"document.getElementById('shut').click()"); both(12)
    e(0,"NO.N.net.peers.map(p=>p.name)"); e(2,"[NO.playing,document.getElementById('lmsg').textContent]"); 
    e(2,"document.getElementById('joinb').click()"); time.sleep(3); e(2,"[NO.N.net.on,document.getElementById('lmsg').textContent]"); both(3); e(0,"NO.N.net.peers.map(p=>p.name)")
finally: sv.kill(); ps.terminate()
