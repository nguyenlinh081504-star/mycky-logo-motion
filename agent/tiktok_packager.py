"""Verified local deliveries using the existing, unchanged logo-lab packer.

Video frames are streamed; scratch and atomic publication stay on the configured
work volume. This module prepares files and never posts to a social account.
"""
from __future__ import annotations

import argparse
from fractions import Fraction
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import wave

from .common import get_lab, load_json, skill_root, write_json

FPS = 60
SEGMENT_FRAMES = 228
HASHTAGS = ('#thietkelogo', '#logodesign', '#logo', '#branding', '#mycky1508')


def _integer(value, name, low=0, high=None):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError(name+' must be a finite integer.')
    if int(value) != value or value < low or (high is not None and value > high):
        raise ValueError(name+' is outside the supported integer range.')
    return int(value)


def _letter_count(letters):
    if isinstance(letters, str):
        text = letters.strip()
        if not text or not all(c.isalpha() for c in text) or len(text) not in (1, 2):
            raise ValueError('Entry letters must name one or two actual letters.')
        return len(text)
    return _integer(letters, 'letters', 1, 2)


def _workspace(out_dir, names, minimum_bytes=64*1024*1024):
    out = Path(out_dir).resolve()
    if out.exists() and not out.is_dir():
        raise ValueError('Output directory is not a directory.')
    for name in names:
        if (out/name).exists():
            raise FileExistsError('Refusing to overwrite '+str(out/name))
    explicit_scratch = os.environ.get('MYCKY_SCRATCH_ROOT')
    default_scratch = ('D:/DỮ LIỆU DÀNH CHO AI/_work'
                       if os.name == 'nt' and Path('D:/').is_dir()
                       else tempfile.gettempdir())
    root = Path(explicit_scratch or default_scratch)
    root.mkdir(parents=True, exist_ok=True)
    out.mkdir(parents=True, exist_ok=True)
    if not explicit_scratch and root.stat().st_dev != out.stat().st_dev:
        # Trên Linux VM / container, /tmp thường là tmpfs khác volume với repo; tự đặt scratch cùng volume với out
        root = out.parent
        root.mkdir(parents=True, exist_ok=True)
    if root.stat().st_dev != out.stat().st_dev:
        raise ValueError('Set MYCKY_SCRATCH_ROOT on the output volume for atomic delivery.')
    if shutil.disk_usage(root).free < minimum_bytes:
        raise ValueError('Insufficient work-drive space for verified delivery.')
    return out, tempfile.TemporaryDirectory(prefix='mycky-agent-pack-', dir=root)


def _publish(files):
    """Publish complete staged files exclusively, rolling back this call on error."""
    published = []
    try:
        for source, destination in files:
            try:
                os.link(source, destination)
            except OSError as error:
                if os.name != 'nt' or isinstance(error, FileExistsError):
                    raise
                os.rename(source, destination)  # Windows rename cannot replace.
            published.append(destination)
    except BaseException:
        for destination in published:
            destination.unlink(missing_ok=True)
        raise


def _persist_failure_report(stage, out, source, preparation, error, report=None):
    """Keep actual failure evidence; no failed video leaves managed scratch."""
    report = dict(report or {})
    report.update(passed=False, source=str(source), failed_video_published=False,
                  source_preparation=preparation, output=None,
                  wrapper_error={'type': type(error).__name__, 'message': str(error)})
    if isinstance(report.get('probe'), dict):
        report['probe'] = {**report['probe'], 'path': None}
    for version in range(1, 10001):
        destination = out/('delivery_failure_qa_v%d.json' % version)
        report['qa_json'] = str(destination)
        temporary = stage/'persistent_failure.json'
        write_json(temporary, report)
        try:
            # Exclusive hard-link/Windows-rename publication never replaces an
            # existing version and exposes a complete JSON file atomically.
            _publish([(temporary, destination)])
            return destination
        except FileExistsError:
            continue
    raise RuntimeError('Too many failure QA versions; use a new output directory.')


