from shot import *; import json
pg=open_(900,500,'#hold'); pg.wait_for_function("!document.getElementById('btns').hidden",timeout=240000)
pg.evaluate("""()=>{window.R=s=>{for(let i=0;i<s/.04;i++){if(!NO.playing)break;NO.tick(.04,false)}};
window.goTo=(x,z)=>{const P=NO.W.path(NO.pl.p.x,NO.pl.p.z,x,z);if(!P)return 'NO PATH';for(const w of P){let n=0;while(Math.hypot(w[0]-NO.pl.p.x,w[1]-NO.pl.p.z)>.3&&n++<700&&NO.playing){NO.cam.yaw=Math.atan2(w[0]-NO.pl.p.x,w[1]-NO.pl.p.z);NO.keys.KeyW=1;NO.keys.run=1;NO.tick(.04,false)}NO.keys.KeyW=0;if(n>=700)return 'STUCK '+NO.pl.p.x.toFixed(1)+','+NO.pl.p.z.toFixed(1)+' to '+w}return (NO.act&&NO.act[1])||'-'};
window.use=s=>{NO.keys.use=1;R(s+.15);NO.keys.use=0;const a=NO.act&&NO.act[1];R(.1);return a};window.dlg=()=>{let t=document.querySelector('#talk'),o=[];while(!t.hidden){o.push(t.children[1].textContent.slice(0,60));t.querySelector('button').click()}return o};
window.seedFor=k=>{for(let s=1;s<9999;s++){const r=NO.mk(s);if(r.routes[0]===k)return s}}}""")
