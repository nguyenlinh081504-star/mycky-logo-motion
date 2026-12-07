from pathlib import Path
import os
import tempfile,unittest,json,subprocess,sys
import numpy as np
from PIL import Image
from agent.supreme_engine import SupremeMotionEngine,main,audit_npz
from agent.supreme_router import FontLock,SmartRouter,digest,HardVetoRules,verify_opening_frames,PersonalitySelector
from agent.supreme_geometry import LogoTopologyFingerprint,UnweaveDecomposer
from agent.common import get_lab
ROOT=Path(__file__).resolve().parents[2]
WORK=Path(os.environ.get('MYCKY_TEST_SCRATCH') or get_lab().CONFIG.get('scratch_root') or Path.cwd())
class SupremeIntegrationTests(unittest.TestCase):
 def setUp(self):
  WORK.mkdir(parents=True,exist_ok=True)
  self.tmp=tempfile.TemporaryDirectory(dir=WORK);self.addCleanup(self.tmp.cleanup);self.p=Path(self.tmp.name)
 def logo(self):
  a=np.full((120,120,3),255,np.uint8);a[20:100,50:70]=0
  p=self.p/'logo.png';Image.fromarray(a).save(p);return p
 def test_plan_cli_and_saved_rationale_font_assets(self):
  r=main(['plan','--logo',str(self.logo()),'--letters','WD','--out',str(self.p/'plan')])
  self.assertEqual(r['version'],'6.0.0-supreme');SupremeMotionEngine().pre_render(r['rationale'])
  self.assertTrue((self.p/'plan/opening_00_alpha.png').is_file());self.assertTrue((self.p/'plan/opening_01_alpha.png').is_file())
 def test_rationale_operator_tamper_even_rehashed_rejected(self):
  r=SupremeMotionEngine().plan(self.logo(),'T',self.p/'plan');a=json.loads(Path(r['rationale']).read_text())
  a['selected']['operators']=['raw_full_sdf_morph'];a.pop('rationale_sha256');a['rationale_sha256']=digest(a)
  with self.assertRaises(ValueError):SupremeMotionEngine().pre_render(a)
 def test_actual_opening_font_pixels_verified(self):
  a,proof=FontLock().render('TB',64);h,w=a.shape;f=np.full((200,300,3),255,np.uint8);f[20:20+h,30:30+w]=255-a[:,:,None]
  self.assertTrue(verify_opening_frames([f],[{'proof':proof,'frame_index':0,'xy':[30,20]}]))
  with self.assertRaises(ValueError):verify_opening_frames([f],[{'proof':proof,'frame_index':-1,'xy':[30,20]}])
  with self.assertRaises(ValueError):verify_opening_frames([f,f],[{'proof':proof,'frame_index':1,'xy':[30,20]}],[0,1])
  f[25:50,35:80]=0
  with self.assertRaises(ValueError):verify_opening_frames([f],[{'proof':proof,'frame_index':0,'xy':[30,20]}])
 def test_real_render_operator_after_plan(self):
  from agent.supreme_operators import OPERATORS
  plan=SupremeMotionEngine().plan(self.logo(),'W',self.p/'plan')
  r=SupremeMotionEngine().pre_render(plan['rationale']);self.assertTrue(r['selected']['allowed'])
  src=np.zeros((120,120),np.float32);src[30:90,45:75]=1
  dst=OPERATORS['OP_STROKE_WEIGHT_BREATHE'](src,1,start_radius=0,end_radius=-2)
  self.assertGreater(src.sum(),dst.sum());self.assertGreater(dst.sum(),0)
 def test_pipeline_does_not_render_without_rationale(self):
  calls=[]
  with self.assertRaises(ValueError):SupremeMotionEngine().render_and_export({'status':'SELECTED'},lambda *x:calls.append('render'),lambda*x:calls.append('export'),output_path=self.p/'x.mp4')
  self.assertEqual(calls,[])
 def test_missing_opening_proof_blocks_before_export(self):
  p=SupremeMotionEngine().plan(self.logo(),'T',self.p/'plan')
  with self.assertRaises(ValueError):SupremeMotionEngine().render_and_export(p['rationale'],lambda*a:{'frames':[np.ones((20,20,3),np.uint8)*255]},lambda*a:None,output_path=self.p/'x.mp4')
  self.assertFalse((self.p/'x.mp4').exists())
 def test_unweave_protects_hole_and_open_hook(self):
  a=np.zeros((80,80),np.uint8);a[15:65,15:65]=255;a[25:55,25:55]=0
  r=UnweaveDecomposer().decompose({'O':a},bridges=[{'owner':'O','points':[[20,40],[35,40],[45,40],[60,40]],'width':10,'evidence':'test anchors'}])
  self.assertEqual(r['glyphs']['O'][40,40],0)
  j=np.zeros((80,80),np.uint8);j[15:65,20:26]=255;j[59:65,20:60]=255;j[45:65,54:60]=255
  with self.assertRaises(ValueError):UnweaveDecomposer().decompose({'J':j},bridges=[{'owner':'J','points':[[23,15],[50,15],[57,30],[57,45]],'width':6,'evidence':'bad closure'}])
 def test_operator_name_cannot_bypass_veto(self):
  r=HardVetoRules().evaluate({'crossing_count':2},{},{'operators':['raw_full_sdf_morph']})
  self.assertIn('VETO_01',[x['id'] for x in r['violations']])
 def test_unknown_crossing_not_claimed(self):
  a=np.zeros((100,100),np.uint8);a[10:90,45:55]=255
  self.assertIsNone(LogoTopologyFingerprint().analyze(a)['crossing_count'])
  self.assertEqual(LogoTopologyFingerprint().analyze(a,semantic_evidence={'crossings':[]})['crossing_count'],0)
 def test_conflicting_geometry_blocks(self):
  fp={'crossing_count':2,'stroke_contrast_ratio':3.,'angularity_score':.8,'n_components':5,'source_closed_loops':2,'target_closed_loops':0,'loop_topology_delta':2}
  self.assertEqual(SmartRouter().select(fp)['status'],'BLOCKED')
 def test_personality_restraint(self):
  with self.assertRaises(ValueError):PersonalitySelector().validate_tracks('PREMIUM_LUXURY',[{'role':'hero','peak_start':0,'peak_end':1,'ease':'cubic'},{'role':'hero','peak_start':.5,'peak_end':2,'ease':'cubic'}])
  with self.assertRaises(ValueError):PersonalitySelector().validate_tracks('PREMIUM_LUXURY',[{'overshoot':1.01,'ease':'cubic'}])
 def test_orchestrator_v6_cli(self):
  p=subprocess.run([sys.executable,str(ROOT/'agent/orchestrator.py'),'supreme','capabilities'],capture_output=True,text=True)
  self.assertEqual(p.returncode,0,p.stderr);self.assertEqual(json.loads(p.stdout)['version'],'6.0.0-supreme')
 def test_cli_reuses_configured_runtime_without_pythonpath(self):
  env=os.environ.copy();env.pop('PYTHONPATH',None)
  p=subprocess.run([sys.executable,str(ROOT/'agent/orchestrator.py'),'supreme','capabilities'],capture_output=True,text=True,env=env)
  self.assertEqual(p.returncode,0,p.stderr);self.assertEqual(json.loads(p.stdout)['version'],'6.0.0-supreme')
 def test_angular_logo_does_not_default_to_weight_breathe(self):
  fp={'crossing_count':0,'stroke_contrast_ratio':1.1,'angularity_score':.95,'n_components':1,'source_closed_loops':1,'target_closed_loops':0}
  r=SmartRouter().select(fp)
  self.assertIn(r['selected']['id'],['L28','L29'])
  self.assertFalse(next(x for x in r['evaluated'] if x['id']=='L26')['allowed'])
  self.assertFalse(next(x for x in r['evaluated'] if x['id']=='L33')['allowed'])
 def test_engine_render_audit_real_mp4_export(self):
  from agent.supreme_auditor import frame_evidence_digest
  from agent.common import get_lab
  alpha,proof=FontLock().render('T',72);h,w=alpha.shape
  frame=np.full((1920,1080,3),255,np.uint8);frame[800:800+h,510:510+w]=255-alpha[:,:,None]
  target=np.zeros((1920,1080),bool);target[800:800+h,510:510+w]=alpha>127
  bg=np.ones_like(target);bg[800:800+h,510:510+w]=alpha==0
  logo=self.p/'target.png';Image.fromarray(frame).save(logo)
  job=SupremeMotionEngine().plan(logo,'T',self.p/'plan')
  # The engine's plan size is160; render evidence may use72 but must be same locked face.
  rationale=json.loads(Path(job['rationale']).read_text());frames=[frame]*45;src_hash='synthetic-font-source-v1'
  manifest={'opening_frame_range':[0,1],'operators':rationale['selected']['operators'],'ease':rationale['personality']['ease'],'overshoot':1,'entry_frames':[0],
    'tracks':[{'role':'hero','peak_start':0,'peak_end':.1,'ease':rationale['personality']['ease'],'overshoot':1}]}
  def render(attempt,prescription):
   return {'frames':frames,'target_logo_mask':target,'timestamps':np.arange(45)/60,
     'background_masks':[bg]*45,'icon_masks':[target]*45,'scene_types':['white']*45,
     'source_hash':src_hash,'output_dir':self.p/f'qa-{attempt}',
     'visual_review':{'reviewer':'synthetic-test-review','passed':True,'frame_digest':frame_evidence_digest(frames,target,src_hash)},
     'opening_evidence':[{'proof':proof,'frame_index':0,'xy':[510,800]}],'motion_manifest':manifest}
  output=self.p/'engine-real.mp4'
  def export(bundle,report):
   lab=get_lab();cmd=[lab.executable('ffmpeg'),'-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','60','-i','pipe:0','-an','-c:v','libx264','-crf','0','-preset','ultrafast','-pix_fmt','yuv420p','-threads','1',str(output)]
   p=subprocess.run(cmd,input=b''.join(f.tobytes() for f in frames),capture_output=True)
   if p.returncode:raise ValueError(p.stderr.decode('utf-8','replace'))
   return output
  result=SupremeMotionEngine().render_and_export(job['rationale'],render,export,output_path=output)
  self.assertTrue(result['exported'],result);self.assertTrue(output.is_file())
 def test_actual_manifest_linear_cannot_export(self):
  alpha,proof=FontLock().render('T',32);h,w=alpha.shape;frame=np.full((200,300,3),255,np.uint8);frame[10:10+h,10:10+w]=255-alpha[:,:,None]
  job=SupremeMotionEngine().plan(self.logo(),'T',self.p/'plan')
  def render(*args):return {'frames':[frame],'opening_evidence':[{'proof':proof,'frame_index':0,'xy':[10,10]}],
   'motion_manifest':{'ease':'linear','tracks':[{'role':'hero','peak_start':0,'peak_end':1,'ease':'linear'}]}}
  with self.assertRaises(ValueError):SupremeMotionEngine().render_and_export(job['rationale'],render,lambda*a:None,output_path=self.p/'bad.mp4')
 def test_manifest_operators_bound_to_selection(self):
  engine=SupremeMotionEngine();job=engine.plan(self.logo(),'T',self.p/'plan');r=engine.pre_render(job['rationale'])
  alternative=['OP_RADIAL_WHIP_REVEAL'] if r['selected']['operators']!=['OP_RADIAL_WHIP_REVEAL'] else ['OP_TRIM_PATH_INTERLOCK']
  with self.assertRaisesRegex(ValueError,'operators differ'):
   engine.validate_render_evidence(r,{'frames':[np.full((100,100,3),255,np.uint8)],'motion_manifest':{'operators':alternative}})
 def test_audit_cli_cannot_skip_font_and_manifest_guard(self):
  job=SupremeMotionEngine().plan(self.logo(),'T',self.p/'plan');np.savez(self.p/'frames.npz',frames=np.full((2,120,120,3),255,np.uint8))
  (self.p/'evidence.json').write_text('{}')
  with self.assertRaisesRegex(ValueError,'motion manifest'):
   audit_npz(self.p/'frames.npz',self.logo(),self.p/'qa',rationale=job['rationale'],evidence=self.p/'evidence.json')
 def test_shard_manifest_covers_all_entries_and_supported_count(self):
  fp={'n_components':4,'angularity_score':.9,'crossing_count':0,'stroke_contrast_ratio':1.2}
  r=HardVetoRules().evaluate(fp,{}, {'operators':['OP_STAGGERED_SHARD_ASSEMBLY'],'entry_frames':[0,6]})
  self.assertIn('VETO_08',[x['id'] for x in r['violations']])
  valid=HardVetoRules().evaluate(fp,{}, {'operators':['OP_STAGGERED_SHARD_ASSEMBLY'],'entry_frames':[0,6,12,18]})
  self.assertTrue(valid['allowed'])
  planned=SmartRouter().select({**fp,'n_components':8})
  self.assertFalse(next(x for x in planned['evaluated'] if x['id']=='L34')['allowed'])
if __name__=='__main__':unittest.main()