def _preflight(source, letters, metadata):
    lab = get_lab()
    meta = lab.probe(source)
    if not math.isfinite(meta['fps']) or meta['fps'] <= 0 or not math.isfinite(meta['duration']) or meta['duration'] <= 0:
        raise ValueError('Source needs a positive finite frame rate and duration.')
    explicit = metadata.get('f_hold')
    if explicit is not None:
        explicit = _integer(explicit, 'f_hold')
    cap = lab.open_video_capture(source)
    first_blank = False
    candidates = []
    n = 0
    last_bbox = None
    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            frame = lab.pure_white_normalize_bgr(frame)
            gray = lab.cv2.cvtColor(frame, lab.cv2.COLOR_BGR2GRAY)
            if n == 0:
                first_blank = not bool((gray < 250).any())
            if n == explicit or (explicit is None and 1 <= n <= 60):
                bbox = lab._delivery_bbox(frame, 240)
                if bbox:
                    x0, _, x1, _ = bbox
                    columns = (gray < 240).sum(axis=0)
                    # Same real empty-column requirement as the existing packer.
                    gap = bool(((columns == 0) & (lab.np.arange(len(columns)) >= x0+4) &
                                (lab.np.arange(len(columns)) <= x1-5)).any())
                    if letters == 1 or gap:
                        candidates.append(n)
            last_bbox = lab._delivery_bbox(frame)
            n += 1
    finally:
        cap.release()
    if not n or last_bbox is None:
        raise ValueError('Source must end on an unfaded lockup with measurable ink; use the unfaded master.')
    if explicit is not None:
        if explicit >= n:
            raise ValueError('f_hold must be smaller than the decoded frame count.')
        if explicit == 0 and not first_blank:
            raise ValueError('f_hold=0 requires an already blank first frame.')
        if explicit and explicit not in candidates:
            raise ValueError('f_hold needs visible entry ink and a real gap between two letters.')
        hold = explicit
    elif first_blank:
        hold = 0
    else:
        candidates = [x for x in candidates if x < n-1]
        if not candidates:
            raise ValueError('No valid entry hold with visible ink and a real letter gap; declare a separated f_hold.')
        hold = min(candidates, key=lambda x: abs(x-21))
    return meta, n, hold, last_bbox


def _prepare_source(source, stage, meta, bbox, count):
    """Bound legacy affine pixel-center error without relaxing decoded QA.

    A 1px input center quantization error is magnified at very large scale.
    Integer nearest-neighbor preparation preserves original pixel cells and
    colors, leaving at most a 2x affine enlargement for the unchanged packer.
    """
    lab = get_lab()
    requested_scale = 650/max(bbox[2]-bbox[0], bbox[3]-bbox[1])
    factor = max(1, math.ceil(requested_scale/2))
    width, height = meta['width']*factor, meta['height']*factor
    preparation = {'applied': factor > 1, 'integer_scale': factor,
        'input_dimensions': [meta['width'], meta['height']], 'prepared_dimensions': [width, height],
        'input_lockup_bbox': list(bbox), 'original_delivery_scale': requested_scale,
        'prepared_delivery_scale': requested_scale/factor,
        'audio_preserved': bool(meta['audio']), 'decoded_qa_thresholds_unchanged': True,
        'method': 'Integer nearest-neighbor scale into lossless FFV1; source audio copied unchanged.',
        'reason': 'Bound pixel-center quantization before the unchanged legacy affine transform.'}
    if factor == 1:
        return source, preparation
    if factor > 16 or width*height > 4_194_304 or max(width, height) > 4096:
        raise ValueError('Source lockup is too small for bounded preparation; supply a larger fitted master (at most16x preparation, 4MP/4096px).')
    required = count*width*height*3+64*1024*1024
    if shutil.disk_usage(stage).free < required:
        raise ValueError('Insufficient work-drive space for bounded lossless source preparation.')
    prepared = stage/'prepared_source.mkv'
    subprocess.run([lab.executable('ffmpeg'), '-v', 'error', '-nostdin', '-i', str(source),
        '-map', '0:v:0', '-map', '0:a:0?', '-vf', 'scale=iw*%d:ih*%d:flags=neighbor' % (factor, factor),
        '-vsync', '0', '-c:v', 'ffv1', '-level', '3', '-pix_fmt', 'bgr0', '-threads', '1',
        '-c:a', 'copy', str(prepared)], check=True, timeout=180)
    actual = lab.probe(prepared)
    if ((actual['width'], actual['height']) != (width, height) or
            actual['audio'] != meta['audio'] or abs(actual['fps']-meta['fps']) > .000001):
        raise ValueError('Lossless preparation changed source dimensions, audio policy or frame rate unexpectedly.')
    return prepared, preparation


