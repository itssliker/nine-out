from base import *; from cast import CAST; import sys, base64
rs=np.random.RandomState(4)
_,UV,F,FT,G=B; F=np.array(F); FT=np.array(FT); body=np.where(G=='body')[0]
W=json.load(open('src-data/mpfb2/src/mpfb/data/rigs/standard/weights.game_engine.json'))['weights']
TW,TH=1536,1024
avg=make({'caucasian':.4,'african':.35,'asian':.25},old=.1); T=tris(F[body]); TT=tris(FT[body])
# head island and small islands, by uv place
c=UV[TT].mean(1); head=(c[:,0]>.635)&(c[:,1]<.83)&(c[:,1]>.14)
small1=(c[:,0]>.75)&(c[:,1]<.14); small2=(c[:,0]<.156)&(c[:,1]>.54)&(c[:,1]<.64)
def remap(uv):
    o=np.zeros_like(uv); u,v=uv[...,0],uv[...,1]; k=uv.mean(-2) if uv.ndim==3 else uv
    return o
hu=UV[TT].copy(); q=hu[head]; hu[head]=np.stack([(q[...,1]-.146)/(.822-.146),1-(1.0-q[...,0])/(1-.638)*.775],-1)  # rotate: face up
hu[head]=np.stack([1-hu[head][...,0],1-(1-hu[head][...,1])],-1)
q=hu[small1]; hu[small1]=np.stack([.02+(q[...,0]-.755)*1.0,.01+(q[...,1]-.01)*1.35],-1); q=hu[small2]; hu[small2]=np.stack([.3+(q[...,0]-.01)*1.0,.03+(q[...,1]-.545)*1.6],-1)
ctr=avg[T].mean(1); in3=(ctr[:,1]>.585)&(abs(ctr[:,0])<.13); head&=in3; small1&=in3; small2&=in3
neck=in3&~head&~small1&~small2&(ctr[:,1]>.585)&(np.hypot(ctr[:,0],(ctr[:,2]-.06))<.115)&(c[:,1]>.6)&(c[:,0]<.62)
q=UV[TT][neck]; lo,hi=q.reshape(-1,2).min(0),q.reshape(-1,2).max(0); hu[neck]=np.array([.46,.012])+(q-lo)/(hi-lo)*np.array([.53,.2]); print('neck',neck.sum(),lo,hi)
sel=head|small1|small2|neck; T=T[sel]; hu=hu[sel].astype(np.float32)
Na=normals(avg,tris(F[body]))
P,mask=rast(hu,avg[T],TW,TH); Nm,_=rast(hu,Na[T],TW,TH)
k=mask.astype(np.uint8); lab=cv2.distanceTransformWithLabels(1-k,cv2.DIST_L2,3,labelType=cv2.DIST_LABEL_PIXEL)[1]; ys,xs=np.where(k>0); lut=np.zeros(lab.max()+1,int); lut[lab[ys,xs]]=np.arange(len(ys)); near=lut[lab]
fill=lambda a:a[ys,xs][near]
P=fill(P); Nm=fill(Nm); X,Y,Z=P[...,0],P[...,1],P[...,2]; AX=abs(X)
def eyec(V,s): return V[np.unique(F[np.where(G==f'helper-{s}-eye')[0]])].mean(0)
el=eyec(avg,'l'); ex,ey,ez=abs(el[0]),el[1],el[2]
hv=np.unique(T); hz=avg[hv]; nose=hz[np.argmax(np.where((hz[:,1]<ey)&(hz[:,1]>ey-.08),hz[:,2],-9))]; top=hz[:,1].max()
lm=cv2.imread('src-data/mpfb2/src/mpfb/data/textures/mpfb_lips.jpg',0); em=cv2.imread('src-data/mpfb2/src/mpfb/data/textures/mpfb_ears.jpg',0); lidm=cv2.imread('src-data/mpfb2/src/mpfb/data/textures/mpfb_eyelids.jpg',0)
srcuv,_=rast(hu,UV[TT[sel]],TW,TH); srcuv=fill(srcuv)
def samp(im): h,w=im.shape; return cv2.remap(im.astype(np.float32)/255,(srcuv[...,0]*w).astype(np.float32),((1-srcuv[...,1])*h).astype(np.float32),cv2.INTER_LINEAR)
lips,ears,lids=[cv2.GaussianBlur(samp(i),(0,0),2) for i in (lm,em,lidm)]
my=float(Y[lips>.6].mean()); mw=float(AX[lips>.6].max()); chin=hz[(abs(hz[:,0])<.01)&(hz[:,2]>nose[2]-.06)][:,1].min()
print(dict(eye=(ex,ey,ez),nose=nose,top=top,mouth=my,mw=mw,chin=chin))
def noise(s,seed,oct=4):
    r=np.random.RandomState(seed); o=np.zeros((TH,TW),np.float32); a=1;t=0
    for i in range(oct): 
        h,w=int(s*2**i*TH/TW)+2,int(s*2**i)+2; o+=a*cv2.resize(r.rand(h,w).astype(np.float32),(TW,TH),interpolation=cv2.INTER_CUBIC); t+=a;a*=.55
    return o/t-.5
