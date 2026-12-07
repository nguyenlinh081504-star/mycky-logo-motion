"""Real generated media tests. No client media or private paths are fixtures."""
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import unittest
import wave
import hashlib

from agent.common import get_lab


class TikTokPackagerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.lab = get_lab()
        default_scratch = ('D:/DỮ LIỆU DÀNH CHO AI/_work'
                           if os.name == 'nt' and Path('D:/').is_dir()
                           else tempfile.gettempdir())
        root = Path(os.environ.get('MYCKY_SCRATCH_ROOT') or default_scratch)
        root.mkdir(parents=True, exist_ok=True)
        cls.temp = tempfile.TemporaryDirectory(prefix='packager-test-', dir=root)
        cls.root = Path(cls.temp.name)
        cls.sources = []
        for i in range(2):
            path = cls.root / ('source%d.mkv' % i)
            # A lossless master keeps this test independent of input-codec
            # ringing magnified by the legacy packer's placement transform.
            process = subprocess.Popen([cls.lab.executable('ffmpeg'), '-v', 'error', '-nostdin',
                '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '256x192', '-r', '60', '-i', 'pipe:0',
                '-an', '-c:v', 'ffv1', '-threads', '1', str(path)], stdin=subprocess.PIPE)
            for n in range(24):
                frame = cls.lab.np.full((192, 256, 3), 255, dtype=cls.lab.np.uint8)
                if n:
                    frame[60:132, 50:100] = 0
                    frame[60:132, 156:206] = 0
                    frame[72:120, 166:196] = (35, 45, 130)
                process.stdin.write(frame.tobytes())
            process.stdin.close()
            if process.wait():
                raise RuntimeError('Fixture encode failed.')
            cls.sources.append(path)

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def test_single_uses_existing_pack_and_verifies_decoded_geometry(self):
        # Removing normalization, blank-entry checks, or publication must break this.
        from agent import tiktok_packager
        result = tiktok_packager.package_single(self.sources[0], self.root/'single', letters=2,
                                                metadata={'fade_out_frames': 999})
        self.assertTrue(result['passed'])
        for key in ('output', 'delivery_qa', 'safezone_qa'):
            self.assertTrue(Path(result[key]).is_file())
        qa = json.loads(Path(result['delivery_qa']).read_text(encoding='utf8'))
        self.assertEqual(qa['decoded']['frames'], 24)
        self.assertEqual(qa['decoded']['f000_ink_px'], 0)
        self.assertEqual(qa['decoded']['bg_corners_min'], 255)
        self.assertLessEqual(abs(qa['decoded']['last_center'][0]-540), 1.5)
        self.assertLessEqual(abs(qa['decoded']['last_center'][1]-820), 1.5)
        self.assertEqual(qa['decoded']['width'], 1080)
        self.assertEqual(qa['decoded']['height'], 1920)
        self.assertEqual(qa['f_hold'], 0)
        self.assertEqual(qa['fade_out_frames'], 0)
        with self.assertRaises(ValueError):
            tiktok_packager.package_single(self.sources[0], self.root/'invalid_tiktok_fade',
                                           target='tiktok', metadata={'fade_out_frames': 999})
        self.assertFalse(self.lab.probe(result['output'])['audio'])
        before = Path(result['output']).read_bytes()
        with self.assertRaises(FileExistsError):
            tiktok_packager.package_single(self.sources[0], self.root/'single')
        self.assertEqual(Path(result['output']).read_bytes(), before)

    def test_two_fixture_reel_has_real_boundaries_pulses_and_declared_letters(self):
        # Wrong segment duration, missing second pulse, invented titles and #log fail.
        from agent import tiktok_packager
        state = self.root/'second_job.json'
        state.write_text(json.dumps({'artifacts': {'delivery_video': str(self.sources[0])},
                                     'config': {'letters': 'XY'}}), encoding='utf8')
        result = tiktok_packager.compile_reel([
            str(state), {'delivery': {'output': str(self.sources[1])}, 'letters': 'KD'}
        ], self.root/'reel')
        self.assertTrue(result['passed'])
        card = Path(result['publish_card']).read_text(encoding='utf8')
        self.assertIn('XY', card)
        self.assertIn('KD', card)
        self.assertIn('?', card)
        self.assertEqual(re.findall(r'#[\w]+', card),
                         ['#thietkelogo', '#logodesign', '#logo', '#branding', '#mycky1508'])
        self.assertIn('19:08 (UTC+7)', card)
        qa = json.loads(Path(result['qa']).read_text(encoding='utf8'))
        self.assertTrue(qa['fixture_compatibility'])
        self.assertEqual(qa['silent']['frames'], 456)
        self.assertEqual(qa['silent']['boundary_ink_px'], {'0': 0, '228': 0})
        self.assertEqual(qa['sfx']['frames'], 456)
        self.assertFalse(self.lab.probe(result['silent'])['audio'])
        self.assertTrue(self.lab.probe(result['sfx'])['audio'])
        actual = subprocess.check_output([self.lab.executable('ffprobe'), '-v', 'error',
            '-count_frames', '-select_streams', 'v:0', '-show_entries', 'stream=nb_read_frames',
            '-of', 'csv=p=0', result['silent']], timeout=90).decode().strip()
        self.assertEqual(int(actual), 456)
        raw = subprocess.check_output([self.lab.executable('ffmpeg'), '-v', 'error', '-i',
            result['sfx'], '-map', '0:a:0', '-f', 's16le', '-ac', '1', '-ar', '48000', '-'], timeout=90)
        audio = self.lab.np.frombuffer(raw, dtype='<i2').astype(float)/32768
        for start in (0, 182400):
            self.assertGreater(float(abs(audio[start:start+4800]).max()), .1)
        self.assertLess(float(abs(audio[24000:168000]).max()), .005)

    def test_rejects_nonfinite_entry_and_missing_reel_letter_declaration(self):
        from agent import tiktok_packager
        for value in (float('nan'), float('inf'), -1, 1.5, True):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    tiktok_packager.package_single(self.sources[0], self.root/'invalid',
                                                   metadata={'f_hold': value})
        with self.assertRaises(ValueError):
            tiktok_packager.compile_reel([{'output': str(x)} for x in self.sources], self.root/'bad_reel')
        self.assertFalse((self.root/'bad_reel'/'tiktok_publish_card.md').exists())

    def test_nonblank_master_gets_entry_and_faded_master_cannot_be_repacked(self):
        # Losing the automatic entry or accepting a vanished final logo fails.
        from agent import tiktok_packager
        source = self.root/'nonblank.mkv'
        subprocess.run([self.lab.executable('ffmpeg'), '-v', 'error', '-nostdin',
            '-i', str(self.sources[0]), '-vf', 'trim=start_frame=1:end_frame=12,setpts=PTS-STARTPTS',
            '-an', '-c:v', 'ffv1', '-threads', '1', str(source)], check=True, timeout=60)
        result = tiktok_packager.package_single(source, self.root/'auto_entry')
        self.assertGreater(result['f_hold'], 0)
        qa = json.loads(Path(result['delivery_qa']).read_text(encoding='utf8'))
        self.assertEqual(qa['decoded']['f000_ink_px'], 0)
        repacked = tiktok_packager.package_single(result['output'], self.root/'already_normalized')
        self.assertEqual(repacked['f_hold'], 0)
        self.assertTrue(repacked['passed'])
        faded = tiktok_packager.package_single(source, self.root/'faded', target='tiktok',
                                               metadata={'f_hold': 3, 'fade_out_frames': 4})
        with self.assertRaisesRegex(ValueError, 'unfaded'):
            tiktok_packager.package_single(faded['output'], self.root/'must_not_publish')
        self.assertFalse((self.root/'must_not_publish'/'capcut.mp4').exists())

    def test_audio_qa_rejects_beats_delayed_by_190_milliseconds(self):
        # A peak anywhere in the first 200ms must not pass as an on-time beat.
        from agent import tiktok_packager
        np = self.lab.np
        samples = np.zeros(364800, dtype='<i2')
        burst = np.rint(16000*np.sin(2*np.pi*900*np.arange(240)/48000)).astype('<i2')
        for onset in (9120, 191520):
            samples[onset:onset+240] = burst
        wav = self.root/'delayed.wav'
        with wave.open(str(wav), 'wb') as handle:
            handle.setnchannels(1)
            handle.setsampwidth(2)
            handle.setframerate(48000)
            handle.writeframes(samples.tobytes())
        video = self.root/'delayed.mp4'
        subprocess.run([self.lab.executable('ffmpeg'), '-v', 'error', '-nostdin',
            '-f', 'lavfi', '-i', 'color=white:s=16x16:r=60:d=7.6', '-i', str(wav),
            '-map', '0:v:0', '-map', '1:a:0', '-c:v', 'libx264', '-threads', '1',
            '-c:a', 'aac', '-b:a', '192k', '-t', '7.6', str(video)], check=True, timeout=60)
        qa = tiktok_packager._audio_qa(video, 2)
        self.assertFalse(qa['passed'])
        self.assertGreater(qa['pulses'][0]['onset_error_s'], .15)

    def test_low_resolution_lockup_is_prepared_before_strict_legacy_qa(self):
        # The 60x100px lockup exposed a 3.5px pixel-center error at scale6.5.
        from agent import tiktok_packager
        from agent.tests.test_agent_orchestrator import AgentOrchestratorTests
        fixture = AgentOrchestratorTests()
        fixture.root = self.root/'small_lockup'
        fixture.root.mkdir()
        master, _ = fixture.movie(frames=130)
        with_audio = fixture.root/'source_audio.mkv'
        subprocess.run([self.lab.executable('ffmpeg'), '-v', 'error', '-nostdin',
            '-i', str(master), '-f', 'lavfi', '-i', 'sine=frequency=440:sample_rate=48000',
            '-map', '0:v:0', '-map', '1:a:0', '-c:v', 'copy', '-c:a', 'pcm_s16le',
            '-t', '2.166666667', str(with_audio)], check=True, timeout=60)
        original = hashlib.sha256(with_audio.read_bytes()).hexdigest()
        result = tiktok_packager.package_single(with_audio, fixture.root/'delivery', target='tiktok', letters=1)
        qa = json.loads(Path(result['delivery_qa']).read_text(encoding='utf8'))
        self.assertTrue(qa['passed'])
        self.assertEqual(qa['decoded']['frames'], 130)
        self.assertLessEqual(abs(qa['decoded']['last_center'][0]-540), 1.5)
        self.assertLessEqual(abs(qa['decoded']['last_center'][1]-820), 1.5)
        self.assertLessEqual(abs(max(qa['decoded']['last_ink_size'])-650), 3)
        self.assertEqual(qa['source_preparation']['integer_scale'], 4)
        self.assertEqual(qa['source_preparation']['input_dimensions'], [320, 240])
        self.assertEqual(qa['source_preparation']['prepared_dimensions'], [1280, 960])
        self.assertTrue(qa['source_preparation']['audio_preserved'])
        self.assertTrue(self.lab.probe(result['output'])['audio'])
        self.assertEqual(hashlib.sha256(with_audio.read_bytes()).hexdigest(), original)

    def test_failed_legacy_qa_is_retained_without_publishing_video(self):
        # A real oversized intermediate frame fails corner QA. Its report must
        # survive scratch cleanup and subsequent retries must preserve old QA.
        from agent import tiktok_packager
        source = self.root/'bad_corners.mkv'
        proc = subprocess.Popen([self.lab.executable('ffmpeg'), '-v', 'error', '-nostdin',
            '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '256x192', '-r', '60', '-i', 'pipe:0',
            '-an', '-c:v', 'ffv1', '-threads', '1', str(source)], stdin=subprocess.PIPE)
        for i in range(8):
            frame = self.lab.np.full((192, 256, 3), 255, dtype=self.lab.np.uint8)
            if i == 3:
                frame[:] = 0
            elif i:
                frame[71:121, 98:116] = 0
                frame[71:121, 140:158] = 0
            proc.stdin.write(frame.tobytes())
        proc.stdin.close()
        self.assertEqual(proc.wait(), 0)
        out = self.root/'failure_evidence'
        for i in (1, 2):
            expected = out/('delivery_failure_qa_v%d.json' % i)
            with self.assertRaises(ValueError) as error:
                tiktok_packager.package_single(source, out)
            self.assertIn(str(expected), str(error.exception))
            qa = json.loads(expected.read_text(encoding='utf8'))
            self.assertFalse(qa['passed'])
            self.assertEqual(qa['bg_corners_min'], 0)
            self.assertFalse(qa['failed_video_published'])
            self.assertFalse((out/'capcut.mp4').exists())
            if i == 1:
                original = expected.read_bytes()
        self.assertEqual((out/'delivery_failure_qa_v1.json').read_bytes(), original)


if __name__ == '__main__':
    unittest.main()
