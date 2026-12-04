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


def _similarity(left, right):
    def relative(a, b):
        return 1.0 - min(1.0, abs(a - b) / max(abs(a), abs(b), 1.0))
    def aspect(a):
        box = a.get('ink_bbox') or [0, 0, 1, 1]
        return float(box[2]) / max(float(box[3]), 1.0)
    a_angles = set(left.get('dominant_angles_deg', []))
    b_angles = set(right.get('dominant_angles_deg', []))
    union = a_angles | b_angles
    basis = {
        'letters': float(bool(_letters(left)) and _letters(left) == _letters(right)),
        'counter_count': relative(float(left.get('counters_count', 0)), float(right.get('counters_count', 0))),
        'component_count': relative(len(left.get('connected_components', [])), len(right.get('connected_components', []))),
        'aspect_ratio': relative(aspect(left), aspect(right)),
        'stroke_contrast': relative(float(left.get('stroke_contrast_ratio', 1)), float(right.get('stroke_contrast_ratio', 1))),
        'angles': len(a_angles & b_angles) / len(union) if union else 0.0,
        'brand_vibe': float(left.get('brand_vibe') == right.get('brand_vibe')),
    }
    weights = {'letters': .15, 'counter_count': .20, 'component_count': .10, 'aspect_ratio': .15,
               'stroke_contrast': .15, 'angles': .15, 'brand_vibe': .10}
    return sum(basis[key] * weight for key, weight in weights.items()), basis


class MemoryStore:
    def __init__(self, directory=None):
        if directory is not None:
            self.directory = Path(directory)
        elif os.environ.get('MYCKY_AGENT_MEMORY_DIR'):
            self.directory = Path(os.environ['MYCKY_AGENT_MEMORY_DIR'])
        elif os.name == 'nt':
            if not Path('D:/').is_dir():
                raise ValueError('Default private memory requires drive D:. Set MYCKY_AGENT_MEMORY_DIR to an explicitly chosen writable location.')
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
            score, basis = _similarity(anatomy, record['anatomy'])
            matches.append(dict(record, similarity=round(score, 6), similarity_basis=basis))
        return sorted(matches, key=lambda item: (-item['similarity'], str(item.get('job_id', ''))))[:limit]

    def get_relevant_antipatterns(self, anatomy):
        validate_finite(anatomy)
        custom_path = self.directory / 'anti_patterns.jsonl'
        # A private episode directory still inherits the tracked safety lessons.
        rules = {r['id']: r for r in _read_lines(SEED_DIRECTORY / 'anti_patterns.jsonl')}
        if custom_path.resolve() != (SEED_DIRECTORY / 'anti_patterns.jsonl').resolve():
            rules.update({r['id']: r for r in _read_lines(custom_path)})
        letters = _letters(anatomy)
        return [dict(rule, relevance_basis='global' if rule.get('scope') == 'global' else 'explicit_letter_pair:' + letters)
                for _, rule in sorted(rules.items())
                if rule.get('scope') == 'global' or letters in rule.get('letter_pairs', [])]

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
