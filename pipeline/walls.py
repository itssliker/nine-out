import numpy as np, cv2; from fabric_h import per as _p, nm; from scipy.spatial import cKDTree; O='out/'; S=1024
def per(f,seed,o=5): return cv2.resize(_p(512,f,seed,o),(S,S),interpolation=cv2.INTER_CUBIC) if f<=8 and o<=5 else np.asarray(_big(f,seed,o))
def _big(f,seed,o):
    q=np.random.RandomState(seed); out=np.zeros((S,S),np.float32); a=1
    for i in range(o):
        n=min(f*2**i,512); g=np.pad(q.rand(n,n).astype(np.float32),2,mode='wrap'); b=cv2.resize(g,(int(S*(n+4)/n),)*2,interpolation=cv2.INTER_CUBIC); s=int(2*S/n); out+=a*(b[s:s+S,s:s+S]-.5); a*=.55
    return out
y,x=np.mgrid[0:S,0:S].astype(np.float32); ss=lambda a,b,v:np.clip((v-a)/(b-a),0,1)**2*(3-2*np.clip((v-a)/(b-a),0,1))
def cracks(n,seed,wob,width,keep):
    r=np.random.RandomState(seed); p=r.rand(n,2)*S; P=np.concatenate([p+[i*S,j*S] for i in(-1,0,1) for j in(-1,0,1)]); wx,wy=per(8,seed+1)*wob,per(8,seed+2)*wob; fx,fy=per(64,seed+3,3)*9,per(64,seed+4,3)*9; d,_=cKDTree(P).query(np.stack([(x+wx+fx).ravel(),(y+wy+fy).ravel()],1),k=2); e=(d[:,1]-d[:,0]).reshape(S,S); m=ss(keep,keep+.12,per(4,seed+5,3)); return np.exp(-(e/width)**2)*m
def save(n,c,h,ns,r):
    cv2.imwrite(O+f'w_{n}_c.jpg',np.clip(c,0,255).astype(np.uint8)[...,::-1],[1,88]); cv2.imwrite(O+f'w_{n}_n.jpg',nm(h,ns),[1,88]); cv2.imwrite(O+f'w_{n}_r.jpg',cv2.resize(np.clip(r*255,0,255).astype(np.uint8),(512,512),interpolation=cv2.INTER_AREA),[1,85])
rgb=lambda v,t:v[...,None]*np.array(t)
big,mid,fine,gr=per(3,1),per(8,2),per(64,3,4),np.random.RandomState(5).randn(S,S).astype(np.float32); gr=cv2.GaussianBlur(gr,(0,0),.7)
pores=(cv2.GaussianBlur((np.random.RandomState(8).rand(S,S)>.9988).astype(np.float32),(0,0),1.3)*9).clip(0,1)
strk=cv2.GaussianBlur(np.random.RandomState(9).randn(8,S).astype(np.float32),(0,0),6); strk=cv2.resize(strk/strk.std(),(S,S),interpolation=cv2.INTER_CUBIC)
# wall: cast panels 1.5 m, tie holes
px,py=x%512,y%512; seam=np.exp(-(np.minimum(px,512-px)/2.2)**2)+np.exp(-(np.minimum(py,512-py)/2.2)**2); hx=np.minimum(abs(px-90),abs(px-422)); hy=np.minimum(abs(py-90),abs(py-422)); hole=ss(9,6,np.hypot(hx,hy)); rim=np.exp(-((np.hypot(hx,hy)-10)/2.5)**2)
ck=cracks(9,20,120,1.6,.05); pan=np.random.RandomState(4).rand(2,2)[(y//512).astype(int),(x//512).astype(int)]
v=163+34*big+26*mid+13*fine+3*gr+7*strk*ss(-.2,.3,big)+(pan-.5)*13; v*=1-.30*seam.clip(0,1)-.5*hole-.33*pores-.35*ck; save('wall',rgb(v,(1,.985,.95)),fine*1.0+gr*.10-seam*1.2-hole*5+rim*.6-pores*2.2-ck*2+mid*2,1.1,.78+.18*mid+.05*fine)
# rough, spalled concrete
sp=ss(.06,.13,per(5,31)+per(16,32,4)*.35); agg=per(48,33,4); v=150+40*big+24*fine+4*gr-sp*(22-60*agg)-60*cracks(14,40,90,2,-.1); save('rough',rgb(v,(1,.975,.93)),fine*1.6+gr*.2+sp*(agg*7-3.5)-cracks(14,40,90,2,-.1)*3,1.5,.9+.08*fine)
# paint with peeling
pe=per(5,51)+per(20,52,4)*.35; chip=ss(.215,.225,pe); edge=np.exp(-((pe-.215)/.014)**2); scf=(np.abs(per(8,55,2)+.0)<.012)*ss(.05,.2,per(6,56,3)); base=1+.13*mid+.05*fine+.035*strk
c=rgb(base*(1-.12*scf),(104,124,112))*(1-chip[...,None])+rgb(148+40*fine+20*mid,(1,.97,.92))*chip[...,None]; c*=(1-.18*edge*(1-chip))[...,None]; save('paint',c,(1-chip)*2.2+fine*.35+chip*fine*2+gr*.04,1.2,.42+.14*mid+chip*.5+scf*.2)
# floor: sealed slab, 4 m
jn=np.exp(-(np.minimum(x%512,512-x%512)/2.0)**2)+np.exp(-(np.minimum(y%512,512-y%512)/2.0)**2); jn=jn.clip(0,1); fc=cracks(7,60,170,1.3,.02); st=ss(.14,.32,per(4,62)); r=np.random.RandomState(63); scr=np.zeros((S,S),np.float32)
for _ in range(130): a=r.rand()*6.28; L=r.uniform(15,150); p=r.rand(2)*S; q=p+L*np.array([np.cos(a),np.sin(a)]); cv2.line(scr,tuple(int(k*8) for k in p),tuple(int(k*8) for k in q),float(r.uniform(.2,.8)),1,cv2.LINE_AA,3)
v=138+34*big+22*mid+9*fine+2.4*gr-26*st+10*scr; v*=1-.55*jn-.38*fc; save('floor',rgb(v,(1,.985,.955)),fine*.35+gr*.05-jn*4-fc*1.6-scr*.25,1.0,.34+.30*mid+.26*big+.12*fine+jn*.4+fc*.3-.12*st+scr*.1)
# yard: worn asphalt
stn=per(180,71,2); ac=cracks(12,72,110,2.4,-.02); du=ss(-.05,.3,per(4,75)); v=104+22*big+15*mid+15*stn+4*gr+24*du; v*=1-.5*ac; save('ground',rgb(v,(1,.975,.93)),stn*1.6+gr*.2-ac*4,.8,.88+.1*stn)
