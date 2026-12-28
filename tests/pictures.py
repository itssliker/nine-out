exec(open('helpers.py').read())
import time
S=lambda js,o:grab(pg,js,o)
pg.screenshot(path='t0.png')
pg.evaluate("()=>{NO.G.quality.level=2;NO.G.resize(760,430);NO.role('runner');NO.zedGo('hard',77);NO.life.hit=()=>{};window.st=(n,d=.04)=>{for(let i=0;i<n;i++){NO.inf=0;NO.tick(d,false)}};const Z=NO.Z;Z.a.forEach((q,i)=>{if(i>70)q.st=6});window.grp=(x,z,n,cr)=>Z.a.slice(0,n).forEach((q,i)=>{Object.assign(q,{x:x+(i%5)*.95,z:z+(i/5|0)*1.1-1.6,st:2,aw:20,hp:100,crawl:i%4===cr,stun:0})})}")
S("grp(-4.5,-2.6,16,1);NO.pl.p.set(-11,0,-3);NO.cam.yaw=1.5;NO.arms.add('shotgun');NO.keys.block=1;st(34);NO.view()",'b0.jpg')
S("NO.keys.block=0;NO.Z.a.forEach(q=>q.st===2||q.st===4?q.stun=5:0);NO.G.camera.position.set(NO.pl.p.x+1.2,1.45,NO.pl.p.z+.2);NO.G.camera.lookAt(NO.pl.p.x+4,1.2,NO.pl.p.z);NO.G.render()",'b1.jpg')
S("NO.arms.cur='fists';grp(-6,-2.6,16,9);NO.pl.p.set(-10,0,0);NO.cam.yaw=1.2;NO.cam.want=4;st(10);NO.send('dance','');st(150);NO.view()",'b2.jpg')
S("NO.Z.stop();NO.start({...NO.fresh(11)});NO.S.min=600;NO.life.hit=()=>{};NO.G.resize(760,430);const g=NO.guards.find(g=>g.armed);g.p={x:-4,z:-1.6};g.yaw=-1.6;NO.place(-12,-1.6,1.57);NO.arms.add('pistol');NO.life.wanted=99;for(let i=0;i<30;i++){g.state='chase';g.tid='me';g.sees=null;NO.arms.deadly=9;NO.life.wanted=99;NO.keys.block=1;NO.tick(.04,false)}NO.view();window.o=[g.aim,g.state]",'b3.jpg')
print(pg.evaluate("window.o"))
# do guards wait for doors?
print(pg.evaluate("""()=>{NO.start({...NO.fresh(12)});NO.S.min=600;const D=NO.W.doors,res=[];const g=NO.guards[0];for(const [k,a,b] of [['sec',[-62,1],[-62,-6]],['motor',[-62,-1],[-62,6]],['back',[12.8,4],[12.8,10]],['wash',[26,6],[26,11]]]){NO.guards.slice(1).forEach(q=>{q.p={x:60,z:10};q.zone='east';q.state='patrol'});NO.W.setDoor(k,false);for(let i=0;i<120;i++)NO.W.updateDoors(.04);NO.place(40,14,0);g.p={x:a[0],z:a[1]};g.vx=g.vz=0;let min=9;NO.AI.investigate(g,b[0],b[1],0);g.fast=1;let crossed=null;for(let i=0;i<260;i++){NO.tick(.03,false);const s=D[k].solid,c=(s.z0+s.z1)/2;if(crossed==null&&(g.p.z-c)*(a[1]-c)<0)crossed=+D[k].t.toFixed(2)}res.push([k,crossed])}return res}"""))
