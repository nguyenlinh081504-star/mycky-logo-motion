"""Real synthetic-media acceptance cases for the additive V4.5 agent."""
from pathlib import Path
from tempfile import TemporaryDirectory
import importlib, json, os, subprocess, sys, unittest
from agent.common import get_lab, load_json
LAB=get_lab(); np,cv2=LAB.np,LAB.cv2
SCRATCH=Path(os.environ.get('MYCKY_TEST_SCRATCH') or LAB.CONFIG.get('scratch_root') or Path.cwd())

class AgentOrchestratorTests(unittest.TestCase):
 def setUp(self):
  SCRATCH.mkdir(parents=True,exist_ok=True);self.temp=TemporaryDirectory(prefix='agent-v45-',dir=SCRATCH);self.addCleanup(self.temp.cleanup);self.root=Path(self.temp.name)
 def mod(self,name):return importlib.import_module('agent.'+name)
 def image(self,name,kind='L',accent=False):
  a=np.full((180,180,3),255,np.uint8)
  if kind=='square':a[35:145,35:145]=0
  else:a[25:150,40:60]=0;a[130:150,40:135]=0
  if accent:a[8:13,85:90]=0
  p=self.root/name;from PIL import Image;Image.fromarray(a).save(p);return p
 def movie(self,name='source.mkv',frames=130,fast=False,freeze=False):
  p=self.root/name;w,h=320,240;count=frames
  cmd=[LAB.executable('ffmpeg'),'-v','error','-nostdin','-f','rawvideo','-pix_fmt','bgr24','-s',f'{w}x{h}','-r','60','-i','pipe:0','-an','-vf','scale=flags=accurate_rnd+full_chroma_int','-c:v','ffv1','-pix_fmt','bgr0','-threads','1',str(p)]
  proc=subprocess.Popen(cmd,stdin=subprocess.PIPE,stderr=subprocess.PIPE);last=None
  for i in range(count):
   fr=np.full((h,w,3),255,np.uint8)
   if i>0:
    active=30 if fast else 72;u=min(1,max(0,(i-(16 if freeze else 0))/active));x=int(round(-60+202*u))
    if x+60>0:fr[70:170,max(0,x):max(0,x+60)]=0
    if freeze and i==45:fr[35:205,20:300]=0
   last=fr.copy();proc.stdin.write(fr.tobytes())
  proc.stdin.close();err=proc.stderr.read();proc.stderr.close();self.assertEqual(proc.wait(),0,err.decode('utf8','replace'))
  target=self.root/'target.png';from PIL import Image;Image.fromarray(last).save(target)
  return p,target
 def test_anatomy_vision_proves_symmetry_and_detects_angles(self):
  a=self.mod('anatomy_vision');sq=a.analyze_logo(self.image('sq.png','square'));l=a.analyze_logo(self.image('L.png'))
  self.assertGreaterEqual(sq['symmetry_proof']['rot90_iou'],.90);self.assertLess(l['symmetry_proof']['rot90_iou'],.60);self.assertTrue(l['has_vertical_stem']);self.assertTrue(l['dominant_angles_deg'])
 def test_formula_router_blocks_radial_with_counterfactual_log(self):
  a=self.mod('anatomy_vision').analyze_logo(self.image('L.png'));r=self.mod('formula_router').route_formulas(a,memory_dir=self.root/'memory')
  rows=json.dumps(r['counterfactual_rejections']);self.assertIn('F24',rows);self.assertIn('F25',rows);self.assertIn('F40',rows);self.assertIn('0.90',rows)
 def test_formula_router_auto_splits_multi_beat_when_accent_present(self):
  a=self.mod('anatomy_vision').analyze_logo(self.image('accent.png',accent=True));r=self.mod('formula_router').route_formulas(a,memory_dir=self.root/'memory')
  self.assertGreaterEqual(len(r['beats']),3);self.assertIn('accent',json.dumps(r['beats'],ensure_ascii=False).lower())
 def test_formula_router_selects_correct_disappearance_operators(self):
  a=self.mod('anatomy_vision').analyze_logo(self.image('logo.png'));router=self.mod('formula_router')
  for letters,ops in [('VM',['RETRACT_TO_SERIF']),('XY',['RETRACT_TO_ZERO']),('KD',['SLIDE_ABSORB','PUNCH_HOLLOW']),('HA',['SHEAR_THEN_ABSORB'])]:
   with self.subTest(letters=letters):
    measured=a
    if letters=='HA':
     from PIL import Image,ImageDraw
     source=Image.open(self.root/'logo.png');draw=ImageDraw.Draw(source);draw.line([(96,25),(148,150)],fill=(0,0,0),width=9);source.save(self.root/'HA.png')
     measured=self.mod('anatomy_vision').analyze_logo(self.root/'HA.png')
    r=router.route_formulas(measured,letters=letters,memory_dir=self.root/'memory');payload=json.dumps(r['candidates']);
    for op in ops:self.assertIn(op,payload)
 def test_self_critique_catches_swap_jump_and_opening_freeze(self):
  v,target=self.movie(freeze=True);q=self.mod('self_critique').analyze_video(v,target_logo=target,out_dir=self.root/'qa');codes=json.dumps(q['failures']);self.assertIn('TELEPORT_SWAP_JUMP',codes);self.assertIn('OPENING_FREEZE',codes);self.assertTrue((self.root/'qa/velocity_curve.png').is_file())
 def test_repair_planner_auto_fixes_fast_morph_via_sdf_and_passes_recheck(self):
  v,target=self.movie(fast=True);crit=self.mod('self_critique');repair=self.mod('repair_planner');q=crit.analyze_video(v,target_logo=target,out_dir=self.root/'before');self.assertIn('MORPH_TOO_FAST',json.dumps(q['failures']))
  p=repair.plan_repairs(q);action=next(x for x in p['actions'] if x['code']=='MORPH_TOO_FAST');result=repair.execute_repair(v,action,self.root/'repaired',qa_context={'target_logo':str(target)})
  self.assertTrue(result.get('output'));after=crit.analyze_video(result['output'],target_logo=target,out_dir=self.root/'after');self.assertNotIn('MORPH_TOO_FAST',json.dumps(after['failures']));self.assertLess(after['metrics']['ghost_midgray_ratio']['ratio'],.025)
 def test_repair_planner_never_repeats_failed_prescription_and_escalates(self):
  repair=self.mod('repair_planner');qa={'failures':[{'code':'LOW_TARGET_IOU','details':'unalignable fixture'}],'metrics':{},'morph_window':{'start_frame':1,'end_frame':60,'duration_s':1},'fps':60};history=[];seen=set()
  for round_no in range(3):
   p=repair.plan_repairs(qa,history)
   if p['status']=='ESCALATED_TO_USER':break
   for action in p['actions']:
    self.assertNotIn(action['fingerprint'],seen);seen.add(action['fingerprint']);history.append({**action,'status':'failed','round':round_no+1})
  self.assertEqual(repair.plan_repairs(qa,history)['status'],'ESCALATED_TO_USER')
 def test_orchestrator_ideation_mode_stops_cleanly_at_stage_3(self):
  o=self.mod('orchestrator');job=o.init_job(logo=self.image('L.png'),out=self.root/'job',mode='ideation',letters='L',memory_dir=self.root/'memory');result=o.run_job(job['job_state']);self.assertEqual(result['status'],'AWAITING_USER_SELECTION');state=load_json(job['job_state']);self.assertEqual(state['stage'],3);self.assertTrue(state['artifacts']['motion_contract'])
 def test_orchestrator_auto_mode_runs_all_6_stages_and_updates_memory(self):
  v,target=self.movie();o=self.mod('orchestrator');job=o.init_job(logo=target,candidate=v,out=self.root/'job',mode='auto',letters='L',memory_dir=self.root/'memory');result=o.run_job(job['job_state']);self.assertEqual(result['status'],'COMPLETED',result);state=load_json(job['job_state']);self.assertEqual(state['stage'],6);qa=load_json(state['artifacts']['delivery_qa']);self.assertTrue(qa['passed']);self.assertEqual(qa['f000_ink_px'],0);self.assertEqual(qa['bg_corners_min'],255);self.assertAlmostEqual(qa['actual_center'][1],820,delta=1.5);self.assertTrue((self.root/'memory/job_history.jsonl').read_text('utf-8').strip())
 def test_tiktok_packager_compiles_reel_and_generates_clean_publish_card(self):
  v,target=self.movie(frames=90);p=self.mod('tiktok_packager');one=p.package_single(v,self.root/'one',letters=1);two=p.package_single(v,self.root/'two',letters=1);r=p.compile_reel([{'output':one['output'],'letters':'L'},{'output':two['output'],'letters':'K'}],self.root/'reel');self.assertTrue(r['passed']);card=Path(r['publish_card']).read_text('utf-8');tags=[x for x in card.split() if x.startswith('#') and len(x)>1];self.assertIn('#logodesign',tags);self.assertNotIn('#log',tags);self.assertIn('19:08',card);self.assertTrue(Path(r['silent']).is_file());self.assertTrue(Path(r['sfx']).is_file())

if __name__=='__main__':unittest.main(verbosity=2)