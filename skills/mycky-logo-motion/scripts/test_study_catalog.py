import hashlib,json,unittest
from pathlib import Path

S=Path(__file__).resolve().parents[1]
BASE='2ceee4b9056fd270963dcde45d25d8642a0165856f100904b845381ac11fed86'
BASE55='348617ea32896a91672602c61d95999f211fc47c52058ff5cd3411a4a8d3f2e5'
BASE61='e9744eda1bbcb92fd006b135b8460da7b68d2e06fbed7352f2b97c4604dbdde4'
BASE67='10356932360d334557c356fa642ff47f8c057e628013c8a9e53c7aef45277d12'
class StudyCatalogTests(unittest.TestCase):
 def test_existing_42_are_preserved(self):
  a=json.loads((S/'references/formulas.json').read_text(encoding='utf-8'))
  b=json.dumps(a['formulas'][:42],ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
  self.assertEqual(hashlib.sha256(b).hexdigest(),BASE)
 def test_existing_55_are_preserved(self):
  a=json.loads((S/'references/formulas.json').read_text(encoding='utf-8'))
  b=json.dumps(a['formulas'][:55],ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
  self.assertEqual(hashlib.sha256(b).hexdigest(),BASE55)
 def test_existing_61_are_preserved(self):
  a=json.loads((S/'references/formulas.json').read_text(encoding='utf-8'))
  b=json.dumps(a['formulas'][:61],ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
  self.assertEqual(hashlib.sha256(b).hexdigest(),BASE61)
 def test_existing_67_are_preserved(self):
  a=json.loads((S/'references/formulas.json').read_text(encoding='utf-8'))
  b=json.dumps(a['formulas'][:67],ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
  self.assertEqual(hashlib.sha256(b).hexdigest(),BASE67)
 def test_all_31_cases_have_real_evidence_and_reusable_formula(self):
  a=json.loads((S/'references/formulas.json').read_text(encoding='utf-8'))
  study=json.loads((S/'references/measured-study-v7.json').read_text(encoding='utf-8'))
  self.assertEqual(a['count'],len(a['formulas']));self.assertGreaterEqual(len(a['formulas']),73)
  cases=study['cases'];self.assertEqual(len(cases),31)
  self.assertEqual({x['mechanism_type'] for x in cases},set(range(1,11)))
  self.assertEqual(len({x['id'] for x in cases}),31)
  by_id={f['id']:f for f in a['formulas']}
  for c in cases:
   self.assertIn(c['formula_id'],by_id)
   self.assertGreaterEqual(len(c['observed_phases']),2)
   self.assertTrue(c['anatomy_map']);self.assertTrue(c['implementation_inference'])
   self.assertTrue((S/c['video']).is_file());self.assertTrue((S/c['contact']).is_file())
   times=json.loads((S/c['pts_evidence']).read_text(encoding='utf-8'))['all_frame_pts']
   for phase in c['observed_phases']:
    lo,hi=phase['source_frames'];self.assertGreaterEqual(hi,lo)
    self.assertAlmostEqual(times[lo]['pts_s'],phase['source_pts_s'][0],places=5)
    self.assertAlmostEqual(times[hi]['pts_s'],phase['source_pts_s'][1],places=5)
   f=by_id[c['formula_id']];self.assertEqual(f['evidence']['case_id'],c['id'])
   self.assertTrue(f['requirements']);self.assertTrue(f['acceptance'])
 def test_policy_and_portable_resources(self):
  a=json.loads((S/'references/measured-study-v7.json').read_text(encoding='utf-8'))
  self.assertFalse(a['policy']['mandatory_placement_hold_for_every_logo'])
  self.assertEqual(a['policy']['minimum_alternative_mechanisms_when_feasible'],3)
  self.assertTrue(a['policy']['target_geometry_decides'])
  self.assertTrue((S/'references/ideation-playbook.md').is_file())
  for c in a['cases']:
   self.assertNotIn('C:/',json.dumps(c));self.assertNotIn('D:/',json.dumps(c))
 def test_single_glyph_roles_and_local_repeat_scope(self):
  a=json.loads((S/'references/formulas.json').read_text(encoding='utf-8'))
  by_id={f['id']:f for f in a['formulas']}
  study=json.loads((S/'references/measured-study-v7.json').read_text(encoding='utf-8'))
  cases={c['id']:c for c in study['cases']}
  self.assertEqual(cases['H1']['mechanism_type'],7)
  self.assertEqual(cases['H2']['mechanism_type'],8)
  self.assertEqual(by_id['F60']['repeat_scope'],'local_arrow')
  self.assertTrue(by_id['F60']['requires_repeated_module'])
  self.assertFalse(by_id['F56']['requires_repeated_module'])
  self.assertEqual(cases['M']['detail_reveal'],'whole_pendant_coverage')
  self.assertEqual(cases['Q']['detail_reveal'],'tail_retirement_and_stem_leaf_reveal')
  self.assertEqual(cases['H2']['negative_space_export'],'true_alpha_with_multibackground_qa')
  for key in ['e','H1','M','Q','G','H2']:
   self.assertEqual(cases[key]['source_key'],5)
   self.assertEqual(cases[key]['system'],4)
 def test_combined_library_media_and_legacy_paths(self):
  root=S/'assets/reference-library-v7'
  m=json.loads((root/'manifest.json').read_text(encoding='utf-8'))
  self.assertEqual(len(m['cases']),32);self.assertEqual(len(m['originals']),7)
  for c in m['cases']:
   for field in ['file','poster','contact']:self.assertTrue((root/c[field]).is_file())
  for o in m['originals']:self.assertTrue((root/o['path']).is_file())
  self.assertTrue(all(c['file'].startswith('../reference-library-v4/') for c in m['cases'][:14]))
  t=(S/'references/ideation-playbook.md').read_text(encoding='utf-8')
  self.assertIn('H1 / H2',t);self.assertIn('12.',t)
  self.assertIn('15.',t);self.assertIn('L1 / L2',t)
 def test_symmetry_cases_scope_and_pts_preserved(self):
  study=json.loads((S/'references/measured-study-v7.json').read_text(encoding='utf-8'))
  by={c['id']:c for c in study['cases']}
  for key in ['P','B','L1','C','J','L2']:
   c=by[key];self.assertEqual(c['source_key'],6);self.assertEqual(c['mechanism_type'],9)
   self.assertTrue((S/c['pivot_fit_evidence']).is_file())
   self.assertTrue(c['native_clip_pts_verified'])
  self.assertEqual(by['B']['transform_model'],'mirror_y')
  self.assertEqual(by['J']['transform_model'],'mirror_y')
  self.assertEqual(by['P']['clone_module_policy'],'prepared_core_plus_parent_tail')
  self.assertEqual(by['B']['stem_policy'],'shared_union_owner')
  self.assertEqual(by['J']['stem_policy'],'separated_gap_clone_on_left')
  self.assertGreater(by['C']['pre_rotation_fit_degrees'],30)
 def test_radial_generation_and_measurement_scope(self):
  study=json.loads((S/'references/measured-study-v7.json').read_text(encoding='utf-8'))
  by={c['id']:c for c in study['cases']}
  self.assertEqual(by['A']['clone_schedule'],'binary_doubling')
  self.assertEqual(by['A']['radial_degree'],8)
  for key,k in [('S',4),('X',3),('P2',4),('B2',4),('W',4)]:
   self.assertEqual(by[key]['clone_schedule'],'chained_sequential')
   self.assertEqual(by[key]['radial_degree'],k)
  for key in ['S','X','P2','A','B2','W']:
   self.assertEqual(by[key]['source_key'],7);self.assertEqual(by[key]['system'],6)
   self.assertTrue((S/by[key]['radial_measurement_evidence']).is_file())
  for key in ['X','B2','W']:self.assertEqual(by[key]['module_transition'],'source_retirement_and_draw_reveal')


 def test_workflow_section0_atlas_and_original_playbook_are_present(self):
  play=(S/'references/ideation-playbook.md').read_text(encoding='utf-8')
  self.assertIn('## 0. Quy trình thực thi 4 bước',play)
  self.assertIn('(motion-knowledge-atlas.md)',play)
  self.assertIn('<!-- END_WORKFLOW_V8 -->',play)
  rest=play.split('<!-- END_WORKFLOW_V8 -->',1)[-1].lstrip('\n')
  self.assertEqual(hashlib.sha256(rest.encode()).hexdigest(),'a1a61230e18c75185d4695854916aeb0623fa24b03ce3ede2608f1ffd64ac88d')
  atlas=S/'references/motion-knowledge-atlas.md';self.assertTrue(atlas.is_file())
  if atlas.is_file():
   text=atlas.read_text(encoding='utf-8')
   for part in ['## 1. Tám họ logo','## 2. Sáu ngành hàng','## 3. Mười lỗi','## 4. Bốn nguyên tắc','## 5. Sáu cách']:self.assertIn(part,text)
  skill=(S/'SKILL.md').read_text(encoding='utf-8')
  self.assertIn('(references/motion-knowledge-atlas.md)',skill)
  self.assertIn('ideation-playbook.md#0-',skill)
 def test_existing_73_are_preserved_for_workflow_upgrade(self):
  a=json.loads((S/'references/formulas.json').read_text(encoding='utf-8'))
  self.assertGreaterEqual(len(a['formulas']),73)
  b=json.dumps(a['formulas'][:73],ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
  self.assertEqual(hashlib.sha256(b).hexdigest(),'6003604c264c25911ad30d985a74f7adbdd07652cfcf025095e3aa578bf495b0')

if __name__=='__main__':unittest.main()
