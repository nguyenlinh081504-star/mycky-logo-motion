import hashlib,json,unittest
from pathlib import Path

S=Path(__file__).resolve().parents[1]
BASE='2ceee4b9056fd270963dcde45d25d8642a0165856f100904b845381ac11fed86'
class StudyCatalogTests(unittest.TestCase):
 def test_existing_42_are_preserved(self):
  a=json.loads((S/'references/formulas.json').read_text(encoding='utf-8'))
  b=json.dumps(a['formulas'][:42],ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
  self.assertEqual(hashlib.sha256(b).hexdigest(),BASE)
 def test_all_13_cases_have_real_evidence_and_reusable_formula(self):
  a=json.loads((S/'references/formulas.json').read_text(encoding='utf-8'))
  study=json.loads((S/'references/measured-study-v4.json').read_text(encoding='utf-8'))
  self.assertEqual(a['count'],55);self.assertEqual(len(a['formulas']),55)
  cases=study['cases'];self.assertEqual(len(cases),13)
  self.assertEqual({x['mechanism_type'] for x in cases},{1,2,3,4,5})
  self.assertEqual(len({x['id'] for x in cases}),13)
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
  a=json.loads((S/'references/measured-study-v4.json').read_text(encoding='utf-8'))
  self.assertFalse(a['policy']['mandatory_placement_hold_for_every_logo'])
  self.assertEqual(a['policy']['minimum_alternative_mechanisms_when_feasible'],3)
  self.assertTrue(a['policy']['target_geometry_decides'])
  self.assertTrue((S/'references/ideation-playbook.md').is_file())
  for c in a['cases']:
   self.assertNotIn('C:/',json.dumps(c));self.assertNotIn('D:/',json.dumps(c))

if __name__=='__main__':unittest.main()
