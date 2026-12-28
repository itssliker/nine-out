exec(open('helpers.py').read())
def e(j,w=0):
    try: v=pg.evaluate(j)
    except Exception as x: v='ERR '+str(x)[:300]
    print('  ',j[:80],'=>',json.dumps(v)[:200],flush=True); w and pg.wait_for_timeout(w); return v
def begin(k,role='runner'):
    print('==',k,role); e(f"(()=>{{NO.role('{role}');NO.start({{...NO.fresh(seedFor('{k}'))}});NO.guards.length=0;return NO.run.routes}})()")
end="[NO.playing,document.querySelector('#end p').textContent.slice(0,90)]"
# a real start: win every friend by fetching
begin('fence')
for m in ['isaiah','rafael','kai','terrence','mateo','malik','dez','andre']:
    e(f"(()=>{{const P=NO.crew['{m}'].root.position,Q={{isaiah:'glasses',rafael:'letter',malik:'clay',dez:'battery',andre:'queen',terrence:'wraps',mateo:'soap',kai:'thread'}}['{m}'],near=(x,z)=>{{let b;for(const [a,c] of [[1.2,0],[-1.2,0],[0,1.2],[0,-1.2],[1,1],[-1,-1],[1,-1],[-1,1]]){{const r=goTo(x+a,z+c);if(r!=='NO PATH'&&!r.startsWith('STUCK')&&r!=='-')return r;b=r}}return b}};const o=[near(P.x,P.z)];use(.1);o.push(dlg().length);const I=NO.props[Q].position;o.push(near(I.x,I.z));use(.8);o.push(!!NO.S.items[Q],NO.S.min|0);if(NO.S.min>1200)NO.S.min=700;near(P.x,P.z);use(.1);dlg();return [...o,!!NO.S.trust['{m}']]}})()")
e("NO.S.tools"); e("goTo(...NO.run.site.cut.map((v,i)=>v+(i==0?(NO.run.site.cut[0]>57?-.9:0):(NO.run.site.cut[0]>57?0:NO.run.site.cut[1]<0?.9:-.9))))"); e("use(4.7)",700); e("NO.outside"); e("goTo(NO.run.site.hatch[0],NO.run.site.hatch[1]-.8)"); e("use(3.2)"); e(end)
begin('crypt'); e("(()=>{NO.S.trust={rafael:1};NO.S.tools={crank:1};const s=NO.mk(NO.S.seed).shelf;return s})()"); e("(()=>{const s=NO.run.shelf,x=-36.4+(s%3)*4.2,z=s<3?10.1:4.6;return goTo(x,z)})()"); e("use(2.6)",700); e("NO.outside"); e("goTo(NO.run.site.hatch[0],NO.run.site.hatch[1]-.8)"); e("use(3.2)"); e(end)
begin('van','picker'); e("NO.S.known={van:1};[NO.props.fuel.visible,NO.props.fuel.position]"); e("goTo(-32.2,30.4)"); e("use(12.4)"); e("(()=>{const p=NO.props.fuel.position;return [[0,-1.1],[-1.2,0],[0,1.1]].map(d=>goTo(p.x+d[0],p.z+d[1]))})()"); e("use(.9)"); e("NO.S.items"); e("goTo(-62,1.0)"); e("use(3)"); e("goTo(-60,12.6)"); e("use(4.2)"); e("use(1.8)"); e("R(10);1"); e(end)
begin('truck'); e("NO.S.trust={mateo:1};NO.S.min=965;goTo(12.8,6)"); e("use(.8)"); e("goTo(13,19.2)"); e("use(2.2)"); e(end)
begin('dig'); e("NO.S.trust={isaiah:1,rafael:1,malik:1};NO.S.tools={chisel:1};NO.S.edge=100;NO.S.dug=360;NO.S.min=1318;R(1.5);NO.guards.length=0;goTo(-9.3,-7.7)"); e("use(1)",700); e("goTo(21.2,-12.6)"); e("use(6.6)"); e("goTo(55.2,-17.3)"); e("use(3.4)"); e(end)
begin('fence','slim'); e("goTo(-26,21.8)"); e("use(1.6)",700); e("[NO.pl.p.x,NO.pl.p.z]"); e("NO.S.trust={isaiah:1};(()=>{const v=NO.run.vents[0];return v})()")
