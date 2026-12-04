'use strict';
const assert=require('node:assert/strict');
const vm=require('node:vm'),fs=require('node:fs');
const api=require('./video-recipes.cjs');
let groups=0;function test(name,fn){fn();groups++;console.log('PASS '+name)}
const near=(a,b,e=1e-9)=>assert.ok(Math.abs(a-b)<=e,`${a} != ${b}`);
const names=['slideAbsorbStem','shearThenAbsorb','retractStemToSerif','retractShortStemToZero','detachMigrateAndFlipY','punchHollowCore','fadeSwapSingleStroke180'];
test('seven runtime exports exist in CJS and browser UMD',()=>{
 names.forEach(n=>assert.equal(typeof api[n],'function',n+' missing'));
 const context={};vm.runInNewContext(fs.readFileSync(require.resolve('./video-recipes.cjs'),'utf8'),context);
 names.forEach(n=>assert.equal(typeof context.MyckyVideoRecipes[n],'function'));
});
test('slide keeps duplicate until phase and alignment gates both pass',()=>{
 let s=api.slideAbsorbStem({x:100},{x:180},.5);assert.equal(s.renderB,true);assert.equal(s.absorbed,false);
 s=api.slideAbsorbStem({x:100},{x:180},1,{showSharedHighlight:true});assert.equal(s.dx,0);assert.equal(s.xB,100);assert.equal(s.absorbed,true);assert.equal(s.renderB,false);assert.equal(s.highlightShared,true);
 assert.equal(api.slideAbsorbStem({x:1},{x:1},.5).absorbed,false);
 assert.equal(api.slideAbsorbStem({x:0},{x:1e9},.98).renderB,true);
});
test('shear is complete before translation starts',()=>{
 const H={x:10,cy:80};let s=api.shearThenAbsorb(H,20,150,.30);assert.equal(s.x,H.x);assert.equal(s.phase,'shear');assert.equal(s.absorbed,false);
 s=api.shearThenAbsorb(H,20,150,1);assert.equal(s.angleDeltaDeg,0);assert.equal(s.x,150);assert.equal(s.absorbed,true);
 const before=api.shearThenAbsorb(H,20,150,.45),after=api.shearThenAbsorb(H,20,150,.450001);near(before.x,after.x,1e-6);near(before.angleDeg,after.angleDeg);assert.deepEqual(H,{x:10,cy:80});
});
test('serif retraction preserves positive foot and locked bottom',()=>{
 const stem={x:0,yTop:10,yBottom:110,w:12};let last=Infinity;
 for(let i=0;i<=100;i++){const s=api.retractStemToSerif(stem,i/100);assert.ok(s.remainingHeight<=last+1e-9);assert.ok(s.remainingHeight>=s.minSerifHeight-1e-9);assert.equal(s.yBottom,110);assert.equal(s.serifPreserved,true);last=s.remainingHeight;}
 const s=api.retractStemToSerif(stem,1);near(s.remainingHeight,14);assert.ok(s.remainingHeight>=s.minSerifHeight);
});
test('short-stem length decreases monotonically to exact zero',()=>{
 let last=Infinity;for(let i=0;i<=20;i++){const s=api.retractShortStemToZero({length:50},-45,i/20);assert.ok(last>=s.length);last=s.length;}
 const s=api.retractShortStemToZero({length:50},-45,1);assert.equal(s.length,0);assert.equal(s.visible,false);
});
test('Y flip passes edge-on and preserves y without mutating bowl',()=>{
 const bowl=[[10,20],[30,40],[20,60]],copy=structuredClone(bowl);
 const s=api.detachMigrateAndFlipY(bowl,{x:3},40,20,.20+.55/2);assert.ok(s.edgeOnWidthRatio<.02);s.bowlPts.forEach(p=>near(p[0],20));assert.deepEqual(s.bowlPts.map(p=>p[1]),[20,40,60]);
 const end=api.detachMigrateAndFlipY(bowl,{x:3},40,20,1);assert.equal(end.cosTheta,-1);assert.equal(end.stemX,40);assert.deepEqual(end.bowlPts,[[30,20],[10,40],[20,60]]);assert.deepEqual(bowl,copy);
});
test('hollow core requires absorption and retains both walls',()=>{
 assert.throws(()=>api.punchHollowCore({x:20,w:10},1,{absorbed:false}));assert.throws(()=>api.punchHollowCore({x:20,w:10},1));
 const s=api.punchHollowCore({x:20,w:10},1,{absorbed:true});assert.ok(s.holeWidth>0);assert.ok(s.wallWidthEachSide>0);near(s.holeWidth+2*s.wallWidthEachSide,10);
 assert.equal(api.punchHollowCore({x:20,w:10},0,{absorbed:true}).holeWidth,0);
});
test('single-stroke rotation waits for completed draw-on',()=>{
 for(let i=0;i<65;i++){let s=api.fadeSwapSingleStroke180(i/100);assert.equal(s.rotateDeg,0);}
 const s=api.fadeSwapSingleStroke180(1);assert.equal(s.blockAlpha,0);assert.equal(s.strokeTrim,1);assert.equal(s.rotateDeg,180);
 assert.throws(()=>api.fadeSwapSingleStroke180(.5,{drawEnd:.9,rotateEnd:.8}));
});
test('all operators reject nonfinite inputs and option values',()=>{
 for(const bad of [NaN,Infinity,-Infinity]){
 const calls=[()=>api.slideAbsorbStem({x:0},{x:10},bad),()=>api.slideAbsorbStem({x:0},{x:10},.5,{absorbTolerance:bad}),()=>api.shearThenAbsorb({x:0,cy:10},20,10,.5,{split:bad}),()=>api.shearThenAbsorb({x:0,cy:10},20,10,.5,{absorbTolerance:bad}),()=>api.retractStemToSerif({x:0,yTop:0,yBottom:10,w:2},.5,{serifHeightRatio:bad}),()=>api.retractShortStemToZero({length:bad},45,.5),()=>api.detachMigrateAndFlipY([[bad,0],[1,1]],{x:0},1,0,.5),()=>api.punchHollowCore({x:0,w:10},.5,{absorbed:true,holeWidthRatio:bad}),...['fadeEnd','drawStart','drawEnd','rotateEnd'].map(k=>()=>api.fadeSwapSingleStroke180(.5,{[k]:bad}))];
 calls.forEach(fn=>assert.throws(fn));
 }
});
test('degenerate geometry and invalid schedules fail early',()=>{
 [()=>api.slideAbsorbStem({x:0},{x:1},.5,{absorbTolerance:-1}),()=>api.retractStemToSerif({x:0,yTop:10,yBottom:0,w:2},1),()=>api.retractStemToSerif({x:0,yTop:0,yBottom:10,w:0},1),()=>api.retractShortStemToZero({length:-1},45,1),()=>api.detachMigrateAndFlipY([],{x:0},1,0,.5),()=>api.punchHollowCore({x:0,w:0},1,{absorbed:true}),()=>api.fadeSwapSingleStroke180(.5,{fadeEnd:0}),()=>api.fadeSwapSingleStroke180(.5,{drawStart:.7,drawEnd:.6}),()=>api.fadeSwapSingleStroke180(.5,{drawStart:-.1}),()=>api.fadeSwapSingleStroke180(.5,{rotateEnd:1.1})].forEach(fn=>assert.throws(fn));
});
test('finite q clamps and reverse seek returns deterministic state',()=>{
 const f=q=>api.fadeSwapSingleStroke180(q);assert.deepEqual(f(-2),f(0));assert.deepEqual(f(2),f(1));const middle=f(.5);f(1);f(0);assert.deepEqual(f(.5),middle);
});
console.log(`PASS morph-shared runtime ${groups}/${groups} groups`);