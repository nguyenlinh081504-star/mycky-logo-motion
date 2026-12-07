"""Bounded, append-only technical episodes and explicit anti-pattern retrieval."""
from __future__ import annotations

import json
import math
import os
from pathlib import Path
import re
import tempfile


SEED_DIRECTORY = Path(__file__).resolve().parent / 'memory'
MAX_RECORD_BYTES = 1_000_000
MAX_MEMORY_BYTES = 64_000_000


def validate_finite(value, depth=0):
    """Reject non-JSON numbers and unbounded user-supplied structures early."""
    if depth > 30:
        raise ValueError('JSON nesting exceeds 30 levels')
    if isinstance(value, float) and not math.isfinite(value):
        raise ValueError('All numeric values must be finite')
    if isinstance(value, (list, tuple, dict)):
        if len(value) > 10000:
            raise ValueError('JSON collection exceeds 10000 entries')
        for item in (value.values() if isinstance(value, dict) else value):
            validate_finite(item, depth + 1)
    elif isinstance(value, str) and len(value) > MAX_RECORD_BYTES:
        raise ValueError('JSON string exceeds size limit')


def _letters(anatomy):
    return ''.join(re.findall('[A-Z]', str(anatomy.get('letters', '')).upper()))


def _bounded_number(value, name, low=0.0, high=1e9):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not low <= value <= high:
        raise ValueError(name + ' is outside finite bounds')
    return float(value)


def _read_lines(path):
    if not path.exists():
        return []
    if path.stat().st_size > MAX_MEMORY_BYTES:
        raise ValueError('Memory file exceeds 64 MB; select a bounded archive')
    records = []
    with path.open(encoding='utf-8') as handle:
        for index, line in enumerate(handle, 1):
            if not line.strip():
                continue
            if len(line.encode('utf-8')) > MAX_RECORD_BYTES:
                raise ValueError('Memory record exceeds 1 MB')
            try:
                value = json.loads(line)
                validate_finite(value)
            except (ValueError, TypeError) as error:
                raise ValueError(f'Invalid memory record at {path.name}:{index}') from error
            if not isinstance(value, dict):
                raise ValueError('Memory records must be JSON objects')
            records.append(value)
            if len(records) > 100000:
                raise ValueError('Memory exceeds 100000 records')
    return records


def _core_bbox(anatomy):
    regions = anatomy.get('regions')
    if isinstance(regions, dict) and isinstance(regions.get('emblem_core_bbox'), list) and len(regions['emblem_core_bbox']) == 4:
        return regions['emblem_core_bbox']
    return anatomy.get('ink_bbox') or [0, 0, 1, 1]


def _core_component_count(anatomy):
    regions = anatomy.get('regions')
    if isinstance(regions, dict) and isinstance(regions.get('emblem_core_ids'), list) and regions['emblem_core_ids']:
        return len(regions['emblem_core_ids'])
    return len(anatomy.get('connected_components', []))


def _similarity(left, right):
    def relative(a, b):
        return 1.0 - min(1.0, abs(a - b) / max(abs(a), abs(b), 1.0))

    def aspect(a):
        box = _core_bbox(a)
        return float(box[2]) / max(float(box[3]), 1.0)

    a_angles = set(left.get('dominant_angles_deg', []))
    b_angles = set(right.get('dominant_angles_deg', []))
    union = a_angles | b_angles
    a_halo = bool(left.get('protected_halo_gaps'))
    b_halo = bool(right.get('protected_halo_gaps'))
    basis = {
        'letters': float(bool(_letters(left)) and _letters(left) == _letters(right)),
        'counter_count': relative(float(left.get('counters_count', 0)), float(right.get('counters_count', 0))),
        'component_count': relative(float(_core_component_count(left)), float(_core_component_count(right))),
        'aspect_ratio': relative(aspect(left), aspect(right)),
        'stroke_contrast': relative(float(left.get('stroke_contrast_ratio', 1)), float(right.get('stroke_contrast_ratio', 1))),
        'angles': len(a_angles & b_angles) / len(union) if union else 0.0,
        'brand_vibe': float(left.get('brand_vibe') == right.get('brand_vibe')),
        'halo_parity': float(a_halo == b_halo),
        'emblem_core_scoped': bool(isinstance(left.get('regions'), dict) or isinstance(right.get('regions'), dict)),
    }
    weights = {
        'letters': .15,
        'counter_count': .20,
        'component_count': .10,
        'aspect_ratio': .15,
        'stroke_contrast': .15,
        'angles': .12,
        'brand_vibe': .08,
        'halo_parity': .05,
    }
    return sum(basis[key] * weight for key, weight in weights.items()), basis


