import sys; sys.argv=['x']
src=open('anim2.py').read(); head=src[:src.index("walk('w_stern'")].replace("inputs/anim_base.json","out/anim2.json"); exec(head)
def vel(f):
    n,G,P,ft=bvh(D_+f); v=np.linalg.norm(np.diff(P[::24,0][:,[0,2]],axis=0),axis=1); print(f,len(P),v.round(1).tolist()[:45],'hip',P[::120,0,1].round(0).tolist()[:14]); return len(P)
for f in ['020/20_08.bvh','104/104_03.bvh','091/91_25.bvh','105/105_24.bvh','137/137_16.bvh']: vel(f)
def tr(nm,f,lo,hi,a,b):
    try: walk(nm,f,lo,hi,a,b)
    except Exception as e: print(nm,'ERR',e)
tr('z_franken','104/104_03.bvh',520,1100,120,230); tr('z_march','020/20_08.bvh',60,900,110,260); tr('z_drag','091/91_25.bvh',500,1800,110,240); tr('z_hurt','105/105_24.bvh',760,1500,120,240)
json.dump(J,open('../game/assets/anim.json','w'),separators=(',',':')); print(os.path.getsize('../game/assets/anim.json'))
