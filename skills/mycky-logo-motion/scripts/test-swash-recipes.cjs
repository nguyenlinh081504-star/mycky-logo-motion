/* V22 invariants; independent integral checks, not endpoint-only snapshots. */
const assert=require('node:assert/strict'),m=require('./video-recipes.cjs');
assert.equal(typeof m.extendSwashArcLength,'function','V22 helper is missing');
const near=(a,b,e=1e-6)=>assert.ok(Math.abs(a-b)<=e,`${a} != ${b}`),dist=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]);
let passed=0;const test=(name,fn)=>{fn();passed++;console.log('PASS V22 '+name);};
const line=(a,b)=>[a,[a[0]+(b[0]-a[0])/3,a[1]+(b[1]-a[1])/3],[a[0]+2*(b[0]-a[0])/3,a[1]+2*(b[1]-a[1])/3],b];
const unequal=[line([0,0],[10,0]),line([10,0],[100,0])];
const curved=[[[0,0],[40,0],[60,55],[110,55]],[[110,55],[150,55],[185,15],[220,15]]];
function independentLength(cs){let total=0,N=4096;for(const c of cs){const speed=t=>{let u=1-t;return Math.hypot(...[0,1].map(k=>3*u*u*(c[1][k]-c[0][k])+6*u*t*(c[2][k]-c[1][k])+3*t*t*(c[3][k]-c[2][k])));};let sum=speed(0)+speed(1);for(let i=1;i<N;i++)sum+=(i%2?4:2)*speed(i/N);total+=sum/(3*N);}return total;}
test('zero/end states and complete cubic commands',()=>{
 const a=m.extendSwashArcLength(unequal,0),b=m.extendSwashArcLength(unequal,1);
 near(a.length,0);assert.deepEqual(a.prefixCubics,[]);assert.deepEqual(a.upper,[]);assert.deepEqual(a.lower,[]);near(b.totalLength,100);near(b.length,b.totalLength);assert.deepEqual(b.prefixCubics,unequal);near(dist(b.tip.point,[100,0]),0);
});
test('unequal cubic lengths use global distance, not segment time',()=>{
 const a=m.extendSwashArcLength(unequal,.5);near(a.length,50);near(a.tip.point[0],50);assert.equal(a.cut.segmentIndex,1);near(a.cut.t,4/9);
});
test('nonuniform collinear cubic is inverted by length, not LUT linear t',()=>{
 const a=m.extendSwashArcLength([[[0,0],[0,0],[0,0],[100,0]]],.5,{tolerance:1e-6});near(a.tip.point[0],50);near(a.cut.t,Math.cbrt(.5));
});
test('curved total and prefix length agree with independent Simpson integral',()=>{
 for(const q of [.15,.25,.5,.75,1]){
  const s=m.extendSwashArcLength(curved,q,{tolerance:1e-4,samples:24});
  assert.ok(Math.abs(s.totalLength-independentLength(curved))<=s.lengthErrorBound+1e-7);
  assert.ok(Math.abs(s.length-independentLength(s.prefixCubics))<=2e-4);assert.ok(s.lengthErrorBound<=1e-4);
 }
});
test('length and LUT are monotone through phase progress',()=>{
 let last=-1;for(let i=0;i<=100;i++){const s=m.extendSwashArcLength(curved,i/100,{samples:12});assert.ok(s.length>=last);last=s.length;assert.ok(s.lut.every((p,k)=>k===0||p.s>=s.lut[k-1].s));}
});
test('root G1 preserves point/direction and rejects reversed anchor',()=>{
 const s=m.extendSwashArcLength(curved,.5,{anchorPoint:[0,0],anchorTangent:[1,0],wBase:7});assert.deepEqual(s.root.point,[0,0]);near(s.root.tangent[0],1);near(s.root.tangent[1],0);assert.equal(s.root.g1Matched,true);near(s.centerline[0].width,7);
 assert.throws(()=>m.extendSwashArcLength(curved,.5,{anchorTangent:[-1,0]}));assert.throws(()=>m.extendSwashArcLength(curved,.5,{anchorPoint:[1,0]}));
});
test('both offset boundaries match normals and sharp moving tip',()=>{
 for(const q of [.01,.25,.5,.75,1]){
  const s=m.extendSwashArcLength(curved,q,{samples:24,wBase:8,gamma:.9});
  s.centerline.forEach((p,i)=>{near(dist(s.upper[i],s.lower[i]),p.width);near((s.upper[i][0]+s.lower[i][0])/2,p.point[0]);near((s.upper[i][1]+s.lower[i][1])/2,p.point[1]);const d=[s.upper[i][0]-p.point[0],s.upper[i][1]-p.point[1]];near(d[0]*p.tangent[0]+d[1]*p.tangent[1],0);assert.ok(p.width>=0&&p.width<=8);});
  near(s.tip.width,0);near(dist(s.upper.at(-1),s.lower.at(-1)),0);near(dist(s.upper.at(-1),s.tip.point),0);
 }
});
test('optional root blend can flatten boundary width slope',()=>{
 const s=m.extendSwashArcLength([line([0,0],[200,0])],1,{samples:1024,wBase:8,rootBlendFraction:.1});near(s.root.widthSlope,0);const a=s.upper[0],b=s.upper[1];assert.ok(Math.abs((b[1]-a[1])/(b[0]-a[0]))<.003);
});
test('freezeBody snapshots supplied geometry without mutation or false external proof',()=>{
 const body={d:'M0 0L0 80',width:8},before=structuredClone(body);let results=[];
 for(const q of [0,.25,.75,1]){const s=m.extendSwashArcLength(unequal,q,{freezeBody:true,body,samples:12});assert.deepEqual(s.body,before);assert.equal(s.bodyFreezeVerified,true);results.push(s);}
 assert.deepEqual(body,before);body.width=99;assert.equal(results[0].body.width,8);
 assert.equal(m.extendSwashArcLength(unequal,.5,{freezeBody:true}).bodyFreezeVerified,false);
});
test('deterministic reverse seeks, no mutations, finite q clamping',()=>{
 const before=structuredClone(curved),a=m.extendSwashArcLength(curved,.6,{samples:12});m.extendSwashArcLength(curved,.1,{samples:12});assert.deepEqual(a,m.extendSwashArcLength(curved,.6,{samples:12}));assert.deepEqual(curved,before);
 assert.deepEqual(m.extendSwashArcLength(curved,-1,{samples:12}),m.extendSwashArcLength(curved,0,{samples:12}));assert.deepEqual(m.extendSwashArcLength(curved,4,{samples:12}),m.extendSwashArcLength(curved,1,{samples:12}));
});
test('disconnected/kinked/degenerate paths and invalid options are rejected',()=>{
 for(const cs of [[],[[[0,0],[0,0],[0,0],[0,0]]],[line([0,0],[10,0]),line([11,0],[30,0])],[line([0,0],[10,0]),line([10,0],[10,20])]])assert.throws(()=>m.extendSwashArcLength(cs,.5));
 for(const opts of [{tolerance:0},{wBase:0},{gamma:0},{samples:1},{samples:Infinity},{rootBlendFraction:.8},{maxDepth:-1}])assert.throws(()=>m.extendSwashArcLength(curved,.5,opts));assert.throws(()=>m.extendSwashArcLength(curved,NaN));
});
test('accuracy budget exhaustion raises instead of claiming exact length',()=>{assert.throws(()=>m.extendSwashArcLength(curved,.5,{tolerance:1e-12,maxDepth:0}),/tolerance|depth/i);});
test('UMD geometry works without a host structuredClone global',()=>{
 const fs=require('node:fs'),vm=require('node:vm'),path=require('node:path'),sandbox={module:{exports:{}}};
 vm.runInNewContext(fs.readFileSync(path.join(__dirname,'video-recipes.cjs'),'utf8'),sandbox);
 const result=sandbox.module.exports.extendSwashArcLength(unequal,.5,{samples:8,freezeBody:true,body:{d:'M0 0L0 80'}});
 assert.equal(JSON.stringify(result.body),'{"d":"M0 0L0 80"}');near(result.length,50);
});
test('removable interior stationary parameter keeps the geometric tangent',()=>{
 const c=[[[0,0],[1,0],[0,0],[1,0]]];
 for(const q of [.499,.5,.501,1]){const s=m.extendSwashArcLength(c,q,{samples:16});assert.ok(s.centerline.every(p=>p.tangent[0]>.999999&&Math.abs(p.tangent[1])<1e-9));}
 const s=m.extendSwashArcLength(c,.5,{samples:16});near(s.tip.point[0],.5);near(s.cut.t,.5);
});
test('a true interior reversal cusp still rejects an undefined ribbon normal',()=>{
 assert.throws(()=>m.extendSwashArcLength([[[0,0],[1,0],[1,0],[0,0]]],.5,{samples:16}),/cusp|normal|reversal/i);
});
console.log(`PASS V22 ${passed}/${passed} behavioural groups (100%)`);
