from base import *; from scipy.spatial.transform import Rotation as R; import base64
def bvh(fn):
    t=open(fn).read().split('MOTION'); names=[];par=[];off=[];ch=[];st=[];cur=-1;nc=0
    for l in t[0].splitlines():
        p=l.split()
        if not p: continue
        if p[0] in('ROOT','JOINT'): names.append(p[1]); par.append(cur); off.append(None); ch.append(None); pend=len(names)-1; end=False
        elif p[0]=='End': end=True
        elif p[0]=='{': st.append(cur); cur=cur if end else pend
        elif p[0]=='}': cur=st.pop(); end=False
        elif p[0]=='OFFSET' and not end: off[pend]=[float(x) for x in p[1:]]
        elif p[0]=='CHANNELS': ch[pend]=(nc,p[2:]); nc+=len(p)-2
    m=t[1].split('\n'); ft=float([l for l in m if 'Frame Time' in l][0].split()[-1]); X=np.array([[float(x) for x in l.split()] for l in m if l.strip() and l.strip()[0] in '-0123456789'])
    off=np.array(off); n=len(names); G=[None]*n; P=np.zeros((len(X),n,3))
    for j in range(n):
        s,c=ch[j]; q=None; tr=np.zeros((len(X),3))
        for k,a in enumerate(c):
            v=X[:,s+k]
            if 'position' in a: tr[:,'XYZ'.index(a[0])]=v
            else: r=R.from_rotvec(np.outer(np.radians(v),np.eye(3)["XYZ".index(a[0])])); q=r if q is None else q*r
        if par[j]<0: G[j]=q; P[:,j]=tr
        else: G[j]=G[par[j]]*q; P[:,j]=P[:,par[j]]+G[par[j]].apply(off[j])
    return names,G,P,ft
MAP=dict(pelvis='Hips',spine_01='LowerBack',spine_02='Spine',spine_03='Spine1',neck_01='Neck1',head='Head',clavicle_l='LeftShoulder',upperarm_l='LeftArm',lowerarm_l='LeftForeArm',hand_l='LeftHand',thigh_l='LeftUpLeg',calf_l='LeftLeg',foot_l='LeftFoot',ball_l='LeftToeBase',clavicle_r='RightShoulder',upperarm_r='RightArm',lowerarm_r='RightForeArm',hand_r='RightHand',thigh_r='RightUpLeg',calf_r='RightLeg',foot_r='RightFoot',ball_r='RightToeBase')
NXT=dict(upperarm='lowerarm',lowerarm='hand',thigh='calf',calf='foot')
def body():
    rig=json.load(open('src-data/mpfb2/src/mpfb/data/rigs/standard/rig.game_engine.json')); V=make(dict(caucasian=.4,african=.4,asian=.2),bulk=-.05,muscle=.25); F=np.array(B[2]);G=B[4]; H={}
    for k,e in rig.items():
        h=e['head']; H[k]=V[np.unique(F[G==h['cube_name']])].mean(0) if h['strategy']=='CUBE' else V[h['vertex_index']] if h['strategy']=='VERTEX' else V[h['vertex_indices']].mean(0)
    return rig,H
rig,H=body(); order=[]; 
def visit(b): order.append(b); [visit(k) for k in rig if rig[k]['parent']==b]
[visit(k) for k in rig if not rig[k]['parent']]
def align(a,b): a=a/np.linalg.norm(a);b=b/np.linalg.norm(b); c=np.cross(a,b); s=np.linalg.norm(c); return R.from_rotvec(c/s*np.arctan2(s,a@b)) if s>1e-8 else R.identity()
def retarget(fn,a,b,step,loop=True,blend=8,rate=None):
    n,Gs,Ps,ft=bvh(fn); ix={x:i for i,x in enumerate(n)}; fr=np.arange(a,b,step); lr=Ps[0,ix['LeftUpLeg']]-Ps[0,ix['RightUpLeg']]; Y0=R.from_rotvec([0,np.arctan2(lr[2],lr[0]),0]); Ps=Y0.apply(Ps.reshape(-1,3)).reshape(Ps.shape); print('start heading',np.degrees(np.arctan2(lr[2],lr[0])).round())
    out={}; loc={}; 
    # rest directions of the source T-pose (frame 0) against ours
    for bn in order:
        if bn in MAP:
            j=ix[MAP[bn]]; D=Y0*Gs[j][fr]*Gs[j][0].inv()*Y0.inv(); A=R.identity(); s=bn[:-2]
            if s in NXT: c=ix[MAP[NXT[s]+bn[-2:]]]; A=align(H[NXT[s]+bn[-2:]]-H[bn],Ps[0,c]-Ps[0,j])
            elif s=='hand': c=ix[MAP['lowerarm'+bn[-2:]]]; A=align(H[bn]-H['lowerarm'+bn[-2:]],Ps[0,j]-Ps[0,c])
            elif s=='clavicle': A=R.identity()
            out[bn]=D*A
        else: p=rig[bn]['parent']; out[bn]=out[p] if p in out else R.from_quat(np.tile([0,0,0,1.],(len(fr),1)))
    hipS=Ps[0,0,1]; k=H['pelvis'][1]-(-.82); sc=k/ (Ps[0,ix['Hips'],1]-min(Ps[0,ix['LeftToeBase'],1],Ps[0,ix['RightToeBase'],1])+.0) ; root=Ps[fr,0]*sc
    # face +z, travel removed
    fwd=out['pelvis'].apply([0,0,1]); yaw=np.arctan2(fwd[:,0].mean(),fwd[:,2].mean()); 
    if loop and np.linalg.norm(root[-1,[0,2]]-root[0,[0,2]])>.6: d=root[-1]-root[0]; yaw=np.arctan2(d[0],d[2])
    Y=R.from_rotvec([0,-yaw,0]); root=Y.apply(root); out={b_:Y*q for b_,q in out.items()}; out['Root']=R.from_quat(np.tile([0,0,0,1.],(len(fr),1))); N=len(fr); t=np.arange(N)/N
    speed=np.linalg.norm((root[-1]-root[0])[[0,2]])/((N-1)*step*ft); rx=root[:,0]-np.linspace(root[0,0],root[-1,0],N); 
    for bn in order: p=rig[bn]['parent']; loc[bn]=(out[p].inv()*out[bn]) if p else out[bn]
    Q=np.stack([loc[b_].as_quat() for b_ in order],1); Q=np.where(Q[...,3:]<0,-Q,Q); y=root[:,1]-H['pelvis'][1]
    if loop: # ease the end into the start
        w=np.zeros(N); w[-blend:]=(np.arange(blend)+1)/(blend+1); 
        dq=[R.from_quat(Q[0,i])*R.from_quat(Q[-1,i]).inv() for i in range(Q.shape[1])]
        for i in range(Q.shape[1]):
            rv=dq[i].as_rotvec(); m=np.clip((t-.0),0,1)**2; Q[:,i]=(R.from_rotvec(rv[None]*m[:,None])*R.from_quat(Q[:,i])).as_quat()
        y=y+(y[0]-y[-1])*t**2; rx=rx+(rx[0]-rx[-1])*t**2
    Q=np.where(Q[...,3:]<0,-Q,Q); print(fn.split('/')[-1],'frames',len(Ps),'dt',round(ft,4),'used',N,'speed',round(speed,2),'hip',y.min().round(3),y.max().round(3)); return Q,y,rx-rx.mean(),speed,step*ft
