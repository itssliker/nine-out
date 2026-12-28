from anim import *
J=json.load(open('inputs/anim_base.json')); K=J['bones']; ki=[order.index(b) for b in K]; b64=lambda a:base64.b64encode(np.ascontiguousarray(a).tobytes()).decode()
k0=H['pelvis'][1]+.82; ank=H['foot_l'][1]-H['Root'][1]; C=J['clips']
def put(nm,q,cyc=False):
    Q,y,x,sp,dt=q; y=y+H['pelvis'][1]-k0
    if cyc: l,r=feet(Q); s0=int(np.argmax((l-r)[:,2])); Q=np.roll(Q,-s0,0);y=np.roll(y,-s0);x=np.roll(x,-s0)
    l,r=feet(Q); fy=np.minimum(l[:,1],r[:,1])+y; y=y+(ank-(fy if not cyc else np.percentile(fy,20)))
    C[nm]=dict(n=len(Q),dt=round(dt,5),speed=round(float(sp),3),q=b64(np.round(Q[:,ki]*32000).astype(np.int16)),y=(y/k0).round(4).tolist(),x=x.round(4).tolist()); print('PUT',nm,len(Q),round(float(sp),2),y.min().round(2),y.max().round(2))
def walk(nm,f,lo,hi,a=90,b=170):
    d,s,e=cycle(D_+f,lo,hi,a,b); print(nm,'cycle',round(d,1),s,e); put(nm,retarget(D_+f,s,e,4),1)
walk('w_stern','104/104_28.bvh',150,390); walk('w_macho','091/91_33.bvh',500,1500,110,200); walk('w_cool','091/91_23.bvh',420,1500,110,190); walk('w_swing','132/132_42.bvh',200,650,100,170)
def quiet(f,L,lo=60,hi=99999):
    n,G,P,ft=bvh(D_+f); i=n.index; X=np.concatenate([P[:,i(s)]-P[:,0] for s in('LeftHand','RightHand','LeftFoot','RightFoot','Head')],1); hi=min(hi,len(P)-L); 
    return min((np.linalg.norm(X[a]-X[a+L])+.4*np.linalg.norm(P[a,0]-P[a+L,0]),a) for a in range(lo,hi,10))[1]
for nm,f,L,lo,hi in [('i_wait','141/141_20.bvh',480,60,9**9),('i_strong','137/137_41.bvh',480,60,9**9),('i_norm','137/137_28.bvh',480,60,9**9)]:
    try: a=quiet(f,L,lo,hi); put(nm,retarget(D_+f,a,a+L,8))
    except Exception as e: print(nm,'ERR',e)
# boxing stance: the calmest stretch with both hands up
n,G,P,ft=bvh(D_+'014/14_01.bvh'); i=n.index; he=[(P[:,i(s+'Hand'),1]-P[:,i(s+'Arm'),1])/ np.linalg.norm(P[0,i(s+'Hand')]-P[0,i(s+'Arm')]) for s in('Left','Right')]; ex=[np.linalg.norm(P[:,i(s+'Hand')]-P[:,i(s+'Arm')],axis=1) for s in('Left','Right')]
L=100; best=min((max(ex[0][a:a+L].max(),ex[1][a:a+L].max())+8*max(0,-min(he[0][a:a+L].min(),he[1][a:a+L].min())-.25)*10+.15*np.linalg.norm(np.concatenate([P[a,j]-P[a+L,j] for j in(i('LeftHand'),i('RightHand'),i('LeftFoot'),i('RightFoot'))])),a) for a in range(100,5400,8)); print('box',best); put('box',retarget(D_+'014/14_01.bvh',best[1],best[1]+L,4))
def shot(nm,f,a,b,step,yawfr,face0=None,feetY=False):
    ft_=bvh(D_+f)[3]; n,G,P,_=bvh(D_+f); Q,y,x,sp,dt=retarget(D_+f,a,b,step,False)
    # undo mean-yaw and use a chosen frame
    q0=R.from_quat(Q[:,order.index('pelvis')]); root=Q[:,order.index('Root')]; fw=q0[yawfr].apply([0,0,1]); yw=np.arctan2(fw[0],fw[2]); 
    if face0 is not None: yw=face0(Q)
    Y=R.from_rotvec([0,-yw,0]); Q[:,order.index('pelvis')]=(Y*q0).as_quat(); 
    if feetY: l,r=feet(Q); fy=np.minimum(l[:,1],r[:,1]); yy=ank-fy
    else: fr=np.arange(a,b,step); st=max(P[fr,0,1]); yy=(P[fr,0,1]/st)*k0*.985
    if feetY: pass
    # horizontal root in facing frame
    fr=np.arange(a,b,step); s=k0/np.percentile(P[:,0,1],90); lr=P[0,i_(n,'LeftUpLeg')]-P[0,i_(n,'RightUpLeg')]; Y0=R.from_rotvec([0,np.arctan2(lr[2],lr[0]),0]); rt=Y0.apply(P[fr,0])*s
    return Q,yy,rt,dt
def i_(n,x): return n.index(x)
def store(nm,Q,yy,xz,dt): C[nm]=dict(n=len(Q),dt=round(dt,5),speed=0,q=b64(np.round(Q[:,ki]/np.linalg.norm(Q[:,ki],axis=2,keepdims=True)*32000).astype(np.int16)),y=(np.asarray(yy)/k0).round(4).tolist(),x=np.asarray(xz[0]).round(4).tolist(),z=np.asarray(xz[1]).round(4).tolist()); print('SHOT',nm,len(Q),np.round(yy[[0,-1]],2),'xz',np.round([xz[0][-1],xz[1][-1]],2))
for nm,k,sd in [('jab',3915,0),('cross',4973,1),('hook',1358,1),('jab2',289,0)]:
    Q,yy,rt,dt=shot(nm,'014/14_01.bvh',k-18,k+27,3,0,None,True); store(nm,Q,yy,(np.zeros(len(Q)),np.zeros(len(Q))),dt)
def headdir(Q,f):
    q0=R.from_quat(Q[f,order.index('pelvis')]); d=q0.apply([0,1,0]); return np.arctan2(d[0],d[2]), q0.apply([0,0,1])[1]
Q,yy,rt,dt=shot('fall','090/90_18.bvh',74,190,4,0); hd,up=headdir(Q,-1); print('fall lies toward',np.degrees(hd).round(),'belly up' if up>0 else 'face down',up.round(2)); d=rt-rt[0]; 
store("fall",Q,np.maximum(yy,.1)-k0,(np.zeros(len(Q)),np.linspace(0,-.35,len(Q))),dt)
Q2,y2,rt2,dt2=shot('getup','140/140_08.bvh',230,800,7,0); h2,u2=headdir(Q2,0); pi=order.index('pelvis'); Y=R.from_rotvec([0,hd-h2,0]); Q2[:,pi]=(Y*R.from_quat(Q2[:,pi])).as_quat(); f=R.from_quat(Q2[-1,pi]).apply([0,0,1]); ph=np.arctan2(f[0],f[2]); t=np.linspace(0,1,len(Q2)); e=np.clip((t-.3)/.6,0,1); e=e*e*(3-2*e); Q2[:,pi]=(R.from_rotvec(np.outer(-ph*e,[0,1,0]))*R.from_quat(Q2[:,pi])).as_quat(); print('getup start',u2.round(2),'end yaw',np.degrees(ph).round()); store("getup",Q2,np.maximum(y2,.1)-k0,(np.zeros(len(Q2)),-.35*(1-e)),dt2)
print(sum(len(c['q']) for c in C.values())); json.dump(J,open('out/anim2.json','w'),separators=(',',':'))