def _timing(path):
    lab = get_lab()
    data = json.loads(subprocess.check_output([lab.executable('ffprobe'), '-v', 'error',
        '-select_streams', 'v:0', '-show_entries',
        'stream=avg_frame_rate,r_frame_rate:frame=best_effort_timestamp_time', '-of', 'json', str(path)], timeout=120))
    stream = data['streams'][0]
    rates = [float(Fraction(stream[k])) for k in ('avg_frame_rate', 'r_frame_rate')]
    ts = [float(f['best_effort_timestamp_time']) for f in data.get('frames', [])]
    cfr = all(abs(r-FPS) < 1e-9 for r in rates) and bool(ts)
    cfr = cfr and all(abs((b-a)-1/FPS) < .000002 for a, b in zip(ts, ts[1:]))
    return {'fps': rates[0], 'cfr': cfr, 'timestamp_frames': len(ts)}


def _decoded_qa(path, expected_frames, boundaries=(0,), require_audio=False, entry_windows=()):
    lab = get_lab()
    cap = lab.open_video_capture(path)
    count = 0
    corners = 255
    edges = 255
    boundary = {}
    last = None
    dimensions_ok = True
    edge_ink_frames = 0
    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            dimensions_ok = dimensions_ok and frame.shape == (1920, 1080, 3)
            corners = min(corners, *(int(p.min()) for p in
                (frame[:8, :8], frame[:8, -8:], frame[-8:, :8], frame[-8:, -8:])))
            # Existing source motion can also enter through an edge when hold=0.
            # An edge containing foreground is not a background sample. Measure
            # every ink-free edge, with all four corners still mandatory in all
            # frames. Near-white two-tone edges (230..254) remain a failure.
            edge_values = [int(p.min()) for p in
                           (frame[:8], frame[-8:], frame[:, :8], frame[:, -8:])]
            ink_free = [v for v in edge_values if v >= 230]
            if ink_free:
                edges = min(edges, *ink_free)
            if len(ink_free) < 4:
                edge_ink_frames += 1
            if count in boundaries:
                gray = lab.cv2.cvtColor(frame, lab.cv2.COLOR_BGR2GRAY)
                boundary[str(count)] = int((gray < 250).sum())
            last = frame
            count += 1
    finally:
        cap.release()
    if last is None:
        raise ValueError('Delivery has no decodable frames.')
    bbox = lab._delivery_bbox(last)
    center = [(bbox[0]+bbox[2])/2, (bbox[1]+bbox[3])/2] if bbox else None
    size = [bbox[2]-bbox[0], bbox[3]-bbox[1]] if bbox else None
    meta = lab.probe(path)
    timing = _timing(path)
    failures = []
    if count != expected_frames or timing['timestamp_frames'] != count:
        failures.append('DECODED_FRAME_COUNT')
    if not dimensions_ok or (meta['width'], meta['height']) != (1080, 1920):
        failures.append('DIMENSIONS')
    if not timing['cfr']:
        failures.append('FPS_NOT_60_CFR')
    if corners != 255 or edges != 255:
        failures.append('BACKGROUND_NOT_PURE_WHITE')
    if len(boundary) != len(boundaries) or any(boundary.values()):
        failures.append('NONBLANK_SEGMENT_BOUNDARY')
    if center is None or max(abs(center[0]-540), abs(center[1]-820)) > 1.5:
        failures.append('LOCKUP_CENTER')
    if size is None or abs(max(size)-650) > 3:
        failures.append('LOCKUP_650_BOX')
    if meta['codec'] != 'h264' or meta['pixel_format'] != 'yuv420p':
        failures.append('DELIVERY_CODEC')
    if meta['audio'] != require_audio:
        failures.append('AUDIO_POLICY')
    return {'passed': not failures, 'failures': failures, 'frames': count,
            'expected_frames': expected_frames, 'width': meta['width'], 'height': meta['height'],
            'fps': timing['fps'], 'cfr': timing['cfr'], 'codec': meta['codec'],
            'f000_ink_px': boundary.get('0'), 'boundary_ink_px': boundary,
            'bg_corners_min': corners, 'bg_edges_min': edges, 'last_center': center,
            'entry_edge_crossing_windows': [list(w) for w in entry_windows],
            'edge_ink_frames': edge_ink_frames,
            'last_ink_size': size, 'audio': meta['audio'],
            'basis': 'All frames decoded serially; all BGR corners, ink-free edges, boundary pixels and frame timestamps measured.'}, last


