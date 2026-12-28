from base import *; import bpy, base64; from scipy.spatial import cKDTree
dec=lambda s,t:np.frombuffer(base64.b64decode(s),t)
Bd=json.load(open('out/bodies.json')); Hd=json.load(open('out/heads.json')); b64=lambda a:base64.b64encode(np.ascontiguousarray(a).tobytes()).decode()
srgb=lambda h:np.array([(h>>16)&255,(h>>8)&255,h&255],float)
def dm(V,T,n):
    m=bpy.data.meshes.new('m'); m.from_pydata([tuple(v) for v in V],[],[tuple(int(i) for i in t) for t in T]); m.update(); o=bpy.data.objects.new('o',m); bpy.context.scene.collection.objects.link(o); d=o.modifiers.new('d','DECIMATE'); d.ratio=min(1,n/len(T)); e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; e.calc_loop_triangles(); v=np.array([x.co[:] for x in e.vertices]); t=np.array([x.vertices[:] for x in e.loop_triangles]); return v,t
def build(kind,head,tone,cols,cap):
    d=Bd[kind]; V=dec(d['p'],np.int16).reshape(-1,3)/30000.; ao=dec(d['ao'],np.uint8)/255.; si=dec(d['si'],np.uint8).reshape(-1,4); sw=dec(d['sw'],np.uint8).reshape(-1,4); T=dec(d['tri'],np.uint16).reshape(-1,3); vs=[];ts=[];cs=[];iss=[];ws=[];k=0
    parts=[(['shirt','collar','trim','pocket'],1000),(['pants','trimp'],700),(['shoe'],260),(['skin'],700),(['vest','belt','gear'],700)]
    for names,n in parts:
        t=np.concatenate([T[s//3:(s+c)//3] for m,s,c in d['groups'] if m in names] or [np.zeros((0,3),int)]); 
        if not len(t): continue
        u,inv=np.unique(t.ravel(),return_inverse=True); v,tt=dm(V[u],inv.reshape(-1,3),n); q=u[cKDTree(V[u]).query(v)[1]]; c=tone if names[0]=='skin' else srgb(cols[names[0]]); col=c[None]*(.45+.6*ao[q])[:,None]; vs.append(v);ts.append(tt+k);cs.append(col);iss.append(si[q]);ws.append(sw[q]);k+=len(v)
    h=Hd['heads'][head]; P=dec(h['p'],np.int16).reshape(-1,3)/50000.; uv=dec(Hd['uv'],np.uint16).reshape(-1,2)/65535.; Th=dec(Hd['tri'],np.uint16).reshape(-1,3); im=cv2.imread(f'out/h_{head}.jpg')[...,::-1]; im=cv2.GaussianBlur(im,(0,0),4); C=im[np.clip(((1-uv[:,1])*1024).astype(int),0,1023),np.clip((uv[:,0]*1536).astype(int),0,1535)].astype(float); scalp=dec(h['s'],np.uint8)/255.
    N=normals(P,Th); P2=P+N*(scalp*.007)[:,None]; v,tt=dm(P2,Th,1000); q=cKDTree(P2).query(v)[1]; hb=d['names'].index('head'); vs.append(v+np.array(d['eye']));ts.append(tt+k);cs.append(C[q]);iss.append(np.tile([hb,0,0,0],(len(v),1)));ws.append(np.tile([255,0,0,0],(len(v),1)));k+=len(v)
    if cap:
        v=[];t=[]; n,r=16,5
        for j in range(r+1):
            for i in range(n):
                a=j/r*np.pi/2; th=i/n*2*np.pi; v.append([np.sin(th)*.088*np.cos(a)**.8,.034+np.sin(a)*.09,-.079+np.cos(th)*.11*np.cos(a)**.74])
        for j in range(r):
            for i in range(n): a=j*n+i;b=j*n+(i+1)%n; t+=[[a,b,b+n],[a,b+n,a+n]]
        b0=len(v)
        for i in range(9):
            u=i/8*2-1; th=u*1.1; v.append([np.sin(th)*.088,.036,-.079+np.cos(th)*.11]); v.append([np.sin(th)*.1,.022-u*u*.014,-.079+np.cos(th)*.11+.066*np.sqrt(1-u*u*.95)])
        for i in range(8): a=b0+i*2; t+=[[a,a+1,a+2],[a+2,a+1,a+3]]
        v=np.array(v)+np.array(d['eye']); vs.append(v);ts.append(np.array(t)+k);cs.append(np.tile(srgb(0x14181d),(len(v),1)).astype(float));iss.append(np.tile([hb,0,0,0],(len(v),1)));ws.append(np.tile([255,0,0,0],(len(v),1)));k+=len(v)
    v=np.vstack(vs);t=np.vstack(ts); print(kind,len(v),len(t)); return dict(p=b64(np.round(v*30000).astype(np.int16)),n=b64(np.round(normals(v,t)*127).astype(np.int8)),c=b64(np.clip(np.vstack(cs),0,255).astype(np.uint8)),si=b64(np.vstack(iss).astype(np.uint8)),sw=b64(np.vstack(ws).astype(np.uint8)),t=b64(t.astype(np.uint16)))
O=dict(g=build('g','g2',np.array([190,145,118.]),{'shirt':0x33414f,'pants':0x1b2128,'shoe':0x0e0e0f,'vest':0x181b1f},1),n=build('n','you',np.array([176,126,96.]),{'shirt':0xb25a28,'pants':0xb25a28,'shoe':0x3b3a38},0))
json.dump(O,open('out/lod.json','w'))
