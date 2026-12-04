/* v2.2 engineering helpers. They reconstruct motion, not a reference author's source. */
(function(root,factory){if(typeof module==='object'&&module.exports)module.exports=factory();else root.MyckyVideoRecipes=factory();})(typeof globalThis==='object'?globalThis:this,function(){
'use strict';
const clamp=x=>Math.max(0,Math.min(1,x));
function finite(...v){if(!v.every(Number.isFinite))throw Error('Finite numeric input required');}
function fanClones(base,pivot,q,{count,step}){
 finite(base.x,base.y,base.angle,...pivot,q,step);
 if(pivot.length!==2||!Number.isInteger(count)||count<1||count>64)throw Error('2D pivot and 1..64 copies required');
 q=clamp(q);return Array.from({length:count},(_,k)=>{
  if(k===0||q===0)return {...base};
  const a=step*k*q*Math.PI/180,c=Math.cos(a),s=Math.sin(a),x=base.x-pivot[0],y=base.y-pivot[1];
  return {x:pivot[0]+c*x-s*y,y:pivot[1]+s*x+c*y,angle:base.angle+step*k*q};
 });
}
/* Interval weights = visible coverage change on a fixed registered canvas.
 * Piecewise-linear inverse is deterministic/monotone, but is NOT C1 at knots.
 * Measure densely, regularize weights, and review velocity before using it. */
function changeClock(qs,weights){
 if(qs.length<2||weights.length!==qs.length-1||qs[0]!==0||qs.at(-1)!==1)throw Error('Complete 0..1 progress table required');
 finite(...qs,...weights);
 if(weights.some(x=>x<0)||qs.some((x,i)=>i&&x<=qs[i-1]))throw Error('Strict progress and nonnegative change required');
 const total=weights.reduce((a,b)=>a+b,0);
 if(total===0)return {at(u){finite(u);return clamp(u)}};
 const avg=total/weights.length,ws=weights.map(x=>Math.max(x,avg*1e-4));
 const sum=ws.reduce((a,b)=>a+b,0),cs=[0];for(const w of ws)cs.push(cs.at(-1)+w/sum);cs[cs.length-1]=1;
 return {at(u){finite(u);u=clamp(u);if(u===0||u===1)return u;
  let lo=0,hi=cs.length-1;while(hi-lo>1){let mid=(lo+hi)>>1;if(cs[mid]<u)lo=mid;else hi=mid;}
  return qs[lo]+(qs[hi]-qs[lo])*(u-cs[lo])/(cs[hi]-cs[lo]);
 }};
}
/* DAYU implementations are engineering reconstructions, not recovered author code.
 * Angles are radians in SVG's x-right/y-down plane. Geometry is never randomized. */
function smooth(u){u=clamp(u);return u*u*u*(u*(u*6-15)+10);}
function motionProgress(u,ramp=.2){
 u=clamp(u);
 const rise=x=>(x/2-ramp*Math.sin(Math.PI*x/ramp)/(2*Math.PI))/(1-ramp);
 if(u<ramp)return rise(u);
 if(u>1-ramp)return 1-rise(1-u);
 return (u-ramp/2)/(1-ramp);
}
function subtractiveArcSplit(opts,q){
 const {cx,cy,rOuter,rInner,segments,splitGapRad=0,rotateDeg=0}=opts;
 finite(cx,cy,rOuter,rInner,splitGapRad,rotateDeg,q);
 if(rOuter<=0||rInner<0||rInner>=rOuter||splitGapRad<0)throw Error('Positive ordered radii and nonnegative angular gap required');
 if(!Array.isArray(segments)||!segments.length||segments.length>64)throw Error('1..64 unwrapped arc segments required');
 const finalInner=opts.rInnerFinal??rOuter-(rOuter-rInner)*.22;
 finite(finalInner);if(finalInner<rInner||finalInner>=rOuter)throw Error('Final inner radius must thin within the outer circle');
 const hasAnchor=Object.hasOwn(opts,'starCx')||Object.hasOwn(opts,'starCy');
 const starCx=hasAnchor?opts.starCx:cx,starCy=hasAnchor?opts.starCy:cy;
 finite(starCx,starCy);
 q=clamp(q);
 const cut=motionProgress((q-.35)/.45),bloom=smooth((q-.8)/.2);
 const arcs=segments.map(s=>{
  const {a0,a1,taperStart=1,taperEnd=1}=s;
  finite(a0,a1,taperStart,taperEnd);
  const span=a1-a0;
  if(span<=0||span>2*Math.PI+1e-9||taperStart<0||taperStart>1||taperEnd<0||taperEnd>1)throw Error('Positive unwrapped span <=2pi and taper strengths 0..1 required');
  // Saturate the cut on narrow spans rather than reversing their winding.
  const halfGap=Math.min(splitGapRad/2,span/2)*cut;
  return {a0:a0+halfGap,a1:a1-halfGap,rOuter,
   rInnerMid:rInner+(finalInner-rInner)*cut,taper0:taperStart*cut,taper1:taperEnd*cut};
 });
 return {cx,cy,rotationDeg:rotateDeg*smooth(q/.35),arcs,
  star:{cx:starCx,cy:starCy,scale:bloom,alpha:bloom},
  anchorSource:hasAnchor?'explicit_artwork_anchor':'generic_center_supply_actual_elbow',
  cutProgress:cut,engineering_status:'not_client_validated'};
}
function mirrorFoldHalfGlyph(ptsLocal,axisX,q,opts={}){
 const {foldEnd=.55,holdEnd=.65,minEdgeCos=.032,gapPx=8}=opts;
 const monolineWidth=opts.monolineWidth??0,sourceStrokeWidth=opts.sourceStrokeWidth??monolineWidth;
 const inkPadding=opts.inkPadding??monolineWidth/2;
 finite(axisX,q,foldEnd,holdEnd,minEdgeCos,gapPx,inkPadding,monolineWidth,sourceStrokeWidth);
 if(foldEnd<=0||foldEnd>holdEnd||holdEnd>=1||minEdgeCos<=0||minEdgeCos>1||gapPx<0||inkPadding<0||monolineWidth<0||sourceStrokeWidth<0)throw Error('Ordered phases, positive edge cosine and nonnegative gap/width required');
 function points(pts){
  if(!Array.isArray(pts)||pts.length<2)throw Error('At least two matched 2D points required');
  return pts.map(p=>{if(!Array.isArray(p)||p.length!==2)throw Error('Points must be [x,y] pairs');finite(...p);return [...p];});
 }
 const target=points(ptsLocal),edge=axisX-gapPx/2-inkPadding;
 if(target.some(p=>p[0]>edge+1e-9))throw Error('Target half crosses the reserved center-gap ink boundary');
 const scale=opts.sourceScaleX??1.5;finite(scale);if(scale<=0)throw Error('Positive sourceScaleX required');
 const source=opts.sourcePts?points(opts.sourcePts):target.map(([x,y])=>[edge+(x-edge)*scale,y]);
 if(source.length!==target.length)throw Error('Semantic source/target point counts must match');
 q=clamp(q);const fold=smooth(q/foldEnd);
 // Explicit endpoint copies prevent tiny drift in the settled original.
 const leftStaticPts=q>=foldEnd?target.map(p=>[...p]):source.map((p,i)=>p.map((v,k)=>v+(target[i][k]-v)*fold));
 const strokeWidth=sourceStrokeWidth+(monolineWidth-sourceStrokeWidth)*fold;
 const mirrorActive=q>=holdEnd,leftInkMax=Math.max(...leftStaticPts.map(p=>p[0]))+inkPadding;
 if(!mirrorActive)return {leftStaticPts,rightMirrorPts:[],projectionPts:[],mirrorActive:false,cloneCount:0,
  centerGapPx:2*(axisX-leftInkMax),gapMeasurement:'control_hull_with_ink_padding_lower_bound',minCosApplied:false,effectiveCos:1,gapOffsetX:0,strokeWidth,foldProgress:fold};
 const m=motionProgress((q-holdEnd)/(1-holdEnd)),rawCos=Math.cos(Math.PI*m);
 const minCosApplied=Math.abs(rawCos)<minEdgeCos;
 const effectiveCos=(rawCos<0?-1:1)*Math.max(Math.abs(rawCos),minEdgeCos);
 const projectionPts=target.map(([x,y])=>[axisX+effectiveCos*(x-axisX),y]);
 // Pure axis projection narrows a nonzero gap at intermediate angles. Keep it
 // separately auditable, then translate ONLY the clone outside the gap strip.
 const xs=projectionPts.map(p=>p[0]);
 const gapOffsetX=effectiveCos>=0?Math.min(0,edge-Math.max(...xs)):
  Math.max(0,axisX+gapPx/2+inkPadding-Math.min(...xs));
 const rightMirrorPts=projectionPts.map(([x,y])=>[x+gapOffsetX,y]);
 const rightXs=rightMirrorPts.map(p=>p[0]);
 // Before edge-on, both copies occupy the left side. These are geometric
 // hull/padding bounds, exact for boundary-point geometry; not raster ink QA.
 const centerGapPx=effectiveCos<0?Math.min(...rightXs)-inkPadding-leftInkMax:
  2*(axisX-Math.max(leftInkMax,Math.max(...rightXs)+inkPadding));
 return {leftStaticPts,rightMirrorPts,projectionPts,mirrorActive:true,cloneCount:1,centerGapPx,gapMeasurement:'control_hull_with_ink_padding_lower_bound',
  minCosApplied,effectiveCos,gapOffsetX,strokeWidth,foldProgress:fold};
}
/* V22: arc length is bounded numerical geometry; de Casteljau splitting is exact
 * at its solved parameter. q is the extension phase, not the whole logo film. */
function extendSwashArcLength(cubics,q,opts={}){
 const {tolerance=1e-3,maxDepth=20,samples=128,wBase=6,gamma=.9,rootBlendFraction=0}=opts;
 finite(q,tolerance,maxDepth,samples,wBase,gamma,rootBlendFraction);
 if(tolerance<=0||!Number.isInteger(maxDepth)||maxDepth<0||maxDepth>24||!Number.isInteger(samples)||samples<2||samples>2048||wBase<=0||gamma<.65||gamma>1.15||rootBlendFraction<0||rootBlendFraction>.25)throw Error('Invalid swash tolerance/depth/sampling/width/taper options');
 if(!Array.isArray(cubics)||!cubics.length||cubics.length>256)throw Error('1..256 connected cubics required');
 const cs=cubics.map(c=>{if(!Array.isArray(c)||c.length!==4)throw Error('Four controls per cubic required');return c.map(p=>{if(!Array.isArray(p)||p.length!==2)throw Error('2D cubic controls required');finite(...p);return [...p];});});
 const distance=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]);
 const mix=(a,b,t)=>[a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t];
 function split(c,t){const a=mix(c[0],c[1],t),b=mix(c[1],c[2],t),d=mix(c[2],c[3],t),e=mix(a,b,t),f=mix(b,d,t),v=mix(e,f,t);return [[c[0],a,e,v],[v,f,d,c[3]]];}
 function derivative(c,t){
  const v=[0,1,2].map(i=>[3*(c[i+1][0]-c[i][0]),3*(c[i+1][1]-c[i][1])]);
  return mix(mix(v[0],v[1],t),mix(v[1],v[2],t),t);
 }
 function tangent(c,t){
  let d=derivative(c,t),length=Math.hypot(...d);
  if(length===0){
   if(t>0&&t<1){
    const second=[0,1].map(k=>6*((1-t)*(c[2][k]-2*c[1][k]+c[0][k])+t*(c[3][k]-2*c[2][k]+c[1][k])));
    const third=[0,1].map(k=>6*(c[3][k]-3*c[2][k]+3*c[1][k]-c[0][k]));
    // At a stationary inflection C'~(C'''/2)*(t-t0)^2: the limiting
    // direction is the same on both sides. A nonzero C'' reverses it.
    if(Math.hypot(...second)<=Math.hypot(...third)*Number.EPSILON*16&&Math.hypot(...third)>0)return third.map(v=>v/Math.hypot(...third));
    throw Error('Interior reversal/cusp cannot define a single ribbon normal');
   }
   const candidates=t===0?[c[1],c[2],c[3]].map(p=>[p[0]-c[0][0],p[1]-c[0][1]]):t===1?[c[2],c[1],c[0]].map(p=>[c[3][0]-p[0],c[3][1]-p[1]]):[];
   d=candidates.find(v=>Math.hypot(...v)>1e-12);if(!d)throw Error('Stationary/cusp tangent cannot define a ribbon normal');length=Math.hypot(...d);
  }
  return d.map(v=>v/length);
 }
 const aligned=(a,b)=>a[0]*b[0]+a[1]*b[1]>=1-1e-6;
 for(let i=0;i<cs.length;i++){
  if(cs[i].slice(1).reduce((v,p,k)=>v+distance(p,cs[i][k]),0)===0)throw Error('Remove zero-length cubic');
  if(i&&(distance(cs[i-1][3],cs[i][0])>1e-7||!aligned(tangent(cs[i-1],1),tangent(cs[i],0))))throw Error('Connected G1 cubic chain required');
 }
 const rootPoint=[...cs[0][0]],rootTangent=tangent(cs[0],0);
 let g1Matched=null;
 if(opts.anchorPoint){finite(...opts.anchorPoint);if(opts.anchorPoint.length!==2||distance(rootPoint,opts.anchorPoint)>1e-7)throw Error('Swash root must equal glyph terminal');}
 if(opts.anchorTangent){
  finite(...opts.anchorTangent);const n=Math.hypot(...opts.anchorTangent);
  if(opts.anchorTangent.length!==2||n===0||!aligned(rootTangent,opts.anchorTangent.map(v=>v/n)))throw Error('Swash root tangent must match glyph terminal G1 in the same direction');g1Matched=true;
 }
 const leaves=[];
 function bounds(c,budget,depth=0,index=0,t0=0,t1=1,collect=false){
  const chord=distance(c[0],c[3]),poly=distance(c[0],c[1])+distance(c[1],c[2])+distance(c[2],c[3]);
  finite(chord,poly);const error=Math.max(0,(poly-chord)/2);
  if(error<=budget){const length=(poly+chord)/2;if(collect){if(leaves.length>=65536)throw Error('Arc tolerance exceeds leaf budget');leaves.push({c,index,t0,t1,length,error});}return {length,error};}
  if(depth>=maxDepth)throw Error('Arc tolerance not met within maxDepth');
  const [a,b]=split(c,.5),mid=(t0+t1)/2,left=bounds(a,budget/2,depth+1,index,t0,mid,collect),right=bounds(b,budget/2,depth+1,index,mid,t1,collect);
  return {length:left.length+right.length,error:left.error+right.error};
 }
 let totalLength=0,lengthErrorBound=0;
 for(let i=0;i<cs.length;i++){const result=bounds(cs[i],tolerance/cs.length,0,i,0,1,true);totalLength+=result.length;lengthErrorBound+=result.error;}
 if(!Number.isFinite(totalLength)||totalLength<=0)throw Error('Positive finite total arc length required');
 let accumulated=0;for(const l of leaves){l.s0=accumulated;accumulated+=l.length;l.s1=accumulated;}
 function at(s){
  if(s<=0)return {point:[...rootPoint],tangent:[...rootTangent],segmentIndex:0,t:0};
  if(s>=totalLength)return {point:[...cs.at(-1)[3]],tangent:tangent(cs.at(-1),1),segmentIndex:cs.length-1,t:1};
  let low=0,high=leaves.length-1;
  while(low<high){const mid=(low+high)>>1;if(leaves[mid].s1<s)low=mid+1;else high=mid;}
  const l=leaves[low],target=s-l.s0;let a=0,b=1,v=target/l.length;
  const budget=Math.min(tolerance/(100*cs.length),1e-6),stop=Math.max(1e-10,tolerance*1e-5);
  for(let k=0;k<42;k++){
   const partial=bounds(split(l.c,v)[0],budget).length,delta=partial-target;
   if(Math.abs(delta)<=stop)break;
   if(delta<0)a=v;else b=v;
   const speed=Math.hypot(...derivative(l.c,v)),candidate=speed>1e-14?v-delta/speed:NaN;
   v=Number.isFinite(candidate)&&candidate>a&&candidate<b?candidate:(a+b)/2;
  }
  const t=l.t0+(l.t1-l.t0)*v,index=l.index;
  return {point:split(cs[index],t)[0][3],tangent:tangent(cs[index],t),segmentIndex:index,t};
 }
 q=clamp(q);const progress=motionProgress(q),length=progress*totalLength,end=at(length);
 const prefixCubics=length===0?[]:q===1?cs:cs.slice(0,end.segmentIndex).concat([split(cs[end.segmentIndex],end.t)[0]]);
 const centerline=[],upper=[],lower=[];
 if(length>0)for(let i=0;i<=samples;i++){
  const z=i/samples,s=length*z,p=at(s);
  const h=rootBlendFraction>0&&z<rootBlendFraction?2*z*z/rootBlendFraction-z*z*z/(rootBlendFraction*rootBlendFraction):z;
  const width=i===samples?0:wBase*Math.pow(Math.max(0,1-h),gamma),n=[-p.tangent[1],p.tangent[0]];
  centerline.push({s,point:[...p.point],tangent:[...p.tangent],width});
  upper.push([p.point[0]-width*n[0]/2,p.point[1]-width*n[1]/2]);lower.push([p.point[0]+width*n[0]/2,p.point[1]+width*n[1]/2]);
 }
 function cloneGeometry(v,seen=new Set()){
  if(v===null||typeof v==='string'||typeof v==='boolean')return v;
  if(typeof v==='number'){finite(v);return v;}
  if(typeof v!=='object'||seen.has(v))throw Error('Body must be acyclic JSON geometry');
  seen.add(v);let copy;
  if(Array.isArray(v))copy=v.map(x=>cloneGeometry(x,seen));
  else if(Object.prototype.toString.call(v)==='[object Object]')copy=Object.fromEntries(Object.entries(v).map(([k,x])=>[k,cloneGeometry(x,seen)]));
  else throw Error('Body must be plain JSON geometry');
  seen.delete(v);return copy;
 }
 const body=opts.body===undefined?null:cloneGeometry(opts.body);
 return {progress,totalLength,length,lengthErrorBound,prefixCubics,
  lut:[{segmentIndex:0,t:0,s:0},...leaves.map(l=>({segmentIndex:l.index,t:l.t1,s:l.s1}))],
  cut:{segmentIndex:end.segmentIndex,t:end.t},centerline,upper,lower,outline:upper.concat([...lower].reverse()),
  root:{point:rootPoint,tangent:rootTangent,width:wBase,widthSlope:length>0&&rootBlendFraction===0?-wBase*gamma/length:0,g1Matched},
  tip:{point:[...end.point],tangent:[...end.tangent],width:0},
  freezeBody:opts.freezeBody===true,body,bodyFreezeVerified:opts.freezeBody===true&&opts.body!==undefined,
  engineering_status:'not_client_validated'};
}
function validateStudy(data){
 const errors=[],seen=new Set(),sources=new Map();
 if(!Array.isArray(data.sources)||!Array.isArray(data.observations))return ['sources/observations arrays required'];
 for(const s of data.sources){
  if(sources.has(s.id))errors.push('duplicate source '+s.id);sources.set(s.id,s);
  if(s.kind!=='video')errors.push('video only: '+s.id);
  if(s.origin==='local_upload'){
   const safe=p=>typeof p==='string'&&/^assets\/.+\.mp4$/.test(p)&&!p.includes('..')&&!p.includes('\\')&&!p.includes(':');
   if(s.url||!s.not_mycky1508_channel||!Array.isArray(s.local_clips)||!s.local_clips.length||s.local_clips.some(c=>!safe(c.file)||!/^[a-f0-9]{64}$/.test(c.sha256||'')))errors.push('local video provenance '+s.id);
  }else if(!/^https:\/\/(www\.)?(douyin\.com|bilibili\.com)\/(video\/)/.test(s.url||''))errors.push('direct video URL required '+s.id);
  if(!s.author||!Number.isFinite(s.duration)||s.duration<=0)errors.push('source metadata '+s.id);
  if(!Array.isArray(s.reviewed_window)||s.reviewed_window[0]<0||s.reviewed_window[1]>s.duration||s.reviewed_window[1]<=s.reviewed_window[0])errors.push('review window '+s.id);
 }
 for(const o of data.observations){
  if(seen.has(o.id))errors.push('duplicate observation '+o.id);seen.add(o.id);
  const s=sources.get(o.source),w=o.window;
  if(!s){errors.push('unknown source '+o.id);continue;}
  if(!Array.isArray(w)||w.length!==2||!w.every(Number.isFinite)||w[0]<s.reviewed_window[0]||w[1]>s.reviewed_window[1]||w[1]<=w[0])errors.push('outside reviewed window '+o.id);
  if(s.origin==='local_upload'&&(!Array.isArray(s.reviewed_windows)||!Array.isArray(w)||!s.reviewed_windows.some(r=>r.length===2&&w[0]>=r[0]&&w[1]<=r[1])))errors.push('outside local reviewed windows '+o.id);
  if(!['sampled_motion','cut','uncertain'].includes(o.continuity)||!o.observed||!o.uncertainty)errors.push('observation evidence '+o.id);
  if(o.continuity!=='sampled_motion'&&o.claim==='continuous_morph')errors.push('cut/uncertain is not morph '+o.id);
  if(!Array.isArray(o.formula_ids)||o.formula_ids.length===0)errors.push('formula mapping '+o.id);
 }
 return errors;
}
/* DAYU L13-L24 runtime operators. Source F43-F48 map to catalog F74-F79.
 * Pure deterministic state: the renderer still owns actual measured contours. */