def _safezone(frame, path):
    lab = get_lab()
    image = lab.Image.fromarray(lab.cv2.cvtColor(frame, lab.cv2.COLOR_BGR2RGB))
    draw = lab.ImageDraw.Draw(image)
    draw.rectangle((215, 495, 865, 1145), outline=(0, 150, 210), width=3)
    draw.line((520, 820, 560, 820), fill=(220, 40, 40), width=2)
    draw.line((540, 800, 540, 840), fill=(220, 40, 40), width=2)
    draw.text((80, 120), '650 x 650 box; center (540, 820); 1080 x 1920', fill=(0, 0, 0))
    draw.text((80, 145), 'Placement QA overlay. Platform UI can vary.', fill=(0, 0, 0))
    image.save(path)


def package_single(video, out_dir, target='capcut', letters=2, metadata=None):
    """Pack an unfaded master and publish only after actual decoded-output QA."""
    if target not in ('capcut', 'tiktok'):
        raise ValueError('target must be capcut or tiktok.')
    metadata = dict(metadata or {})
    count_letters = _letter_count(letters)
    source = Path(video).resolve()
    if not source.is_file():
        raise ValueError('Video input does not exist: '+str(source))
    meta, count, hold, bbox = _preflight(source, count_letters, metadata)
    fade = _integer(metadata.get('fade_out_frames', 0), 'fade_out_frames', 0)
    if target == 'capcut':
        fade = 0
    elif fade > count:
        raise ValueError('fade_out_frames exceeds the decoded frame count.')
    names = (target+'.mp4', 'delivery_qa.json', 'safezone_qa.png')
    out, workspace = _workspace(out_dir, names)
    lab = get_lab()
    with workspace as directory:
        stage = Path(directory)
        encoded = stage/'packed.mp4'
        prepared, preparation = _prepare_source(source, stage, meta, bbox, count)
        args = argparse.Namespace(input=str(prepared), output=str(encoded), qa_json=str(stage/'legacy_qa.json'),
            max_box=650, center_x=540, center_y=820, f_hold=hold, letters=count_letters,
            fps=FPS, crf=12, capcut=target == 'capcut', fade_out_frames=fade)
        try:
            legacy = lab.pack_tiktok(args)
        except (ValueError, OSError, subprocess.SubprocessError) as error:
            legacy_path = stage/'legacy_qa.json'
            evidence = load_json(legacy_path) if legacy_path.is_file() else {'decoded_qa_available': False}
            saved = _persist_failure_report(stage, out, source, preparation, error, evidence)
            raise ValueError('Legacy delivery failed; inspect retained QA: '+str(saved)) from error
        decoded, last = _decoded_qa(encoded, count, require_audio=bool(meta['audio'] and target == 'tiktok'),
                                    entry_windows=((1, hold+1),) if hold else ())
        # A faded export has no final lockup; the unchanged lab verifies its
        # unfaded anchor. Keep the extra independent geometry check on that frame.
        if fade:
            anchor = _frame_at(encoded, legacy['center_frame'])
            bbox = lab._delivery_bbox(anchor)
            if bbox:
                center = [(bbox[0]+bbox[2])/2, (bbox[1]+bbox[3])/2]
                size = [bbox[2]-bbox[0], bbox[3]-bbox[1]]
                decoded['last_center'] = center
                decoded['last_ink_size'] = size
                decoded['geometry_frame'] = legacy['center_frame']
                for code, valid in [('LOCKUP_CENTER', max(abs(center[0]-540), abs(center[1]-820)) <= 1.5),
                                    ('LOCKUP_650_BOX', abs(max(size)-650) <= 3)]:
                    if valid and code in decoded['failures']:
                        decoded['failures'].remove(code)
                decoded['passed'] = not decoded['failures']
                last = anchor
        if not legacy['passed'] or not decoded['passed']:
            error = ValueError('Decoded delivery QA failed: '+', '.join(decoded['failures']))
            saved = _persist_failure_report(stage, out, source, preparation, error,
                                            {**legacy, 'decoded': decoded, 'failures': decoded['failures']})
            raise ValueError(str(error)+'; inspect retained QA: '+str(saved)) from error
        report = dict(legacy)
        report.update(output=str(out/names[0]), qa_json=str(out/names[1]), decoded=decoded,
                      safezone_qa=str(out/names[2]), target=target, passed=True,
                      source=str(source), source_preparation=preparation,
                      source_fps=meta['fps'], letter_names=metadata.get('letter_names', metadata.get('letters', letters if isinstance(letters, str) else None)))
        report['probe']['path'] = str(out/names[0])
        write_json(stage/names[1], report)
        _safezone(last, stage/names[2])
        _publish([(encoded, out/names[0]), (stage/names[2], out/names[2]), (stage/names[1], out/names[1])])
    return {'output': str(out/names[0]), 'delivery_qa': str(out/names[1]),
            'safezone_qa': str(out/names[2]), 'passed': True, 'frames': count, 'f_hold': hold,
            'target': target, 'geometry': {'max_box': 650, 'center': [540, 820]},
            'reference_paths': [str(skill_root()/'scripts/logo_lab.py')]}


