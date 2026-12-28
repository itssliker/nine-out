exec(open('helpers.py').read())
J="""(team)=>{const o=[];for(let s=0;s<5;s++){NO.role('runner');if(team)NO.practice();else NO.start({...NO.fresh(30+s)});const ev=[];let t=0,first=null,L=NO.life;const og=L.gsay;L.gsay=(g,c,q)=>{if(['spot','run','crouch','odd','defy'].includes(c))ev.push(t.toFixed(0)+c);return og(g,c,q)};
if(team){for(const k in NO.W.doors)if(/^cell/.test(k))NO.W.setDoor(k,true);}
const pts=[[-10,2],[5,3.5],[-14,9]];let k=0,P=null;for(;t<70&&NO.playing;t+=.04){if(NO.talk)document.querySelector('#talk button').click();if(!P||!P.length){const q=pts[k++%3];P=NO.W.path(NO.pl.p.x,NO.pl.p.z,q[0],q[1])||[]}const w=P[0];if(w){if(Math.hypot(w[0]-NO.pl.p.x,w[1]-NO.pl.p.z)<.4)P.shift();NO.cam.yaw=Math.atan2(w[0]-NO.pl.p.x,w[1]-NO.pl.p.z);NO.keys.KeyW=1;NO.keys.run=s%2}NO.tick(.04,false);if(first==null&&L.hp<100)first=+t.toFixed(1);if(first!=null&&(L.down>0||NO.S.caught))break}
o.push({run:s%2,firstHit:first,end:+t.toFixed(0),chasing:NO.guards.filter(g=>g.state==='chase').length,ev:ev.slice(0,7).join(' ')});L.gsay=og;NO.keys.KeyW=0}return o}"""
for t in (False,True):
    print('TEAM' if t else 'SOLO'); [print(x) for x in pg.evaluate(J,t)]
