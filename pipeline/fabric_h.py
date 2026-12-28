import numpy as np, cv2; r=np.random.RandomState(3); O='out/'
def nm(h,s): 
    h=h.astype(np.float32); gx=(np.roll(h,-1,1)-np.roll(h,1,1))*s; gy=(np.roll(h,-1,0)-np.roll(h,1,0))*s; n=np.stack([-gx,gy,np.ones_like(gx)],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True); return ((n*.5+.5)*255).round().astype(np.uint8)[...,::-1]
def per(S,f,seed,o=4):
    q=np.random.RandomState(seed); out=np.zeros((S,S),np.float32); a=1
    for i in range(o): 
        n=f*2**i; g=np.pad(q.rand(n,n).astype(np.float32),2,mode='wrap'); k=S//n if S%n==0 else S/n; b=cv2.resize(g,(int(S*(n+4)/n),)*2,interpolation=cv2.INTER_CUBIC); s=int(2*S/n); out+=a*(b[s:s+S,s:s+S]-.5); a*=.55
    return out