def _v8_antipattern_applicable(rule_id, anatomy, letters):
    """Lọc tinh gọn AP07..AP12 theo đúng giải phẫu đo được để không bơm nhầm luật khung/wordmark/bowl vào logo đơn nét."""
    flags = anatomy.get('dna_flags') if isinstance(anatomy.get('dna_flags'), dict) else {}
    regions = anatomy.get('regions') if isinstance(anatomy.get('regions'), dict) else {}
    has_v8_dna = bool(flags or regions)
    counters = int(anatomy.get('counters_count', 0))
    halo_n = len(anatomy.get('protected_halo_gaps', []))
    contrast = float(anatomy.get('stroke_contrast_ratio', 1.0))
    v_stem = bool(anatomy.get('has_vertical_stem', False))
    has_frame = bool(flags.get('has_outer_frame') or int(regions.get('outer_ring_count', 0)) > 0)
    has_wm = bool(
        flags.get('has_wordmark')
        or regions.get('wordmark_line1_ids')
        or anatomy.get('annotations', {}).get('wordmark')
    )
    is_serif_or_halo = bool(
        flags.get('is_high_contrast_serif')
        or flags.get('has_protected_halo_gaps')
        or contrast >= 1.8
        or halo_n >= 1
    )
    closed_letters = bool(set(letters) & set('DABHRNPOQG'))
    bowl_letters = bool(set(letters) & set('DBPR'))
    gates = {
        'AP07': (
            bool(flags.get('has_closed_counters') or is_serif_or_halo or (counters > 0 and closed_letters)),
            'dna:closed_counters_or_serif',
        ),
        'AP08': (
            bool(v_stem and (flags.get('has_closed_counters') or is_serif_or_halo or bowl_letters)),
            'dna:stem_bowl_polar_overlap',
        ),
        'AP09': (
            bool(is_serif_or_halo or has_frame),
            'dna:reconstructed_stem_lock',
        ),
        'AP10': (
            bool(is_serif_or_halo or halo_n >= 1),
            'dna:sequential_pull_before_swash',
        ),
        'AP11': (
            bool(has_frame),
            'dna:outer_frame_cw_12h',
        ),
        'AP12': (
            bool(has_wm or is_serif_or_halo or has_v8_dna),
            'dna:wordmark_and_full_range_bt709',
        ),
    }
    return gates.get(rule_id, (True, 'global'))