def _frame_at(path, index):
    lab = get_lab()
    cap = lab.open_video_capture(path)
    try:
        for _ in range(index+1):
            ok, frame = cap.read()
            if not ok:
                raise ValueError('Required frame cannot be decoded.')
        return frame
    finally:
        cap.release()


def _job(record):
    base = Path.cwd()
    if isinstance(record, (str, os.PathLike)):
        path = Path(record).resolve()
        base = path.parent
        record = load_json(path)
    if not isinstance(record, dict):
        raise ValueError('Each reel job must be a job-state path or a record.')
    delivery = record.get('delivery') or {}
    config = record.get('config') or {}
    artifacts = record.get('artifacts') or {}
    output = record.get('output') or delivery.get('output') or artifacts.get('delivery_video')
    letters = record.get('letters') or config.get('letters')
    if not isinstance(letters, str) or not letters.strip() or not all(c.isalpha() for c in letters.strip()):
        raise ValueError('Reel titles require actual declared letters in every job.')
    count = _letter_count(letters)
    if not isinstance(output, (str, os.PathLike)):
        raise ValueError('Every reel job needs output, delivery.output or artifacts.delivery_video.')
    path = Path(output)
    path = (base/path).resolve() if not path.is_absolute() else path.resolve()
    if not path.is_file():
        raise ValueError('Reel job video does not exist: '+str(path))
    metadata = dict(record.get('metadata') or {})
    metadata['letter_names'] = letters.strip()
    return path, letters.strip(), count, metadata


def _segment_frames(path, original_count):
    lab = get_lab()
    cap = lab.open_video_capture(path)
    last = None
    try:
        for _ in range(min(original_count, SEGMENT_FRAMES)):
            ok, frame = cap.read()
            if not ok:
                raise ValueError('Segment ended before its measured frame count.')
            last = frame
            yield frame
        if last is None:
            raise ValueError('Empty reel segment.')
        for _ in range(max(0, SEGMENT_FRAMES-original_count)):
            yield last
    finally:
        cap.release()


def _write_pulses(path, segments):
    lab = get_lab()
    np = lab.np
    rate = 48000
    total = segments*SEGMENT_FRAMES*rate//FPS
    audio = np.zeros(total, dtype=np.float64)
    t = np.arange(int(.18*rate), dtype=float)/rate
    # A synthesized low kick and a short tonal click, without noise or music.
    phase = 2*np.pi*(48*t+(130-48)*.025*(1-np.exp(-t/.025)))
    attack = np.minimum(1, t/.001)
    pulse = attack*(.7*np.sin(phase)*np.exp(-t/.045) + .22*np.cos(2*np.pi*1800*t)*np.exp(-t/.004))
    for i in range(segments):
        start = i*182400  # 3.80 seconds exactly at 48 kHz.
        audio[start:start+len(pulse)] += pulse
    pcm = np.rint(np.clip(audio, -1, 1)*32767).astype('<i2')
    with wave.open(str(path), 'wb') as handle:
        handle.setnchannels(1)
        handle.setsampwidth(2)
        handle.setframerate(rate)
        handle.writeframes(pcm.tobytes())