ss=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
blob=lambda x,y,z,r:np.exp(-(((AX-x)**2+(Y-y)**2+(Z-z)**2)/r**2))
n1,n2,n3,fine=noise(6,1),noise(24,2),noise(90,3),rs.randn(TH,TW).astype(np.float32)
fine=cv2.GaussianBlur(fine,(0,0),.8); fine/=fine.std()
# hair regions
jaw=ss(ey-.028-.012,ey-.05-.012,Y+np.clip(.055-AX,0,.03)*.75)  # below the cheek line
under=ss(chin-.022,chin-.004,Y-np.clip(nose[2]-.03-Z,0,.2)*.12)
beardR=jaw*under*(1-ss(.3,.6,lips))*ss(-.028,.0,Z-(ez-.075)); beardR*=1-blob(0,nose[1]-.004,nose[2],.017)*1.0; beardR*=1-.6*np.exp(-((AX/.006)**2))*(Y>my)*1.0; beardR*=(1-ss(.2,.5,ears))
mc=(nose[1]-.007+my)/2+.002-np.clip(AX-.012,0,1)*.62; mousR=np.exp(-((Y-mc)/(.0075+.05*np.clip(AX-.014,0,.02)))**4)*ss(mw*1.62,mw*1.25,AX)*(1-ss(.3,.6,lips))*(Z>ez-.03)*(1-.55*np.exp(-(AX/.0025)**2))
gap=1-np.exp(-(((AX-mw*.95)/.01)**2+((Y-my+.018)/.016)**2))*.45; beardR=np.clip(beardR,0,1)*gap
def scalp(rec):
    front=top-.062+rec*.022+n2*.006-np.clip(AX-.045,0,.1)*(.5-rec*.6)
    earz=ez-.075; lim=np.where(Z>earz+.02,front,0); back=ey-.045+ss(earz-.05,earz+.01,Z)*.055
    line=back*(1-ss(earz-.005,earz+.03,Z))+front*ss(earz-.005,earz+.03,Z)
    side=(AX>.055)&(Z>earz-.01)&(Z<earz+.032); s=ss(-.004,.006,Y-line)
    burn=ss(.058,.064,AX)*ss(earz-.012,earz-.002,Z)*(1-ss(earz+.022,earz+.032,Z))*ss(ey-.03,ey-.015,Y); s=np.maximum(s,burn)
    return s*(1-ss(.15,.45,ears))*ss(ey-.062,ey-.05,Y)
