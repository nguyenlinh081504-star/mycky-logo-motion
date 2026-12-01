import math,unittest
from pathlib import Path
try:
 from workflow_tools import fit_layout,example_timeline,qa_frames,score_candidate,symmetry_hint
except ImportError:
 fit_layout=example_timeline=qa_frames=score_candidate=symmetry_hint=None

class WorkflowToolsTests(unittest.TestCase):
 def require(self,fn):self.assertTrue(callable(fn),'workflow_tools helper not implemented')
 def test_portrait_layout_fits_tall_lockup_and_reports_real_margins(self):
  self.require(fit_layout);r=fit_layout((200,100),(200,1000))
  self.assertAlmostEqual(r['hero_scale'],2.8);self.assertAlmostEqual(r['lockup_scale'],.76)
  self.assertEqual(r['lockup_render_size'],(152,760));self.assertEqual(r['horizontal_margins'],(464,464))
  self.assertFalse(r['width_limit_active'])
 def test_wide_lockup_has_ninety_pixel_margins_only_when_width_binds(self):
  self.require(fit_layout);r=fit_layout((400,400),(1200,200))
  self.assertEqual(r['horizontal_margins'],(90,90));self.assertTrue(r['width_limit_active'])
  self.assertAlmostEqual(r['lockup_scale'],.75)
 def test_invalid_or_outside_safe_canvas_is_rejected(self):
  self.require(fit_layout)
  for size in [(0,1),(-1,4),(math.nan,10)]:
   with self.assertRaises(ValueError):fit_layout(size,(100,100))
  with self.assertRaises(ValueError):fit_layout((100,100),(100,100),lockup_center=(5,5))
 def test_312_frame_examples_partition_and_optional_slogan_stays_inside_budget(self):
  self.require(example_timeline)
  for slogan in [False,True]:
   r=example_timeline(slogan=slogan);self.assertEqual(r['total_frames'],312);self.assertEqual(r['duration_s'],5.2)
   self.assertEqual(len(r['phases']),8);self.assertEqual(r['phases'][0]['start'],0);self.assertEqual(r['phases'][-1]['end'],312)
   self.assertTrue(all(a['end']==b['start'] for a,b in zip(r['phases'],r['phases'][1:])))
   self.assertGreaterEqual(312-r['phases'][-1]['start'],69)
   self.assertTrue(all(e['end']<=r['phases'][-1]['start'] for e in r['text_events']))
   self.assertEqual(any(e['name']=='slogan' for e in r['text_events']),slogan)
 def test_slogan_delay_is_relative_to_wordmark_start(self):
  self.require(example_timeline);r=example_timeline(slogan=True);a,b=r['text_events']
  self.assertEqual(b['start']-a['start'],15);self.assertEqual(b['end']-b['start'],21)
 def test_qa_dense_window_and_transition_triplets_are_all_kept(self):
  self.require(qa_frames);r=qa_frames(312,[(90,140)],[21,51,96,138,165,189,225])
  self.assertGreaterEqual(len(r),20);self.assertEqual(r,sorted(set(r)));self.assertIn(0,r);self.assertIn(311,r)
  for b in [21,51,96,138,165,189,225]:self.assertTrue({b-1,b,b+1}.issubset(r))
  self.assertGreaterEqual(sum(90<=x<140 for x in r),5)
 def test_qa_exceeds_twenty_when_boundaries_need_more(self):
  self.require(qa_frames);r=qa_frames(100,[(20,80)],list(range(5,96,5)))
  self.assertGreater(len(r),20)
 def test_qa_short_video_and_invalid_windows(self):
  self.require(qa_frames);self.assertEqual(qa_frames(3,[(0,3)],[1]),[0,1,2])
  with self.assertRaises(ValueError):qa_frames(312,[(130,90)],[96])
 def evidence(self):
  return {k:{'value':.8,'basis':'reviewed q0..1 and contact fixture'} for k in ['ancestry','topology','endpoint','pacing']}
 def checks(self):return {k:True for k in ['artwork_identity','topology','ancestry','connectivity','phase_order','no_spurious_strokes']}
 def test_hundred_point_profile_and_failure_gate(self):
  self.require(score_candidate);review={'status':'pass','evidence':['actual-contact.png and1x/.25x window']}
  r=score_candidate(self.evidence(),self.checks(),review);self.assertEqual(r['score100'],80);self.assertEqual(r['status'],'eligible')
  checks=self.checks();checks['topology']=False;r=score_candidate(self.evidence(),checks,review)
  self.assertEqual(r['status'],'rejected');self.assertEqual(r['score100'],0)
 def test_missing_visual_evidence_remains_pending(self):
  self.require(score_candidate);r=score_candidate(self.evidence(),self.checks(),{'status':'pending','evidence':[]})
  self.assertEqual(r['status'],'pending');self.assertIsNone(r['score100'])
  ev=self.evidence();ev['ancestry']['basis']='PENDING: guess'
  self.assertEqual(score_candidate(ev,self.checks(),{'status':'pass','evidence':['frame.png']})['status'],'pending')
 def test_symmetry_thresholds_never_auto_verify_modules_or_select_formula(self):
  self.require(symmetry_hint)
  for score in [.54,.6,.74,.96,1]:
   r=symmetry_hint(score);self.assertFalse(r['module_verified']);self.assertFalse(r['automatic_optical_settle'])
   self.assertEqual(r['route_status'],'unresolved')
  self.assertEqual(symmetry_hint(.74)['screening_band'],'candidate')
  self.assertEqual(symmetry_hint(.6)['screening_band'],'ambiguous')
  with self.assertRaises(ValueError):symmetry_hint(1.1)


 def test_cli_qa_includes_nested_text_event_boundaries(self):
  import json,subprocess,sys
  r=subprocess.run([sys.executable,str(Path(__file__).with_name('workflow_tools.py')),'--slogan'],capture_output=True,text=True,check=True)
  plan=json.loads(r.stdout);frames=plan['qa_frame_indices']
  for b in [189,204,213,225]:self.assertTrue({b-1,b,b+1}.issubset(frames),f'missing text boundary{b}')

if __name__=='__main__':unittest.main()
