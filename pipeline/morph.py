from base import *; import base64
H=json.load(open('out/heads.json')); vi=np.array(json.load(open('out/headvi.json'))['vi']); G=B[4]; F=np.array(B[2])
lf=np.where(np.char.find(G.astype(str),'eyelashes')>=0)[0]; lt=tris(F[lf]); lu=tris(np.array(B[3])[lf]); lv=np.unique(np.stack([lt.ravel(),lu.ravel()],1),axis=0)[:,0]
D_=D+'targets/expression/units/caucasian/'; have=[f[:-7] for f in os.listdir(D_) if f.endswith('.target')]
E=dict(smile=[('mouth-corner-puller',1.5),('mouth-elevation',.35),('eye-left-slit',.3),('eye-right-slit',.3),('mouth-part-later',0.0),('cheek-up',.0)],shock=[('mouth-open',.75),('eyebrows-left-up',1),('eyebrows-right-up',1),('eye-left-opened-up',.7),('eye-right-opened-up',.7)],worry=[('eyebrows-left-inner-up',1),('eyebrows-right-inner-up',1),('mouth-depression',.7)],angry=[('eyebrows-left-down',1),('eyebrows-right-down',1),('mouth-compression',.6),('nose-compression',.4),('eye-left-slit',.35),('eye-right-slit',.35)],blink=[('eye-left-closure',1),('eye-right-closure',1)],talk=[('mouth-open',.38)])
b=lambda a:base64.b64encode(np.ascontiguousarray(a).tobytes()).decode(); O={}
for k,L in E.items():
    d=np.zeros((19158,3)); used=[]
    for n,w in L:
        if n not in have or not w: continue
        i,x=target('expression/units/caucasian/'+n); d[i]+=x*w*.1; used.append(n)
    print(k,used,'max mm',round(np.abs(d[vi]).max()*1000,1)); O[k]=dict(p=b(np.round(d[vi]*200000).clip(-32767,32767).astype(np.int16)),l=b(np.round(d[lv]*200000).clip(-32767,32767).astype(np.int16)))
json.dump(O,open('out/faces.json','w')); print(len(vi),len(lv),os.path.getsize('out/faces.json'))
