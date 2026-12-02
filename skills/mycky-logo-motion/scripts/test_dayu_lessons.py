"""Local DAYU lesson/media and provenance integration tests."""
import hashlib,json,unittest,tempfile,subprocess,shutil,re
from pathlib import Path
import logo_lab as lab

class DayuLessonTests(unittest.TestCase):
    root=Path(__file__).resolve().parents[1]
    def read(self,name):
        path=self.root/name
        self.assertTrue(path.is_file(),str(path))
        return json.loads(path.read_text(encoding='utf-8-sig'))
    def test_six_local_clips_and_hashes_are_real(self):
        manifest=self.read('assets/lessons/dayu_6_secrets/manifest.json')
        self.assertEqual(len(manifest['lessons']),6)
        for entry in manifest['lessons']:
            with self.subTest(lesson=entry['lesson_id']):
                p=self.root/entry['clip_file'];self.assertTrue(p.is_file())
                self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(),entry['sha256'])
                cap=lab.open_video_capture(p);count=0
                while True:
                    ok,frame=cap.read()
                    if not ok:break
                    count+=1;self.assertEqual(frame.shape[:2],(960,720))
                cap.release();self.assertEqual(count,entry['frames']);self.assertGreater(count,0)
    def test_lesson_routes_time_windows_and_evidence_resolve(self):
        ledger=self.read('references/reference-video-ledger.json')
        lessons=[v for v in ledger['videos'] if v.get('lesson_group')=='dayu_6_secrets']
        self.assertEqual({v['lesson_id'] for v in lessons},{f'L{i:02}' for i in range(1,7)})
        for v in lessons:
            self.assertTrue((self.root/v['clip_file']).is_file());self.assertTrue((self.root/v['evidence_strip']).is_file())
            a,b=v['watch_window_sec'];self.assertGreaterEqual(a,0);self.assertLess(a,b);self.assertLessEqual(b,v['duration_s'])
            self.assertTrue(v['not_mycky1508_channel']);self.assertEqual(v['engineering_status'],'not_client_validated')
    def test_source_and_observations_preserve_honest_provenance(self):
        study=self.read('references/video-study-v22.json');sid='dayu_kuaishou_6_secrets_2026_12_02'
        sources=[s for s in study['sources'] if s['id']==sid];self.assertEqual(len(sources),1)
        source=sources[0];self.assertEqual(source['author'],'大鱼品牌设计');self.assertTrue(source['not_mycky1508_channel']);self.assertIsNone(source.get('url'))
        obs=[o for o in study['observations'] if o['source']==sid]
        self.assertEqual({o['id'] for o in obs},{f'O{i}' for i in range(29,35)})
        for o in obs:
            for field in ['timecode','glyphs','brand','industry','formula_ids','recipe_ids','observed','invariants','failure_traps','engineering_inference','uncertainty']:
                self.assertIn(field,o);self.assertTrue(o[field] or field=='recipe_ids',field)
            self.assertEqual(o['engineering_status'],'not_client_validated')
    def test_graph_has_valid_edges_counts_and_unvalidated_recipes(self):
        g=self.read('references/dayu-6-secrets-graph.json');ids={n['id'] for n in g['nodes']}
        self.assertEqual(len(ids),g['meta']['nodes_count']);self.assertEqual(len(g['edges']),g['meta']['edges_count'])
        for e in g['edges']:self.assertIn(e['source'],ids);self.assertIn(e['target'],ids)
        for n in g['nodes']:
            if n['id'] in ['V20','V21']:self.assertEqual(n['engineering_status'],'not_client_validated')
    def test_full_source_hash_and_native_frame_count(self):
        manifest=self.read('assets/lessons/dayu_6_secrets/manifest.json');p=self.root/manifest['source_file']
        self.assertTrue(p.is_file());self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(),manifest['source_sha256'])
        info=lab.probe(p);self.assertEqual(info['declared_frames'],1428);self.assertEqual((info['width'],info['height']),(720,1556))
        cap=lab.open_video_capture(p);count=0
        while cap.read()[0]:count+=1
        cap.release();self.assertEqual(count,1428)
    def test_reference_media_are_ignored_but_metadata_remains_publishable(self):
        manifest=self.read('assets/lessons/dayu_6_secrets/manifest.json')
        ignored=[manifest['source_file']]
        for v in manifest['lessons']:ignored.extend([v['clip_file'],v['evidence_strip'],v['dense_evidence_strip']])
        ignored.append('assets/lessons/dayu_6_secrets/evidence/00_ALL_6_SECRETS_6FPS_OVERVIEW.jpg')
        with tempfile.TemporaryDirectory(prefix='dayu-ignore-',dir=lab.CONFIG.get('scratch_root')) as directory:
            subprocess.run(['git','init','-q',directory],check=True,capture_output=True)
            shutil.copy2(self.root/'.gitignore',Path(directory)/'.gitignore')
            # NUL records avoid Windows text-mode CRLF becoming literal filename bytes.
            result=subprocess.run(['git','-C',directory,'check-ignore','--no-index','-z','--stdin'],input=('\0'.join(ignored)+'\0').encode('utf-8'),capture_output=True)
            self.assertEqual(result.returncode,0,result.stderr);self.assertEqual(set(result.stdout.decode('utf-8').rstrip('\0').split('\0')),set(ignored))
            metadata=subprocess.run(['git','-C',directory,'check-ignore','--no-index','references/dayu-6-secrets-graph.json','assets/lessons/dayu_6_secrets/manifest.json'],capture_output=True)
            self.assertEqual(metadata.returncode,1)
    def test_dayu_primary_local_document_links_resolve(self):
        for name in ['video-recipe-lab.html','dayu-6-secrets-study.md','dayu-6-secrets-graph-report.md']:
            p=self.root/'references'/name;text=p.read_text(encoding='utf-8')
            links=re.findall(r'(?:href|src)="([^"]+)"',text)+re.findall(r'\]\(([^)]+)\)',text)
            for link in links:
                link=link.split('#')[0]
                if link and not re.match(r'^[a-z]+:',link):self.assertTrue((p.parent/link).is_file(),str(p.parent/link))