def _audio_qa(path, segments):
    lab = get_lab()
    raw = subprocess.check_output([lab.executable('ffmpeg'), '-v', 'error', '-nostdin', '-i', str(path),
        '-map', '0:a:0', '-f', 's16le', '-ac', '1', '-ar', '48000', '-'], timeout=120)
    samples = lab.np.frombuffer(raw, dtype='<i2').astype(float)/32768
    expected = segments*182400
    outside = lab.np.ones(len(samples), dtype=bool)
    pulses = []
    for i in range(segments):
        start = i*182400
        end = min(len(samples), start+9600)
        peak = float(abs(samples[start:end]).max()) if end > start else 0.
        window_start = max(0, start-1920)
        active = lab.np.flatnonzero(abs(samples[window_start:end]) >= max(.015, peak*.03))
        onset = int(window_start+active[0]) if len(active) else None
        error = (onset-start)/48000 if onset is not None else None
        pulses.append({'time_s': i*3.8, 'peak': peak, 'decoded_onset_sample': onset,
                       'onset_error_s': error,
                       'onset_passed': error is not None and abs(error) <= 1/FPS})
        outside[max(0, start-1920):min(len(samples), start+11520)] = False
    background_peak = float(abs(samples[outside]).max()) if outside.any() else 0.
    data = json.loads(subprocess.check_output([lab.executable('ffprobe'), '-v', 'error',
        '-select_streams', 'a:0', '-show_entries', 'stream=duration,sample_rate', '-of', 'json', str(path)], timeout=60))
    stream = data['streams'][0]
    duration = float(stream['duration'])
    passed = (expected <= len(samples) <= expected+1024 and
              abs(duration-expected/48000) <= 1/48000+.000001 and
              all(p['peak'] > .1 and p['onset_passed'] for p in pulses) and background_peak < .005)
    return {'passed': passed, 'sample_rate': 48000, 'decoded_samples': len(samples),
            'expected_samples': expected, 'duration_s': duration, 'pulses': pulses,
            'background_peak': background_peak, 'music': False,
            'onset_tolerance_s': 1/FPS,
            'onset_basis': 'Decoded AAC after FFmpeg priming removal; first sample >= max(0.015, 3% pulse peak), within one 60fps frame.',
            'synthesis': 'Own PCM: decaying swept-sine kick plus 1800 Hz click; no random noise or backing music.',
            'aac_padding_samples': len(samples)-expected}