class MemoryStore:
    def __init__(self, directory=None):
        if directory is not None:
            self.directory = Path(directory)
        elif os.environ.get('MYCKY_AGENT_MEMORY_DIR'):
            self.directory = Path(os.environ['MYCKY_AGENT_MEMORY_DIR'])
        elif os.name == 'nt' and Path('D:/').is_dir():
            self.directory = Path('D:/DỮ LIỆU DÀNH CHO AI/_work/MYCKY_AGENT_MEMORY')
        else:
            self.directory = Path(os.environ.get('TMPDIR') or tempfile.gettempdir()) / 'mycky-agent-memory'

    def find_similar_jobs(self, anatomy, limit=3):
        validate_finite(anatomy)
        if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= 20:
            raise ValueError('Memory retrieval limit must be 1..20')
        matches = []
        for record in _read_lines(self.directory / 'job_history.jsonl'):
            if record.get('qa_passed') is not True or not isinstance(record.get('anatomy'), dict):
                continue
            raw_score, basis = _similarity(anatomy, record['anatomy'])
            repairs = record.get('repair_history', [])
            failed_rounds = sum(
                1 for r in (repairs if isinstance(repairs, list) else [])
                if isinstance(r, dict) and str(r.get('status', '')).lower() in {'failed', 'needs_render_input'}
            )
            penalty = min(0.06, 0.02 * failed_rounds)
            adjusted = max(0.0, min(1.0, raw_score - penalty))
            basis = dict(basis, failed_repair_rounds=failed_rounds, repair_penalty=round(penalty, 6))
            matches.append(dict(record, similarity=round(adjusted, 6), similarity_basis=basis))
        return sorted(matches, key=lambda item: (-item['similarity'], str(item.get('job_id', ''))))[:limit]

    def load_all_antipatterns(self):
        custom_path = self.directory / 'anti_patterns.jsonl'
        rules = {r['id']: r for r in _read_lines(SEED_DIRECTORY / 'anti_patterns.jsonl')}
        if custom_path.resolve() != (SEED_DIRECTORY / 'anti_patterns.jsonl').resolve():
            rules.update({r['id']: r for r in _read_lines(custom_path)})
        return [rule for _, rule in sorted(rules.items())]

    def get_relevant_antipatterns(self, anatomy):
        validate_finite(anatomy)
        letters = _letters(anatomy)
        selected = []
        for rule in self.load_all_antipatterns():
            rid = rule.get('id', '')
            scope = rule.get('scope')
            if scope == 'letter_pair':
                if letters in rule.get('letter_pairs', []):
                    selected.append(dict(rule, relevance_basis='explicit_letter_pair:' + letters))
            elif scope == 'global':
                ok, basis = _v8_antipattern_applicable(rid, anatomy, letters)
                if ok:
                    selected.append(dict(rule, relevance_basis=basis))
        return selected

    def record_success(self, record):
        if not isinstance(record, dict):
            raise ValueError('Episode must be an object')
        validate_finite(record)
        required = {'job_id', 'anatomy', 'formula_ids', 'final_iou', 'repair_history', 'qa_passed', 'validation_status'}
        if not required.issubset(record):
            raise ValueError('Episode missing: ' + ', '.join(sorted(required - record.keys())))
        if record['qa_passed'] is not True:
            raise ValueError('Only qa_passed=true episodes may be appended')
        if not isinstance(record['anatomy'], dict) or not isinstance(record['repair_history'], list):
            raise ValueError('Episode anatomy/repair_history must be structured')
        if not isinstance(record['job_id'], str) or not record['job_id'].strip() or len(record['job_id']) > 200:
            raise ValueError('job_id must be a nonempty string up to 200 characters')
        if not isinstance(record['formula_ids'], list) or not record['formula_ids'] or any(not re.fullmatch(r'F\d{2}', str(x)) for x in record['formula_ids']):
            raise ValueError('formula_ids must contain explicit Fxx catalog IDs')
        _bounded_number(record['final_iou'], 'final_iou', .985, 1.0)
        if not isinstance(record['validation_status'], str) or not record['validation_status'].strip() or len(record['validation_status']) > 200:
            raise ValueError('validation_status must be an explicit nonempty status up to 200 characters')
        status = record['validation_status']
        client_claim = 'client' in status.lower() and status.lower() not in {'not_client_validated', 'client_validation_pending'}
        if (client_claim or record.get('client_validated') is True) and not (
                record.get('client_validated') is True and record.get('client_validation_evidence')):
            raise ValueError('Client validation requires an explicit flag and evidence')
        stored = {key: value for key, value in record.items() if key not in {'memory_path', 'already_recorded'}}
        stored.setdefault('client_validated', False)
        path = self.directory / 'job_history.jsonl'
        matching = [item for item in _read_lines(path) if item.get('job_id') == stored['job_id']]
        for existing in matching:
            existing.setdefault('client_validated', False)
            if existing != stored:
                raise ValueError('job_id already records a different successful episode; use a new job_id')
        if matching:
            return dict(matching[0], memory_path=str(path.resolve()), already_recorded=True)
        encoded = json.dumps(stored, ensure_ascii=False, allow_nan=False, separators=(',', ':')) + '\n'
        if len(encoded.encode('utf-8')) > MAX_RECORD_BYTES:
            raise ValueError('Episode exceeds 1 MB')
        self.directory.mkdir(parents=True, exist_ok=True)
        if path.exists() and path.stat().st_size + len(encoded.encode('utf-8')) > MAX_MEMORY_BYTES:
            raise ValueError('Memory would exceed 64 MB')
        # Append only; no rewrite, truncation, or inferred client approval.
        with path.open('a', encoding='utf-8', newline='\n') as handle:
            handle.write(encoded)
            handle.flush()
        return dict(stored, memory_path=str(path.resolve()), already_recorded=False)


def find_similar_jobs(anatomy, directory=None, limit=3):
    return MemoryStore(directory).find_similar_jobs(anatomy, limit)


def get_relevant_antipatterns(anatomy, directory=None):
    return MemoryStore(directory).get_relevant_antipatterns(anatomy)