bx=(AX-ex)/.026; browy=ey+.0225+.0035*(1-(bx-.25)**2)-.004*np.clip(bx,0,2); browR=ss(1.1,.65,abs(bx-.08))*np.exp(-((Y-browy)/(.0030*(1.1-.38*np.clip(bx,-1,1.2))))**2)*(Z>ez-.02)
# jacobian for strokes
dPu=cv2.Sobel(P,cv2.CV_32F,1,0,ksize=5)/128; dPv=cv2.Sobel(P,cv2.CV_32F,0,1,ksize=5)/128
def strokes(img,dens,n,dirf,L,col,alpha,rs,jit=.35,th=1):
    p=np.clip(dens*mask,0,None).ravel(); area=np.linalg.norm(np.cross(dPu,dPv),axis=-1).ravel(); p=p*area; p=p/p.sum(); idx=rs.choice(len(p),n,p=p); yy,xx=np.divmod(idx,TW); d=dirf(P[yy,xx],Nm[yy,xx])+rs.randn(n,3)*jit; d/=np.linalg.norm(d,axis=1,keepdims=True); d*=(L*rs.uniform(.5,1.2,n))[:,None]
    a=dPu[yy,xx];b=dPv[yy,xx]; aa=(a*a).sum(1);bb=(b*b).sum(1);ab=(a*b).sum(1);ad=(a*d).sum(1);bd=(b*d).sum(1);D=aa*bb-ab*ab+1e-16; du=np.clip((ad*bb-bd*ab)/D,-40,40); dv=np.clip((bd*aa-ad*ab)/D,-40,40)
    lay=np.zeros((TH,TW),np.float32); s=16
    for x,y,u,v in zip(xx,yy,du,dv): cv2.line(lay,(int(x*s),int(y*s)),(int((x+u)*s),int((y+v)*s)),1.0,th,cv2.LINE_AA,4)
    lay=np.clip(lay,0,1)[...,None]*alpha; return img*(1-lay)+np.array(col,np.float32)*lay, lay[...,0]
down=lambda p,n:np.array([0,-1,.15])+np.stack([np.sign(p[:,0])*.25,0*p[:,0],0*p[:,0]],1)
browd=lambda p,n:np.stack([np.sign(p[:,0])*1.0,.75-np.clip((abs(p[:,0])-ex+.02)/.04,0,1)*1.1,-.3+0*p[:,0]],1)
back=lambda p,n:np.array([0,-.35,-1.0])+0*p
# shared relief: pores and creases
wr=np.zeros((TH,TW),np.float32); fy=(Y-(ey+.04))/.012; wr-=np.exp(-((((fy+n1*1.6)%1)-.5)/.13)**2)*ss(ey+.036,ey+.044,Y)*ss(top-.04,top-.06,Y)*(AX<.045)*(Z>ez-.005)*ss(.05,.03,AX)
cr=np.exp(-((((np.arctan2(Y-ey,AX-ex-.012)*3.2+n2*1.2)%1)-.5)/.14)**2)*np.exp(-((np.hypot(AX-ex-.026,(Y-ey)*1.1)/.011)**2)); wr-=cr
nl=np.exp(-(((AX-(.017+(nose[1]+.008-Y)*.52))/.0022)**2))*ss(my-.016,my-.004,Y)*ss(nose[1]+.012,nose[1],Y)*(Z>ez-.03); wr-=nl*1.1
liplines=np.sin(X*2600+n2*14)*lips*.22
pore=np.clip(cv2.GaussianBlur(rs.randn(TH,TW).astype(np.float32),(0,0),1.1)*3.2-.9,0,2.2); ph=-pore*(.42+blob(.018,nose[1]+.015,nose[2]-.02,.032)*.25)*(1-lips)+fine*.10+n3*.9
def rough_h(old,st): return ph*.34+wr*(old*2.2)*1.5+liplines*.35+n2*.5
def nmap(h,s=1.0):
    h=h.astype(np.float32)
    h=cv2.GaussianBlur(h,(0,0),.6); gx=cv2.Sobel(h,cv2.CV_32F,1,0,ksize=3)*.25*s; gy=cv2.Sobel(h,cv2.CV_32F,0,1,ksize=3)*.25*s; n=np.stack([-gx,gy,np.ones_like(gx)],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True); return n*.5+.5
