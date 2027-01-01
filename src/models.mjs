/** FAB03 deterministic educational models.
 * Units are explicit. No operational recipe, process qualification, or equipment prediction.
 * Domain errors return NaN rather than silently extrapolating. Models with arbitrary
 * normalized forms are explicitly identified as illustrative, not fitted experimental data.
 */
export const clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
const valid=(...x)=>x.every(Number.isFinite);
const pos=(...x)=>valid(...x)&&x.every(v=>v>0);
const nn=(...x)=>valid(...x)&&x.every(v=>v>=0);
const rad=d=>d*Math.PI/180;
export const numericalAperture=(n,angleDeg)=>pos(n)&&nn(angleDeg)&&angleDeg<=90?n*Math.sin(rad(angleDeg)):NaN;
export const na=numericalAperture;

/** λ in vacuum, nm. k1,k2 are process/convention-dependent, not universal constants.
 * DOF denotes a characteristic full axial span under the chosen k2 convention.
 * This comparative model is not an exact vector/high-NA imaging calculation.
 */
export function rayleigh(lambdaNm,na,k1=.4,k2=.5){
 if(!pos(lambdaNm,na,k1,k2))return{cdNm:NaN,dofNm:NaN};
 return {cdNm:k1*lambdaNm/na,dofNm:k2*lambdaNm/(na*na)};
}
/** Dimensional Fresnel spreading scale (not a CD prediction), for gap in air, μm. */
export const fresnelScale=(lambdaNm,gapUm)=>pos(lambdaNm)&&nn(gapUm)?Math.sqrt(lambdaNm*gapUm*1000):NaN;
export const sinc=x=>Math.abs(x)<1e-10?1:Math.sin(x)/x;
/** 1D scalar Fraunhofer PSF of an ideal slit pupil, intensity ∝ sinc².
 * Spatial coordinate nm; zeros at ±λ/(2NA), for an incoherently emitting point.
 * Distinct from a circular pupil Airy pattern. No coherence/aberration/resist model.
 */
export const slitPSF=(xNm,lambdaNm,na)=>valid(xNm)&&pos(lambdaNm,na)?sinc(2*Math.PI*na*xNm/lambdaNm)**2:NaN;
/** Two equally bright mutually incoherent sources; add intensities, not amplitudes.
 * Samples normalized to their sampled maximum; x coordinate in nm. */
export function twoSourcePSF(separationNm,lambdaNm,na,points=201){
 if(!nn(separationNm)||!pos(lambdaNm,na)||!Number.isInteger(points)||points<3||points>5001)return[];
 let width=separationNm/2+1.5*lambdaNm/na;
 let p=Array.from({length:points},(_,i)=>{let x=-width+2*width*i/(points-1);return{x,intensity:slitPSF(x-separationNm/2,lambdaNm,na)+slitPSF(x+separationNm/2,lambdaNm,na)};});
 let max=Math.max(...p.map(q=>q.intensity));return p.map(q=>({...q,intensity:q.intensity/max}));
}
export const twoSourceContrast=(separationNm,lambdaNm,na)=>{let p=twoSourcePSF(separationNm,lambdaNm,na,1201);if(!p.length)return NaN;let mid=2*slitPSF(separationNm/2,lambdaNm,na),peak=Math.max(...p.map(q=>slitPSF(q.x-separationNm/2,lambdaNm,na)+slitPSF(q.x+separationNm/2,lambdaNm,na)));return clamp((peak-mid)/peak,0,1);};

/** Synthetic alignment marks. Design positions in mm; displacements in nm.
 * Rigid translation and exact rotation, with an optional deterministic noise vector.
 * Angle mrad. Fit is an exact planar least-squares rigid transform (no scale/shear).
 */
