const assert=require('node:assert/strict');
const m=require('./video-recipes.cjs');
const near=(a,b,e=1e-8)=>assert.ok(Math.abs(a-b)<e,`${a} != ${b}`);
const base={x:12,y:0,angle:7};
for(const q of [0,.25,.5,.75,1]){
 const s=m.fanClones(base,[0,0],q,{count:4,step:90});assert.deepEqual(s[0],base);
 s.forEach((p,k)=>{near(Math.hypot(p.x,p.y),12);near(p.angle,7+90*k*q)});
}
assert.deepEqual(m.fanClones(base,[0,0],0,{count:4,step:90}),Array.from({length:4},()=>base));
const middle=m.fanClones(base,[0,0],.5,{count:4,step:90});near(middle[3].angle,142);
assert.throws(()=>m.fanClones(base,[0,0],.5,{count:0,step:90}));
assert.throws(()=>m.fanClones(base,[0,0],NaN,{count:4,step:90}));
const clock=m.changeClock([0,.25,.5,.75,1],[1,1,6,2]);
near(clock.at(0),0);near(clock.at(1),1);near(clock.at(.2),.5);
let prev=-1;for(let i=0;i<=1000;i++){const q=clock.at(i/1000);assert.ok(q>=prev);prev=q}
const still=m.changeClock([0,.5,1],[0,0]);near(still.at(.37),.37);
assert.throws(()=>m.changeClock([0,.5,1],[1,-1]));
assert.throws(()=>m.changeClock([0,.5,.5,1],[1,1,1]));
assert.throws(()=>m.changeClock([.1,1],[1]));
const fs=require('node:fs');const path=require('node:path');
const ledger=JSON.parse(fs.readFileSync(path.join(__dirname,'../references/video-study-v22.json'),'utf8'));
assert.deepEqual(m.validateStudy(ledger),[]);
const broken=structuredClone(ledger);broken.sources[0].kind='image_post';assert.ok(m.validateStudy(broken).length);
const cut=structuredClone(ledger);cut.observations[0].continuity='cut';cut.observations[0].claim='continuous_morph';assert.ok(m.validateStudy(cut).length);
const absent=structuredClone(ledger);absent.observations[0].source='missing';assert.ok(m.validateStudy(absent).length);
const bad=structuredClone(ledger);bad.observations[0].window=[0,999];assert.ok(m.validateStudy(bad).length);
const duplicate=structuredClone(ledger);duplicate.observations.push(duplicate.observations[0]);assert.ok(m.validateStudy(duplicate).length);
console.log('PASS v2.2 fan, change-clock, video-only provenance and negative cases');

require('./test-dayu-recipes.cjs');
require('./test-swash-recipes.cjs');
