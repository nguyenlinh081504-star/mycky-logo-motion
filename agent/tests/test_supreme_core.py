from pathlib import Path
import tempfile,unittest,json,hashlib,os
import numpy as np
from PIL import Image
from agent.supreme_geometry import LogoTopologyFingerprint,UnweaveDecomposer
from agent.supreme_router import FontLock,PersonalitySelector,SmartRouter,HardVetoRules,load_registry
from agent.common import get_lab

WORK=Path(os.environ.get('MYCKY_TEST_SCRATCH') or get_lab().CONFIG.get('scratch_root') or Path.cwd())

class SupremeCoreTests(unittest.TestCase):
 def setUp(self):
  WORK.mkdir(parents=True,exist_ok=True)
  self.tmp=tempfile.TemporaryDirectory(dir=WORK);self.addCleanup(self.tmp.cleanup);self.p=Path(self.tmp.name)
 def ring(self):
  x=np.zeros((100,100),np.uint8);x[20:80,20:80]=255;x[32:68,32:68]=0;return x
 def test_font_load_render_and_fallback_rejection(self):
  lock=FontLock();a,proof=lock.render('TB',64)
  self.assertGreater(a.sum(),0);self.assertEqual(proof['font_sha256'],lock.bold_sha256)
  self.assertTrue(lock.validate(proof)['passed'])
  for p in ['Arial','DejaVu','Inter','Helvetica','SPOTIFYMIXUI REGULAR.TTF']:
   with self.subTest(p=p):self.assertFalse(lock.validate({**proof,'font_path':p})['passed'])
  with self.assertRaises(ValueError):lock.render('\U0010FFFF',40)
 def test_font_tampering_fails(self):
  lock=FontLock();b=self.p/'SPOTIFYMIXUI BOLD.TTF';b.write_bytes(b'not a font')
  self.assertFalse(lock.validate({'font_path':str(b),'font_sha256':lock.bold_sha256})['passed'])
 def test_measured_topology_and_determinism(self):
  fp=LogoTopologyFingerprint();a=fp.analyze(self.ring(),source_masks=[self.ring()])
  self.assertEqual(a,fp.analyze(self.ring(),source_masks=[self.ring()]))
  self.assertEqual(a['negative_space_holes'],1);self.assertEqual(a['n_components'],1)
  self.assertEqual(a['loop_topology_delta'],0);self.assertGreater(a['symmetry']['vertical'],.99)
  b=self.ring();b[60:80,20:40]=0
  self.assertEqual(fp.analyze(b)['negative_space_holes'],0)
 def test_components_relative_ink_threshold(self):
  a=self.ring();a[1,1]=255;fp=LogoTopologyFingerprint().analyze(a)
  self.assertEqual(fp['n_components'],1)
 def test_unweave_restores_shared_stem_preserves_counter(self):
  a=self.ring();shared=np.zeros_like(a);shared[20:80,20:25]=255
  d=UnweaveDecomposer().decompose({'A':a,'B':a},shared_masks=[{'owners':['A','B'],'mask':shared}],counter_masks={'A':[a==0],'B':[a==0]})
  self.assertTrue(np.all(d['glyphs']['A'][shared>0]>0));self.assertEqual(d['glyphs']['A'][50,50],0)
 def test_unweave_cubic_bridge_with_evidence_and_unknown(self):
  a=np.zeros((80,80),np.uint8);a[36:44,5:26]=255;a[36:44,54:75]=255
  d=UnweaveDecomposer().decompose({'J':a},bridges=[{'owner':'J','points':[[24,40],[34,40],[46,40],[55,40]],'width':8,'evidence':'supplied tangent anchors'}])
  self.assertGreater(d['glyphs']['J'][40,40],0);self.assertEqual(d['restorations'][0]['status'],'inferred_from_explicit_anchors')
  with self.assertRaises(ValueError):UnweaveDecomposer().decompose({'J':a},bridges=[{'owner':'J','points':[[1,1]]*4,'width':8}])
 def fp(self,**kw):
  return dict(n_components=1,crossing_count=0,has_precarved_halo_gaps=False,stroke_contrast_ratio=1.2,angularity_score=.2,source_closed_loops=1,target_closed_loops=1,negative_space_holes_between_letters=0,symmetry={'vertical':0,'rot180':0},**kw)
 def test_four_locked_personalities(self):
  s=PersonalitySelector()
  for p in ['PREMIUM_LUXURY','MINIMAL_TECH','ENERGETIC_BRUTALIST','PLAYFUL_LIFESTYLE']:
   r=s.select(self.fp(),requested=p);self.assertEqual(r['name'],p);self.assertEqual(r['max_heroes'],1)
  self.assertEqual(s.select({**self.fp(),'stroke_contrast_ratio':3})['name'],'PREMIUM_LUXURY')
  with self.assertRaises(ValueError):s.select(self.fp(),requested='anything')
 def test_all_eleven_vetoes_reject_concrete_banned_behavior(self):
  lock=FontLock();_,proof=lock.render('WD',32)
  cases=[
   ('VETO_01',{'crossing_count':1},{'traits':['raw_full_sdf_morph']}),
   ('VETO_02',{'stroke_contrast_ratio':3},{'traits':['polygon_vertex_morph']}),
   ('VETO_03',{'source_closed_loops':2,'target_closed_loops':0,'angularity_score':.8},{'traits':['direct_whole_letter_morph']}),
   ('VETO_04',{'n_components':5,'angularity_score':.8},{'traits':['single_blob_morph']}),
   ('VETO_05',{'symmetry':{'vertical':.9,'rot180':0}},{'traits':['asymmetric_arbitrary_morph']}),
   ('VETO_06',{'negative_space_holes_between_letters':1},{'traits':['opaque_counter_collapse']}),
   ('VETO_07',{}, {'ease':'linear'}),
   ('VETO_08',{}, {'entry_frames':[0,0]}),
   ('VETO_09',{}, {'overshoot':1.03}),
   ('VETO_10',{}, {'traits':['unseeded_random']}),
   ('VETO_11',{}, {'font_proof':{**proof,'font_path':'Arial'}})]
  for vid,upd,cand in cases:
   with self.subTest(vid=vid):
    r=HardVetoRules().evaluate({**self.fp(),**upd},{'personality':'PREMIUM_LUXURY','opening_base_letters_scene':True,'any_visible_motion':True,'multi_element_scene':True},{'font_proof':proof,'ease':'cubicInOut','entry_frames':[0,6],'overshoot':1,**cand})
    self.assertIn(vid,[x['id'] for x in r['violations']]);self.assertFalse(r['allowed'])
 def test_nan_rejected_not_allowed(self):
  with self.assertRaises(ValueError):HardVetoRules().evaluate({**self.fp(),'stroke_contrast_ratio':float('nan')},{},{})
 def test_registry_has_34_lessons_eleven_new_operators(self):
  r=load_registry();self.assertEqual([x['id'] for x in r],[f'L{i:02}' for i in range(1,35)])
  ops=[op for x in r[24:] for op in x['operators']]
  self.assertEqual(len(ops),11);self.assertIn('OP_ARC_TO_WEDGE_MORPH',r[27]['operators'])
 def test_router_deterministic_rationale_before_render(self):
  _,proof=FontLock().render('WD',32);fp={**self.fp(),'crossing_count':2}
  ctx={'opening_base_letters_scene':True,'font_proof':proof,'personality':'PREMIUM_LUXURY'}
  a=SmartRouter().select(fp,ctx);b=SmartRouter().select(fp,ctx)
  self.assertEqual(a,b);self.assertEqual(a['schema'],'SelectionRationale')
  self.assertEqual(a['status'],'SELECTED');self.assertEqual(a['selected']['id'],'L25')
  self.assertEqual(len(a['evaluated']),34)
 def test_missing_font_proof_blocks_opening_plan(self):
  r=SmartRouter().select(self.fp(),{'opening_base_letters_scene':True})
  self.assertEqual(r['status'],'BLOCKED');self.assertIsNone(r['selected'])
if __name__=='__main__':unittest.main()
