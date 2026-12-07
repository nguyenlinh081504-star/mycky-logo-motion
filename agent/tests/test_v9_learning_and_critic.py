"""Comprehensive V9 unit & integration tests: Self-Learning Taste, Conditional Reflections, VLM Critic Gate, and 4 Anti-Amnesia Locks."""
from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest
from unittest import mock

from PIL import Image, ImageDraw

from agent import (
    anatomy_vision,
    feedback_loop,
    formula_router,
    orchestrator,
    preflight,
    repair_planner,
    vlm_critic,
)
from agent.common import get_lab, load_json, write_json
from agent.memory_store import MemoryStore

LAB = get_lab()
np, cv2 = LAB.np, LAB.cv2
SCRATCH = Path(os.environ.get('MYCKY_TEST_SCRATCH') or LAB.CONFIG.get('scratch_root') or Path.cwd())


class V9LearningAndCriticTests(unittest.TestCase):
    def setUp(self):
        SCRATCH.mkdir(parents=True, exist_ok=True)
        self.temp = TemporaryDirectory(prefix='agent-v9-', dir=SCRATCH)
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.mem_dir = self.root / 'memory'
        self.mem_dir.mkdir(parents=True, exist_ok=True)

    def _make_interlock_halo_logo(self, name='da_halo.png') -> Path:
        """Tạo logo monogram serif có khoang âm + khe halo cắt âm + khung bao + wordmark (ARCH_D)."""
        canvas = Image.new('RGB', (720, 960), (255, 255, 255))
        d = ImageDraw.Draw(canvas)
        # Khung viên nang bao ngoài
        d.rounded_rectangle((110, 90, 610, 630), radius=210, outline=(0, 0, 0), width=10)
        # Trụ dọc dày + bụng cong tạo khoang âm kín (D-like)
        d.rectangle((235, 210, 285, 510), fill=(0, 0, 0))
        d.arc((195, 210, 445, 510), start=-90, end=90, fill=(0, 0, 0), width=36)
        # Chân chéo A-like với khe cắt âm halo hẹp 8px sát bụng D
        d.polygon([(395, 210), (430, 210), (505, 510), (465, 510)], fill=(0, 0, 0))
        d.polygon([(395, 210), (412, 210), (345, 510), (325, 510)], fill=(0, 0, 0))
        # Dải swash mỏng cắt ngang kèm khe âm halo 7px ở trụ dọc
        d.rectangle((230, 352, 290, 376), fill=(255, 255, 255))
        d.rectangle((190, 360, 525, 368), fill=(0, 0, 0))
        # Wordmark tách biệt phía dưới
        d.rectangle((190, 725, 530, 755), fill=(0, 0, 0))
        d.rectangle((250, 785, 470, 802), fill=(0, 0, 0))
        out = self.root / name
        canvas.save(out)
        return out

    def _make_monoline_logo(self, name='mono.png') -> Path:
        """Tạo logo đơn nét không khoang âm, không khung bao, không khe hẹp V (ARCH_G)."""
        canvas = Image.new('RGB', (320, 320), (255, 255, 255))
        d = ImageDraw.Draw(canvas)
        d.arc((60, 60, 260, 260), start=35, end=285, fill=(0, 0, 0), width=14)
        out = self.root / name
        canvas.save(out)
        return out

    def _make_clean_movie(self, name='cand.mkv', frames=96) -> tuple[Path, Path]:
        """Tạo clip FFV1 60fps sạch (f000 trắng 100%, nền trắng 255, khớp target ở frame cuối)."""
        video_path = self.root / name
        w, h = 320, 240
        cmd = [
            LAB.executable('ffmpeg'), '-v', 'error', '-nostdin',
            '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{w}x{h}', '-r', '60', '-i', 'pipe:0',
            '-an', '-vf', 'scale=flags=accurate_rnd+full_chroma_int',
            '-c:v', 'ffv1', '-pix_fmt', 'bgr0', '-threads', '1', str(video_path),
        ]
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
        last = None
        for i in range(frames):
            fr = np.full((h, w, 3), 255, np.uint8)
            if i > 0:
                u = min(1.0, max(0.0, i / 54.0))
                x = int(round(-60 + 190 * u))
                if x + 60 > 0:
                    fr[70:170, max(0, x):min(w, x + 60)] = 0
            last = fr.copy()
            proc.stdin.write(fr.tobytes())
        proc.stdin.close()
        err = proc.stderr.read()
        proc.stderr.close()
        self.assertEqual(proc.wait(), 0, err.decode('utf8', 'replace'))
        target = self.root / (Path(name).stem + '_target.png')
        Image.fromarray(last).save(target)
        return video_path, target

    # 1. Mandatory Test 1
    def test_feedback_approve_updates_taste_profile_and_golden_history(self):
        logo = self._make_interlock_halo_logo()
        anat = anatomy_vision.analyze_logo(logo, letters='DA')
        arch = formula_router.classify_archetype(anat)['id']

        res = feedback_loop.record(
            verdict='approve',
            channel='@mycky1508',
            memory_dir=self.mem_dir,
            anatomy=anat,
            archetype_id=arch,
            duration_s=4.45,
            formula_ids=['F10', 'F19'],
            notes='Nhịp 4.45s rất sang, dải lụa mượt',
        )
        self.assertEqual(res['status'], 'APPROVED_RECORDED')

        store = MemoryStore(self.mem_dir)
        taste = store.get_channel_taste('@mycky1508', arch)
        other_channel_taste = store.get_channel_taste('@linhthietkelogo', arch)
        self.assertIsNotNone(taste)
        self.assertEqual(taste['sample_count'], 1)
        self.assertIn('F10', taste['preferred_formulas'])
        self.assertGreater(taste['preferred_duration_s'], 4.20)
        # Không làm bẩn gu của kênh @linhthietkelogo
        self.assertEqual(other_channel_taste.get('sample_count', 0) if other_channel_taste else 0, 0)

        # Kiểm tra Golden Episode đã lưu vào job_history.jsonl
        episodes = [json.loads(line) for line in (self.mem_dir / 'job_history.jsonl').read_text(encoding='utf-8').splitlines() if line.strip()]
        self.assertEqual(len(episodes), 1)
        self.assertEqual(episodes[0]['verdict'], 'approved')
        self.assertTrue(episodes[0]['client_validated'])

        # Kiểm tra formula_router cộng +8 điểm taste_boost và áp dụng thời lượng đã học
        contract = formula_router.route_formulas(anat, memory_dir=self.mem_dir, letters='DA', channel='@mycky1508')
        self.assertIsNotNone(contract['taste_applied'])
        self.assertEqual(contract['selected_archetype']['recommended_duration_s'], taste['preferred_duration_s'])
        f10_cand = next(c for c in contract['candidates'] if 'F10' in c['formula_ids'])
        self.assertEqual(f10_cand['observed_basis']['fit']['taste_priority_boost'], 8.0)

    # 2. Mandatory Test 2
    def test_feedback_reject_records_conditional_reflection_and_auto_promotes(self):
        logo = self._make_interlock_halo_logo()
        anat = anatomy_vision.analyze_logo(logo, letters='DA')
        arch = formula_router.classify_archetype(anat)['id']

        r1 = feedback_loop.record(
            verdict='reject',
            channel='@mycky1508',
            memory_dir=self.mem_dir,
            anatomy=anat,
            archetype_id=arch,
            defect_tag='stem_sudden_disappear',
            root_cause='Cắt chân chữ D đột ngột trong 1 frame khi dải lụa chạm trụ',
            rule='Bắt buộc kéo thu chân chữ D từ đáy lên trên hoàn tất 100% trước khi dải swash bắt đầu vẽ.',
            auto_promote=True,
        )
        self.assertEqual(r1['occurrences'], 1)
        self.assertIsNone(r1['promoted_to_ap_id'])

        # Lần 2 lặp lại cùng lỗi -> tự thăng hạng thành AP13+ và tạo file backup an toàn
        r2 = feedback_loop.record(
            verdict='reject',
            channel='@mycky1508',
            memory_dir=self.mem_dir,
            anatomy=anat,
            archetype_id=arch,
            defect_tag='stem_sudden_disappear',
            root_cause='Vẫn cắt bụp chân trụ ở frame 78',
            rule='Bắt buộc kéo thu chân chữ D từ đáy lên trên hoàn tất 100% trước khi dải swash bắt đầu vẽ.',
            auto_promote=True,
        )
        self.assertGreaterEqual(r2['occurrences'], 2)
        self.assertTrue(str(r2['promoted_to_ap_id']).startswith('AP'))
        ap_id = r2['promoted_to_ap_id']

        ap_file = self.mem_dir / 'anti_patterns.jsonl'
        self.assertTrue(ap_file.is_file())
        # Chạy thêm 1 lượt curate để xác nhận cơ chế .bak backup + idempotent không sinh trùng AP14
        cur = feedback_loop.curate(memory_dir=self.mem_dir, promote_threshold=2)
        self.assertTrue((self.mem_dir / 'anti_patterns.jsonl.bak').is_file())
        self.assertEqual(cur['promoted_antipatterns'], [])

        # Router tự động bơm AP13 vào hard_vetoes cho logo cùng DNA
        contract = formula_router.route_formulas(anat, memory_dir=self.mem_dir, letters='DA', channel='@mycky1508')
        self.assertIn(ap_id, contract['hard_vetoes'])

    # 3. Mandatory Test 3
    def test_reflection_recall_respects_condition_dna_flags(self):
        halo_logo = self._make_interlock_halo_logo()
        mono_logo = self._make_monoline_logo()
        halo_anat = anatomy_vision.analyze_logo(halo_logo, letters='DA')
        mono_anat = anatomy_vision.analyze_logo(mono_logo, letters='S')

        halo_arch = formula_router.classify_archetype(halo_anat)['id']
        mono_arch = formula_router.classify_archetype(mono_anat)['id']
        self.assertNotEqual(halo_arch, mono_arch)

        rec = feedback_loop.record(
            verdict='reject',
            channel='@mycky1508',
            memory_dir=self.mem_dir,
            anatomy=halo_anat,
            archetype_id=halo_arch,
            defect_tag='extra_bottom_serif_invented',
            rule='Không tự vẽ thêm tai serif đáy không có trong *_target_pure.png.',
            condition_dna_flags={'has_protected_halo_gaps': True, 'has_closed_counters': True},
            must_match_flags={'has_protected_halo_gaps': True},
            forbid_flags={'is_monoline_calligraphy': True},
        )

        store = MemoryStore(self.mem_dir)
        recalled_for_halo = store.recall_reflections(halo_anat, halo_arch, channel='@mycky1508')
        recalled_for_mono = store.recall_reflections(mono_anat, mono_arch, channel='@mycky1508')

        self.assertIn(rec['reflection_id'], [r['id'] for r in recalled_for_halo])
        self.assertEqual(recalled_for_mono, [])

    # 4. Mandatory Test 4
    def test_vlm_critic_board_builder_creates_3_row_composite(self):
        video, target = self._make_clean_movie('board_clip.mkv', frames=80)
        out_dir = self.root / 'critic_board_test'
        board_path = Path(vlm_critic.build_vlm_critic_board(
            out_dir=out_dir,
            target_logo=target,
            video=video,
            morph_window=[10, 50],
        ))
        self.assertTrue(board_path.is_file())
        with Image.open(board_path) as im:
            self.assertEqual(im.size, (1360, 1162))
            arr = np.asarray(im.convert('RGB'))
        # Cả 3 tầng (Row 1: 46..346, Row 2: 384..744, Row 3: 782..1142) đều có nội dung đồ họa thực (không rỗng)
        for y0, y1 in [(46, 346), (384, 744), (782, 1142)]:
            band = arr[y0:y1, :, :]
            self.assertGreater(float(band.std()), 8.0)

    # 5. Mandatory Test 5
    def test_vlm_critic_rubric_gate_rejects_below_8_or_avg_8_5_or_hard_fail(self):
        frames_map = {dim: [0, 24, 48] for dim in vlm_critic.DIMENSION_NAMES}

        # Case A: PASS chuẩn (min=8.6 >= 8.0, avg=8.88 >= 8.5, 0 hard_failures)
        good = vlm_critic.evaluate_verdict({
            'scores': {
                'stroke_cleanliness': 9.0,
                'junction_and_halo_clarity': 9.0,
                'logical_sequence_and_causality': 8.8,
                'composition_and_breathing_room': 8.6,
                'brand_identity_and_restraint': 9.0,
            },
            'observed_frames': frames_map,
            'hard_failures': [],
            'notes': 'All stems crisp, sequence clean.',
        })
        self.assertTrue(good['passed'])
        self.assertEqual(good['verdict'], 'PASS')

        # Case B: REJECT do 1 trục < 8.0 dù trung bình 9.10 >= 8.5
        one_low = vlm_critic.evaluate_verdict({
            'scores': {
                'stroke_cleanliness': 9.5,
                'junction_and_halo_clarity': 7.5,
                'logical_sequence_and_causality': 9.5,
                'composition_and_breathing_room': 9.5,
                'brand_identity_and_restraint': 9.5,
            },
            'observed_frames': frames_map,
            'hard_failures': [],
        })
        self.assertFalse(one_low['passed'])
        self.assertEqual(one_low['verdict'], 'REJECT')

        # Case C: REJECT do avg = 8.20 < 8.5 dù mọi trục đều >= 8.0
        low_avg = vlm_critic.evaluate_verdict({
            'scores': {dim: 8.2 for dim in vlm_critic.DIMENSION_NAMES},
            'observed_frames': frames_map,
            'hard_failures': [],
        })
        self.assertFalse(low_avg['passed'])
        self.assertLess(low_avg['average_score'], 8.5)

        # Case D: REJECT ngay lập tức khi có hard_failure dù điểm 9.4
        hard_fail = vlm_critic.evaluate_verdict({
            'scores': {dim: 9.4 for dim in vlm_critic.DIMENSION_NAMES},
            'observed_frames': frames_map,
            'hard_failures': ['rubber_sdf_edge'],
        })
        self.assertFalse(hard_fail['passed'])
        self.assertIn('rubber_sdf_edge', hard_fail['hard_failures'])

        # Case E: REJECT nếu không viện dẫn frame cụ thể (chống chấm bừa không nhìn ảnh)
        no_frames = vlm_critic.evaluate_verdict({
            'scores': {dim: 9.2 for dim in vlm_critic.DIMENSION_NAMES},
            'observed_frames': {},
            'hard_failures': [],
        })
        self.assertFalse(no_frames['passed'])

    # 6. Mandatory Test 6
    def test_vlm_critic_agent_native_mode_works_without_api_key(self):
        video, target = self._make_clean_movie('native_mode.mkv', frames=72)
        out_dir = self.root / 'native_qa'
        clean_env = {k: v for k, v in os.environ.items() if k not in ('GEMINI_API_KEY', 'GOOGLE_API_KEY')}
        with mock.patch.dict(os.environ, clean_env, clear=True):
            pending = vlm_critic.run_vlm_critic(
                out_dir=out_dir,
                video=video,
                target_logo=target,
                mode='agent_native',
            )
            self.assertEqual(pending['status'], 'AWAITING_VISUAL_CRITIC')
            self.assertTrue(Path(pending['board_path']).is_file())
            self.assertTrue(Path(pending['request_path']).is_file())

            req = load_json(pending['request_path'])
            verdict_payload = dict(req['required_verdict_template'])
            verdict_file = out_dir / 'agent_submitted_verdict.json'
            write_json(verdict_file, verdict_payload)

            done = vlm_critic.run_vlm_critic(
                out_dir=out_dir,
                mode='agent_native',
                verdict_input=verdict_file,
            )
            self.assertTrue(done['passed'])
            self.assertEqual(done['verdict'], 'PASS')
            self.assertTrue(Path(done['verdict_path']).is_file())

    # 7. Mandatory Test 7
    def test_recall_hard_filters_must_match_and_forbid_flags(self):
        store = MemoryStore(self.mem_dir)
        base_anat = {
            'letters': 'DA',
            'width': 1080,
            'height': 1920,
            'ink_bbox': [200, 200, 600, 600],
            'counters_count': 2,
            'protected_halo_gaps': [{'gap_px': 9.5}],
            'stroke_contrast_ratio': 3.1,
            'has_vertical_stem': True,
            'symmetry_proof': {'rot90_iou': 0.12, 'rot120_iou': 0.10, 'rot180_iou': 0.22, 'flip_x_iou': 0.20, 'flip_y_iou': 0.18},
            'dna_flags': {
                'has_closed_counters': True,
                'has_protected_halo_gaps': True,
                'is_high_contrast_serif': True,
                'has_outer_frame': False,
                'has_rot90_symmetry': False,
            },
        }
        refs = [
            # Bị loại cứng vì thiếu must_match_flags: has_outer_frame=True
            {
                'id': 'REF_MUST_FAIL',
                'archetype_id': 'ARCH_D_INTERLOCK_SWASH_HALO',
                'defect_tag': 'ring_seam_bleed',
                'transferable_rule': 'Ring seam lock',
                'condition_dna_flags': {'has_closed_counters': True, 'has_protected_halo_gaps': True},
                'must_match_flags': {'has_outer_frame': True},
                'forbid_flags': {},
                'verification_hook': 'vlm_critic:logical_sequence_and_causality:ring_seam_bleed',
            },
            # Bị loại cứng vì chạm forbid_flags: has_protected_halo_gaps=True
            {
                'id': 'REF_FORBID_FAIL',
                'archetype_id': 'ARCH_D_INTERLOCK_SWASH_HALO',
                'defect_tag': 'no_halo_only_rule',
                'transferable_rule': 'Only for non-halo',
                'condition_dna_flags': {'has_closed_counters': True},
                'must_match_flags': {'has_closed_counters': True},
                'forbid_flags': {'has_protected_halo_gaps': True},
                'verification_hook': 'vlm_critic:stroke_cleanliness',
            },
        ]
        # Thêm 4 bài hợp lệ để kiểm tra trần cứng Top 3
        for idx in range(1, 5):
            refs.append({
                'id': f'REF_VALID_{idx:02d}',
                'archetype_id': 'ARCH_D_INTERLOCK_SWASH_HALO',
                'defect_tag': f'valid_tag_{idx}',
                'transferable_rule': f'Valid rule {idx}',
                'condition_dna_flags': {'has_closed_counters': True, 'has_protected_halo_gaps': True},
                'must_match_flags': {'has_protected_halo_gaps': True},
                'forbid_flags': {'has_rot90_symmetry': True},
                'verification_hook': 'self_critique:STEM_BOWL_WHITE_SEAM',
            })
        store.save_reflections(refs, backup=False)

        s_must, b_must = store.score_reflection(refs[0], base_anat, 'ARCH_D_INTERLOCK_SWASH_HALO')
        s_forbid, b_forbid = store.score_reflection(refs[1], base_anat, 'ARCH_D_INTERLOCK_SWASH_HALO')
        self.assertEqual(s_must, 0.0)
        self.assertIn('missing_must_match', b_must['rejected'])
        self.assertEqual(s_forbid, 0.0)
        self.assertIn('hit_forbid_flag', b_forbid['rejected'])

        recalled = store.recall_reflections(base_anat, 'ARCH_D_INTERLOCK_SWASH_HALO', min_score=0.70, limit=5)
        recalled_ids = [r['id'] for r in recalled]
        self.assertEqual(len(recalled), 3)
        self.assertNotIn('REF_MUST_FAIL', recalled_ids)
        self.assertNotIn('REF_FORBID_FAIL', recalled_ids)

    # 8. Mandatory Test 8
    def test_preflight_generates_compact_active_brief_under_60_lines(self):
        logo = self._make_interlock_halo_logo()
        out_dir = self.root / 'preflight_out'
        result = preflight.run_preflight(
            logo=logo,
            out_dir=out_dir,
            letters='DA',
            channel='@mycky1508',
            memory_dir=self.mem_dir,
        )
        self.assertEqual(result['status'], 'PREFLIGHT_READY')
        self.assertLessEqual(result['active_brief_lines'], 60)

        brief_path = Path(result['active_brief_path'])
        self.assertTrue(brief_path.is_file())
        content = brief_path.read_text(encoding='utf-8')
        lines = content.splitlines()
        self.assertLessEqual(len(lines), 60)
        self.assertIn('## 1. Archetype & Single Required Reference', content)
        self.assertIn('## 2. Learned Channel Taste (`@mycky1508`)', content)
        self.assertIn('## 3. Top Recalled Reflections & Hard Vetoes', content)
        self.assertIn('## 4. Mandatory Verification Hooks', content)

    # 9. Mandatory Test 9
    def test_lesson_compliance_flags_repeat_offense_and_updates_stats(self):
        logo = self._make_interlock_halo_logo()
        anat = anatomy_vision.analyze_logo(logo, letters='DA')
        contract = formula_router.route_formulas(
            anat,
            memory_dir=self.mem_dir,
            letters='DA',
            channel='@mycky1508',
            record_recall=True,
            job_id='job_compliance_test',
        )
        recalled = contract['recalled_reflections']
        self.assertGreaterEqual(len(recalled), 1)
        seed2 = next(r for r in recalled if r['id'] == 'REF_SEED_002')
        self.assertEqual(seed2['stats']['times_recalled'], 1)

        # Kịch bản vi phạm lại chính lỗi STEM_BOWL_WHITE_SEAM mà REF_SEED_002 đã cảnh báo
        bad_qa = {
            'passed': False,
            'failures': [{'code': 'MORPH_TOO_FAST'}, {'code': 'STEM_BOWL_WHITE_SEAM', 'seam_frames': 3}],
            'morph_window': {'start_frame': 10, 'end_frame': 40, 'duration_s': 0.5},
            'fps': 60.0,
        }
        comp = vlm_critic.verify_lesson_compliance(
            recalled,
            qa_report=bad_qa,
            vlm_verdict=None,
            memory_dir=self.mem_dir,
            eval_token='job_compliance_round1',
        )
        self.assertFalse(comp['passed'])
        self.assertIn('REPEAT_OFFENSE:REF_SEED_002', comp['repeat_offense_codes'])

        store = MemoryStore(self.mem_dir)
        updated_seed2 = next(r for r in store.load_reflections() if r['id'] == 'REF_SEED_002')
        self.assertEqual(updated_seed2['stats']['times_repeated_anyway'], 1)

        # Kiểm tra repair_planner đẩy REPEAT_OFFENSE lên dòng đầu tiên (actions[0]) với nhãn [CRITICAL REPEAT OFFENSE]
        bad_qa['failures'].extend(comp['repeat_offenses'])
        plan = repair_planner.plan_repairs(bad_qa, history=[])
        self.assertEqual(plan['actions'][0]['code'], 'REPEAT_OFFENSE:REF_SEED_002')
        self.assertIn('[CRITICAL REPEAT OFFENSE]', plan['actions'][0]['details'])

        # Kịch bản tuân thủ sạch ở job tiếp theo -> tăng times_prevented_defect cho cả REF_SEED_001 và REF_SEED_002
        clean_qa = {'passed': True, 'failures': []}
        clean_vlm = vlm_critic.evaluate_verdict({
            'scores': {d: 9.2 for d in vlm_critic.DIMENSION_NAMES},
            'observed_frames': {d: [0, 20, 40] for d in vlm_critic.DIMENSION_NAMES},
            'hard_failures': [],
        })
        comp_ok = vlm_critic.verify_lesson_compliance(
            recalled,
            qa_report=clean_qa,
            vlm_verdict=clean_vlm,
            memory_dir=self.mem_dir,
            eval_token='job_compliance_clean',
        )
        self.assertTrue(comp_ok['passed'])
        updated_seed2_after = next(r for r in store.load_reflections() if r['id'] == 'REF_SEED_002')
        self.assertEqual(updated_seed2_after['stats']['times_prevented_defect'], 1)

    # 10. Architectural Optimization Test (Damped EMA + Anti-False-Positive + Audit)
    def test_damped_ema_resists_first_sample_outlier_and_audit_flags_weak_rules(self):
        store = MemoryStore(self.mem_dir)
        # Mẫu duyệt đầu tiên bị vọt lên 6.00s so với prior 4.20s -> Damped Shrinkage EMA (kappa=2.0) ghìm về 4.80s thay vì nhảy thẳng lên 6.00s
        updated = store.update_taste_on_approve(
            channel='@mycky1508',
            archetype_id='ARCH_D_INTERLOCK_SWASH_HALO',
            duration_s=6.00,
            formula_ids=['F10'],
            prior_duration_s=4.20,
        )
        self.assertAlmostEqual(updated['preferred_duration_s'], 4.80, places=2)

        # Kiểm tra chống dương tính giả ở REPEAT_OFFENSE khi VLM chỉ bắt lỗi thẻ khác trên cùng trục
        unrelated_vlm = vlm_critic.evaluate_verdict({
            'scores': {
                'stroke_cleanliness': 9.0,
                'junction_and_halo_clarity': 9.0,
                'logical_sequence_and_causality': 7.4,
                'composition_and_breathing_room': 9.0,
                'brand_identity_and_restraint': 9.0,
            },
            'observed_frames': {d: [5, 25] for d in vlm_critic.DIMENSION_NAMES},
            'hard_failures': [],
            'defect_tags': ['wrong_ring_direction'],
        })
        ref_swash = [{
            'id': 'REF_SEED_002',
            'defect_tag': 'early_swash_before_pull_complete',
            'transferable_rule': 'Pull D stem 100% before swash',
            'verification_hook': 'vlm_critic:logical_sequence_and_causality:early_swash_before_pull_complete',
        }]
        comp = vlm_critic.verify_lesson_compliance(ref_swash, qa_report={'failures': []}, vlm_verdict=unrelated_vlm)
        self.assertTrue(comp['passed'])

        # Kiểm tra feedback_loop.audit phát hiện NEEDS_STRONGER_RULE khi bài học bị phớt lờ >= 50% qua >= 3 lần nhắc
        store.save_reflections([{
            'id': 'REF_WEAK_001',
            'archetype_id': 'ARCH_D_INTERLOCK_SWASH_HALO',
            'defect_tag': 'stubborn_defect',
            'transferable_rule': 'Rule text too vague',
            'condition_dna_flags': {'has_closed_counters': True},
            'must_match_flags': {'has_closed_counters': True},
            'forbid_flags': {},
            'verification_hook': 'vlm_critic:stroke_cleanliness:stubborn_defect',
            'stats': {'times_recalled': 4, 'times_prevented_defect': 1, 'times_repeated_anyway': 3},
        }], backup=False)
        report = feedback_loop.audit(memory_dir=self.mem_dir)
        self.assertIn('REF_WEAK_001', [w['id'] for w in report['needs_stronger_rule']])

    # 11. Orchestrator V9 Pause/Resume Integration Test
    def test_orchestrator_v9_visual_critic_pause_resume_and_repeat_offense_block(self):
        video, target = self._make_clean_movie('orch_v9.mkv', frames=96)
        job_dir = self.root / 'job_v9_pause'
        init_res = orchestrator.init_job(
            logo=target,
            candidate=video,
            out=job_dir,
            mode='auto',
            letters='L',
            memory_dir=self.mem_dir,
            channel='@mycky1508',
            require_vlm_critic=True,
        )
        clean_env = {k: v for k, v in os.environ.items() if k not in ('GEMINI_API_KEY', 'GOOGLE_API_KEY')}
        with mock.patch.dict(os.environ, clean_env, clear=True):
            paused = orchestrator.run_job(init_res['job_state'])
            self.assertEqual(paused['status'], 'AWAITING_VISUAL_CRITIC')
            state = load_json(init_res['job_state'])
            self.assertTrue(Path(state['artifacts']['active_brief']).is_file())
            self.assertTrue(Path(state['artifacts']['vlm_critic_board']).is_file())
            self.assertTrue(Path(state['artifacts']['vlm_critic_request']).is_file())

            # Nộp verdict PASS -> hoàn thành trọn vẹn Stage 4..6 -> COMPLETED
            req = load_json(state['artifacts']['vlm_critic_request'])
            pass_verdict = job_dir / 'pass_verdict.json'
            write_json(pass_verdict, req['required_verdict_template'])
            completed = orchestrator.run_job(init_res['job_state'], visual_verdict=pass_verdict)
            self.assertEqual(completed['status'], 'COMPLETED')
            final_state = load_json(init_res['job_state'])
            final_qa = load_json(final_state['artifacts']['candidate_qa'])
            self.assertTrue(final_qa.get('vlm_critic_passed'))


if __name__ == '__main__':
    unittest.main(verbosity=2)
