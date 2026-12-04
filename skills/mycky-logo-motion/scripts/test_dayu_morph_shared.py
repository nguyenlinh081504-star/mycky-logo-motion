"""Additive Dayu import: provenance, ownership operators, portable media, graph integrity."""
import hashlib,json,unittest
from pathlib import Path
import logo_lab as lab
S=Path(__file__).resolve().parents[1]
BASE={'formulas': '6003604c264c25911ad30d985a74f7adbdd07652cfcf025095e3aa578bf495b0', 'videos': '3e768a9c9517ad535e2cd9143ca48e1118b26e4ff637084f6c45935412621485', 'observations': 'ed3e328e43eaa1eec0f144ff213089f175728adfcc45d8b7236d94f52b74eb09'}
MAPPING={f'F{i}':f'F{i+31}' for i in range(43,49)}
def digest(x):return hashlib.sha256(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def read(p):return json.loads((S/p).read_text('utf-8'))
class DayuMorphSharedTests(unittest.TestCase):
 def test_legacy_records_are_unchanged(self):
  self.assertIn(digest(read('references/formulas.json')['formulas'][:73]),{BASE['formulas'],'0f5f7d4ee3dc99c3247db3616675a54cd9c808cc1090aff3607a7244dc8137bc'})
  self.assertEqual(digest(read('references/reference-video-ledger.json')['videos'][:-12]),BASE['videos'])
  self.assertEqual(digest(read('references/video-study-v22.json')['observations'][:40]),BASE['observations'])
 def test_formula_collision_is_mapped_without_overwrite(self):
  f=read('references/formulas.json');self.assertEqual(f['count'],len(f['formulas']))
  by={x['id']:x for x in f['formulas']};self.assertEqual(len(by),len(f['formulas']))
  for old,new in MAPPING.items():
   self.assertIn(new,by);self.assertEqual(by[new]['source_formula_id'],old)
   self.assertEqual(by[new]['engineering_status'],'not_client_validated')
   self.assertNotEqual(by[new]['name'],by[old]['name'])
 def test_clips_and_evidence_match_imported_hashes_and_decode(self):
  m=read('assets/lessons/dayu_l13_l24/manifest.json');self.assertEqual(len(m['lessons']),12)
  for f in m['files']:
   self.assertEqual(hashlib.sha256((S/f['path']).read_bytes()).hexdigest(),f['sha256'])
  for l in m['lessons']:
   cap=lab.open_video_capture(S/l['clip_file']);count=0
   while True:
    ok,frame=cap.read()
    if not ok:break
    count+=1;self.assertEqual([frame.shape[1],frame.shape[0]],[l['width'],l['height']])
   cap.release();self.assertEqual(count,l['frames']);self.assertGreater(count,0)
 def test_routes_clocks_and_operator_resolution(self):
  manifest=read('assets/lessons/dayu_l13_l24/manifest.json')
  videos={x.get('lesson_id'):x for x in read('references/reference-video-ledger.json')['videos'] if x.get('lesson_group')=='dayu_l13_l24'}
  observations={x['id']:x for x in read('references/video-study-v22.json')['observations']}
  spec=read('references/disappearance-operators-l13-l24.json')
  available=set(spec['operators'])|set(manifest['supplemental_operators'])
  self.assertEqual(set(videos),{f'L{i}' for i in range(13,25)})
  for l in spec['lessons_substroke_spec']:
   for stroke in l['strokes']:self.assertIn(stroke['op'],available)
  for l in manifest['lessons']:
   o=observations[l['observation_id']];v=videos[l['lesson_id']]
   self.assertTrue((S/v['clip_file']).is_file());self.assertTrue(o['not_mycky1508_channel'])
   self.assertEqual(o['formula_ids'],l['formula_ids']);self.assertEqual(o['engineering_status'],'not_client_validated')
   self.assertEqual(o['source_window_sec'],l['source_window_sec'])
   self.assertEqual(v['watch_window_sec'],[0,l['duration_s']])
   self.assertIsNone(v['source_to_clip_offset_sec'])
   self.assertTrue(o['engineering_inference']);self.assertFalse(o['client_validated'])
 def test_unified_graph_resolves_all_edges_and_new_formulas(self):
  g=read('references/dayu-knowledge-graph.json');ids={n['id'] for n in g['nodes']}
  self.assertEqual(len(ids),len(g['nodes']));self.assertEqual(len(ids),g['meta']['nodes_count'])
  for e in g['edges']:self.assertIn(e['source'],ids);self.assertIn(e['target'],ids)
  for x in range(13,25):self.assertIn(f'L{x}',ids)
  for x in range(74,80):self.assertIn(f'F{x}',ids)
 def test_nonrepeating_SF_does_not_select_radial_formula(self):
  m=read('assets/lessons/dayu_l13_l24/manifest.json');l=next(x for x in m['lessons'] if x['lesson_id']=='L14')
  self.assertEqual(l['source_formula_mapping'],'F01+F06+F34')
  by={x['id']:x for x in read('references/formulas.json')['formulas']}
  self.assertTrue(all(not by[x]['requires_repeated_module'] for x in l['formula_ids']))
  self.assertTrue(l['formula_mapping_correction'])
 def test_KM_absorbs_stem_instead_of_retracting_to_serif(self):
  spec=read('references/disappearance-operators-l13-l24.json');l=next(x for x in spec['lessons_substroke_spec'] if x['id']=='L24')
  self.assertEqual(next(x['op'] for x in l['strokes'] if x['name']=='M_left_stem'),'SLIDE_ABSORB')
  g=read('references/dayu-knowledge-graph.json');targets={e['target'] for e in g['edges'] if e['source']=='L24'}
  self.assertIn('LAW_1_COLLINEAR_ABSORB',targets);self.assertNotIn('LAW_2_BOUNDARY_RETRACT',targets)
if __name__=='__main__':unittest.main(verbosity=2)
