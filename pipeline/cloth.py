import sys; from base import *; import bpy, bmesh; from mathutils import Vector; from mathutils.bvhtree import BVHTree; from scipy.spatial import cKDTree
_,UV,F,FT,G=B; F=np.array(F); fb=F[G=='body']; NB=13380
W=json.load(open('src-data/mpfb2/src/mpfb/data/rigs/standard/weights.game_engine.json'))['weights']; NM=sorted(W); WM=np.zeros((NB,len(NM)),np.float32)
for j,n in enumerate(NM):
    for i,w in W[n]:
        if i<NB: WM[i,j]=w
WM/=np.maximum(WM.sum(1,keepdims=True),1e-6); wt=lambda *p:sum(WM[:,j] for j,n in enumerate(NM) if any(n.startswith(q) for q in p))
def joint(V,n): return V[np.unique(F[G=='joint-'+n])].mean(0)
sc=bpy.context.scene; sc.gravity=(0,-9.81,0)
def obj(n,V,Fa): m=bpy.data.meshes.new(n); m.from_pydata([tuple(v) for v in V],[],[tuple(int(i) for i in f) for f in Fa]); m.update(); o=bpy.data.objects.new(n,m); sc.collection.objects.link(o); return o
def get(o): 
    m=o.data; V=np.zeros(len(m.vertices)*3); m.vertices.foreach_get('co',V); return V.reshape(-1,3)
def garment(V,face_sel,cuts,smooth,sub=1):
    """body faces -> clean open mesh. cuts: (point, keep-side normal, vertex mask)"""
    bm=bmesh.new(); lay=bm.verts.layers.int.new('tag'); vs=[bm.verts.new(v) for v in V[:NB]]; bm.verts.ensure_lookup_table()
    for f in fb[face_sel]: bm.faces.new([vs[i] for i in f])
    for i,v in enumerate(vs): v[lay]=i
    del vs
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    for p,n,mask in cuts:
        fs=[f for f in bm.faces if all(mask[v[lay]] for v in f.verts)]; g=set(fs); 
        for f in fs: g.update(f.verts); g.update(f.edges)
        bmesh.ops.bisect_plane(bm,geom=list(g),plane_co=p,plane_no=n,clear_inner=True)
    for e in range(sub): bmesh.ops.subdivide_edges(bm,edges=list(bm.edges),cuts=1,use_grid_fill=True)
    bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.0008)
    for _ in range(smooth):
        bmesh.ops.smooth_vert(bm,verts=[v for v in bm.verts if not v.is_boundary],factor=.5,use_axis_x=True,use_axis_y=True,use_axis_z=True)
        new={}
        for v in bm.verts:
            if v.is_boundary:
                nb=[e.other_vert(v).co for e in v.link_edges if e.is_boundary]
                if len(nb)==2: new[v]=v.co*.4+(nb[0]+nb[1])*.3
        for v,c in new.items(): v.co=c
    # keep the biggest piece
    left=set(bm.verts); best=[]
    while left:
        st=[left.pop()]; comp=[]
        while st:
            v=st.pop(); comp.append(v)
            for e in v.link_edges:
                w=e.other_vert(v)
                if w in left: left.remove(w); st.append(w)
        if len(comp)>len(best): best=comp
    bs=set(best); bmesh.ops.delete(bm,geom=[v for v in bm.verts if v not in bs],context='VERTS'); bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces)); bm.normal_update()
    bm.verts.index_update(); co=np.array([v.co[:] for v in bm.verts]); N=np.array([v.normal[:] for v in bm.verts]); fa=[[v.index for v in f.verts] for f in bm.faces]; bnd=np.array([v.is_boundary for v in bm.verts]); bm.free()
    if (N*(co-co.mean(0))).sum()<0: N=-N; fa=[f[::-1] for f in fa]
    return co,N,fa,bnd
def simulate(name,co,fa,pin,coll,frames=45,shrink=-.05,bend=.6,mass=.35,air=2,dist=.004):
    o=obj(name,co,fa); vg=o.vertex_groups.new(name='pin'); [vg.add([int(i)],float(pin[i]),'REPLACE') for i in np.where(pin>0)[0]]
    c=o.modifiers.new('c','CLOTH'); s=c.settings; s.quality=8; s.mass=mass; s.tension_stiffness=s.compression_stiffness=25; s.shear_stiffness=12; s.bending_stiffness=bend; s.air_damping=air; s.tension_damping=s.compression_damping=12; s.vertex_group_mass='pin'; s.shrink_min=shrink; k=c.collision_settings; k.collision_quality=4; k.distance_min=dist; c.point_cache.frame_end=frames+2
    for f in range(1,frames+1): sc.frame_set(f)
    e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); out=get(e); sc.frame_set(1); bpy.data.objects.remove(o); bad=~np.isfinite(out).all() or np.abs(out-co).max()>.35
    if bad and dist>.001: print('retry',name,flush=True); return simulate(name+'r',co,fa,pin,coll,frames,shrink*.6,bend,mass,air+3,dist*.45)
    if bad: print('SIM FAILED',name); return np.array(co)
    return out