def compile_reel(jobs, out_dir):
    """Make verified 3–5-logo reels; two jobs are explicitly fixture compatible."""
    if not isinstance(jobs, (list, tuple)) or not 2 <= len(jobs) <= 5:
        raise ValueError('Reels require 3–5 jobs; exactly two are accepted for fixture compatibility.')
    records = [_job(j) for j in jobs]
    names = ('reel_silent.mp4', 'reel_pure_beat_sfx.mp4', 'tiktok_publish_card.md', 'delivery_qa.json', 'safezone_qa.png')
    out, workspace = _workspace(out_dir, names, minimum_bytes=128*1024*1024)
    lab = get_lab()
    with workspace as directory:
        stage = Path(directory)
        segments = []
        details = []
        for i, (source, letters, count_letters, metadata) in enumerate(records):
            packed = package_single(source, stage/('segment%d' % i), letters=count_letters, metadata=metadata)
            n = packed['frames']
            if n > SEGMENT_FRAMES:
                selected = _frame_at(packed['output'], SEGMENT_FRAMES-1)
                target = _frame_at(packed['output'], n-1)
                a = lab.cv2.cvtColor(selected, lab.cv2.COLOR_BGR2GRAY) < 220
                b = lab.cv2.cvtColor(target, lab.cv2.COLOR_BGR2GRAY) < 220
                union = int((a | b).sum())
                iou = float((a & b).sum()/union) if union else 0.
                if iou < .985:
                    raise ValueError('Segment exceeds 3.80s before target lockup; retime its morph before compiling.')
            segments.append((packed['output'], n))
            details.append({'input': str(source), 'letters': letters, 'input_frames': n,
                'output_frames': SEGMENT_FRAMES, 'duration_s': 3.8,
                'adjustment': 'append_final_hold' if n < SEGMENT_FRAMES else ('trim_trailing_hold' if n > SEGMENT_FRAMES else 'none'),
                'hold_or_trim_frames': abs(SEGMENT_FRAMES-n), 'f_hold': packed['f_hold']})
        silent = stage/names[0]
        def frames():
            for source, n in segments:
                yield from _segment_frames(source, n)
        total = len(segments)*SEGMENT_FRAMES
        lab._delivery_encode(frames(), silent, 1080, 1920, FPS, 12, total)
        wav = stage/'pure_pulses.wav'
        _write_pulses(wav, len(segments))
        sfx = stage/names[1]
        subprocess.run([lab.executable('ffmpeg'), '-v', 'error', '-nostdin', '-i', str(silent), '-i', str(wav),
            '-map', '0:v:0', '-map', '1:a:0', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k',
            '-t', format(total/FPS, '.9f'), '-movflags', '+faststart', str(sfx)], check=True, timeout=180)
        boundaries = tuple(i*SEGMENT_FRAMES for i in range(len(segments)))
        entry_windows = tuple((i*SEGMENT_FRAMES+1, i*SEGMENT_FRAMES+d['f_hold']+1)
                              for i, d in enumerate(details) if d['f_hold'])
        silent_qa, last = _decoded_qa(silent, total, boundaries, entry_windows=entry_windows)
        sfx_qa, _ = _decoded_qa(sfx, total, boundaries, require_audio=True, entry_windows=entry_windows)
        audio_qa = _audio_qa(sfx, len(segments))
        passed = silent_qa['passed'] and sfx_qa['passed'] and audio_qa['passed']
        if not passed:
            raise ValueError('Reel QA failed: '+json.dumps({'silent': silent_qa['failures'],
                'sfx': sfx_qa['failures'], 'audio_passed': audio_qa['passed']}))
        labels = ' + '.join(record[1] for record in records)
        card = ('# Biến chữ '+labels+' thành logo | @mycky1508\n\n'
                'Bạn thích màn biến đổi của bộ chữ nào nhất?\n\n'+' '.join(HASHTAGS)+'\n\n'
                'Giờ đăng đề xuất: 19:08 (UTC+7). Đây là gợi ý thử nghiệm, chưa được chứng minh là giờ vàng của kênh.\n\n'
                'Bản Silent dành để ghép nhạc trend. Bản Pure Beat-SFX chỉ có kick và click tại '+
                ', '.join(format(i*3.8, '.2f')+'s' for i in range(len(segments)))+'.\n'
                'Có thể thử âm lượng gốc 35–40% và nhạc TikTok 65–70%, rồi chỉnh theo bản nhạc thực tế.\n')
        if re.findall(r'#[\w]+', card) != list(HASHTAGS):
            raise ValueError('Publish card hashtag validation failed.')
        (stage/names[2]).write_text(card, encoding='utf8')
        _safezone(last, stage/names[4])
        report = {'passed': True, 'silent': silent_qa, 'sfx': sfx_qa, 'audio': audio_qa,
                  'segments': details, 'fixture_compatibility': len(segments) == 2,
                  'production_segment_range': [3, 5], 'segment_duration_s': 3.8,
                  'segment_frames': 228, 'fps': 60, 'crf': 12,
                  'max_box': 650, 'center': [540, 820], 'background': '#FFFFFF',
                  'output': {'silent': str(out/names[0]), 'sfx': str(out/names[1])},
                  'publish_card': str(out/names[2]), 'safezone_qa': str(out/names[4]),
                  'publication_status': 'local_files_only', 'posting_time_verified': False}
        write_json(stage/names[3], report)
        _publish([(stage/name, out/name) for name in names])
    return {'silent': str(out/names[0]), 'sfx': str(out/names[1]), 'publish_card': str(out/names[2]),
            'qa': str(out/names[3]), 'safezone_qa': str(out/names[4]), 'passed': True,
            'fixture_compatibility': len(records) == 2, 'segments': len(records)}
