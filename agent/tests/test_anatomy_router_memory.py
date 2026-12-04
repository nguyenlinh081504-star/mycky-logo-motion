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


if __name__ == '__main__': unittest.main()