def collider(V): 
    o=obj('coll',V[:NB],fb); m=o.modifiers.new('k','COLLISION'); o.collision.thickness_outer=.003; o.collision.thickness_inner=.02; o.collision.cloth_friction=8; return o
def loops(fa):
    ed={}; 
    for f in fa:
        for a,b in zip(f,f[1:]+f[:1]): ed[(a,b)]=1
    nx={a:b for a,b in ed if (b,a) not in ed}; out=[]
    while nx:
        s=next(iter(nx)); L=[s]; c=nx.pop(s)
        while c!=s and c in nx: L.append(c); c=nx.pop(c)
        out.append(L)
    return sorted(out,key=len,reverse=True)
def resample(P,n,closed=True):
    P=np.array(P); Q=np.vstack([P,P[:1]]) if closed else P; d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]; t=np.linspace(0,d[-1],n,endpoint=not closed); return np.stack([np.interp(t,d,Q[:,k]) for k in range(3)],1),d[-1]
class Out:
    def __init__(s): s.v=[];s.n=[];s.uv=[];s.t=[];s.m=[];s.k=0
    def add(s,v,f,uv,mat,nrm=None):
        v=np.asarray(v); T=[]; 
        for q in f: T.append([q[0],q[1],q[2]]); len(q)==4 and T.append([q[0],q[2],q[3]])
        T=np.array(T); s.v.append(v); s.n.append(normals(v,T) if nrm is None else nrm); s.uv.append(np.asarray(uv,float)); s.t.append(T+s.k); s.m+= [mat]*len(T); s.k+=len(v)
def ribbon(out,A,Bb,L,mat,closed=True,rows=None,lift=None):
    """strip between polylines A and B; uv: u metres along, v 0..1 across"""
    n=len(A); R=rows or [(0,0),(1,0)]; V=[];uv=[];f=[]; m=n+1 if closed else n
    for t,h in R:
        for i in range(m):
            j=i%n; p=A[j]*(1-t)+Bb[j]*t; V.append(p+(lift[j]*h if lift is not None else 0)); uv.append((L*i/(n if closed else n-1),t))
    for r in range(len(R)-1):
        for i in range(m-1): f.append([r*m+i,r*m+i+1,(r+1)*m+i+1,(r+1)*m+i])
    out.add(V,f,uv,mat)
def flipfix(out,center):
    pass
