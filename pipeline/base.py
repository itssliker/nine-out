import numpy as np, json, glob, os
D='src-data/mhx/makehuman/data/'
def load():
    V=[];UV=[];F=[];FT=[];G=[];g=None
    for l in open(D+'3dobjs/base.obj'):
        p=l.split()
        if not p: continue
        if p[0]=='v': V.append([float(x) for x in p[1:4]])
        elif p[0]=='vt': UV.append([float(x) for x in p[1:3]])
        elif p[0]=='g': g=p[1]
        elif p[0]=='f':
            a=[q.split('/') for q in p[1:]]; F.append([int(q[0])-1 for q in a]); FT.append([int(q[1])-1 for q in a]); G.append(g)
    return np.array(V),np.array(UV),F,FT,np.array(G)
def target(name):
    i=[];d=[]
    for l in open(D+'targets/'+name+'.target'):
        if l[0]=='#' or not l.strip(): continue
        p=l.split(); i.append(int(p[0])); d.append([float(x) for x in p[1:4]])
    return np.array(i,int),np.array(d).reshape(-1,3)
import ctypes, cv2
_l=ctypes.CDLL('./rast.so')
def rast(uv,at,W,H=None):
    H=H or W; uv=np.ascontiguousarray(uv,np.float32); at=np.ascontiguousarray(at,np.float32); n=len(uv); na=at.shape[-1]
    o=np.zeros((H,W,na),np.float32); m=np.zeros((H,W),np.uint8); f=ctypes.c_void_p
    _l.rast(n,uv.ctypes.data_as(f),at.ctypes.data_as(f),na,W,H,o.ctypes.data_as(f),m.ctypes.data_as(f)); return o,m
def tris(F): F=np.asarray(F); return np.concatenate([F[:,[0,1,2]],F[:,[0,2,3]]])
def normals(V,T):
    n=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); N=np.zeros_like(V); [np.add.at(N,T[:,k],n) for k in range(3)]; return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12)
_c={}
def T_(n):
    if n not in _c: _c[n]=target(n)
    return _c[n]
B=load()
def make(race,bulk=0,muscle=0,height=0,old=0,face={}):
    """race: dict of weights; bulk/muscle/height in -1..1"""
    V=B[0].copy()
    def add(n,w):
        if abs(w)<1e-4: return
        i,d=T_(n); V[i]+=d*w
    for r,w in race.items():
        add(f'macrodetails/{r}-male-young',w*(1-old)); add(f'macrodetails/{r}-male-old',w*old)
    ms={'maxmuscle':max(0,muscle),'minmuscle':max(0,-muscle)}; ms['averagemuscle']=1-sum(ms.values())
    bs={'maxweight':max(0,bulk),'minweight':max(0,-bulk)}; bs['averageweight']=1-sum(bs.values())
    for a,x in ms.items():
        for b,y in bs.items():
            for age,z in (('young',1-old),('old',old)):
                p=x*y*z
                if p>0:
                    add(f'macrodetails/universal-male-{age}-{a}-{b}',p)
                    if height: add(f"macrodetails/height/male-{age}-{a}-{b}-{'max' if height>0 else 'min'}height",p*abs(height))
    for k,w in face.items():
        fo,n=k.split('/')
        if n.startswith('lr-'): add(f'{fo}/l-{n[3:]}',w); add(f'{fo}/r-{n[3:]}',w)
        else: add(k,w)
    return V*.1
