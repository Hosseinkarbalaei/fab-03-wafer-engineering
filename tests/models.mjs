import assert from 'node:assert/strict';
import * as m from '../src/models.mjs';
let checks=0;
const ok=(x,n)=>{assert.ok(x,n);checks++;};
const near=(x,y,n,eps=1e-9)=>ok(Math.abs(x-y)<=eps*Math.max(1,Math.abs(x),Math.abs(y)),n+' ('+x+' vs '+y+')');
for(let n of [1,1.33,1.5])for(let angle of [0,15,30,60,90]){
 near(m.numericalAperture(n,angle),n*Math.sin(angle*Math.PI/180),'NA');
}
for(let lambda of [13.5,193,248,365,436])for(let na of [.33,.55,.65,1.35])for(let k1 of [.25,.4,.61]) {
 const a=m.rayleigh(lambda,na,k1,.5),b=m.rayleigh(lambda,2*na,k1,.5);
 near(a.cdNm,k1*lambda/na,'CD');near(b.cdNm,a.cdNm/2,'CD doubling NA');near(b.dofNm,a.dofNm/4,'DOF doubling NA');
 near(m.slitPSF(0,lambda,na),1,'slit peak');near(m.slitPSF(lambda/(2*na),lambda,na),0,'first slit zero',1e-13);
 near(m.slitPSF(-.31*lambda/na,lambda,na),m.slitPSF(.31*lambda/na,lambda,na),'symmetry');
 for(let sep of [0,.1*lambda/na,lambda/(2*na),2*lambda/na]){
  let p=m.twoSourcePSF(sep,lambda,na);near(Math.max(...p.map(q=>q.intensity)),1,'normalized PSF');
  near(p[0].intensity,p[p.length-1].intensity,'two source symmetric');ok(p.every(q=>q.intensity>=0&&q.intensity<=1),'intensity range');
 }
}
near(m.fresnelScale(400,1),Math.sqrt(400000),'Fresnel units');near(m.fresnelScale(400,4),2*m.fresnelScale(400,1),'Fresnel gap scaling');near(m.fresnelScale(400,0),0,'contact limit');near(m.twoSourceContrast(0,193,.85),0,'coincident sources');
let marks=[[-3,-5],[2,-7],[3,6],[0,8],[-2,-4]];
for(let dx of [-50,0,20])for(let dy of [-28,0,50])for(let t of [-.005,0,.013]){
 let r=m.overlayPoints(dx,dy,t,marks);
 near(r.fit.dxNm,dx,'overlay dx recovered',1e-7);near(r.fit.dyNm,dy,'overlay dy recovered',1e-7);near(r.fit.thetaMrad,t,'overlay theta recovered',1e-10);near(r.fit.rmsNm,0,'exact rigid residual',1e-7);
}
ok(m.overlayPoints(3,4,.01,marks,[[1,2],[3,-4],[0,1],[-3,2],[4,5]]).fit.rmsNm>0,'non-rigid noise remains');
let s=m.cdu([8,10,12]);near(s.mean,10,'CD mean');near(s.cdu3SigmaNm,Math.sqrt(8/3)*3,'population 3 sigma');near(s.uniformityPct,20,'half-range relative mean');
for(let base of [20,100,1000])for(let a of [-10,0,15])for(let b of [-5,0,8]){
 let r=m.waferThickness(base,a,b,21);ok(r.points.every(p=>p.x*p.x+p.y*p.y<=1+1e-9&&p.thicknessNm>0),'wafer disk domain');
 let ts=r.points.map(p=>p.thicknessNm);near(r.meanNm,ts.reduce((s,v)=>s+v,0)/ts.length,'thickness mean');near(r.minNm,Math.min(...ts),'thickness min');near(r.maxNm,Math.max(...ts),'thickness max');near(r.uniformityPct,100*(r.maxNm-r.minNm)/(2*r.meanNm),'uniformity convention');
}
let flat=m.waferThickness(100,0,0);near(flat.meanNm,100,'uniform thickness');near(flat.uniformityPct,0,'flat uniformity');
for(let a of [0,1,2,5,10]){
 let ideal=m.coverage(0,a);near(ideal.side,1,'conformal side');near(ideal.bottom,1,'conformal bottom');
 for(let d of [0,.25,.5,.75,1]){
  let z=m.coverage(d,a);ok(z.side>=0&&z.side<=1&&z.bottom>=0&&z.bottom<=1,'coverage bounded');near(z.top,1,'top ref');ok(m.coverage(d,a+1).side<=z.side&&m.coverage(d,a+1).bottom<=z.bottom,'non-increasing with AR');
 }
}
for(let E of [0,.25,1,5,50]){let z=m.aldSaturation(E,100,.1);near(z.thicknessNm,z.fraction*10,'ALD cycle linear');ok(z.fraction>=0&&z.fraction<=1,'bounded ALD');}
near(m.aldSaturation(0,100,.1).thicknessNm,0,'zero dose');near(m.aldSaturation(100,100,.1).thicknessNm,10,'saturation');
near(m.cvdRate(0,1),0,'no transport');near(m.cvdRate(2,2),1,'equal serial rates');near(m.cvdRate(2,1e9),2,'transport-limited',1e-8);near(m.cvdRate(1e9,2),2,'reaction-limited',1e-8);
for(let stress of [-100,0,200])for(let film of [20,100])for(let sub of [200,500,775]){
 const z=m.stoney(stress,film,sub,130,.28);near(z.curvaturePerM,6*.72*stress*1e6*film*1e-9/(130e9*(sub*1e-6)**2),'Stoney');near(m.stoney(stress,film,2*sub,130,.28).curvaturePerM,z.curvaturePerM/4,'Stoney scaling');
 if(stress===0)ok(z.radiusM===Infinity,'flat infinite radius');else near(z.radiusM,1/Math.abs(z.curvaturePerM),'radius magnitude');
}
let fp=m.fourPoint(2,1,100);near(fp.sheetOhm,2*Math.PI/Math.log(2),'sheet formula');near(fp.resistivityOhmCm,fp.sheetOhm*1e-5,'nm to cm');
near(m.opticalPhase(1.5,100,600).phaseRad,Math.PI,'round trip phase');near(m.opticalPhase(1.5,100,600,60).phaseRad,Math.PI/2,'internal angle');near(m.spinThickness(4,.5),.5,'relative spin');
ok(Number.isNaN(m.rayleigh(0,.3).cdNm),'invalid lambda rejected');ok(Number.isNaN(m.fourPoint(1,0,10).sheetOhm),'invalid current rejected');ok(Number.isNaN(m.numericalAperture(1,91)),'invalid angle rejected');ok(m.waferThickness(100,90,20).points.length===0,'invalid synthetic map rejected');
console.log(JSON.stringify({checks,passed:checks,failed:0,scope:'deterministic educational arithmetic, units, geometry and limiting cases'}));
for (const ell of [0,1e-9,.01,1,10,1000]) for(const L of [1e-6,.001,1,99]) near(m.knudsen(ell,L),ell/L,'unitless Knudsen ratio');
ok(Number.isNaN(m.knudsen(-1,1)),'invalid mean free path rejected');ok(Number.isNaN(m.knudsen(1,0)),'invalid length rejected');console.log('Additional Kn checks passed: 26; total',checks);