def build(kind,V,guard):
    out=Out(); J=lambda n:joint(V,n); neck=J('neck'); sh=J('l-shoulder'); el=J('l-elbow'); ha=J('l-hand'); hip=J('l-upper-leg'); pel=J('pelvis'); an=J('l-ankle'); kn=J('l-knee'); coll=collider(V); up=np.array([0,1,0.])
    N=normals(V[:NB],tris(fb)); arm=wt('upperarm','lowerarm','hand','thumb','index','middle','ring','pinky')
    torso=wt('spine','clavicle','pelvis','neck'); 
    sel=lambda w,t:(w[fb]>t).all(1)
    # ---------- shirt
    f=.93 if guard else .60; ax=lambda s:np.array([s,1,1]); sl=1 if guard else 0
    a0,a1=(el,ha) if guard else (sh,el); 
    P=a0+(a1-a0)*(.80 if guard else .72); d=(a1-a0)/np.linalg.norm(a1-a0); big=arm>.5
    hem=pel[1]+(.045 if guard else -.055)
    cuts=[(Vector(P*ax(s)),Vector(-d*ax(s)),big&(V[:NB,0]*s>0)) for s in (1,-1)]+[(Vector((0,hem,0)),Vector((0,1,0)),arm<.6),(Vector((0,neck[1]+.004,neck[2]+.0)),Vector((0,-1,-.42)),wt('neck','spine_03','clavicle','head')>.3)]
    co,n,fa,bnd=garment(V,sel(torso+arm+wt('thigh'),.5),cuts,10)
    armw=cKDTree(V[:NB]).query(co)[1]; aw=arm[armw]
    n2=np.array(n); off=(.010+.008*aw) if guard else (.014+.012*aw); co=co+n2*off[:,None]
    # hang: let the body of the shirt fall from the chest
    cy=sh[1]-.13; c0=np.array([0,0,pel[2]+.01]); th=np.arctan2(co[:,0],co[:,2]-c0[2]); rr=np.hypot(co[:,0],co[:,2]-c0[2]); T=aw<.35; bins=np.linspace(-np.pi,np.pi,49); ring=T&(co[:,1]<cy+.03); Rc=np.array([rr[ring&(th>=a)&(th<b)].max() if (ring&(th>=a)&(th<b)).any() else 0 for a,b in zip(bins,bins[1:])]); Rc=np.where(Rc>0,Rc,Rc[Rc>0].mean()); Rq=np.interp(th,(bins[1:]+bins[:-1])/2,Rc,period=2*np.pi)
    kf=np.clip((cy-co[:,1])/.12,0,1)*T; want=np.maximum(rr,Rq*(.90 if guard else .985)); g=np.where(rr>1e-6,(rr+(want-rr)*kf)/np.maximum(rr,1e-6),1); co[:,0]*=g; co[:,2]=c0[2]+(co[:,2]-c0[2])*g
    L=loops(fa); nl=max(L,key=lambda l:co[l][:,1].mean()); pin=np.zeros(len(co)); pin[nl]=1; pin[(aw<.3)&(co[:,1]>neck[1]-.05)&(abs(co[:,0])<.10)]=1
    if guard: hl=min(L,key=lambda l:co[l][:,1].mean()); pin[hl]=1
    S=simulate('shirt',co,fa,pin,coll,shrink=-.045 if guard else -.06,bend=.5 if guard else .9)
    for l in L: 
        for _ in range(3): S[l]=S[l]*.5+(S[np.roll(l,1)]+S[np.roll(l,-1)])*.25
    uvS=np.stack([np.where(aw>.5,S[:,2]*.7+S[:,1]*.7+3,np.arctan2(S[:,0],S[:,2]-c0[2])*.16),np.where(aw>.5,np.abs(S[:,0])-S[:,1]*.5,S[:,1])],1)
    out.add(S,fa,uvS,'shirt'); sN=normals(S,out.t[-1]); bv=BVHTree.FromPolygons([tuple(v) for v in S],fa)
    def onto(p,dr,h=.0025,maxd=.25):
        q=bv.ray_cast(Vector(p),Vector(dr),maxd); 
        if q[0] is None: q=bv.find_nearest(Vector(p))
        a=np.array(q[0]); nn=np.array(q[1]); nn=nn if nn@np.array(dr)<0 else -nn; return a+nn*h,nn
    # hems, cuffs
    for l in L:
        p,LL=resample(S[l],64); c=p.mean(0)
        if l is nl or set(l)==set(nl): continue
        q=[bv.find_nearest(Vector(a+(sN[l[int(i*len(l)/64)%len(l)]]*.0)))for i,a in enumerate(p)]
        armh=abs(c[0])>.12; dr=(-(d*ax(np.sign(c[0]))) if armh else up); w=.05 if (armh and guard) else .022; inn=[]; nn=[]
        for a in p:
            b=bv.find_nearest(Vector(a+dr*w)); nr=np.array(b[1]); o=(a-c)-((a-c)@dr)*dr; nr=nr if nr@o>0 else -nr; inn.append(np.array(b[0])); nn.append(nr)
        inn=np.array(inn); nn=np.array(nn); ribbon(out,p,inn,LL,'trim',rows=[(0,-.007),(0,.0032),(.5,.0038),(1,.0030),(1.0,-.001)],lift=nn)
    # placket, buttons, pockets
    fx=0; top=S[nl][:,1][np.argmax(S[nl][:,2])]; bot=hem+(.0 if guard else -.0); ys=np.linspace(top-.012,S[:,1][(abs(S[:,0])<.03)&(S[:,2]>c0[2])].min()+.002,34); A=[];Bq=[];nn=[]
    for y in ys:
        a,m1=onto((-.016,y,.4),(0,0,-1),0,.6); b,m2=onto((.016,y,.4),(0,0,-1),0,.6); A.append(a);Bq.append(b);nn.append((m1+m2)/2)
    ribbon(out,np.array(A),np.array(Bq),ys[0]-ys[-1],'trim',False,[(0,0),(0,.003),(1,.003),(1,0)],np.array(nn))
    def button(p,nr,r=.0058,mat='button'):
        t=np.cross(nr,[0,1,0]); t/=np.linalg.norm(t); b=np.cross(nr,t); k=12; v=[];f=[]
        for rr_,h in ((1,0),(1,.0022),(.72,.0026),(.6,.0016),(0,.0016)): v+=[p+nr*h+(t*np.cos(a)+b*np.sin(a))*r*rr_ for a in np.linspace(0,2*np.pi,k,endpoint=False)]
        for q in range(4): f+=[[q*k+i,q*k+(i+1)%k,(q+1)*k+(i+1)%k,(q+1)*k+i] for i in range(k)]
        out.add(v,f,np.zeros((len(v),2)),mat)
    for i in range(6 if guard else 5): y=ys[0]-.02-(ys[0]-ys[-1]-.05)*i/(5 if guard else 4); p,nr=onto((0,y,.4),(0,0,-1),.003,.6); button(p,nr)
    def patch(cx,cy_,w,h,mat,lift=.003,flap=0,dirz=-1,nx=9,ny=9):
        V_=[];uv=[];f=[]; 
        for j in range(ny):
            for i in range(nx):
                u,v=i/(nx-1),j/(ny-1); yb=cy_-h/2+h*v; p,nr=onto((cx-w/2+w*u,yb-(.012*(1-abs(2*u-1)) if (v==0 and not flap) else 0),.4*-dirz),(0,0,dirz),lift if 0<u<1 and 0<v<1 else lift*.55,.6); V_.append(p); uv.append((u*(1 if dirz<0 else -1)+(0 if dirz<0 else 1),v))
        g=np.array(V_).reshape(ny,nx,3); base_=g.copy(); dz=np.array([0,0,-dirz],float)
        for _ in range(5): h_=g.copy(); h_[1:-1]=(g[:-2]+g[2:])/2; h_[:,1:-1]=h_[:,1:-1]*.5+(g[:,:-2]+g[:,2:])*.25; g[...,2]=h_[...,2]; g[...,2]=np.where((g[...,2]-base_[...,2])*dz[2]<0,base_[...,2],g[...,2])
        V_=list(g.reshape(-1,3))
        for j in range(ny-1):
            for i in range(nx-1): q=[j*nx+i,j*nx+i+1,(j+1)*nx+i+1,(j+1)*nx+i]; f.append(q if dirz<0 else q[::-1])
        out.add(V_,f,uv,mat)
    chest=sh[1]-.115
    if guard:
        for s in (1,-1): patch(.088*s,chest,.095,.11,'pocket'); patch(.088*s,chest+.052,.1,.04,'pocket',.007,1); p,nr=onto((.088*s,chest+.043,.4),(0,0,-1),.008,.6); button(p,nr)
    else: patch(.088,chest,.1,.115,'pocket',nx=15,ny=15); patch(-.09,chest+.01,.115,.036,'num',.0032,1,nx=17,ny=7)
    # sewn seams: shoulders, sides
    def seam(pts,drs,w=.009,mat='trim'):
        P0=[];P1=[];nn=[]; pr=[onto(p,q,0,.5) for p,q in zip(pts,drs)]; pp=np.array([a for a,_ in pr]); st_=np.linalg.norm(np.diff(pp,axis=0),axis=1); br=np.where(st_>2.2*np.median(st_)+.004)[0]; cu=np.r_[0,br+1,len(pp)]; q=np.argmax(np.diff(cu)); pr=pr[cu[q]:cu[q+1]]; pp=pp[cu[q]:cu[q+1]]
        if len(pp)<4: return
        tg=np.gradient(pp,axis=0)
        for a,t in zip(range(len(pp)),tg): m=pr[a][1]; s=np.cross(m,t); s/=np.linalg.norm(s)+1e-9; P0.append(pp[a]-s*w/2);P1.append(pp[a]+s*w/2);nn.append(m)
        ribbon(out,np.array(P0),np.array(P1),float(np.linalg.norm(np.diff(pp,axis=0),axis=1).sum()),mat,False,[(0,0),(.12,.002),(.88,.002),(1,0)],np.array(nn))
    for s in (1,-1):
        yy=np.linspace(sh[1]-.15,hem+.012,20); seam([(s*.4,y,c0[2]) for y in yy],[(-s,0,0)]*20)
        xx=np.linspace(.075,sh[0]-.012,10); seam([(s*x,sh[1]+.3,sh[2]+.012) for x in xx],[(0,-1,0)]*10)
        # armhole
        c=np.array([sh[0]*s*1.02,sh[1]-.012,sh[2]]); dd=np.array([s*.96,-.28,0]); e1=np.array([0,0,1.]); e2=np.cross(dd,e1); an_=np.linspace(-.9,np.pi+.9,22); pts=[c+(e1*np.cos(t)+e2*np.sin(t)*-s)*.25 for t in an_]; seam(pts,[(c-p)/np.linalg.norm(c-p) for p in pts])
    # collar
    p,LL=resample(S[nl],72); i0=np.argmax(p[:,2]); p=np.roll(p,-i0,axis=0); p=np.vstack([p[2:],p[:1]])[:70] if not guard else np.vstack([p[1:]]); c=p.mean(0); o=p-c; o[:,1]=0; o/=np.linalg.norm(o,axis=1,keepdims=True); m=len(p); t=np.linspace(-1,1,m); fr=abs(t); 
    st=.034 if guard else .024; fall=.044 if guard else .05; tip=(np.clip((fr-.72)/.28,0,1)**1.6)*(.026 if guard else .036); lean=.004 if guard else .010; drop=0 if guard else np.clip((fr-.8)/.2,0,1)*.012
    r0=p-o*.004; r1=p+up*(st-drop)[...,None]*1 if np.ndim(st-drop) else p+up*st; r1=r1+o*lean; r2=r1+o*.006+up*-.002; low=p+o*(.024 if guard else .034)[...,None] if False else p+o*(.022 if guard else .032)-up*(fall-st+tip)[:,None]; fw=np.zeros_like(p); fw[:,2]=tip*.35; low=low+fw
    rows=[r0,r0*.5+r1*.5+o*.001,r1,r2,r2*.6+low*.4+o*.004,low]; 
    # keep the leaf off the shirt
    for q in (4,5):
        for i in range(m):
            h=bv.find_nearest(Vector(rows[q][i])); nr=np.array(h[1]); nr=nr if nr@(o[i]+up*.6)>0 else -nr; dq=(rows[q][i]-np.array(h[0]))@nr; 
            if dq<.006: rows[q][i]=rows[q][i]+nr*(.006-dq)
    rows.append(rows[5]-up*.001-o*.003); Vc=np.vstack(rows); k=len(rows); fv=[0,.2,.4,.45,.7,1.0,1.02]; uvc=[(LL*i/m,fv[q]) for q in range(k) for i in range(m)]; fc=[[q*m+i,q*m+i+1,(q+1)*m+i+1,(q+1)*m+i] for q in range(k-1) for i in range(m-1)]; out.add(Vc,fc,uvc,'collar')
    # white tee under the prison shirt / undershirt
    cuts=[(Vector((0,neck[1]+(.006 if guard else .0),neck[2])),Vector((0,-1,-.40)),wt('neck','spine_03','clavicle','head')>.2),(Vector((0,sh[1]-.12,0)),Vector((0,1,0)),arm<2)]
    co2,n2,fa2,_=garment(V,sel(torso,.55),cuts,2); tv=co2+n2*.0035; out.add(tv,fa2,np.stack([tv[:,0],tv[:,1]],1),'tee'); l2=max(loops(fa2),key=lambda l:co2[l][:,1].mean()); p,LL=resample(tv[l2],56); c=p.mean(0); o=p-c; o/=np.linalg.norm(o,axis=1,keepdims=True); ribbon(out,p+up*.003,p-up*.013+o*.008,LL,'rib',rows=[(0,-.002),(0,.002),(1,.002),(1,-.002)],lift=o)
    # ---------- trousers
    leg=wt('thigh','calf','foot','ball'); wa=pel[1]+(.055 if guard else .03); cuts=[(Vector((0,wa,0)),Vector((0,-1,0)),leg<.9),(Vector((0,an[1]+(.03 if guard else .005),0)),Vector((0,1,0)),leg>.5)]
    co,n,fa,bnd=garment(V,sel(wt('pelvis','spine_01','spine_02','thigh','calf','foot'),.5),cuts,8); lw=leg[cKDTree(V[:NB]).query(co)[1]]
    dn=np.clip((hip[1]-co[:,1])/(hip[1]-an[1]),0,1); co=co+n*(.009+.017*np.sqrt(dn))[:,None]; low=co[:,1]<kn[1]
    for s in (1,-1): # straight leg below the knee
        q=(co[:,0]*s>0)&low; t=(kn[1]-co[q][:,1])/(kn[1]-an[1]); ctr_=np.stack([kn[0]*s+(an[0]-kn[0])*s*t,0*t,kn[2]+(an[2]-kn[2])*t+.004],1); dv=co[q]-ctr_; dv[:,1]=0; r=np.linalg.norm(dv,axis=1,keepdims=True); co[q]+=dv/r*(np.maximum(r,.074 if guard else .080)-r)*np.clip(t*3,0,1)[:,None]
    L=loops(fa); wl=max(L,key=lambda l:co[l][:,1].mean()); pin=np.zeros(len(co)); pin[wl]=1; pin[co[:,1]>wa-.03]=1
    PT=simulate('pants',co,fa,pin,coll,frames=50,shrink=-.05,bend=.9)
    for l in L: 
        for _ in range(3): PT[l]=PT[l]*.5+(PT[np.roll(l,1)]+PT[np.roll(l,-1)])*.25
    if not guard: # keep the trousers inside the shirt
        bS=BVHTree.FromPolygons([tuple(v) for v in S],out.t[0].tolist())
        for i in np.where(PT[:,1]>hem+.012)[0]:
            h=bS.find_nearest(Vector(PT[i])); nr=np.array(h[1]); o=np.array([PT[i,0],0,PT[i,2]-c0[2]]); nr=nr if nr@o>0 else -nr; sd=(PT[i]-np.array(h[0]))@nr; w_=min(1,(PT[i,1]-hem-.012)/.03)
            if sd>-.011*w_: PT[i]-=nr*(sd+.011*w_)
    uvP=np.stack([np.arctan2(PT[:,0]-np.sign(PT[:,0])*kn[0]*np.clip((hip[1]+.1-PT[:,1])/.2,0,1),PT[:,2]-pel[2])*.09,PT[:,1]],1); out.add(PT,fa,uvP,'pants'); bv=BVHTree.FromPolygons([tuple(v) for v in PT],fa)
    for l in L:
        p,LL=resample(PT[l],56); c=p.mean(0); top_=set(l)==set(wl); dr=-up if top_ else up; w=.034 if top_ else .024; inn=[];nn=[]
        for a in p: b=bv.find_nearest(Vector(a+dr*w)); o=a-c; o[1]=0; nr=np.array(b[1]); nr=nr if nr@o>0 else -nr; inn.append(np.array(b[0]));nn.append(nr)
        ribbon(out,p,np.array(inn),LL,'trimp',rows=[(0,-.002),(0,.003),(.5,.0035),(1,.003),(1,-.001)],lift=np.array(nn))
    for s in (1,-1): yy=np.linspace(wa-.04,an[1]+.04,40); seam([(s*.5,y,hip[2]+(an[2]-hip[2])*np.clip((hip[1]-y)/(hip[1]-an[1]),0,1)) for y in yy],[(-s,0,0)]*40,.009,'trimp')
    seam([(0,y,.4) for y in np.linspace(wa-.036,wa-.15,12)],[(0,0,-1)]*12,.012,'trimp')
    for s in (1,-1): seam([(s*(.095+.045*t),wa-.045-.12*t,.4) for t in np.linspace(0,1,10)],[(0,0,-1)]*10,.008,'trimp') # slant pockets
    # ---------- shoes
    ft=sel(wt('foot','ball','calf'),.6); 
    for s in (1,-1):
        fs=ft&(V[fb][:,:,0].mean(1)*s>0)&(V[fb][:,:,1].mean(1)<an[1]+(.13 if guard else .06)); o=obj('shoe',V[:NB],fb[fs]); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS'); bmesh.ops.holes_fill(bm,edges=[e for e in bm.edges if e.is_boundary]); bm.normal_update()
        nr=[v.normal.copy() for v in bm.verts]
        for v,q in zip(bm.verts,nr): v.co+=q*.011
        bm.to_mesh(o.data); bm.free(); r=o.modifiers.new('r','REMESH'); r.mode='VOXEL'; r.voxel_size=.0075; sm=o.modifiers.new('s','SMOOTH'); sm.factor=.6; sm.iterations=14; dm=o.modifiers.new('d','DECIMATE'); dm.ratio=.34
        e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); v=get(e); m=e.data; m.calc_loop_triangles(); f=[list(t.vertices) for t in m.loop_triangles]; g0=v[:,1].min(); 
        v[:,1]=np.where(v[:,1]<g0+.03,g0-.004+np.clip(v[:,1]-g0-.012,0,None)*1.9,v[:,1]); lip=np.exp(-((v[:,1]-g0-.014)/.012)**2); vn=normals(v,np.array(f)); vn[:,1]=0; v+=vn*(lip*.004)[:,None]; out.add(v,f,np.stack([v[:,2]*2+s,v[:,1]*2],1),'shoe'); bpy.data.objects.remove(o)
        zf=np.linspace(an[2]+.035,an[2]+.115,6) # laces
        bs=BVHTree.FromPolygons([tuple(a) for a in v],f)
        for i,z in enumerate(zf):
            pts=[]
            for u in np.linspace(-1,1,9):
                h=bs.ray_cast(Vector((an[0]*s+s*(z-an[2])*.12+u*.022,.0+an[1]+.3,z)),Vector((0,-1,0)),1.); pts.append(np.array(h[0])+up*.0025 if h[0] else None)
            if all(q is not None for q in pts): pts=np.array(pts); ribbon(out,pts-np.array([0,0,.0028]),pts+np.array([0,0,.0028]),.05,'lace',False,[(0,-.002),(.2,.001),(.8,.001),(1,-.002)],np.tile(up,(9,1)))
    if guard:
        # belt with pouches, vest
        def ringat(y,h,n=80):
            r=[]; allv=np.vstack([S,PT])
            for t in np.linspace(0,2*np.pi,n,endpoint=False): dv=np.array([np.sin(t),0,np.cos(t)]); q=allv[abs(allv[:,1]-y)<.03]; r.append((((q-c0)*dv).sum(1)).max())
            r=np.array(r); [r.__setitem__(slice(None),(r+np.roll(r,1)+np.roll(r,-1))/3) for _ in range(4)]; t=np.linspace(0,2*np.pi,n,endpoint=False); return np.stack([np.sin(t)*(r+h),0*t+y,c0[2]+np.cos(t)*(r+h)],1)
        by=wa-.012; a=ringat(by,.004); lf=a-np.array([0,by,c0[2]]); lf/=np.linalg.norm(lf,axis=1,keepdims=True); ribbon(out,a-up*.024,a+up*.024,1.0,'belt',rows=[(0,0),(0,.005),(.08,.0065),(.92,.0065),(1,.005),(1,0)],lift=lf)
        def rbox(c,s,rotY,mat,b=.006):
            bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); [setattr(v,'co',Vector((v.co.x*s[0],v.co.y*s[1],v.co.z*s[2]))) for v in bm.verts]; bmesh.ops.bevel(bm,geom=list(bm.edges),offset=b,segments=2,profile=.6,affect='EDGES'); bm.verts.index_update(); v=np.array([x.co[:] for x in bm.verts]); f=[[x.index for x in q.verts] for q in bm.faces]; bm.free(); cr,sr=np.cos(rotY),np.sin(rotY); v=np.stack([v[:,0]*cr+v[:,2]*sr,v[:,1],-v[:,0]*sr+v[:,2]*cr],1)+c; T=[]
            for q in f: T+= [[q[0],q[i],q[i+1]] for i in range(1,len(q)-1)]
            out.add(v,T,np.stack([v[:,0]+v[:,2],v[:,1]],1)*3,mat)
        for ang,s,dy in ((.55,(.055,.075,.03),-.01),(-.6,(.06,.07,.032),-.008),(-1.0,(.05,.085,.034),-.014),(2.3,(.075,.06,.035),0),(-2.2,(.06,.10,.035),-.02)): i=int((ang%(2*np.pi))/(2*np.pi)*80); rbox(a[i]+lf[i]*(s[2]/2+.006)+up*dy,s,ang,'gear')
        i=int(1.57/6.283*80); rbox(a[i]+lf[i]*.03-up*.05,(.045,.16,.05),1.57,'gear',.012); rbox(a[i]+lf[i]*.036+up*.045,(.032,.05,.05),1.57,'gear',.01); rbox(a[0]+lf[0]*.008,(.05,.04,.012),0,'metal',.004); i=80-i; rbox(a[i]+lf[i]*.026-up*.17,(.03,.34,.03),1.57,'gear',.013)
        # vest
        vf=[q for q in fa_shirt(S,out)] if False else None
        cuts=[(Vector((0,by+.045,0)),Vector((0,1,0)),arm<2),(Vector((0,neck[1]-.05,neck[2]+.03)),Vector((0,-1,-.75)),arm<2)]+[(Vector(((sh[0]-.035)*s,sh[1],0)),Vector((-s,-.38,0)),(V[:NB,0]*s>0)) for s in (1,-1)]
        co,n,fv_,bnd=garment(V,sel(torso+arm,.5),cuts,14,2); bS=BVHTree.FromPolygons([tuple(v) for v in S],out.t[0].tolist())
        for i in range(len(co)):
            h=bS.find_nearest(Vector(co[i])); nr=np.array(h[1]); nr=nr if nr@n[i]>0 else -nr; co[i]=np.array(h[0])+nr*.016
        T=[]; [T.extend([[q[0],q[i],q[i+1]] for i in range(1,len(q)-1)]) for q in fv_]
        for _ in range(14): # smooth: plates, not cloth
            A=np.zeros_like(co); k=np.zeros(len(co)); t=np.array(T)
            for x,y in ((0,1),(1,2),(2,0)): np.add.at(A,t[:,x],co[t[:,y]]); np.add.at(k,t[:,x],1); np.add.at(A,t[:,y],co[t[:,x]]); np.add.at(k,t[:,y],1)
            mv=(~bnd)&(k>0); k=np.maximum(k,1); co[mv]=co[mv]*.5+(A/k[:,None])[mv]*.5
        vn=normals(co,np.array(T))
        for i in range(len(co)):
            h=bS.find_nearest(Vector(co[i])); nr=np.array(h[1]); nr=nr if nr@vn[i]>0 else -nr; sd=(co[i]-np.array(h[0]))@nr
            if sd<.012: co[i]+=nr*(.012-sd)
        for l in loops([list(q) for q in T]):
            for _ in range(8): co[l]=co[l]*.5+(co[np.roll(l,1)]+co[np.roll(l,-1)])*.25
        out.add(co,T,np.stack([co[:,0],co[:,1]],1),'vest')
        for l in loops([list(q) for q in T]):
            p,LL=resample(co[l],90); 
            for _ in range(6): p=p*.5+(np.roll(p,1,0)+np.roll(p,-1,0))*.25
            kd=cKDTree(co).query(p)[1]; nn=normals(co,np.array(T))[kd]; cc=p.mean(0); inw=p*0
            ribbon(out,p-nn*.012,p+nn*.002,LL,'belt',rows=[(0,0),(.5,.004),(1,0)],lift=nn)
        bv=BVHTree.FromPolygons([tuple(v) for v in co],T)
        for x,w,h_,yy in ((.075,.075,.10,-.24),(-.075,.075,.10,-.24),(-.085,.06,.12,-.13)): p,nr=onto((x,sh[1]+yy,.4),(0,0,-1),.013,.6); rbox(p,(w,h_,.03),x*2.2,'gear',.007)
        p,nr=onto((.08,sh[1]-.12,.4),(0,0,-1),.004,.6); rbox(p,(.042,.05,.006),.25,'metal',.002)
        for y in (-.17,-.29): 
            xs=np.linspace(-.13,.13,16); pr=[onto((x,sh[1]+y,.4),(0,0,-1),.002,.6) for x in xs]; pp=np.array([a for a,_ in pr]); ribbon(out,pp-up*.011,pp+up*.011,.26,'belt',False,[(0,0),(.1,.002),(.9,.002),(1,0)],np.array([b for _,b in pr]))
    # bare arms and hands from the body, with subdivision
    lim=.52 if not guard else 1; a0,a1=(sh,el) if not guard else (el,ha); P=a0+(a1-a0)*(.45 if not guard else .62); d=(a1-a0)/np.linalg.norm(a1-a0)
    fs=sel(arm,.5); ctr=V[fb].mean(1); keep=fs&(((ctr*[1,1,1]-P)@d>0)*(ctr[:,0]>0)|(((ctr*[-1,1,1])-P)@d>0)*(ctr[:,0]<0))
    fq=fb[keep]; ftq=np.array(FT)[G=='body'][keep]; kk=np.stack([fq.ravel(),ftq.ravel()],1); uq,inv=np.unique(kk,axis=0,return_inverse=True); out.add(V[uq[:,0]],inv.reshape(-1,4).tolist(),UV[uq[:,1]],'skin',N[uq[:,0]])
    bpy.data.objects.remove(coll)
    print([m for m,q in zip(dict.fromkeys(out.m),out.v) if not np.isfinite(q).all()]); v=np.nan_to_num(np.vstack(out.v)); nr=np.vstack(out.n); uv=np.vstack(out.uv); t=np.vstack(out.t); mats=np.array(out.m)
    # weights from the nearest skin, eased
    di,ix=cKDTree(V[:NB]).query(v,k=8); w=1/(di+.012)**2; w/=w.sum(1,keepdims=True); WW=(WM[ix]*w[...,None]).sum(1)
    vm=np.empty(len(v),object); vm[t.ravel()]=np.repeat(mats,3)
    sleeve=np.isin(vm,['shirt','trim','trimp','pants','collar','tee','pocket','num','back','vest']); fing=[j for j,n_ in enumerate(NM) if any(q in n_ for q in('hand','thumb','index','middle','ring_','pinky'))]
    WW[np.ix_(sleeve,fing)]=0; 
    hj=[NM.index(x) for x in('head','neck_01')]; q=np.isin(vm,['collar','vest','tee','rib','shirt']); mv=WW[np.ix_(q,hj)].sum(1); WW[np.ix_(q,hj)]*=.0; WW[np.where(q)[0],NM.index('spine_03')]+=mv
    pq=vm=='shoe'; cj=[NM.index(x) for x in NM if x.startswith('calf')]; WW[np.ix_(pq,cj)]*=.35
    rg=np.isin(vm,['gear','belt','metal'])
    # AO and wear per vertex
    bvh=BVHTree.FromPolygons([tuple(a) for a in np.vstack([v,V[:NB]])],[tuple(a) for a in t]+[tuple(a) for a in (np.array(tris(fb))+len(v))][:0]); r=np.random.RandomState(0); D=r.randn(40,3); D/=np.linalg.norm(D,axis=1,keepdims=True); ao=np.ones(len(v)); 
    for i in range(len(v)):
        n_=nr[i]; o=Vector(v[i]+n_*.004); h=0;c=0
        for d_ in D:
            z=d_@n_
            if z<.1: continue
            c+=z; q=bvh.ray_cast(o,Vector(d_),.16)
            if q[0] is not None: h+=z*(1-q[3]/.16)
        ao[i]=1-h/max(c,1e-6)
    top4=np.argsort(-WW,axis=1)[:,:4]; w4=np.take_along_axis(WW,top4,1); w4/=w4.sum(1,keepdims=True); w8=np.floor(w4*255+.5).astype(int); w8[:,0]+=255-w8.sum(1)
    order=[]; groups=[]; 
    for m_ in dict.fromkeys(out.m): q=np.where(mats==m_)[0]; groups.append([m_,len(order)*3,len(q)*3]); order+=q.tolist()
    import base64; b=lambda a:base64.b64encode(np.ascontiguousarray(a).tobytes()).decode()
    eye=(V[np.unique(F[G=='helper-l-eye'])].mean(0)+V[np.unique(F[G=='helper-r-eye'])].mean(0))/2
    rig=json.load(open('src-data/mpfb2/src/mpfb/data/rigs/standard/rig.game_engine.json')); bones={}
    def pos(e): 
        st_=e['strategy']
        if st_=='CUBE': return V[np.unique(F[G==e['cube_name']])].mean(0)
        if st_=='VERTEX': return V[e['vertex_index']]
        if st_=='MEAN': return V[e['vertex_indices']].mean(0)
        raise Exception(e)
    for k,e in rig.items(): bones[k]=dict(p=e['parent'],h=pos(e['head']).round(5).tolist(),t=pos(e['tail']).round(5).tolist())
    print(kind,'verts',len(v),'tris',len(t),groups,'ao',ao.min(),ao.mean(),flush=True)
    return dict(n=len(v),p=b(np.round(v*30000).astype(np.int16)),nr=b(np.round(nr*127).astype(np.int8)),uv=b(uv.astype(np.float32)),ao=b((ao*255).clip(0,255).astype(np.uint8)),si=b(top4.astype(np.uint8)),sw=b(w8.astype(np.uint8)),tri=b(t[order].astype(np.uint16)),groups=groups,eye=eye.round(5).tolist(),bones=bones,names=NM,ground=float(v[vm=='shoe'][:,1].min()))
if __name__=='__main__':
    R=dict(caucasian=.4,african=.4,asian=.2); O={}
    for k,p,g in (('n',dict(muscle=.25,bulk=-.05),0),('b',dict(muscle=.55,bulk=.4),0),('g',dict(muscle=.5,bulk=.15),1)):
        if len(sys.argv)>1 and k not in sys.argv[1:]: continue
        json.dump(build(k,make(R,**p),g),open(f'out/body_{k}.json','w'))
    json.dump({k:json.load(open(f'out/body_{k}.json')) for k in 'nbg' if os.path.exists(f'out/body_{k}.json')},open('out/bodies.json','w'))