export function overlayPoints(dxNm,dyNm,thetaMrad,positions=[[-4,-4],[4,-4],[4,4],[-4,4],[0,0]],noise=[]){
 if(!valid(dxNm,dyNm,thetaMrad)||positions.length<2||!positions.every(p=>Array.isArray(p)&&valid(p[0],p[1])))return{points:[],fit:{dxNm:NaN,dyNm:NaN,thetaMrad:NaN,rmsNm:NaN}};
 let t=thetaMrad/1000,c=Math.cos(t),s=Math.sin(t);
 const points=positions.map(([xMm,yMm],i)=>{let x=xMm*1e6,y=yMm*1e6;let u=c*x-s*y+dxNm+(noise[i]?.[0]??0),v=s*x+c*y+dyNm+(noise[i]?.[1]??0);return{xMm,yMm,dxNm:u-x,dyNm:v-y,xMeasuredNm:u,yMeasuredNm:v};});
 return{points,fit:fitOverlay(points)};
}
export function fitOverlay(points){
 let n=points.length;if(n<2)return{dxNm:NaN,dyNm:NaN,thetaMrad:NaN,rmsNm:NaN};
 let avg=f=>points.reduce((a,p)=>a+f(p),0)/n;
 let x0=avg(p=>p.xMm*1e6),y0=avg(p=>p.yMm*1e6),u0=avg(p=>p.xMm*1e6+p.dxNm),v0=avg(p=>p.yMm*1e6+p.dyNm);
 let cross=0,dot=0,spread=0;
 for(let p of points){let x=p.xMm*1e6-x0,y=p.yMm*1e6-y0,u=p.xMm*1e6+p.dxNm-u0,v=p.yMm*1e6+p.dyNm-v0;dot+=x*u+y*v;cross+=x*v-y*u;spread+=x*x+y*y;}
 if(!pos(spread)||!valid(cross,dot))return{dxNm:NaN,dyNm:NaN,thetaMrad:NaN,rmsNm:NaN};
 let theta=Math.atan2(cross,dot),c=Math.cos(theta),s=Math.sin(theta),dx=u0-c*x0+s*y0,dy=v0-s*x0-c*y0;
 let rms=Math.sqrt(avg(p=>{let x=p.xMm*1e6,y=p.yMm*1e6;return (c*x-s*y+dx-(x+p.dxNm))**2+(s*x+c*y+dy-(y+p.dyNm))**2;}));
 return{dxNm:dx,dyNm:dy,thetaMrad:theta*1000,rmsNm:rms};
}
/** Population SD/RMS and two different uniformity conventions. 
 * Half-range uniformity = (max-min)/(2*mean)*100 (NOT divided by max+min).
 */
export function stats(values){
 if(!Array.isArray(values)||!values.length||!values.every(Number.isFinite))return{count:0,min:NaN,max:NaN,mean:NaN,sigma:NaN,cvPct:NaN,uniformityPct:NaN};
 let n=values.length,min=Math.min(...values),max=Math.max(...values),mean=values.reduce((a,b)=>a+b,0)/n,sigma=Math.sqrt(values.reduce((a,b)=>a+(b-mean)**2,0)/n);
 return{count:n,min,max,mean,sigma,cvPct:mean===0?NaN:100*sigma/Math.abs(mean),uniformityPct:mean===0?NaN:100*(max-min)/(2*Math.abs(mean)),range:max-min};
}
/** Synthetic sampled CD data: CDU metric by population 3σ, not industry sample convention. */
export function cdu(values){let z=stats(values);return {...z,cdu3SigmaNm:3*z.sigma};}
/** Synthetic thickness map on the unit disk. radialPct and tiltPct are relative signed
 * perturbation coefficients. t=t0*[1 + radialPct/100*(2r²−1)+tiltPct/100*x].
 * All samples retained only for parameter combinations ensuring positive film.
 */
export function waferThickness(baseNm,radialPct,tiltPct,n=21){
 if(!pos(baseNm)||!valid(radialPct,tiltPct)||Math.abs(radialPct)+Math.abs(tiltPct)>=100||!Number.isInteger(n)||n<3||n>201)return {points:[],minNm:NaN,maxNm:NaN,meanNm:NaN,uniformityPct:NaN,cvPct:NaN};
 let points=[];for(let j=0;j<n;j++)for(let i=0;i<n;i++){let x=-1+2*i/(n-1),y=-1+2*j/(n-1),r2=x*x+y*y;if(r2<=1+1e-10){let thicknessNm=baseNm*(1+(radialPct/100)*(2*r2-1)+(tiltPct/100)*x);points.push({x,y,thicknessNm,t:thicknessNm});}}
 let z=stats(points.map(p=>p.thicknessNm));return{points,minNm:z.min,maxNm:z.max,meanNm:z.mean,uniformityPct:z.uniformityPct,cvPct:z.cvPct,sigmaNm:z.sigma};
}
/** Purely illustrative interpolation between perfectly conformal (d=0)
 * and a finite-angular-spread directional process (d=1): wall incidence is
 * suppressed; deeper trench shadows preferentially reduce side and bottom coverage.
 * d and aspect ratio dimensionless; every ratio normalized by top film.
 * Numerical coefficients are invented for visualization, not material/process data.
 */
