"""Swash lesson media, full anatomy import and provenance integration."""
import hashlib,json,unittest,collections,tempfile,subprocess,shutil
from pathlib import Path
import logo_lab as lab

class DayuSwashTests(unittest.TestCase):
    root=Path(__file__).resolve().parents[1]
    def read(self,name):
        p=self.root/name;self.assertTrue(p.is_file(),str(p));return json.loads(p.read_text(encoding='utf-8-sig'))
    def test_six_swatch_clips_and_six_deep_strips(self):
        manifest=self.read('assets/lessons/dayu_swash_L07_L12/manifest.json');self.assertEqual(len(manifest['lessons']),6)
        for v in manifest['lessons']:
            self.assertEqual(hashlib.sha256((self.root/v['clip_file']).read_bytes()).hexdigest(),v['sha256'])
            self.assertTrue((self.root/v['morph_deep_strip']).is_file())
            self.assertEqual(hashlib.sha256((self.root/v['morph_deep_strip']).read_bytes()).hexdigest(),v['morph_deep_sha256'])
            cap=lab.open_video_capture(self.root/v['clip_file']);count=0
            while True:
                ok,frame=cap.read()
                if not ok:break
                count+=1;self.assertEqual(frame.shape[:2],(960,720))
            cap.release();self.assertEqual(count,v['frames'])
    def test_all_supplied_anatomy_table_rows_are_in_visual_playbook(self):
        manifest=self.read('assets/lessons/dayu_swash_L07_L12/manifest.json');source=self.root/manifest['anatomy_source_file']
        self.assertEqual(hashlib.sha256(source.read_bytes()).hexdigest(),manifest['anatomy_sha256'])
        # Escaped Markdown pipes preserve the literal inline formula in a table cell.
        rows=collections.Counter(x.replace('\\|','|') for x in source.read_text(encoding='utf-8-sig').splitlines() if x.startswith('|'))
        target=collections.Counter(x.replace('\\|','|') for x in (self.root/'references/visual-playbook.md').read_text(encoding='utf-8').splitlines() if x.startswith('|'))
        self.assertGreater(len(rows),20)
        for row,n in rows.items():self.assertGreaterEqual(target[row],n,row)
    def test_observations_cuts_and_unvalidated_reconstruction_are_explicit(self):
        d=self.read('references/video-study-v22.json');obs=[o for o in d['observations'] if o['id'] in [f'O{i}' for i in range(35,41)]];self.assertEqual(len(obs),6)
        for o in obs:
            self.assertEqual(o['engineering_status'],'not_client_validated');self.assertTrue(o['engineering_inference']);self.assertEqual(o['recipe_ids'],['V22'])
            if o['id'] in ['O37','O39']:
                self.assertEqual(o['continuity'],'cut');self.assertNotEqual(o['claim'],'continuous_morph');self.assertEqual(o['reconstruction_requirement'],'continuous_native_vector_60fps');self.assertTrue(o['source_transition_windows'])
    def test_swatch_ledger_routes_and_graph_resolve(self):
        d=self.read('references/reference-video-ledger.json');v=[x for x in d['videos'] if x.get('lesson_group')=='dayu_swash_L07_L12'];self.assertEqual({x['lesson_id'] for x in v},{f'L{i:02}' for i in range(7,13)})
        for x in v:
            self.assertTrue((self.root/x['clip_file']).is_file());self.assertTrue((self.root/x['morph_deep_strip']).is_file());a,b=x['watch_window_sec'];self.assertTrue(0<=a<b<=x['duration_s']);self.assertTrue(x['not_mycky1508_channel'])
        g=self.read('references/dayu-swash-L07-L12-graph.json');ids={n['id'] for n in g['nodes']};self.assertEqual(len(ids),g['meta']['nodes_count']);self.assertEqual(len(g['edges']),g['meta']['edges_count'])
        for e in g['edges']:self.assertIn(e['source'],ids);self.assertIn(e['target'],ids)
    def test_all_new_reference_media_are_gitignored(self):
        manifest=self.read('assets/lessons/dayu_swash_L07_L12/manifest.json');files=[manifest['source_file']]
        for x in manifest['lessons']:files.extend([x['clip_file'],x['evidence_strip'],x['morph_deep_strip'],x['dense_evidence_strip']])
        with tempfile.TemporaryDirectory(prefix='swash-ignore-',dir=lab.CONFIG.get('scratch_root')) as temp:
            subprocess.run(['git','init','-q',temp],check=True,capture_output=True);shutil.copy2(self.root/'.gitignore',Path(temp)/'.gitignore')
            result=subprocess.run(['git','-C',temp,'check-ignore','--no-index','-z','--stdin'],input=('\0'.join(files)+'\0').encode('utf-8'),capture_output=True)
            self.assertEqual(result.returncode,0);self.assertEqual(set(result.stdout.decode().rstrip('\0').split('\0')),set(files))
