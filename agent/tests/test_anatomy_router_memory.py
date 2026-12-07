"""Measured fixtures: wrong geometry/gates/append behavior must fail these tests."""
import importlib
import json
import math
import os
from pathlib import Path
import tempfile
import unittest


class AnatomyRouterMemoryTests(unittest.TestCase):
    def setUp(self):
        scratch = Path(os.environ.get('MYCKY_TEST_SCRATCH', Path(__file__).resolve().parents[3]))
        scratch.mkdir(parents=True, exist_ok=True)
        self.tmp = tempfile.TemporaryDirectory(prefix='vision-router-', dir=scratch)
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)

    def module(self, name):
        # An absent implementation is an explicit RED assertion, not a fixture error.
        self.assertIsNotNone(importlib.util.find_spec('agent.' + name), name + ' implementation required')
        return importlib.import_module('agent.' + name)

    def image(self, name, paint, mode='RGB'):
        lab = importlib.import_module('agent.common').get_lab()
        image = lab.Image.new(mode, (160, 160), (255, 255, 255, 255) if mode == 'RGBA' else 'white')
        paint(lab.ImageDraw.Draw(image))
        path = self.root / name
        image.save(path)
        return path

    def anatomy(self, **changes):
        data = {'letters': 'KD', 'width': 160, 'height': 160, 'ink_bbox': [20, 20, 110, 120],
                'connected_components': [{'id': 1, 'area': 4000, 'bbox': [20, 20, 110, 120]}],
                'dominant_angles_deg': [0, 25], 'slanted_angles_deg': [25], 'has_vertical_stem': True,
                'symmetry_proof': {'rot90_iou': .22, 'rot120_iou': .18, 'rot180_iou': .30,
                                   'flip_x_iou': .99, 'flip_y_iou': .98},
                'has_repeated_module': True, 'counters_count': 1, 'counters_areas': [240],
                'protected_halo_gaps': [], 'halo_gaps': [], 'stroke_contrast_ratio': 1.1,
                'corner_sharpness': .8, 'brand_vibe': 'modern_minimal', 'annotations': {}}
        data.update(changes)
        return data

    def test_real_sobel_tangent_angles_and_rotation_iou(self):
        vision = self.module('anatomy_vision')
        square = self.image('square.png', lambda d: d.rectangle((35, 35, 124, 124), fill='black'))
        ell = self.image('L.png', lambda d: (d.rectangle((25, 20, 43, 140), fill='black'),
                                           d.rectangle((25, 121, 120, 140), fill='black')))
        slant = self.image('slant.png', lambda d: d.line((50, 140, 106, 20), fill='black', width=13))
        a, b, c = [vision.analyze_logo(p) for p in (square, ell, slant)]
        self.assertGreaterEqual(a['symmetry_proof']['rot90_iou'], .90)
        self.assertLess(b['symmetry_proof']['rot90_iou'], .60)
        self.assertTrue(b['has_vertical_stem'])
        self.assertIn(0, b['dominant_angles_deg'])
        self.assertTrue(any(20 <= angle <= 30 for angle in c['slanted_angles_deg']), c)

    def test_unicode_transparent_alpha_counters_and_measured_halo(self):
        vision = self.module('anatomy_vision')
        lab = importlib.import_module('agent.common').get_lab()
        image = lab.Image.new('RGBA', (160, 160), (0, 0, 0, 0))
        d = lab.ImageDraw.Draw(image)
        d.rectangle((20, 20, 120, 140), fill=(20, 40, 100, 255))
        d.rectangle((40, 40, 100, 120), fill=(0, 0, 0, 0))
        path = self.root / 'biểu tượng.png'; image.save(path)
        result = vision.analyze_logo(path, self.root / 'reports', letters='B')
        self.assertEqual(result['ink_bbox'], [20, 20, 101, 121])
        self.assertEqual(result['counters_count'], 1)
        self.assertTrue((self.root / 'reports' / '01_anatomy_report.json').is_file())
        gap = self.image('gap.png', lambda d: (d.rectangle((35, 25, 70, 135), fill='black'),
                                             d.rectangle((77, 25, 110, 135), fill='black')))
        measured = vision.analyze_logo(gap)
        self.assertTrue(any(5 <= g['gap_width_px'] <= 7 for g in measured['protected_halo_gaps']))
        self.assertIn(measured['brand_vibe'], ('modern_minimal', 'luxury_serif', 'bold_crest'))
        self.assertTrue(math.isfinite(measured['stroke_contrast_ratio']))

    def test_blank_artwork_is_not_invented_geometry(self):
        vision = self.module('anatomy_vision')
        blank = self.image('blank.png', lambda d: None)
        with self.assertRaises(ValueError): vision.analyze_logo(blank)

    def test_radial_hard_gate_uses_rotations_even_when_flips_match(self):
        router = self.module('formula_router')
        result = router.route_formulas(self.anatomy(), memory_dir=self.root / 'memory')
        rejected = {r['id']: r for r in result['counterfactual_rejections']}
        for fid, metric in [('F24', 'rot120_iou'), ('F25', 'rot90_iou'), ('F40', 'rotation_iou')]:
            self.assertIn(fid, rejected)
            self.assertIn(metric, json.dumps(rejected[fid]))
            self.assertIn('0.90', json.dumps(rejected[fid]))
        self.assertEqual(len(result['candidates']), 3)
        for candidate in result['candidates']:
            self.assertGreaterEqual(candidate['score'], 0)
            self.assertLessEqual(candidate['score'], 100)
            self.assertEqual(set(candidate['scores']), {'fit', 'anatomy', 'clean', 'pacing', 'style'})
            self.assertTrue(candidate['observed_basis'])

    def test_auto_beats_keep_small_accent_between_core_and_wordmark(self):
        router = self.module('formula_router')
        parts = [{'id': 1, 'area': 4000, 'bbox': [20, 40, 100, 100]},
                 {'id': 2, 'area': 120, 'bbox': [60, 10, 12, 10]}]
        result = router.route_formulas(self.anatomy(connected_components=parts), memory_dir=self.root / 'm')
        self.assertEqual([b['beat'] for b in result['beats']], [1, 2, 3])
        self.assertEqual(result['beats'][1]['component_ids'], [2])
        annotated = router.route_formulas(self.anatomy(annotations={'coffee_bean_punch': True}), memory_dir=self.root / 'm')
        self.assertEqual([b['beat'] for b in annotated['beats']], [1, 2, 3])
        self.assertIn('negative', annotated['beats'][1]['type'].lower())

    def test_pair_specific_operators_are_proposals_with_measured_shear(self):
        router = self.module('formula_router')
        for letters, wanted in [('VM', 'RETRACT_TO_SERIF'), ('XY', 'RETRACT_TO_ZERO'),
                                ('KD', 'SLIDE_ABSORB'), ('HA', 'SHEAR_THEN_ABSORB')]:
            result = router.route_formulas(self.anatomy(letters=letters), memory_dir=self.root / 'm')
            maps = [m for c in result['candidates'] for m in c['stroke_map']]
            matching = [m for m in maps if m['operator'] == wanted]
            self.assertTrue(matching, (letters, result))
            self.assertTrue(all(m['status'] == 'proposed_requires_measured_correspondence' for m in matching))
            self.assertTrue(all(m['provenance'] for m in matching))
            if letters == 'KD':
                self.assertTrue(any(m['operator'] == 'PUNCH_HOLLOW' and m['precondition'] == 'stem_overlap_iou == 1.0' for m in maps))
            if letters == 'HA': self.assertEqual(matching[0]['parameters']['targetAngleDeg'], 25)

    def test_dayu_alias_does_not_rename_existing_f43_and_shared_stem_gate(self):
        router = self.module('formula_router')
        result = router.route_formulas(self.anatomy(letters='KD'), memory_dir=self.root / 'm')
        self.assertTrue(any('F74' in c['formula_ids'] for c in result['candidates']))
        self.assertEqual(result['source_formula_aliases']['F43'], 'F74')
        blocked = router.route_formulas(self.anatomy(has_vertical_stem=False, slanted_angles_deg=[], dominant_angles_deg=[90]), memory_dir=self.root / 'm')
        rejected = {r['id']: r for r in blocked['counterfactual_rejections']}
        self.assertIn('F43', rejected)
        self.assertIn('F74', rejected)

    def test_memory_append_success_only_and_retrieval_before_routing(self):
        memory = self.module('memory_store')
        store = memory.MemoryStore(self.root / 'memory')
        record = {'job_id': 'measured-kd', 'anatomy': self.anatomy(), 'formula_ids': ['F74'],
                  'final_iou': .995, 'repair_history': [], 'qa_passed': True, 'validation_status': 'technical_qa_passed'}
        store.record_success(record)
        store.record_success(dict(record, job_id='second'))
        lines = (self.root / 'memory' / 'job_history.jsonl').read_text(encoding='utf-8').splitlines()
        self.assertEqual(len(lines), 2)
        self.assertEqual(json.loads(lines[0])['job_id'], 'measured-kd')
        found = store.find_similar_jobs(self.anatomy(), limit=1)
        self.assertEqual(len(found), 1)
        self.assertEqual(found[0]['formula_ids'], ['F74'])
        routed = self.module('formula_router').route_formulas(self.anatomy(), memory_dir=self.root / 'memory')
        self.assertEqual(routed['memory_context']['similar_jobs'][0]['formula_ids'], ['F74'])
        self.assertEqual(routed['reasoning_order'][0], 'retrieve_memory')
        for change in ({'qa_passed': False}, {'final_iou': float('nan')},
                       {'validation_status': 'client_validated'}):
            with self.assertRaises(ValueError): store.record_success(dict(record, **change))
        self.assertEqual(len((self.root / 'memory' / 'job_history.jsonl').read_text(encoding='utf-8').splitlines()), 2)

    def test_memory_rules_are_seeded_and_pair_relevant_without_hidden_contours(self):
        store = self.module('memory_store').MemoryStore(self.root / 'memory')
        vm = {x['id'] for x in store.get_relevant_antipatterns(self.anatomy(letters='VM'))}
        xy = {x['id'] for x in store.get_relevant_antipatterns(self.anatomy(letters='XY'))}
        self.assertEqual(vm, {'AP01', 'AP02', 'AP03', 'AP04', 'AP05', 'AP06'})
        self.assertNotIn('AP02', xy)
        result = self.module('formula_router').route_formulas(self.anatomy(letters='XY'), memory_dir=self.root / 'm')
        self.assertTrue(all(m['hidden_contour_inferred'] is False for c in result['candidates'] for m in c['stroke_map']))

    def test_nonfinite_anatomy_and_oversized_memory_are_rejected(self):
        router = self.module('formula_router')
        with self.assertRaises(ValueError): router.route_formulas(self.anatomy(stroke_contrast_ratio=float('inf')), memory_dir=self.root / 'm')
        store = self.module('memory_store').MemoryStore(self.root / 'm')
        with self.assertRaises(ValueError): store.find_similar_jobs(self.anatomy(), limit=100000)

    def test_malformed_measurements_and_bounded_record_claims(self):
        router = self.module('formula_router')
        for changes in ({'width': -1}, {'dominant_angles_deg': 'vertical'},
                        {'connected_components': [{'area': -2}]}, {'annotations': []}):
            with self.assertRaises(ValueError): router.route_formulas(self.anatomy(**changes), memory_dir=self.root / 'm')
        store = self.module('memory_store').MemoryStore(self.root / 'm')
        record = {'job_id': 'invalid', 'anatomy': self.anatomy(), 'formula_ids': ['F74'],
                  'final_iou': .40, 'repair_history': [], 'qa_passed': True, 'validation_status': 'technical_qa_only'}
        with self.assertRaises(ValueError): store.record_success(record)
        with self.assertRaises(ValueError): store.record_success(dict(record, final_iou=.99, validation_status=''))

    def test_all_unselected_formulas_have_quantitative_rejection_reasons(self):
        result = self.module('formula_router').route_formulas(self.anatomy(), memory_dir=self.root / 'm')
        selected = {c['id'] for c in result['candidates']}
        rejected = {c['id']: c for c in result['counterfactual_rejections']}
        self.assertEqual(len(selected | set(rejected)), 79)
        ranked = [r for r in rejected.values() if r['metric'] == 'weighted_score']
        self.assertTrue(ranked)
        self.assertTrue(all(isinstance(r['observed'], (int, float)) for r in ranked))

    def test_success_retry_is_idempotent_and_conflicting_job_id_never_rewrites(self):
        store = self.module('memory_store').MemoryStore(self.root / 'memory')
        record = {'job_id': 'one-real-qa', 'anatomy': self.anatomy(), 'formula_ids': ['F74'],
                  'final_iou': .995, 'repair_history': [], 'qa_passed': True, 'validation_status': 'technical_qa_only'}
        first = store.record_success(record)
        path = Path(first['memory_path'])
        original = path.read_bytes()
        receipt = store.record_success(dict(record))
        self.assertEqual(path.read_bytes(), original)
        self.assertTrue(receipt.get('already_recorded'))
        with self.assertRaises(ValueError): store.record_success(dict(record, final_iou=.996))
        self.assertEqual(path.read_bytes(), original)

    def test_default_memory_uses_private_environment_root_and_preserves_tracked_seed(self):
        memory = self.module('memory_store')
        private = self.root / 'private-runtime-memory'
        previous = os.environ.get('MYCKY_AGENT_MEMORY_DIR')
        os.environ['MYCKY_AGENT_MEMORY_DIR'] = str(private)
        def restore():
            if previous is None: os.environ.pop('MYCKY_AGENT_MEMORY_DIR', None)
            else: os.environ['MYCKY_AGENT_MEMORY_DIR'] = previous
        self.addCleanup(restore)
        seed = memory.SEED_DIRECTORY / 'job_history.jsonl'
        original = seed.read_bytes()
        store = memory.MemoryStore()
        self.assertEqual(store.directory.resolve(), private.resolve())
        record = {'job_id': 'private-default', 'anatomy': self.anatomy(), 'formula_ids': ['F74'],
                  'final_iou': .995, 'repair_history': [], 'qa_passed': True, 'validation_status': 'technical_qa_only'}
        receipt = store.record_success(record)
        self.assertEqual(Path(receipt['memory_path']).parent, private.resolve())
        self.assertEqual(memory.MemoryStore().find_similar_jobs(self.anatomy())[0]['job_id'], 'private-default')
        self.assertIn('AP01', {r['id'] for r in memory.MemoryStore().get_relevant_antipatterns(self.anatomy())})
        self.assertEqual(seed.read_bytes(), original)

    def _draw_v8_framed_monogram_with_wordmark(self, name='v8_da_synthetic.png'):
        lab = importlib.import_module('agent.common').get_lab()
        image = lab.Image.new('RGBA', (600, 800), (255, 255, 255, 255))
        d = lab.ImageDraw.Draw(image)
        # Hai vòng viên nang / khung bao đôi rỗng
        d.rounded_rectangle((130, 30, 470, 510), radius=150, outline=(0, 0, 0, 255), width=6)
        d.rounded_rectangle((150, 50, 450, 490), radius=135, outline=(0, 0, 0, 255), width=4)
        # Hai chấm tròn 12h & 6h
        d.ellipse((290, 74, 310, 94), fill=(0, 0, 0, 255))
        d.ellipse((290, 446, 310, 466), fill=(0, 0, 0, 255))
        # Monogram trung tâm có thân thẳng + khoang âm + nét thanh đậm + khe halo 8px
        d.rectangle((225, 165, 257, 375), fill=(0, 0, 0, 255))
        d.arc((185, 165, 345, 375), start=-90, end=90, fill=(0, 0, 0, 255), width=24)
        d.line((265, 375, 335, 170), fill=(0, 0, 0, 255), width=8)
        d.line((335, 170, 402, 375), fill=(0, 0, 0, 255), width=24)
        d.rectangle((265, 280, 385, 287), fill=(0, 0, 0, 255))
        # Dòng 1 wordmark (5 chữ cái tách biệt)
        for idx in range(5):
            x0 = 130 + idx * 72
            d.rectangle((x0, 575, x0 + 42, 635), fill=(0, 0, 0, 255))
        # Dòng 2 wordmark (6 chữ cái nhỏ phía dưới khe trắng 35px)
        for idx in range(6):
            x0 = 145 + idx * 54
            d.rectangle((x0, 675, x0 + 28, 710), fill=(0, 0, 0, 255))
        path = self.root / name
        image.save(path)
        return path

    def _encode_raw_clip(self, frames, name='v8_clip.mkv'):
        lab = importlib.import_module('agent.common').get_lab()
        import subprocess
        h, w = frames[0].shape[:2]
        path = self.root / name
        cmd = [
            lab.executable('ffmpeg'), '-v', 'error', '-nostdin',
            '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{w}x{h}', '-r', '60', '-i', 'pipe:0',
            '-an', '-c:v', 'ffv1', '-threads', '1', str(path),
        ]
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
        for fr in frames:
            proc.stdin.write(fr.tobytes())
        proc.stdin.close()
        err = proc.stderr.read().decode('utf8', 'replace')
        proc.stderr.close()
        self.assertEqual(proc.wait(), 0, err)
        return path

    def test_partition_regions_isolates_emblem_from_rings_dots_and_wordmark(self):
        vision = self.module('anatomy_vision')
        logo = self._draw_v8_framed_monogram_with_wordmark()
        report = vision.analyze_logo(logo, letters='DA')
        regions = report['regions']
        flags = report['dna_flags']
        self.assertEqual(regions['outer_ring_count'], 2)
        self.assertEqual(len(regions['outer_frame_ids']), 2)
        self.assertTrue(flags['has_outer_frame'])
        self.assertTrue(flags['has_double_frame'])
        self.assertTrue(flags['has_wordmark'])
        self.assertTrue(flags['has_two_line_wordmark'])
        self.assertTrue(flags['has_accent_elements'])
        self.assertGreaterEqual(len(regions['accent_ids']), 2)
        wm_all = set(regions['wordmark_line1_ids']) | set(regions['wordmark_line2_ids'])
        self.assertEqual(len(regions['wordmark_line1_ids']), 5)
        self.assertEqual(len(regions['wordmark_line2_ids']), 6)
        self.assertTrue(set(regions['emblem_core_ids']).isdisjoint(wm_all))
        self.assertTrue(set(regions['emblem_core_ids']).isdisjoint(set(regions['outer_frame_ids'])))
        self.assertTrue(set(regions['emblem_core_ids']).isdisjoint(set(regions['accent_ids'])))

    def test_classify_archetype_da_interlock_halo_routes_to_arch_d(self):
        router = self.module('formula_router')
        da_anatomy = self.anatomy(
            letters='DA',
            symmetry_proof={'rot90_iou': .15, 'rot120_iou': .18, 'rot180_iou': .21, 'flip_x_iou': .30, 'flip_y_iou': .35},
            stroke_contrast_ratio=2.76,
            brand_vibe='luxury_serif',
            counters_count=1,
            protected_halo_gaps=[{'id': 'halo_1', 'bbox': [70, 50, 10, 14], 'gap_width_px': 9.8}],
            regions={
                'y_wordmark_split': 540,
                'emblem_core_ids': [4, 5],
                'emblem_core_bbox': [180, 160, 220, 220],
                'outer_frame_ids': [1, 2],
                'outer_ring_count': 2,
                'accent_ids': [3, 6],
                'wordmark_line1_ids': [7, 8, 9],
                'wordmark_line2_ids': [10, 11, 12],
            },
            dna_flags={
                'has_outer_frame': True,
                'has_double_frame': True,
                'outer_ring_count': 2,
                'has_accent_elements': True,
                'has_wordmark': True,
                'has_two_line_wordmark': True,
                'has_closed_counters': True,
                'has_protected_halo_gaps': True,
                'has_rot90_symmetry': False,
                'has_rot120_symmetry': False,
                'has_rot180_symmetry': False,
                'has_mirror_y_symmetry': False,
                'is_high_contrast_serif': True,
            },
        )
        routed = router.route_formulas(da_anatomy, memory_dir=self.root / 'mem_da', letters='DA')
        arch = routed['selected_archetype']
        self.assertEqual(arch['id'], 'ARCH_D_INTERLOCK_SWASH_HALO')
        self.assertEqual(arch['precision_ref_section'], 'H')
        phases = [item['phase'] for item in routed['phase_blueprint']]
        self.assertIn('P5A_PULL_STEM_UP_100PCT', phases)
        self.assertIn('P5B_SWASH_DRAW_ON_1PX', phases)
        self.assertLess(phases.index('P5A_PULL_STEM_UP_100PCT'), phases.index('P5B_SWASH_DRAW_ON_1PX'))
        self.assertIn('P6_RING_DRAW_CW_12H', phases)
        self.assertIn('P6B_ACCENT_BLOOM', phases)
        self.assertIn('P8_WORDMARK_FADE_LIFT', phases)
        self.assertIn('AP07', routed['hard_vetoes'])

    def test_classify_archetype_symmetry_priority(self):
        router = self.module('formula_router')
        arch_b = router.classify_archetype(
            self.anatomy(symmetry_proof={'rot90_iou': .95, 'rot120_iou': .20, 'rot180_iou': .94, 'flip_x_iou': .92, 'flip_y_iou': .92}),
            'S',
        )
        self.assertEqual(arch_b['id'], 'ARCH_B_RADIAL_CLONE')
        arch_a = router.classify_archetype(
            self.anatomy(symmetry_proof={'rot90_iou': .20, 'rot120_iou': .15, 'rot180_iou': .30, 'flip_x_iou': .92, 'flip_y_iou': .25}),
            'BB',
        )
        self.assertEqual(arch_a['id'], 'ARCH_A_FLIP_Y_SYMMETRIC')
        arch_c = router.classify_archetype(
            self.anatomy(symmetry_proof={'rot90_iou': .20, 'rot120_iou': .15, 'rot180_iou': .94, 'flip_x_iou': .25, 'flip_y_iou': .25}),
            'GX',
        )
        self.assertEqual(arch_c['id'], 'ARCH_C_ROT180_TWIN')

    def test_antipatterns_ap07_to_ap12_valid_jsonl(self):
        memory = self.module('memory_store')
        ap_path = memory.SEED_DIRECTORY / 'anti_patterns.jsonl'
        self.assertTrue(ap_path.is_file())
        records = [json.loads(line) for line in ap_path.read_text(encoding='utf-8').splitlines() if line.strip()]
        by_id = {r['id']: r for r in records}
        expected_ids = {f'AP{i:02d}' for i in range(1, 13)}
        self.assertTrue(expected_ids.issubset(set(by_id.keys())))
        self.assertIn('sdf_on_closed_counters', by_id['AP07']['forbidden'])
        for rec in records:
            memory.validate_finite(rec)

    def test_self_critique_detects_tv_range_white_and_unequal_letters(self):
        lab = importlib.import_module('agent.common').get_lab()
        np = lab.np
        critique = self.module('self_critique')
        repair = self.module('repair_planner')
        frames = []
        # f000 trống nhưng nền bị clip TV-range 253
        f0 = np.full((260, 380, 3), 253, np.uint8)
        frames.append(f0)
        # Pha trượt nhanh vào trong 5 frame
        for step in range(1, 6):
            fr = np.full((260, 380, 3), 253, np.uint8)
            off = (5 - step) * 14
            fr[70:190, max(0, 70 - off):max(0, 125 - off)] = 0      # Chữ 1 cao 120px (55x120 = 6600px)
            fr[100:190, min(380, 210 + off):min(380, 265 + off)] = 0  # Chữ 2 cao 90px (lệch 30px!)
            frames.append(fr)
        # Read-hold 6 frame tĩnh (velocity = 0 < 0.25) với 2 chữ lệch chiều cao 30px
        for _ in range(6):
            fr = np.full((260, 380, 3), 253, np.uint8)
            fr[70:190, 70:125] = 0
            fr[100:190, 210:265] = 0
            frames.append(fr)
        # Pha morph chuyển động 55 frame để vượt ngưỡng morph_duration >= 0.85s
        for step in range(55):
            fr = np.full((260, 380, 3), 253, np.uint8)
            shift = int(round(step * 1.2))
            fr[70:190, 70 + shift:125 + shift] = 0
            fr[100:190, 210 - shift:265 - shift] = 0
            frames.append(fr)
        clip = self._encode_raw_clip(frames, 'tv_unequal.mkv')
        qa = critique.analyze_video(clip, out_dir=self.root / 'qa_v8')
        codes = {f['code'] for f in qa['failures']}
        self.assertIn('TV_RANGE_WHITE_CLIP', codes)
        self.assertIn('UNEQUAL_OPENING_LETTERS', codes)
        self.assertTrue((self.root / 'qa_v8' / 'mid_morph_10f.png').is_file())
        plan = repair.plan_repairs(qa)
        by_code = {a['code']: a for a in plan['actions']}
        self.assertEqual(by_code['TV_RANGE_WHITE_CLIP']['prescription'], 'reencode-full-range-bt709')
        self.assertEqual(by_code['UNEQUAL_OPENING_LETTERS']['prescription'], 'lock-equal-opening-font')
        ghost_plan = repair.plan_repairs({
            'failures': [{'code': 'GHOSTING_DETECTED'}],
            'metrics': {'counter_stability': {'samples': [{'counters': 1}]}},
        })
        self.assertEqual(ghost_plan['actions'][0]['parameters']['render_mode'], 'native_vector_only')

    def test_orchestrator_refs_injects_router_matrix_and_archetype_summary(self):
        orch = self.module('orchestrator')
        logo = self._draw_v8_framed_monogram_with_wordmark('orch_v8.png')
        init_res = orch.init_job(logo=logo, out=self.root / 'job_v8', mode='ideation', letters='DA', memory_dir=self.root / 'mem_orch')
        summary = orch.run_job(init_res['job_state'])
        self.assertEqual(summary['status'], 'AWAITING_USER_SELECTION')
        self.assertIsNotNone(summary.get('archetype_route'))
        self.assertIn('archetype_id', summary['archetype_route'])
        self.assertTrue(any('ROUTER_MATRIX.md' in p for p in summary['references_to_read']), summary['references_to_read'])

    def test_self_improvement_multicolor_and_dark_bg_ink_segmentation(self):
        vision = self.module('anatomy_vision')
        lab = importlib.import_module('agent.common').get_lab()
        # Mực vàng sáng (gray > 210 >= 200) trên nền trắng #FFFFFF
        gold = lab.Image.new('RGB', (180, 180), (255, 255, 255))
        d1 = lab.ImageDraw.Draw(gold)
        d1.rectangle((40, 30, 140, 150), fill=(250, 215, 25))
        gold_path = self.root / 'gold_on_white.png'
        gold.save(gold_path)
        rep_gold = vision.analyze_logo(gold_path, letters='D')
        self.assertEqual(rep_gold['ink_method'], 'color_bg_distance>45')
        self.assertGreater(rep_gold['ink_area'], 8000)
        # Mực sáng trên nền tối luxury
        dark = lab.Image.new('RGB', (180, 180), (18, 20, 24))
        d2 = lab.ImageDraw.Draw(dark)
        d2.rectangle((45, 35, 135, 145), fill=(235, 210, 150))
        dark_path = self.root / 'gold_on_dark.png'
        dark.save(dark_path)
        rep_dark = vision.analyze_logo(dark_path, letters='D')
        self.assertEqual(rep_dark['ink_method'], 'light_on_dark_bg_contrast')
        self.assertGreater(rep_dark['ink_area'], 7000)

    def test_self_improvement_memory_similarity_uses_emblem_core_and_penalizes_failed_repairs(self):
        memory = self.module('memory_store')
        store = memory.MemoryStore(self.root / 'mem_sim')
        base_anat = self.anatomy(
            letters='DA',
            regions={'emblem_core_ids': [1, 2], 'emblem_core_bbox': [40, 40, 80, 80]},
            ink_bbox=[10, 40, 500, 400],
        )
        store.record_success({
            'job_id': 'noisy_repaired',
            'anatomy': base_anat,
            'formula_ids': ['F10'],
            'final_iou': .992,
            'repair_history': [{'code': 'GHOSTING_DETECTED', 'status': 'failed', 'round': 1},
                               {'code': 'GHOSTING_DETECTED', 'status': 'failed', 'round': 2}],
            'qa_passed': True,
            'validation_status': 'technical_qa_only',
        })
        store.record_success({
            'job_id': 'clean_first_pass',
            'anatomy': dict(base_anat, ink_bbox=[0, 0, 1200, 900]),
            'formula_ids': ['F19'],
            'final_iou': .996,
            'repair_history': [],
            'qa_passed': True,
            'validation_status': 'technical_qa_only',
        })
        ranked = store.find_similar_jobs(base_anat, limit=2)
        self.assertEqual(ranked[0]['job_id'], 'clean_first_pass')
        self.assertGreater(ranked[0]['similarity'], ranked[1]['similarity'])

    def test_self_improvement_stage2_geometry_detects_stroke_split_4k_junctions(self):
        orch = self.module('orchestrator')
        logo = self._draw_v8_framed_monogram_with_wordmark('split_bridge.png')
        init_res = orch.init_job(logo=logo, out=self.root / 'job_split', mode='ideation', letters='DA', memory_dir=self.root / 'mem_split')
        orch.run_job(init_res['job_state'])
        state = json.loads(Path(init_res['job_state']).read_text(encoding='utf-8'))
        geom = json.loads(Path(state['artifacts']['geometry']).read_text(encoding='utf-8'))
        self.assertIn('stroke_split_4k', geom)
        self.assertTrue(geom['stroke_split_4k']['required'])
        self.assertTrue(Path(geom['emblem_core_mask']).is_file())

    def test_self_improvement_stem_bowl_white_seam_sensor_and_auto_full_range_repair(self):
        lab = importlib.import_module('agent.common').get_lab()
        np = lab.np
        critique = self.module('self_critique')
        repair = self.module('repair_planner')
        frames = [np.full((220, 320, 3), 255, np.uint8)]
        for i in range(60):
            fr = np.full((220, 320, 3), 255, np.uint8)
            x = 30 + i * 2
            if 18 <= i <= 42:
                # Giả lập lỗi tách vạch trắng dọc 2px giữa stem (24x110=2640px) và bowl (44x110=4840px)
                fr[55:165, x:x + 24] = 0
                fr[55:165, x + 26:x + 70] = 0
            else:
                fr[55:165, x:x + 70] = 0
            frames.append(fr)
        seam_clip = self._encode_raw_clip(frames, 'seam_clip.mkv')
        qa = critique.analyze_video(seam_clip)
        codes = {f['code'] for f in qa['failures']}
        self.assertIn('STEM_BOWL_WHITE_SEAM', codes)
        plan = repair.plan_repairs(qa)
        by_code = {a['code']: a for a in plan['actions']}
        self.assertEqual(by_code['STEM_BOWL_WHITE_SEAM']['prescription'], 'increase-polar-overlap')
        self.assertEqual(by_code['STEM_BOWL_WHITE_SEAM']['parameters']['min_overlap_px'], 18)
        # Kiểm thử thực thi tự động reencode-full-range-bt709 nâng nền 253 -> >=254
        tv_frames = []
        for i in range(58):
            fr = np.full((220, 320, 3), 253, np.uint8)
            fr[60:150, 30 + i * 2:100 + i * 2] = 0
            tv_frames.append(fr)
        tv_clip = self._encode_raw_clip(tv_frames, 'tv_auto.mkv')
        tv_qa = critique.analyze_video(tv_clip, require_blank=False)
        tv_action = next(a for a in repair.plan_repairs(tv_qa)['actions'] if a['code'] == 'TV_RANGE_WHITE_CLIP')
        exec_res = repair.execute_repair(tv_clip, tv_action, self.root / 'tv_repaired', qa_context=tv_qa)
        self.assertEqual(exec_res['status'], 'PASS', exec_res)
        self.assertGreaterEqual(exec_res['report']['v8_metrics']['tv_range_white_check']['min_white_ratio'], 0.999)

    def test_cli_module_entrypoints_anatomy_vision_and_formula_router(self):
        import subprocess, sys
        logo = self._draw_v8_framed_monogram_with_wordmark('cli_v8.png')
        out_dir = self.root / 'cli_work'
        repo_root = Path(__file__).resolve().parents[2]
        env = dict(os.environ)
        env['PYTHONPATH'] = str(repo_root) + (os.pathsep + env['PYTHONPATH'] if env.get('PYTHONPATH') else '')
        r1 = subprocess.run(
            [sys.executable, '-m', 'agent.anatomy_vision', str(logo), '--letters', 'DA', '--out-dir', str(out_dir)],
            cwd=str(repo_root), env=env, capture_output=True, text=True,
        )
        self.assertEqual(r1.returncode, 0, r1.stderr)
        anat_json = json.loads(r1.stdout)
        self.assertEqual(anat_json['regions']['outer_ring_count'], 2)
        self.assertTrue((out_dir / '01_anatomy_report.json').is_file())
        r2 = subprocess.run(
            [sys.executable, '-m', 'agent.formula_router', str(out_dir / '01_anatomy_report.json'),
             '--letters', 'DA', '--out-dir', str(out_dir), '--memory-dir', str(self.root / 'cli_mem')],
            cwd=str(repo_root), env=env, capture_output=True, text=True,
        )
        self.assertEqual(r2.returncode, 0, r2.stderr)
        contract_json = json.loads(r2.stdout)
        self.assertIn('selected_archetype', contract_json)
        self.assertTrue((out_dir / '03_motion_contract.json').is_file())


if __name__ == '__main__': unittest.main()