def cycle(fn,lo,hi,minl,maxl):
    n,G,P,ft=bvh(fn); lf,rf,h=n.index('LeftFoot'),n.index('RightFoot'),0; f=np.arange(len(P)); X=np.concatenate([(P[:,j]-P[:,h]) for j in (lf,rf,n.index('LeftHand'),n.index('RightHand'),n.index('LeftLeg'),n.index('RightLeg'))],1); best=(9e9,)
    for a in range(lo,min(hi,len(P)-minl),2):
        for L in range(minl,maxl,2):
            if a+L<min(hi,len(P)): 
                d=np.linalg.norm(X[a]-X[a+L])+3*np.linalg.norm((X[a+1]-X[a])-(X[a+L]-X[a+L-1])); 
                if d<best[0]: best=(d,a,a+L)
    return best
D_='src-data/cmu/data/'

def feet(Q):
    o={};p={}
    for j,b in enumerate(order):
        q=R.from_quat(Q[:,j]); pa=rig[b]['parent']; o[b]=o[pa]*q if pa else q; p[b]=p[pa]+o[pa].apply(H[b]-H[pa]) if pa else np.zeros((len(Q),3))
    return p['foot_l'],p['foot_r']
if __name__=='__main__':
    K=[b for b in order if b in MAP]; ki=[order.index(b) for b in K]; b64=lambda a:base64.b64encode(np.ascontiguousarray(a).tobytes()).decode(); C={}
    k0=H['pelvis'][1]+.82
    def put(nm,q,cyc=False):
        Q,y,x,sp,dt=q; y=y+H['pelvis'][1]-k0
        if cyc: 
            l,r=feet(Q); s0=int(np.argmax((l-r)[:,2])); Q=np.roll(Q,-s0,0);y=np.roll(y,-s0);x=np.roll(x,-s0)
        l,r=feet(Q); fy=np.minimum(l[:,1],r[:,1])+y; ank=H['foot_l'][1]-H['Root'][1]
        if nm!='run' and 'sit' not in nm: y=y+(ank-(fy if not cyc else np.percentile(fy,20)))
        if nm=='run': y=y+(ank-fy.min())
        C[nm]=dict(n=len(Q),dt=round(dt,5),speed=round(float(sp),3),q=b64(np.round(Q[:,ki]*32000).astype(np.int16)),y=(y/k0).round(4).tolist(),x=x.round(4).tolist()); print(nm,len(Q),y.min(),y.max(),'ank',ank)
    put('walk',retarget(D_+'007/07_01.bvh',100,230,4),1); put('run',retarget(D_+'009/09_01.bvh',12,100,3),1)
    put('idle',retarget(D_+'082/82_08.bvh',4,600,6)); put('gidle',retarget(D_+'082/82_08.bvh',4,600,6)); put('talk',retarget(D_+'018/18_08.bvh',760,1600,5)); put('sit',retarget(D_+'013/13_04.bvh',420,790,6)); put('sit2',retarget(D_+'013/13_04.bvh',4010,4390,6))
    fing={}
    for sd in 'lr':
        pn=np.cross(H['index_01_'+sd]-H['hand_'+sd],H['pinky_01_'+sd]-H['hand_'+sd]); pn/=np.linalg.norm(pn)
        for f in ('index','middle','ring','pinky','thumb'):
            for i in (1,2,3):
                b=f'{f}_0{i}_{sd}'; nb=f'{f}_0{i+1}_{sd}'; d=H.get(nb,H[b]+(H[b]-H[f'{f}_0{max(1,i-1)}_{sd}']))-H[b]; d=d/np.linalg.norm(d); a=np.cross(d,pn if sd=='r' else -pn); a/=np.linalg.norm(a); fing[b]=a.round(4).tolist()
    json.dump(dict(bones=K,clips=C,fing=fing),open('out/anim.json','w')); print(os.path.getsize('out/anim.json'))
