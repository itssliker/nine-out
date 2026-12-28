import numpy as np, cv2; r=np.random.RandomState(3); O='out/'
def nm(h,s): 
    h=h.astype(np.float32); gx=(np.roll(h,-1,1)-np.roll(h,1,1))*s; gy=(np.roll(h,-1,0)-np.roll(h,1,0))*s; n=np.stack([-gx,gy,np.ones_like(gx)],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True); return ((n*.5+.5)*255).round().astype(np.uint8)[...,::-1]
def per(S,f,seed,o=4):
    q=np.random.RandomState(seed); out=np.zeros((S,S),np.float32); a=1
    for i in range(o): 
        n=f*2**i; g=np.pad(q.rand(n,n).astype(np.float32),2,mode='wrap'); k=S//n if S%n==0 else S/n; b=cv2.resize(g,(int(S*(n+4)/n),)*2,interpolation=cv2.INTER_CUBIC); s=int(2*S/n); out+=a*(b[s:s+S,s:s+S]-.5); a*=.55
    return out
S=512; y,x=np.mgrid[0:S,0:S]; 
# twill: 10 cm tile, diagonal wales with warp threads
w=np.sin((x+y)*2*np.pi*64/S); th=np.sin(x*2*np.pi*128/S+.6*np.sin(y*2*np.pi*64/S)); h=w*.5+th*.25+per(S,64,1,2)*.9; slub=per(S,8,2,4)
cv2.imwrite(O+'twill_n.jpg',nm(h*.5+slub*.4,.55),[1,92]); c=205+24*w+10*th+34*slub+r.randn(S,S)*7; cv2.imwrite(O+'twill_c.jpg',np.clip(c,0,255).astype(np.uint8),[1,90])
def trim(name,rows,both,W=512,H=128,fray=1,edge=.16):
    yy,xx=np.mgrid[0:H,0:W]; v=1-yy/H; ww=np.sin((xx+yy)*2*np.pi*64/W); h=ww*.12+per(512,32,5,3)[:H]*.5; c=205+20*ww+30*per(512,8,7,4)[:H]; a=np.ones((H,W),np.float32)
    ed=np.minimum(v,1-v) if both else 1-v; c=c+np.exp(-(ed/.05)**2)*(34+40*per(512,16,9,4)[:H])*fray; h=h+np.clip(ed/.10,0,1)*1.6
    for q in rows:
        for t in ((q,1-q) if both else (q,)):
            groove=np.exp(-((v-t)/.028)**2); st=((xx%16)<11); th_=np.exp(-((v-t)/.022)**2)*np.exp(-(((xx%16)-5.5)/4.6)**4); h=h-groove*1.5+th_*2.6; c=c*(1-groove*.30)*(1-th_*.0)+th_*70; c-=np.exp(-((v-t)/.09)**2)*8
    cv2.imwrite(O+name+'_n.jpg',nm(h,.6),[1,92]); cv2.imwrite(O+name+'_c.jpg',np.clip(c,0,255).astype(np.uint8),[1,90])
trim('trim',[.2],True); trim('seam',[.34],True)
def patch(name,W,H,text=None,fs=1,holes=False,dark=False):
    yy,xx=np.mgrid[0:H,0:W]; ww=np.sin((xx+yy)*2*np.pi/6.); h=ww*.12; c=205+18*ww+26*cv2.resize(per(512,8,11,4),(W,H)); d=np.minimum(np.minimum(xx,W-1-xx),np.minimum(yy,H-1-yy)).astype(np.float32); h=h+np.clip(d/6,0,1)*1.6; c=c+np.exp(-(d/5)**2)*50
    for q in (13,21):
        t=np.where(np.minimum(xx,W-1-xx)<np.minimum(yy,H-1-yy),yy,xx); g=np.exp(-((d-q)/2.4)**2); s=np.exp(-((d-q)/2)**2)*np.exp(-(((t%12)-4)/3.6)**4); h=h-g*1.3+s*2.4; c=c*(1-g*.3)+s*70
    img=np.repeat(c[...,None],3,2)
    if text:
        m=np.zeros((H,W),np.uint8); (tw,thh),_=cv2.getTextSize(text,cv2.FONT_HERSHEY_DUPLEX,fs,int(fs*5)); cv2.putText(m,text,((W-tw)//2,(H+thh)//2),cv2.FONT_HERSHEY_DUPLEX,fs,255,int(fs*5),cv2.LINE_AA); m=cv2.GaussianBlur(m,(0,0),1).astype(np.float32)/255
        for i in range(0,W,max(8,int(W/6))): pass
        worn=np.clip(.92-np.clip(cv2.resize(per(512,16,13,5),(W,H)),0,1)*1.5+ww*.08,0,1); img=img*(1-(m*worn)[...,None]*.88)
    cv2.imwrite(O+name+'_n.jpg',nm(h,.6),[1,92]); cv2.imwrite(O+name+'_c.jpg',np.clip(img,0,255).astype(np.uint8),[1,90])
patch('pocket',256,288)
for i,t in enumerate(['41-207','41-388','41-119','41-562','41-734','41-290','41-655','41-901','41-476']): 
    patch('num%d'%i,320,100,t,2.0)
# plain back stencil with no border
for i,t in enumerate(['207','388','119','562','734','290','655','901','476']):
    H,W=256,512; m=np.zeros((H,W),np.uint8); fs=6; (tw,thh),_=cv2.getTextSize(t,cv2.FONT_HERSHEY_DUPLEX,fs,13); cv2.putText(m,t,((W-tw)//2,(H+thh)//2),cv2.FONT_HERSHEY_DUPLEX,fs,255,13,cv2.LINE_AA)
    k=m.copy(); xs=np.where(m.max(0)>0)[0]; m=cv2.GaussianBlur(m,(0,0),1.2).astype(np.float32); n=len(t); 
    m*=np.clip(1.15-np.clip(cv2.resize(per(512,16,20+i,5),(W,H)),0,1)*1.6,0,1); cv2.imwrite(O+'back%d.png'%i,np.dstack([np.full((H,W,3),18,np.uint8),(m*.9).astype(np.uint8)]))
# leather
g=per(S,32,31,4); v=np.abs(per(S,24,33,3)); h=-np.exp(-(v/.035)**2)*.9+g*.5+per(S,128,34,1)*.5; cv2.imwrite(O+'lea_n.jpg',nm(h,1.0),[1,92]); cv2.imwrite(O+'lea_c.jpg',np.clip(190+60*g+np.exp(-(v/.035)**2)*20,0,255).astype(np.uint8),[1,90])
# arm and hand skin, neutral
S2=1024; y,x=np.mgrid[0:S2,0:S2]; b=cv2.resize(per(512,8,41,5),(S2,S2)); p=cv2.GaussianBlur(r.randn(S2,S2).astype(np.float32),(0,0),1.2)*2.5; nails=cv2.resize(cv2.imread('src-data/mpfb2/src/mpfb/data/textures/mpfb_fingernails.jpg',0),(S2,S2)).astype(np.float32)/255
c=np.stack([(218+40*b+p*3),(222+30*b+p*3),(232+16*b+p*3)],-1)*(1-nails[...,None]*.0)+nails[...,None]*np.array([16,10,14]); cv2.imwrite(O+'skin_c.jpg',np.clip(c,0,255).astype(np.uint8),[1,88]); cv2.imwrite(O+'skin_n.jpg',nm(-np.clip(p,0,2)*.35+cv2.resize(per(512,64,43,3),(S2,S2))*.8-nails*.8,.8),[1,88])