function mix(a,b,t){const v=a*(1-t)+b*t;finite(v);return v;}
function runtimeOptions(opts){if(!opts||typeof opts!=='object'||Array.isArray(opts))throw Error('Options must be an object');return opts;}
function runtimeRange(value,lo,hi){finite(value);return Math.max(lo,Math.min(hi,value));}
function absorbTolerance(opts){const tol=opts.absorbTolerance??.25;finite(tol);if(tol<0)throw Error('Nonnegative absorbTolerance required');return tol;}
function slideAbsorbStem(stemA,stemB,q,opts={}){
 runtimeOptions(opts);finite(stemA.x,stemB.x,q);const u=clamp(q),t=smooth(u),tol=absorbTolerance(opts);
 const xB=mix(stemB.x,stemA.x,t),dx=Math.abs(xB-stemA.x);finite(dx);
 const absorbed=u>=.98&&dx<=tol;
 return {q:u,t,xA:stemA.x,xB:absorbed?stemA.x:xB,dx,absorbed,renderA:true,renderB:!absorbed,highlightShared:Boolean(opts.showSharedHighlight&&absorbed)};
}
function shearThenAbsorb(glyphH,targetAngleDeg,targetX,q,opts={}){
 runtimeOptions(opts);finite(glyphH.x,glyphH.cy,targetAngleDeg,targetX,q);
 const u=clamp(q),split=runtimeRange(opts.split??.45,.2,.8),tol=absorbTolerance(opts);
 const uShear=clamp(u/split),uSlide=u<=split?0:clamp((u-split)/(1-split));
 const angleDeg=targetAngleDeg*smooth(uShear),angleDeltaDeg=Math.abs(targetAngleDeg-angleDeg),r=angleDeg*Math.PI/180;
 if(Math.abs(Math.cos(r))<1e-10)throw Error('Shear angle is singular');
 const shearK=Math.tan(r),x=u<=split?glyphH.x:mix(glyphH.x,targetX,smooth(uSlide)),dx=Math.abs(x-targetX);finite(shearK,dx);
 const absorbed=u>=.98&&angleDeltaDeg<=.5&&dx<=tol;
 return {q:u,phase:u<=split?'shear':'absorb',angleDeg,angleDeltaDeg,shearK,x:absorbed?targetX:x,dx,absorbed,renderDuplicateStem:!absorbed};
}
function retractStemToSerif(stem,q,opts={}){
 runtimeOptions(opts);finite(stem.x,stem.yTop,stem.yBottom,stem.w,q);
 if(stem.yBottom<=stem.yTop||stem.w<=0)throw Error('Positive stem height and width required');
 const ratio=runtimeRange(opts.serifHeightRatio??.14,.06,.35),u=clamp(q),fullH=stem.yBottom-stem.yTop,serifH=fullH*ratio;
 finite(fullH,serifH);const remainingHeight=mix(fullH,serifH,smooth(u)),yTop=stem.yBottom-remainingHeight;
 finite(yTop);return {q:u,x:stem.x,w:stem.w,yTop,yBottom:stem.yBottom,remainingHeight,minSerifHeight:serifH,serifPreserved:remainingHeight>=serifH-1e-6};
}
function retractShortStemToZero(stem,targetDiagAngleDeg,q){
 finite(stem.length,targetDiagAngleDeg,q);if(stem.length<0)throw Error('stem.length must be non-negative');
 const u=clamp(q),t=smooth(u);return {q:u,angleDeg:targetDiagAngleDeg*t,length:stem.length*(1-t),visible:u<.995};
}
function detachMigrateAndFlipY(bowlPts,stemRect,targetStemX,pivotX,q,opts={}){
 runtimeOptions(opts);finite(stemRect.x,targetStemX,pivotX,q);
 if(!Array.isArray(bowlPts)||bowlPts.length<2)throw Error('At least two finite bowl points required');
 bowlPts.forEach(p=>{if(!Array.isArray(p)||p.length!==2)throw Error('2D bowl points required');finite(...p);});
 const u=clamp(q),uDetach=clamp(u/.20),uFlip=u<=.20?0:clamp((u-.20)/.55),uSlide=u<=.55?0:u===1?1:clamp((u-.55)/.45);
 const cosTheta=Math.cos(Math.PI*smooth(uFlip));
 const transformedBowl=bowlPts.map(([px,py])=>{const x=pivotX+cosTheta*(px-pivotX);finite(x);return [x,py];});
 return {q:u,detached:uDetach>0,cosTheta,edgeOnWidthRatio:Math.abs(cosTheta),bowlPts:transformedBowl,stemX:mix(stemRect.x,targetStemX,smooth(uSlide))};
}
function punchHollowCore(sharedStem,q,opts={}){
 runtimeOptions(opts);finite(sharedStem.x,sharedStem.w,q);if(sharedStem.w<=0)throw Error('Positive shared stem width required');
 if(opts.absorbed!==true)throw Error('Cannot punch hollow core before collinear stems are100% absorbed');
 const u=clamp(q),ratio=runtimeRange(opts.holeWidthRatio??.34,.12,.65),holeWidth=sharedStem.w*ratio*smooth(u);
 return {q:u,centerX:sharedStem.x,holeWidth,wallWidthEachSide:(sharedStem.w-holeWidth)/2};
}
function fadeSwapSingleStroke180(q,opts={}){
 runtimeOptions(opts);finite(q);const u=clamp(q),fadeEnd=opts.fadeEnd??.25,drawStart=opts.drawStart??.05,drawEnd=opts.drawEnd??.65,rotateEnd=opts.rotateEnd??1;
 finite(fadeEnd,drawStart,drawEnd,rotateEnd);
 if(!(fadeEnd>0&&fadeEnd<=1&&drawStart>=0&&drawStart<drawEnd&&drawEnd<rotateEnd&&rotateEnd<=1))throw Error('Require0<fadeEnd<=1 and0<=drawStart<drawEnd<rotateEnd<=1');
 const blockAlpha=u>=fadeEnd?0:1-smooth(u/fadeEnd),strokeTrim=u<=drawStart?0:u>=drawEnd?1:smooth((u-drawStart)/(drawEnd-drawStart));
 const rotateDeg=u<=drawEnd?0:180*smooth((u-drawEnd)/(rotateEnd-drawEnd));
 return {q:u,blockAlpha,strokeTrim,rotateDeg};
}
return {fanClones,changeClock,validateStudy,subtractiveArcSplit,mirrorFoldHalfGlyph,extendSwashArcLength,slideAbsorbStem,shearThenAbsorb,retractStemToSerif,retractShortStemToZero,detachMigrateAndFlipY,punchHollowCore,fadeSwapSingleStroke180};
});