def curv(V):
    A=np.zeros((len(V),3)); n=np.zeros(len(V)); t=tris(F[body])
    for a,b in ((0,1),(1,2),(2,0)): np.add.at(A,t[:,a],V[t[:,b]]); np.add.at(n,t[:,a],1); np.add.at(A,t[:,b],V[t[:,a]]); np.add.at(n,t[:,b],1)
    n=np.maximum(n,1)[:,None]; return ((A/n-V)*normals(V,t)).sum(1)
def paint(o,seed):
    r=np.random.RandomState(seed); t=np.array(o['tone'],np.float32); t=t.mean()+(t-t.mean())*.86; lum=t.mean()/255; dark=lum<.36
    im=np.ones((TH,TW,3),np.float32)*t; im*=(1+n1*.16+n2*.10+n3*.08+fine*.016)[...,None]
    red=.7*np.clip(blob(0,nose[1]+.004,nose[2],.021)*.85+blob(.036,nose[1]+.008,nose[2]-.035,.026)*.75+ears*.6+blob(0,chin+.008,nose[2]-.02,.022)*.35+n2*.4*(Y<ey+.02),0,1)[...,None]
    im=im*(1-red*.55)+im*np.array([1.09,.77,.72] if not dark else [1.10,.86,.80])*red*.55
    sock=np.clip(np.exp(-(((AX-ex)/.021)**2+((Y-ey+.004)/.014)**2))*(Z>ez-.02),0,1)[...,None]; im*=1-sock*(.24+.1*o['old'])*np.array([.8,1.05,.92])
    fh=blob(0,ey+.055,nose[2]-.03,.045)[...,None]; im*=1+fh*.07
    lc=(im*np.array([.93,.72,.70]) if not dark else im*np.array([.98,.78,.77])); L=np.clip(lips*1.15,0,1)[...,None]; im=im*(1-L)+lc*L; im*=1-(np.exp(-((Y-my)/.0016)**2)*(AX<mw)*(Z>ez-.02)*.55)[...,None]
    # spots
    for _ in range(26): 
        y,x=r.randint(TH),r.randint(TW); cv2.circle(im,(x,y),r.randint(1,3),tuple(float(v) for v in im[y,x]*r.uniform(.55,.85)),-1,cv2.LINE_AA)
    cu,_=rast(hu,curv(o['V'])[T][...,None],TW,TH); cu=cv2.GaussianBlur(fill(cu)[...,0],(0,0),2.5); im*=np.clip(1-np.clip(cu*260,-.12,.5),.45,1.1)[...,None]
    hc=np.array(o['hair'],np.float32); sc=scalp(o.get('recede',0)); alp=0
    im=im*(1-(sc*.80)[...,None])+hc*(sc*.80)[...,None]; im,_=strokes(im,sc,26000,back,.005,hc*.8,.55,r)
    bd=beardR*np.clip(o['stub']*(1+n2*.8),0,1.1); bm=np.maximum(bd,mousR*max(o['stub'],o.get('mous',0))); shade=np.clip(bm,0,1)[...,None]*(.30 if not dark else .38); im=im*(1-shade)+(im*.35+hc*.65)*shade
    dk=hc*.75+5; n=int(24000*o['stub']); im,_=strokes(im,bm**1.3+1e-9,n,down,.0024 if not o['beard'] else .005,dk,.62,r); 
    if o.get('grey'): im,_=strokes(im,bm+1e-9,int(9000*o['grey']),down,.005,(205,200,192),.7,r)
    bc=hc*.7+8 if not o.get('grey') else hc*.55; sh=(browR*.30)[...,None]; im=im*(1-sh)+(im*.3+bc*.7)*sh; im,_=strokes(im,browR**1.2,1150,browd,.0065,bc,.72,r,.2)
    # lash line
    ll=np.exp(-(((AX-ex)/.0165)**2)**2)*np.clip(lids*1.0,0,1)*0; 
    h=rough_h(.06 if o['old']<=.3 else .5,o['stub']); 
    # roughness: oily T zone, dry cheeks
    ro=.56+n3*.12-blob(0,nose[1]+.012,nose[2]-.005,.03)*.17-blob(0,ey+.05,nose[2]-.03,.04)*.10-lips*.18+bm*.18+sc*.25+pore*.05
    return np.clip(im,0,255),nmap(h,1.5),np.clip(ro,.25,1)
