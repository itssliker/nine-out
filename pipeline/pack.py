import subprocess,glob,os,json,numpy as np
r=subprocess.run(['ffmpeg','-v','error','-i','inputs/walking.ogg','-f','f32le','-ac','1','-ar','24000','-'],capture_output=True).stdout; d=np.frombuffer(r,'f4')
e=np.convolve(np.abs(d),np.ones(240)/240,'same'); on=[];i=0
while i<len(d):
    if e[i]>.012 and (not on or i-on[-1]>7200): on.append(max(0,i-120)); i+=7200
    else: i+=1
print('steps',len(on),[round(o/24000,2) for o in on])
for k,o in enumerate(on):
    s=d[o:o+9000].copy(); s*=np.minimum(1,(len(s)-np.arange(len(s)))/1500); s=s/np.abs(s).max()*.9
    subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar','24000','-ac','1','-i','-','-b:a','64k','-write_xing','0','-id3v2_version','0',f'out/step_{k}.mp3'],input=s.astype('f4').tobytes(),check=True)
b=b'';ix={}
from voices import G,C,LG,CI,ZM
TX={}
for w in LG:
    for c_,L in G.items():
        for i,t in enumerate(L): TX[f'{w}_{c_}_{i}']=t
for w,(v,sp,D) in C.items():
    for c_,L in D.items():
        for i,t in enumerate(L): TX[f'{w}_{c_}_{i}']=t
for c_,L in CI.items():
    for i,(t,v,sp) in enumerate(L): TX[f'ci_{c_}_{i}']=t
for c_,L in ZM.items():
    for i,t in enumerate(L): TX[f'me_{c_}_{i}']=t
for f in sorted(glob.glob('out/step_*.mp3'))+sorted(glob.glob('out/v/*.mp3')):
    q=open(f,'rb').read(); br=64000 if 'step_' in f else 40000; ix[os.path.basename(f)[:-4]]=[len(b),len(q),round(len(q)*8/br,2)]+([TX[n_]] if (n_:=os.path.basename(f)[:-4]) in TX else []); b+=q
open('../game/assets/voices.mp3','wb').write(b); json.dump(ix,open('../game/assets/voices.json','w'),separators=(',',':')); print(len(ix),len(b))
