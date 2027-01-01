"""Independent Python/NumPy reference comparison for the actual FAB03 JS kernels.
Educational formula consistency only; no claimed process or device validation.
Run: python python/reference-check.py (requires Node.js, numpy).
"""
import json, subprocess, math, pathlib
import numpy as np
root=pathlib.Path(__file__).resolve().parents[1]
script=r"""
import * as m from './src/models.mjs';
let r={optics:[],psf:[],overlay:[],map:[],ald:[],transport:[],stress:[],probe:[],phase:[]};
for(let l of [13.5,193,248,365,436])for(let a of [.33,.55,.85,1.35])for(let k of [.25,.4,.61]){
r.optics.push({l,a,k,d:m.rayleigh(l,a,k,.5),f:m.fresnelScale(l,2)});
for(let q of [-1.5,-.5,0,.5,1.5])r.psf.push({l,a,q,p:m.slitPSF(q*l/a,l,a)});
}
const pos=[[-3,-4],[4,-3],[5,2],[1,5],[-4,1]];
for(let dx of [-15,0,20])for(let dy of [-30,0,40])for(let t of [-.03,0,.013])for(let noisy of [false,true]) {
  const noise=noisy?[[1,2],[-2,1],[0,1],[4,-3],[-1,1]]:[];
  r.overlay.push({dx,dy,t,noisy,...m.overlayPoints(dx,dy,t,pos,noise)});
}
for(let b of [10,100,500])for(let a of [-15,0,20])for(let t of [-12,0,8])r.map.push({b,a,t,...m.waferThickness(b,a,t,17)});
for(let e of [0,.1,.5,1,4,10,100])for(let c of [0,25,120])r.ald.push({e,c,v:m.aldSaturation(e,c,.11)});
for(let a of [0,.01,.3,1,20])for(let b of [0,.05,1,40])r.transport.push({a,b,v:m.cvdRate(a,b)});
for(let s of [-200,-40,0,75,200])for(let f of [20,150,500])for(let t of [100,400,775])r.stress.push({s,f,t,v:m.stoney(s,f,t,130,.28)});
for(let v of [.01,1,5])for(let i of [.1,1,5])for(let f of [20,500])r.probe.push({v,i,f,d:m.fourPoint(v,i,f)});
for(let n of [1.2,1.5,2.0])for(let f of [10,150,750])for(let l of [193,632.8])for(let a of [0,30,60])r.phase.push({n,f,l,a,v:m.opticalPhase(n,f,l,a)});
console.log(JSON.stringify(r));
"""
data=json.loads(subprocess.run(['node','--input-type=module','-e',script],cwd=root,capture_output=True,text=True,check=True).stdout)
n=0
def near(a,b,label,atol=1e-8,rtol=1e-9):
    global n
    if not math.isclose(a,b,abs_tol=atol,rel_tol=rtol):raise AssertionError((label,a,b))
    n+=1
for x in data['optics']:
    near(x['d']['cdNm'],x['k']*x['l']/x['a'],'CD');near(x['d']['dofNm'],.5*x['l']/x['a']**2,'DOF');near(x['f'],math.sqrt(x['l']*2000),'Fresnel')
for x in data['psf']:
    near(x['p'],np.sinc(2*x['q'])**2,'numpy normalized sinc squared')
for x in data['overlay']:
    p=np.array([[q['xMm']*1e6,q['yMm']*1e6] for q in x['points']])
    q=np.array([[r['xMeasuredNm'],r['yMeasuredNm']] for r in x['points']])
    # independent SVD-based Kabsch/Procrustes solution, row-vector convention.
    pc=p.mean(axis=0);qc=q.mean(axis=0)
    u,_,vt=np.linalg.svd((p-pc).T@(q-qc))
    R=u@np.diag([1.,np.linalg.det(u@vt)])@vt
    shift=qc-pc@R
    angle=math.atan2(R[0,1],R[0,0])*1000
    residual=np.sqrt(np.mean(np.sum((p@R+shift-q)**2,axis=1)))
    near(x['fit']['dxNm'],shift[0],'SVD overlay dx',1e-7)
    near(x['fit']['dyNm'],shift[1],'SVD overlay dy',1e-7)
    near(x['fit']['thetaMrad'],angle,'SVD overlay angle',1e-9)
    near(x['fit']['rmsNm'],residual,'SVD overlay RMS',1e-7)
for x in data['map']:
    u=np.linspace(-1,1,17);xx,yy=np.meshgrid(u,u);mask=(xx**2+yy**2)<=1+1e-10
    expected=x['b']*(1+x['a']/100*(2*(xx[mask]**2+yy[mask]**2)-1)+x['t']/100*xx[mask])
    actual=np.array([p['thicknessNm'] for p in x['points']])
    assert len(expected)==len(actual)
    for a,b in zip(actual,expected):near(a,b,'per-point map')
    near(x['meanNm'],expected.mean(),'map mean')
    near(x['minNm'],expected.min(),'map min')
    near(x['maxNm'],expected.max(),'map max')
    near(x['uniformityPct'],100*np.ptp(expected)/(2*expected.mean()),'map uniformity')
    near(x['cvPct'],100*expected.std()/expected.mean(),'map CV')
for x in data['ald']:
    f=1-math.exp(-x['e']);near(x['v']['fraction'],f,'ALD');near(x['v']['thicknessNm'],f*x['c']*.11,'ALD thickness')
for x in data['transport']:
    a,b=x['a'],x['b'];near(x['v'],a*b/(a+b) if a+b else 0,'serial transport/reaction')
for x in data['stress']:
    # biaxial modulus E/(1−ν); SI conversion explicitly separated
    biax=130e9/.72;stress=x['s']*1e6;film=x['f']*1e-9;sub=x['t']*1e-6
    k=6*stress*film/(biax*sub**2);near(x['v']['curvaturePerM'],k,'Stoney')
    if k:near(x['v']['radiusM'],abs(1/k),'radius')
for x in data['probe']:
    rs=math.pi/math.log(2)*(x['v']*1e-3)/(x['i']*1e-3)
    near(x['d']['sheetOhm'],rs,'4pt');near(x['d']['resistivityOhmCm'],rs*x['f']*1e-7,'resistivity')
for x in data['phase']:
    optical_path=2*x['n']*x['f']*math.cos(math.radians(x['a']))
    near(x['v']['phaseRad'],2*math.pi*optical_path/x['l'],'optical phase')
report={'checks':n,'errors':0,'scope':'Independent NumPy/SVD and SI checks of the exact JS kernel outputs; synthetic illustrations, not manufacturing data'}
print(json.dumps(report,ensure_ascii=False))
# Separately sweep unit-consistent Knudsen ratio over 20 decades using NumPy.
grid=np.geomspace(1e-10,1e10,101);lengths=np.array([1e-9,.1,1.,100.,1e6])
pairs=[[float(el),float(L)] for L in lengths for el in grid]
js="import {knudsen} from './src/models.mjs';const p="+json.dumps(pairs)+";console.log(JSON.stringify(p.map(([e,l])=>knudsen(e,l))))"
actual=np.array(json.loads(subprocess.check_output(['node','--input-type=module','-e',js],cwd=pathlib.Path(__file__).resolve().parents[1],text=True)))
expect=np.divide(np.array(pairs)[:,0],np.array(pairs)[:,1])
assert np.allclose(actual,expect,rtol=1e-12,atol=0)
print(json.dumps({'additional_knudsen_checks':len(pairs),'errors':0,'total':n+len(pairs)}))