if __name__=='__main__':
    only=sys.argv[1:]; loops=T.reshape(-1); uvl=hu.reshape(-1,2); key=np.concatenate([loops[:,None],np.round(uvl*4096).astype(int)],1); uq,first,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); inv=inv.ravel(); vi=loops[first]; tri=inv.reshape(-1,3)
    st=lambda m:m[np.clip(((1-uvl[first][:,1])*TH).astype(int),0,TH-1),np.clip((uvl[first][:,0]*TW).astype(int),0,TW-1)]
    b64=lambda a:base64.b64encode(np.ascontiguousarray(a).tobytes()).decode()
    names=sorted(W); wm=np.zeros((len(B[0]),len(names)),np.float32)
    for j,nm in enumerate(names):
        for i,w in W[nm]: wm[i,j]=w
    json.dump(dict(vi=vi.tolist()),open('out/headvi.json','w'))
    meta=dict(n=len(vi),tri=b64(tri.astype(np.uint16)),uv=b64((np.clip(uvl[first],0,1)*65535).astype(np.uint16)),beard=b64((np.clip(st(cv2.GaussianBlur(beardR,(0,0),3)),0,1)*255).astype(np.uint8)),mous=b64((np.clip(st(cv2.GaussianBlur(mousR,(0,0),3)),0,1)*255).astype(np.uint8)),heads={})
    lf=np.where(np.char.find(G.astype(str),'eyelashes')>=0)[0]; lt=tris(F[lf]); lu=tris(FT[lf]); kk=np.stack([lt.ravel(),lu.ravel()],1); lq,lfi,lin=np.unique(kk,axis=0,return_index=True,return_inverse=True); lv=lq[:,0]; meta['ltri']=b64(lin.ravel().astype(np.uint16)); meta['luv']=UV[lq[:,1]].round(4).ravel().tolist(); ev=avg[np.unique(F[np.where(G=='helper-l-eye')[0]])]; meta['eyer']=float(np.ptp(ev,axis=0)[1]/2); print('eye r',np.ptp(ev,axis=0)/2)
    print('verts',len(vi),'tris',len(tri))
    for s,o in enumerate(CAST):
        o['V']=make(o['race'],o['bulk'],o['muscle'],0,o['old'],o['face']); V=o['V']; org=(eyec(V,'l')+eyec(V,'r'))/2
        sc=st(cv2.GaussianBlur(scalp(o.get('recede',0)).astype(np.float32),(0,0),3)); H=(V[vi]-org); meta['heads'][o['id']]=dict(p=b64(np.round(H*50000).clip(-32767,32767).astype(np.int16)),s=b64((np.clip(sc,0,1)*255).astype(np.uint8)),eye=(eyec(V,'l')-org).round(5).tolist(),lash=b64(np.round((V[lv]-org)*50000).astype(np.int16)),**{('iris' if k=='eye' else k):o[k] for k in ('hair','style','beard','eye','mous','beardlen') if k in o})
        if only and o['id'] not in only: continue
        im,nm,ro=paint(o,s+1); cv2.imwrite(f"out/h_{o['id']}.jpg",im[...,::-1],[1,90]); 
        if o['id'] in('you','isaiah') or 1: cv2.imwrite(f"out/n_{'old' if o['old']>.3 else 'young'}.png",(nm[...,::-1]*255).round().astype(np.uint8)); cv2.imwrite('out/r_head.jpg',(ro*255).astype(np.uint8),[1,88])
        print(o['id'],flush=True)
    json.dump(meta,open('out/heads.json','w'))
