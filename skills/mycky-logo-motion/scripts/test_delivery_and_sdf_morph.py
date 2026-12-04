"""Synthetic media integration tests; no downloads or package installation."""
import importlib.util
import json
import math
import os
import subprocess
import sys
import tempfile
import unittest
from argparse import Namespace
from pathlib import Path

SCRIPT = Path(__file__).with_name('logo_lab.py')
spec = importlib.util.spec_from_file_location('delivery_logo_lab', SCRIPT)
lab = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lab)
np, cv2 = lab.np, lab.cv2


class DeliveryAndSdfMorphTests(unittest.TestCase):
    def setUp(self):
        scratch = os.environ.get('MYCKY_TEST_SCRATCH') or lab.CONFIG.get('scratch_root')
        if scratch:
            Path(scratch).mkdir(parents=True, exist_ok=True)
        self.tmp = tempfile.TemporaryDirectory(prefix='mycky-delivery-', dir=scratch)
        self.root = Path(self.tmp.name)
        self.addCleanup(self.tmp.cleanup)

    def function(self, name):
        self.assertTrue(callable(getattr(lab, name, None)), 'Missing runtime feature: ' + name)
        return getattr(lab, name)

    def fixture(self, name='source.mkv', count=16, bg=249, color=(0, 0, 0), moving=False, joined=False, corner=False, color2=None, pale_first=False):
        """Two separated glyph rectangles, or a moving square for SDF tests."""
        path = self.root / name
        command = [lab.executable('ffmpeg'), '-v', 'error', '-nostdin', '-f', 'rawvideo',
                   '-pix_fmt', 'bgr24', '-s', '256x192', '-r', '60', '-i', 'pipe:0',
                   '-an', '-c:v', 'ffv1', '-threads', '1', str(path)]
        proc = subprocess.Popen(command, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
        for i in range(count):
            frame = np.full((192, 256, 3), bg, np.uint8)
            if moving:
                frame[68:108, 40 + i:80 + i] = color
            elif joined:
                frame[60:132, 50:206] = color
            else:
                frame[60:132, 50:100] = color
                frame[60:132, 156:206] = color if color2 is None else color2
            if corner:
                frame[:20, :20] = 0
            if pale_first and i == 0:
                frame[140:160, 210:230] = 235
            proc.stdin.write(frame.tobytes())
        proc.stdin.close()
        error = proc.stderr.read().decode('utf8', 'replace')
        proc.stderr.close()
        self.assertEqual(proc.wait(), 0, error)
        return path

    def decode(self, path):
        cap = lab.open_video_capture(path)
        frames = []
        try:
            while True:
                ok, frame = cap.read()
                if not ok:
                    break
                frames.append(frame)
        finally:
            cap.release()
        self.assertTrue(frames)
        return frames

    def pack_args(self, source, target='packed.mp4', **overrides):
        return Namespace(input=str(source), output=str(self.root / target), max_box=650,
                         center_x=540, center_y=820, f_hold=12, letters=2, fps=60,
                         crf=12, capcut=True, fade_out_frames=0, qa_json=None, **overrides)

    def morph_args(self, source, target='morph.mp4', **overrides):
        values = dict(input=str(source), output=str(self.root / target), start_frame=4,
                      end_frame=14, factor=1.8, fps=60, crf=12, qa_json=None)
        values.update(overrides)
        return Namespace(**values)

    def assert_white_corners(self, frame):
        corners = np.concatenate([frame[:8, :8].ravel(), frame[:8, -8:].ravel(),
                                  frame[-8:, :8].ravel(), frame[-8:, -8:].ravel()])
        self.assertTrue(np.all(corners == 255), 'Decoded corners must be pure white')

    def test_pack_tiktok_pure_white_and_offscreen_f000(self):
        self.function('pack_tiktok')
        source = self.fixture()
        target = self.root / 'cli.mp4'
        result = subprocess.run([sys.executable, '-X', 'utf8', '-B', str(SCRIPT), 'pack-tiktok',
                                 str(source), str(target), '--max-box', '650',
                                 '--center-y', '820', '--f-hold', '12', '--letters', '2',
                                 '--capcut'], capture_output=True, text=True, encoding='utf8')
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(result.stdout)
        frames = self.decode(target)
        self.assertEqual(len(frames), 16)
        self.assertEqual(frames[0].shape[:2], (1920, 1080))
        self.assertEqual(int((cv2.cvtColor(frames[0], cv2.COLOR_BGR2GRAY) < 240).sum()), 0)
        for frame in frames:
            self.assert_white_corners(frame)
        y, x = np.where(cv2.cvtColor(frames[-1], cv2.COLOR_BGR2GRAY) < 220)
        self.assertLessEqual(abs((x.min() + x.max() + 1) / 2 - 540), 1.5)
        self.assertLessEqual(abs((y.min() + y.max() + 1) / 2 - 820), 1.5)
        self.assertEqual(report['f000_ink_px'], 0)
        self.assertEqual(report['bg_corners_min'], 255)
        self.assertTrue(report['passed'])
        self.assertTrue(target.with_suffix('.qa.json').is_file())

    def test_pack_tiktok_preserves_brand_color(self):
        pack = self.function('pack_tiktok')
        source = self.fixture(bg=250, color=(145, 30, 95))
        args = self.pack_args(source)
        report = pack(args)
        frame = self.decode(args.output)[-1]
        self.assert_white_corners(frame)
        ink = frame[cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY) < 180]
        median = np.median(ink, axis=0)
        self.assertLess(np.max(np.abs(median - [145, 30, 95])), 6)
        self.assertGreater(float(median.max() - median.min()), 90)
        self.assertEqual(report['color_mode'], 'color_preserved')

    def test_pack_tiktok_capcut_vs_fade_out(self):
        pack = self.function('pack_tiktok')
        source = self.fixture()
        capcut = self.pack_args(source, 'capcut.mp4')
        capcut.fade_out_frames = 4
        qa = pack(capcut)
        capcut_frames = self.decode(capcut.output)
        self.assertLess(int(capcut_frames[-1].min()), 10)
        self.assertFalse(lab.probe(capcut.output)['audio'])
        self.assertEqual(qa['fade_out_frames'], 0)
        fade = self.pack_args(source, 'fade.mp4')
        fade.capcut = False
        fade.fade_out_frames = 4
        pack(fade)
        faded = self.decode(fade.output)
        self.assertGreaterEqual(int(faded[-1].min()), 252)
        self.assertLess(int(faded[-4].min()), 10)

    def test_retime_morph_sdf_frame_count_and_sharpness(self):
        morph = self.function('retime_morph')
        source = self.fixture(count=20, bg=255, moving=True)
        args = self.morph_args(source)
        qa = morph(args)
        frames = self.decode(args.output)
        self.assertEqual(len(frames), 28)
        for frame in frames:
            self.assert_white_corners(frame)
        roi = cv2.cvtColor(frames[5][8:168, :153], cv2.COLOR_BGR2GRAY)
        self.assertLess(float(((roi >= 60) & (roi <= 195)).sum() / roi.size), .02)
        self.assertEqual(qa['input_frames'], 20)
        self.assertEqual(qa['output_frames'], 28)
        self.assertEqual(qa['morph_in_frames'], 10)
        self.assertEqual(qa['morph_out_frames'], 18)
        self.assertLess(qa['midgray_ghost_ratio'], .02)
        self.assertEqual(qa['bg_corners_min'], 255)
        self.assertTrue(Path(args.output).with_suffix('.qa.json').is_file())

    def test_retime_morph_invalid_args_raise(self):
        morph = self.function('retime_morph')
        source = self.fixture(count=20)
        cases = [dict(start_frame=14, end_frame=4), dict(factor=0), dict(factor=-1),
                 dict(factor=5.1), dict(factor=math.nan), dict(factor=math.inf),
                 dict(start_frame=-1), dict(end_frame=21), dict(start_frame=4, end_frame=5),
                 dict(fps=math.nan), dict(crf=math.inf), dict(start_frame=.5)]
        for case in cases:
            with self.subTest(case=case), self.assertRaises(ValueError):
                morph(self.morph_args(source, **case))
        self.assertFalse((self.root / 'morph.mp4').exists())

    def test_pack_rejects_unsafe_split_and_nonfinite_options(self):
        pack = self.function('pack_tiktok')
        joined = self.fixture(joined=True)
        with self.assertRaisesRegex(ValueError, '(?i)whitespace|split|gap'):
            pack(self.pack_args(joined))
        source = self.fixture('separated.mkv')
        cases = [dict(max_box=math.nan), dict(max_box=0), dict(max_box=1100),
                 dict(center_x=math.inf), dict(center_y=-10), dict(fps=0),
                 dict(crf=52), dict(f_hold=16), dict(f_hold=-1), dict(letters=3),
                 dict(fade_out_frames=17, capcut=False)]
        for case in cases:
            args = self.pack_args(source)
            for key, value in case.items():
                setattr(args, key, value)
            with self.subTest(case=case), self.assertRaises(ValueError):
                pack(args)

    def test_delivery_never_overwrites_source_output_or_report(self):
        pack = self.function('pack_tiktok')
        source = self.fixture()
        original = source.read_bytes()
        args = self.pack_args(source)
        args.output = str(source)
        with self.assertRaises(ValueError):
            pack(args)
        self.assertEqual(source.read_bytes(), original)
        args = self.pack_args(source)
        Path(args.output).write_bytes(b'previous output')
        with self.assertRaises(ValueError):
            pack(args)
        self.assertEqual(Path(args.output).read_bytes(), b'previous output')
        args = self.pack_args(source, 'report-conflict.mp4')
        report = Path(args.output).with_suffix('.qa.json')
        report.write_text('previous report', encoding='utf8')
        with self.assertRaises(ValueError):
            pack(args)
        self.assertEqual(report.read_text(encoding='utf8'), 'previous report')
        self.assertFalse(Path(args.output).exists())

    def test_pure_white_normalizer_keeps_saturated_ink(self):
        normalize = self.function('pure_white_normalize_bgr')
        frame = np.array([[[249, 249, 249], [235, 235, 235], [145, 30, 95], [0, 0, 0]]], np.uint8)
        result = normalize(frame)
        self.assertTrue(np.all(result[0, :2] == 255))
        self.assertTrue(np.array_equal(result[0, 2:], frame[0, 2:]))
        self.assertEqual(frame[0, 0, 0], 249, 'Normalization must not mutate input')
        with self.assertRaises(ValueError):
            normalize(frame.astype(float))

    def audio_fixture(self):
        silent = self.fixture()
        target = self.root / 'audio.mkv'
        subprocess.run([lab.executable('ffmpeg'), '-v', 'error', '-nostdin', '-i', str(silent),
                        '-f', 'lavfi', '-i', 'sine=frequency=440:sample_rate=48000',
                        '-map', '0:v:0', '-map', '1:a:0', '-c:v', 'copy', '-c:a', 'pcm_s16le',
                        '-t', '0.2666666667', str(target)], check=True)
        return target

    def test_pack_preserves_audio_and_retimes_it_with_output_fps(self):
        source = self.audio_fixture()
        args = self.pack_args(source)
        args.capcut = False
        args.fps = 30
        report = self.function('pack_tiktok')(args)
        self.assertTrue(lab.probe(args.output)['audio'])
        self.assertAlmostEqual(lab.probe(args.output)['duration'], 16 / 30, places=2)
        samples = subprocess.check_output([lab.executable('ffmpeg'), '-v', 'error', '-i', args.output,
                                           '-vn', '-ac', '1', '-ar', '48000', '-f', 'f32le', 'pipe:1'])
        wave = np.frombuffer(samples, np.float32)
        self.assertGreater(float(np.sqrt(np.mean(wave * wave))), .05)
        self.assertGreaterEqual(len(wave), 25000)
        self.assertEqual(report['audio_policy'], 'source_audio_atempo_to_video_duration_then_pad_or_trim')
        args = self.pack_args(source, 'capcut-audio.mp4')
        self.function('pack_tiktok')(args)
        self.assertFalse(lab.probe(args.output)['audio'])

    def test_retime_audio_requires_explicit_segment_plan(self):
        source = self.audio_fixture()
        args = self.morph_args(source)
        with self.assertRaisesRegex(ValueError, '(?i)audio.*plan'):
            self.function('retime_morph')(args)
        self.assertFalse(Path(args.output).exists())

    def test_pack_one_letter_and_f_hold_zero(self):
        source = self.fixture(joined=True)
        args = self.pack_args(source)
        args.letters = 1
        report = self.function('pack_tiktok')(args)
        self.assertEqual(report['f000_ink_px'], 0)
        args = self.pack_args(source, 'source-entry.mp4')
        args.f_hold = 0
        report = self.function('pack_tiktok')(args)
        self.assertGreater(report['f000_ink_px'], 0)
        self.assertEqual(report['output_frames'], 16)

    def test_retime_failed_decoded_qa_keeps_report_without_video(self):
        source = self.fixture(count=20, bg=255, moving=True, corner=True)
        args = self.morph_args(source)
        with self.assertRaisesRegex(ValueError, 'QA failed'):
            self.function('retime_morph')(args)
        self.assertFalse(Path(args.output).exists())
        report = json.loads(Path(args.output).with_suffix('.qa.json').read_text(encoding='utf8'))
        self.assertFalse(report['passed'])
        self.assertEqual(report['bg_corners_min'], 0)

    def test_retime_multicolor_median_limitation_is_reported(self):
        source = self.fixture(count=20, bg=255, color=(180, 0, 0), color2=(0, 0, 180))
        args = self.morph_args(source)
        report = self.function('retime_morph')(args)
        self.assertEqual(report['color_mode'], 'median_color_sdf')
        self.assertTrue(report['multicolor_detected'])
        self.assertFalse(report['midgray_metric_applicable'])
        self.assertTrue(any('not preserved' in note for note in report['limitations']))

    def test_retime_empty_or_too_small_resampled_window_is_rejected(self):
        source = self.fixture(count=20, bg=255, color=(255, 255, 255))
        with self.assertRaisesRegex(ValueError, 'ink'):
            self.function('retime_morph')(self.morph_args(source))
        source = self.fixture('nonempty.mkv', count=20)
        with self.assertRaisesRegex(ValueError, 'two morph frames'):
            self.function('retime_morph')(self.morph_args(source, factor=.01))

    def test_capcut_ignores_fade_longer_than_clip(self):
        source = self.fixture()
        args = self.pack_args(source)
        args.fade_out_frames = 999
        report = self.function('pack_tiktok')(args)
        self.assertEqual(report['fade_out_frames'], 0)
        self.assertLess(int(self.decode(args.output)[-1].min()), 10)

    def test_retime_preserves_pale_neutral_artwork_outside_window(self):
        source = self.fixture(count=20, bg=255, moving=True, pale_first=True)
        args = self.morph_args(source)
        self.function('retime_morph')(args)
        patch = self.decode(args.output)[0][145:155, 215:225]
        self.assertLess(float(np.median(patch)), 245)
        self.assertGreater(float(np.median(patch)), 225)


if __name__ == '__main__':
    unittest.main()
