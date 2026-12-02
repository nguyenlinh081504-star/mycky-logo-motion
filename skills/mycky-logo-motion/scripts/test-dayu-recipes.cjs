/* DAYU V20/V21 behavioural invariants; run from test-video-recipes.cjs. */
const assert=require('node:assert/strict');
const m=require('./video-recipes.cjs');
const near=(a,b,e=1e-8)=>assert.ok(Math.abs(a-b)<=e,`${a} != ${b}`);
assert.equal(typeof m.subtractiveArcSplit,'function','V20 helper is not exported');
assert.equal(typeof m.mirrorFoldHalfGlyph,'function','V21 helper is not exported');
let passed=0;
function test(name,fn){fn();passed++;console.log('PASS DAYU '+name);}
const arc={cx:12,cy:-9,rOuter:110,rInner:65,rotateDeg:45,splitGapRad:.3,
 starCx:55,starCy:21,segments:[{a0:.1,a1:Math.PI,taperStart:1,taperEnd:1},{a0:Math.PI,a1:5.7,taperStart:.8,taperEnd:1}]};
const half=[[-50,-55],[-10,-70],[-5,-20],[-25,10],[-5,60],[-40,20]];
const fold={foldEnd:.55,holdEnd:.65,minEdgeCos:.032,gapPx:10};
test('arc endpoints and phase gates',()=>{
 const a=m.subtractiveArcSplit(arc,0),b=m.subtractiveArcSplit(arc,.35),c=m.subtractiveArcSplit(arc,.8),d=m.subtractiveArcSplit(arc,1);
 near(a.rotationDeg,0);near(b.rotationDeg,45);near(c.rotationDeg,45);near(d.rotationDeg,45);
 assert.deepEqual(a.arcs,b.arcs);assert.deepEqual(c.arcs,d.arcs);
 for(const q of [0,.25,.5,.75,.8]){const s=m.subtractiveArcSplit(arc,q).star;near(s.scale,0);near(s.alpha,0);}
 near(d.star.scale,1);near(d.star.alpha,1);
});
test('arc radius, angle length, anchor and monotone thinning at 1001 q',()=>{
 let last=[-Infinity,-Infinity];
 for(let i=0;i<=1000;i++){
  const a=m.subtractiveArcSplit(arc,i/1000);near(a.star.cx,55);near(a.star.cy,21);
  a.arcs.forEach((v,k)=>{assert.equal(v.rOuter,110);assert.ok(v.a1>=v.a0);assert.ok(v.rInnerMid>=65&&v.rInnerMid<110);assert.ok(v.rInnerMid>=last[k]);last[k]=v.rInnerMid;assert.ok(v.taper0>=0&&v.taper0<=1&&v.taper1>=0&&v.taper1<=1);});
 }
});
test('arc excessive gap cannot reverse a short segment',()=>{
 const a=m.subtractiveArcSplit({...arc,splitGapRad:50,segments:[{a0:1,a1:1.001,taperStart:1,taperEnd:1}]},1).arcs[0];assert.ok(a.a1>=a.a0);
});
test('arc callers are unchanged and reverse seeks repeat exactly',()=>{
 const before=structuredClone(arc),a=m.subtractiveArcSplit(arc,.61);m.subtractiveArcSplit(arc,.1);assert.deepEqual(a,m.subtractiveArcSplit(arc,.61));assert.deepEqual(arc,before);
 assert.deepEqual(m.subtractiveArcSplit(arc,-1),m.subtractiveArcSplit(arc,0));assert.deepEqual(m.subtractiveArcSplit(arc,4),m.subtractiveArcSplit(arc,1));
});
test('arc invalid radii, anchor, taper, span and progress are rejected',()=>{
 for(const opts of [{rOuter:0},{rInner:110},{rInner:-1},{splitGapRad:-1},{rotateDeg:NaN},{starCy:undefined},{segments:[]},{segments:[{a0:2,a1:1}]},{segments:[{a0:0,a1:1,taperStart:2}]}])assert.throws(()=>m.subtractiveArcSplit({...arc,...opts},.5));
 assert.throws(()=>m.subtractiveArcSplit(arc,NaN));
});
test('fold uses explicit semantic source and reaches target before settle',()=>{
 const source=half.map(([x,y])=>[x*1.8,y+12]),o={...fold,sourcePts:source,sourceStrokeWidth:22,monolineWidth:6,inkPadding:0};
 assert.deepEqual(m.mirrorFoldHalfGlyph(half,0,0,o).leftStaticPts,source);
 for(const q of [.55,.60,.65,.75,1])assert.deepEqual(m.mirrorFoldHalfGlyph(half,0,q,o).leftStaticPts,half);
 near(m.mirrorFoldHalfGlyph(half,0,.55,o).strokeWidth,6);
});
test('settle is static and clone born at same pose once',()=>{
 for(const q of [.55,.6,.649999]){const s=m.mirrorFoldHalfGlyph(half,0,q,fold);assert.deepEqual(s.leftStaticPts,half);assert.equal(s.mirrorActive,false);assert.deepEqual(s.rightMirrorPts,[]);}
 const s=m.mirrorFoldHalfGlyph(half,0,.65,fold);assert.equal(s.mirrorActive,true);assert.deepEqual(s.rightMirrorPts,half);assert.equal(s.cloneCount,1);
});
test('mirror preserves left half and y; final reflection exact',()=>{
 for(let i=0;i<=1000;i++){
  const q=.65+.35*i/1000,s=m.mirrorFoldHalfGlyph(half,0,q,fold);assert.deepEqual(s.leftStaticPts,half);
  s.rightMirrorPts.forEach((p,k)=>near(p[1],half[k][1]));assert.equal(s.cloneCount,1);
 }
 const e=m.mirrorFoldHalfGlyph(half,0,1,fold);e.rightMirrorPts.forEach((p,k)=>near(p[0],-half[k][0]));near(e.gapOffsetX,0);near(e.centerGapPx,10);
});
test('gap is measured from rendered points, never a clamped report',()=>{
 for(let i=0;i<=1000;i++){
  const s=m.mirrorFoldHalfGlyph(half,0,.65+.35*i/1000,fold),l=Math.max(...s.leftStaticPts.map(p=>p[0]));
  const actual=s.effectiveCos<0?Math.min(...s.rightMirrorPts.map(p=>p[0]))-l:2*(0-Math.max(l,...s.rightMirrorPts.map(p=>p[0])));
  near(s.centerGapPx,actual);assert.ok(actual>=10-1e-9);
 }
});
test('literal cosine projection is auditable separately from gap translation',()=>{
 const s=m.mirrorFoldHalfGlyph(half,0,.9,fold);
 s.projectionPts.forEach((p,k)=>{near(p[0],s.effectiveCos*half[k][0]);near(p[1],half[k][1]);near(s.rightMirrorPts[k][0],p[0]+s.gapOffsetX);});
});
test('edge-on does not collapse at or next to mirror midpoint',()=>{
 for(const q of [.825-1e-8,.825,.825+1e-8]){
  const s=m.mirrorFoldHalfGlyph(half,0,q,fold);assert.equal(s.minCosApplied,true);assert.ok(Math.abs(s.effectiveCos)>=.032);assert.ok(Math.max(...s.rightMirrorPts.map(p=>p[0]))-Math.min(...s.rightMirrorPts.map(p=>p[0]))>1);
 }
});
test('stroke padding reserves physical ink gap',()=>{
 const target=half.map(([x,y])=>[x-3,y]),o={...fold,inkPadding:3,monolineWidth:6};
 for(const q of [.65,.75,.825,.83,.9,1]){
  const s=m.mirrorFoldHalfGlyph(target,0,q,o),l=Math.max(...s.leftStaticPts.map(p=>p[0]))+3;
  const actual=s.effectiveCos<0?Math.min(...s.rightMirrorPts.map(p=>p[0]))-3-l:2*(0-Math.max(l,Math.max(...s.rightMirrorPts.map(p=>p[0]))+3));near(s.centerGapPx,actual);assert.ok(actual>=10-1e-8);
 }
});
test('mirror is deterministic, clamps finite q, never mutates target/source',()=>{
 const pts=structuredClone(half),opts=structuredClone(fold),a=m.mirrorFoldHalfGlyph(half,0,.84,fold);m.mirrorFoldHalfGlyph(half,0,.1,fold);assert.deepEqual(a,m.mirrorFoldHalfGlyph(half,0,.84,fold));assert.deepEqual(half,pts);assert.deepEqual(fold,opts);
 assert.deepEqual(m.mirrorFoldHalfGlyph(half,0,-1,fold),m.mirrorFoldHalfGlyph(half,0,0,fold));assert.deepEqual(m.mirrorFoldHalfGlyph(half,0,2,fold),m.mirrorFoldHalfGlyph(half,0,1,fold));
});
test('fold rejects invalid target, source correspondence and options',()=>{
 for(const o of [{foldEnd:0},{holdEnd:1},{foldEnd:.8,holdEnd:.6},{minEdgeCos:0},{minEdgeCos:2},{gapPx:-1},{inkPadding:-1},{sourcePts:[[0,0]]},{sourceStrokeWidth:NaN}])assert.throws(()=>m.mirrorFoldHalfGlyph(half,0,.5,{...fold,...o}));
 assert.throws(()=>m.mirrorFoldHalfGlyph([[1,0],[3,2]],0,.7,fold));assert.throws(()=>m.mirrorFoldHalfGlyph(half,0,Infinity,fold));
});
test('gap measurement is labelled as a geometric lower bound',()=>{
 const s=m.mirrorFoldHalfGlyph(half,0,1,fold);assert.equal(s.gapMeasurement,'control_hull_with_ink_padding_lower_bound');
});
test('local Kuaishou provenance validates without an invented URL',()=>{
 const fs=require('node:fs'),path=require('node:path'),d=JSON.parse(fs.readFileSync(path.join(__dirname,'../references/video-study-v22.json'),'utf8'));
 assert.deepEqual(m.validateStudy(d),[]);const s=d.sources.find(x=>x.id==='dayu_kuaishou_6_secrets_2026_12_02');assert.equal(s.url,null);assert.equal(s.author,'大鱼品牌设计');assert.equal(s.not_mycky1508_channel,true);
});
test('local provenance rejects traversal, absent hashes and unreviewed gaps',()=>{
 const fs=require('node:fs'),path=require('node:path'),d=JSON.parse(fs.readFileSync(path.join(__dirname,'../references/video-study-v22.json'),'utf8'));
 for(const mutate of [s=>s.local_clips[0].file='assets/../secret.mp4',s=>s.local_clips[0].sha256='',s=>s.not_mycky1508_channel=false]){
  const bad=structuredClone(d);mutate(bad.sources.find(x=>x.origin==='local_upload'));assert.ok(m.validateStudy(bad).length);
 }
 const bad=structuredClone(d);bad.observations.find(o=>o.id==='O33').window=[10,11];assert.ok(m.validateStudy(bad).some(s=>s.includes('local reviewed')));
});
test('L05 observed motif polarity is explicitly positive, not a carve claim',()=>{
 const fs=require('node:fs'),path=require('node:path'),d=JSON.parse(fs.readFileSync(path.join(__dirname,'../references/video-study-v22.json'),'utf8'));
 assert.equal(d.observations.find(o=>o.id==='O33').observed_polarity,'positive_black');
});
console.log(`PASS DAYU ${passed}/${passed} behavioural groups (100%); browser/asset QA remains separate`);
