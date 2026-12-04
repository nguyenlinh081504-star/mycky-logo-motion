"""Small real-media regression tests for the eight sensors and bounded repair."""
import math
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

from agent.common import get_lab
from agent.self_critique import analyze_video
from agent.repair_planner import plan_repairs, execute_repair

lab = get_lab()
np, cv2 = lab.np, lab.cv2


class CritiqueRepairTests(unittest.TestCase):
    def setUp(self):
        scratch = Path(os.environ.get('MYCKY_SCRATCH_ROOT', Path(__file__).resolve().parents[3]/'test_scratch'))
        scratch.mkdir(parents=True, exist_ok=True)
        self.tmp = tempfile.TemporaryDirectory(prefix='critique-', dir=scratch)
        self.root = Path(self.tmp.name)
        self.addCleanup(self.tmp.cleanup)

    def frame(self, x=20, value=0):
        image = np.full((200, 320, 3), 255, np.uint8)
        image[50:150, x:x+80] = value
        return image

    def fixture(self, frames, name='clip.mkv'):
        path = self.root/name
        command = [lab.executable('ffmpeg'), '-v', 'error', '-nostdin', '-f', 'rawvideo',
                   '-pix_fmt', 'bgr24', '-s', '320x200', '-r', '60', '-i', 'pipe:0',
                   '-an', '-c:v', 'ffv1', '-threads', '1', str(path)]
        process = subprocess.Popen(command, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
        for image in frames:
            process.stdin.write(image.tobytes())
        process.stdin.close()
        error = process.stderr.read().decode('utf8', 'replace')
        process.stderr.close()
        self.assertEqual(process.wait(), 0, error)
        return path

    def codes(self, qa):
        return {item['code'] for item in qa['failures']}

    def test_real_fast_clip_is_sdf_retimed_and_rechecked(self):
        # Exactly 30 native-frame transitions = 0.50 seconds, no fabricated QA.
        frames = [self.frame(20+i*5) for i in range(31)]
        video = self.fixture(frames+[frames[-1]]*5)
        qa = analyze_video(video, out_dir=self.root/'qa', require_blank=False)
        self.assertAlmostEqual(qa['morph_window']['duration_s'], .50)
        self.assertEqual(self.codes(qa), {'MORPH_TOO_FAST'})
        plan = plan_repairs(qa)
        action = plan['actions'][0]
        self.assertEqual(action['prescription'], 'retime-morph')
        self.assertAlmostEqual(action['parameters']['factor'], 2.2)
        # A previous failure can leave only its receipt, without an MP4.
        # Such evidence must survive the next operation unchanged.
        (self.root/'repair').mkdir()
        receipt = self.root/'repair'/'repair_retime_morph_result.json'
        receipt.write_text('previous failed repair evidence', encoding='utf8')
        result = execute_repair(video, action, self.root/'repair', qa_context=qa)
        self.assertEqual(result['status'], 'PASS', result)
        recheck = result['report']
        self.assertTrue(recheck['passed'])
        self.assertGreaterEqual(recheck['morph_window']['duration_s'], .85)
        self.assertLess(recheck['metrics']['ghost_midgray_ratio']['ratio'], .025)
        self.assertEqual(recheck['repair_operation']['command'], 'retime-morph')
        self.assertTrue(Path(result['output']).is_file())
        self.assertEqual(Path(result['output']).stem, 'repair_retime_morph_v2')
        self.assertEqual(receipt.read_text('utf8'), 'previous failed repair evidence')
        self.assertTrue((self.root/'qa'/'velocity_curve.png').is_file())
        self.assertEqual(recheck['visual_acceptance'].split(':')[0], 'PENDING')

    def test_opening_freeze_and_single_frame_swap_are_measured(self):
        frames = [self.frame() for _ in range(15)]
        frames.extend(self.frame(20+i*2) for i in range(1, 62))
        frames[40] = self.frame(225)
        qa = analyze_video(self.fixture(frames), require_blank=False)
        self.assertIn('OPENING_FREEZE', self.codes(qa))
        self.assertIn('TELEPORT_SWAP_JUMP', self.codes(qa))
        self.assertEqual(qa['metrics']['opening_freeze_check']['frozen_transitions'], 14)
        jump = next(f for f in qa['failures'] if f['code'] == 'TELEPORT_SWAP_JUMP')
        self.assertIn(jump['frame'], [40, 41])

    def test_all_eight_sensors_include_exact_gray_and_eight_border_regions(self):
        frames = [self.frame(20+i*2) for i in range(61)]
        frames[0][20, 20] = 249
        frames[3][:8, 156:164] = 254
        qa = analyze_video(self.fixture(frames))
        self.assertEqual(len(qa['metrics']), 8)
        self.assertGreater(qa['metrics']['entry_blank_check']['f000_ink_px'], 0)
        self.assertEqual(len(qa['metrics']['bg_uniformity_check']['region_minima']), 8)
        self.assertEqual(qa['metrics']['bg_uniformity_check']['region_minima']['top'], 254)
        self.assertIn('TWO_TONE_WHITE_BG', self.codes(qa))

    def test_ghost_ratio_is_roi_based_and_colored_ink_is_pending(self):
        ghost = self.fixture([self.frame(20+i*2, 110) for i in range(61)], 'gray.mkv')
        qa = analyze_video(ghost, require_blank=False)
        self.assertIn('GHOSTING_DETECTED', self.codes(qa))
        self.assertGreater(qa['metrics']['ghost_midgray_ratio']['ratio'], .025)
        colored = self.fixture([self.frame(20+i*2, (150, 40, 80)) for i in range(61)], 'color.mkv')
        qa = analyze_video(colored, require_blank=False)
        self.assertEqual(qa['metrics']['ghost_midgray_ratio']['status'], 'PENDING_COLOR_REVIEW')
        self.assertFalse(qa['metrics']['ghost_midgray_ratio']['applicable'])
        self.assertNotIn('GHOSTING_DETECTED', self.codes(qa))
        self.assertTrue(qa['pending_reviews'])

    def test_counter_check_has_eleven_samples_and_ignores_blank_entry(self):
        frames = []
        for i in range(61):
            image = self.frame(20+i*2)
            image[70:130, 40+i*2:80+i*2] = 255
            frames.append(image)
        frames[0][:] = 255
        qa = analyze_video(self.fixture(frames), morph_window=[0, 61], expected_counters=1)
        check = qa['metrics']['counter_stability']
        self.assertEqual(len(check['samples']), 11)
        self.assertEqual(check['status'], 'PASS')
        self.assertTrue(check['samples'][0]['intentional_empty'])
        frames[30] = self.frame(80)
        qa = analyze_video(self.fixture(frames, 'collapse.mkv'), morph_window=[0, 61], expected_counters=1)
        self.assertIn('COUNTER_COLLAPSE', self.codes(qa))
        annotated = [1]*11
        annotated[0] = annotated[5] = 0
        qa = analyze_video(self.root/'collapse.mkv', morph_window=[0, 61], expected_counters=annotated)
        self.assertNotIn('COUNTER_COLLAPSE', self.codes(qa))

    def test_registered_iou_uses_artwork_and_keeps_aspect_ratio(self):
        from PIL import Image
        frames = [self.frame(20+i*2) for i in range(61)]
        video = self.fixture(frames)
        target = self.root/'original.png'
        Image.fromarray(frames[-1]).save(target)
        qa = analyze_video(video, target_logo=target, require_blank=False)
        self.assertGreaterEqual(qa['metrics']['target_lockup_iou']['iou'], .985)
        bad = np.full((200, 320, 3), 255, np.uint8)
        bad[50:150, 140:180] = 0
        Image.fromarray(bad).save(target)
        qa = analyze_video(video, target_logo=target, require_blank=False)
        self.assertIn('LOW_TARGET_IOU', self.codes(qa))

    def test_bright_color_iou_uses_the_same_source_contrast_segmentation(self):
        from PIL import Image
        for color in ((0, 200, 0), (0, 255, 0), (0, 255, 255)):
            with self.subTest(bgr=color):
                frames = [self.frame(20+i*2, color) for i in range(61)]
                video = self.fixture(frames, 'color_'+str(color[1])+str(color[2])+'.mkv')
                target = self.root/'color_target.png'
                Image.fromarray(cv2.cvtColor(frames[-1], cv2.COLOR_BGR2RGB)).save(target)
                qa = analyze_video(video, target_logo=target, require_blank=False)
                measured = qa['metrics']['target_lockup_iou']
                self.assertEqual(measured['registration']['status'], 'MEASURED')
                self.assertAlmostEqual(measured['iou'], 1.)

    def test_bright_green_counter_topology_is_measured_after_blank_entry(self):
        frames = []
        for i in range(61):
            x = 20+i*2
            image = self.frame(x, (0, 255, 0))
            image[70:130, x+20:x+60] = 255
            frames.append(image)
        frames[0][:] = 255
        qa = analyze_video(self.fixture(frames), morph_window=[0, 61], expected_counters=1)
        check = qa['metrics']['counter_stability']
        self.assertEqual(check['status'], 'PASS')
        self.assertEqual(check['samples'][0]['ink_px'], 0)
        for sample in check['samples'][1:]:
            self.assertEqual(sample['counters'], 1)
            self.assertGreater(sample['ink_px'], 0)
        self.assertNotIn('COUNTER_COLLAPSE', self.codes(qa))
        self.assertEqual(qa['metrics']['ghost_midgray_ratio']['status'], 'PENDING_COLOR_REVIEW')

    def test_border_sensor_excludes_actual_entry_ink_and_keeps_strict_corners(self):
        frames = []
        for i in range(61):
            image = np.full((200, 320, 3), 255, np.uint8)
            x = -80+i*4
            if x+80 > 0:
                image[50:150, max(0, x):min(320, x+80)] = 0
            frames.append(image)
        qa = analyze_video(self.fixture(frames))
        check = qa['metrics']['bg_uniformity_check']
        self.assertEqual(check['status'], 'PASS')
        self.assertGreater(check['excluded_logo_roi_samples']['left'], 0)
        self.assertEqual(check['excluded_logo_roi_samples']['top_left'], 0)
        frames[20][:4, :4] = 0
        qa = analyze_video(self.fixture(frames, 'bad_corner.mkv'))
        self.assertIn('TWO_TONE_WHITE_BG', self.codes(qa))

    def test_failed_prescription_never_runs_twice_and_three_rounds_escalate(self):
        video = self.fixture([self.frame(20+i*2) for i in range(61)])
        qa = analyze_video(video, out_dir=self.root/'qa', require_blank=False)
        qa['failures'] = [{'code': 'LOW_TARGET_IOU', 'severity': 'error', 'frame': 37, 'details': {}}]
        history, fingerprints = [], set()
        for round_no in range(1, 4):
            plan = plan_repairs(qa, history)
            self.assertEqual(plan['status'], 'REPAIR_PLANNED')
            action = plan['actions'][0]
            self.assertNotIn(action['fingerprint'], fingerprints)
            fingerprints.add(action['fingerprint'])
            result = execute_repair(video, action, self.root/'native')
            self.assertEqual(result['status'], 'NEEDS_RENDER_INPUT')
            self.assertIsNone(result['output'])
            history.append({'action': action, 'status': result['status'], 'round': round_no})
        plan = plan_repairs(qa, history)
        self.assertEqual(plan['status'], 'ESCALATED_TO_USER')
        self.assertEqual(plan['actions'], [])
        self.assertTrue(any('f000037_4x.png' in p for p in plan['reference_paths']))
        # A single available retime signature that failed is exhausted now.
        fast = analyze_video(video, morph_window=[0, 31], require_blank=False)
        first = plan_repairs(fast)['actions'][0]
        again = plan_repairs(fast, [{'action': first, 'status': 'FAILED'}])
        self.assertEqual(again['status'], 'ESCALATED_TO_USER')
        # The orchestrator stores lowercase statuses. Only failed signatures
        # are prohibited; an earlier success is not a failed prescription.
        successful = plan_repairs(fast, [{**first, 'status': 'success', 'round': 1}])
        self.assertEqual(successful['status'], 'REPAIR_PLANNED')
        self.assertEqual(successful['actions'][0]['fingerprint'], first['fingerprint'])

    def test_native_and_local_boundary_repairs_are_honest(self):
        for code in ('GHOSTING_DETECTED', 'COUNTER_COLLAPSE', 'ORPHAN_FRINGE'):
            qa = {'failures': [{'code': code, 'details': {'junction': 'j2'}}]}
            action = plan_repairs(qa)['actions'][0]
            result = execute_repair('not-opened.mp4', action, self.root/'not-created')
            self.assertEqual(result['status'], 'NEEDS_RENDER_INPUT')
            self.assertFalse((self.root/'not-created').exists())
            if code == 'ORPHAN_FRINGE':
                self.assertEqual(action['parameters']['boundary_model'], 'local_cubic')
                next_action = plan_repairs(qa, [{'action': action, 'status': 'FAILED'}])['actions'][0]
                self.assertEqual(next_action['parameters']['boundary_model'], 'run_identity')

    def test_nonfinite_windows_and_audio_are_rejected_without_fake_output(self):
        video = self.fixture([self.frame(20+i*5) for i in range(31)])
        for window in ([math.nan, 31], [0, math.inf], [0, 32], [1.5, 20], [2, 3]):
            with self.subTest(window=window), self.assertRaises(ValueError):
                analyze_video(video, morph_window=window)
        qa = analyze_video(video, require_blank=False)
        action = plan_repairs(qa)['actions'][0]
        bad_action = dict(action, parameters=dict(action['parameters'], factor=math.nan))
        with self.assertRaises(ValueError):
            execute_repair(video, bad_action, self.root/'nan')
        audio = self.root/'with_audio.mkv'
        subprocess.run([lab.executable('ffmpeg'), '-v', 'error', '-nostdin', '-i', str(video),
                        '-f', 'lavfi', '-i', 'sine=frequency=440:sample_rate=48000', '-map', '0:v:0',
                        '-map', '1:a:0', '-c:v', 'copy', '-c:a', 'pcm_s16le', '-shortest', str(audio)], check=True)
        result = execute_repair(audio, action, self.root/'audio-repair', qa_context=qa)
        self.assertEqual(result['status'], 'NEEDS_AUDIO_PLAN')
        self.assertIsNone(result['output'])
        self.assertFalse((self.root/'audio-repair').exists())


if __name__ == '__main__':
    unittest.main()