export function coverage(directionality,aspectRatio){if(!valid(directionality,aspectRatio)||directionality<0||directionality>1||aspectRatio<0)return{top:NaN,side:NaN,bottom:NaN};
 let d=directionality,a=aspectRatio;return{top:1,side:1-d*(1-.2/(1+a)),bottom:1-d*(1-1/(1+.25*a))};}
/** A phenomenological self-limiting exponential dose response using exposure divided
 * by an arbitrary characteristic exposure; gpc is provided, not inferred. No recipe.
 */
export function aldSaturation(exposure,cycles,gpcNm){if(!nn(exposure,cycles,gpcNm))return{fraction:NaN,thicknessNm:NaN};let fraction=-Math.expm1(-exposure);return{fraction,thicknessNm:cycles*gpcNm*fraction};}
/** Unit-driving-force serial resistances/normalized flux: 1/(1/transfer+1/reaction).
 * Both coefficients in same normalized units, not actual gas kinetic parameters. */
export const cvdRate=(transfer,reaction)=>nn(transfer,reaction)?(transfer===0||reaction===0?0:1/(1/transfer+1/reaction)):NaN;
/** Stoney relation Δκ=6(1−νs)σf tf/(Es ts²).
 * Equibiaxial, isotropic substrate, thin uniform film tf≪ts; small curvature.
 * Sign follows the chosen curvature/stress convention; magnitude radius |1/κ|.
 */
export function stoney(stressMPa,filmNm,substrateUm,modulusGPa,nu){if(!valid(stressMPa,nu)||!pos(filmNm,substrateUm,modulusGPa)||nu<=-1||nu>=.5)return{curvaturePerM:NaN,radiusM:NaN,thinFilmRatio:NaN};let tf=filmNm*1e-9,ts=substrateUm*1e-6,curvaturePerM=6*(1-nu)*stressMPa*1e6*tf/(modulusGPa*1e9*ts*ts);return{curvaturePerM,radiusM:curvaturePerM===0?Infinity:Math.abs(1/curvaturePerM),thinFilmRatio:tf/ts};}
/** Equally spaced collinear four-point probes on laterally infinite, uniform thin
 * sheet; thickness ≪ probe spacing. Sheet resistance π/ln 2 × V/I.
 * Bulk resistivity ρ=Rs t; thickness nm to cm. Use positive reading magnitudes.
 */
export function fourPoint(vMv,iMa,filmNm){if(!nn(vMv)||!pos(iMa,filmNm))return{sheetOhm:NaN,resistivityOhmCm:NaN};let sheetOhm=Math.PI/Math.log(2)*vMv/iMa;return{sheetOhm,resistivityOhmCm:sheetOhm*filmNm*1e-7};}
/** Round-trip phase thickness in a nonabsorbing planar film, real n, internal
 * propagation angle. NOT Δ or Ψ of real ellipsometry; no multilayer inversion.
 */
export function opticalPhase(n,filmNm,lambdaNm,angleDeg=0){if(!pos(n,lambdaNm)||!nn(filmNm,angleDeg)||angleDeg>=90)return{phaseRad:NaN,phaseDeg:NaN};let phaseRad=4*Math.PI*n*filmNm*Math.cos(rad(angleDeg))/lambdaNm;return{phaseRad,phaseDeg:phaseRad*180/Math.PI};}
/** Relative empirical power-law illustration: t/tref=(ω/ωref)^(-exponent).
 * Exponent supplied by user, no universal spin process relationship. */
export const spinThickness=(relativeSpeed,exponent=.5)=>pos(relativeSpeed)&&nn(exponent)?relativeSpeed**(-exponent):NaN;

export function knudsen(ell,L){return Number.isFinite(ell)&&Number.isFinite(L)&&ell>=0&&L>0?ell/L:NaN}
