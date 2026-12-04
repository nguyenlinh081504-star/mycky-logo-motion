"""Evidence-ranked formula proposals with rotation gates and explicit provenance."""
from __future__ import annotations

import json
from pathlib import Path
import re

from .common import skill_root, write_json
from . import memory_store


WEIGHTS = {'fit': .30, 'anatomy': .25, 'clean': .20, 'pacing': .15, 'style': .10}
INVARIANTS = ['measured_source_and_target_artwork_only', 'no_font_substitution',
              'no_hidden_contour_inference_from_letter_names', 'static_registration_before_render',
              'counter_topology_and_protected_halo_gaps_preserved',
              'punch_only_after_stem_overlap_iou_equals_1', 'native_vector_or_sdf_morph_no_minterpolate',
              'blank_f000_and_pure_white_255_background', 'final_target_registered_iou_gte_0.985']


def _number(value, name, minimum=0, maximum=1):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not minimum <= value <= maximum:
        raise ValueError(name + ' is outside its finite measurement bounds')
    return float(value)


def _validate(anatomy):
    if not isinstance(anatomy, dict):
        raise ValueError('anatomy must be a JSON object')
    memory_store.validate_finite(anatomy)
    for dimension in ('width', 'height'):
        if dimension in anatomy:
            _number(anatomy[dimension], dimension, 2, 16_000_000)
    if anatomy.get('width', 2) * anatomy.get('height', 2) > 16_000_000:
        raise ValueError('Artwork exceeds 16000000 pixels')
    if not isinstance(anatomy.get('annotations', {}), dict):
        raise ValueError('annotations must be an object')
    if not isinstance(anatomy.get('symmetry_proof', {}), dict):
        raise ValueError('symmetry_proof must be an object')
    for key, value in anatomy.get('symmetry_proof', {}).items():
        _number(value, key)
    for key in ('stroke_contrast_ratio', 'corner_sharpness'):
        if key in anatomy:
            _number(anatomy[key], key, 0, 10000 if key == 'stroke_contrast_ratio' else 1)
    parts = anatomy.get('connected_components', [])
    if not isinstance(parts, list) or len(parts) > 10000:
        raise ValueError('connected_components must be a bounded list')
    for part in parts:
        if not isinstance(part, dict):
            raise ValueError('Each component must be an object')
        _number(part.get('area', 0), 'component area', 0, 16_000_000)
    for key in ('dominant_angles_deg', 'slanted_angles_deg'):
        if not isinstance(anatomy.get(key, []), list):
            raise ValueError(key + ' must be a list')
        for angle in anatomy.get(key, []):
            _number(angle, 'tangent angle', -90, 90)


def _letters(value):
    if not isinstance(value, str) or len(value) > 200:
        raise ValueError('letters must be a string up to 200 characters')
    return ''.join(re.findall('[A-Z]', value.upper()))


def _catalog():
    # This one exact existing resource is enough; no full playbook/context dump.
    path = skill_root() / 'references' / 'formulas.json'
    with path.open(encoding='utf-8') as handle:
        catalog = json.load(handle)
    return catalog['formulas'], catalog.get('dayu_source_formula_id_map', {})


def _rejection(fid, metric, value, requirement, message):
    return {'id': fid, 'formula_id': fid, 'metric': metric, 'observed': value,
            'required': requirement, 'reason': message,
            'reference_paths': ['skills/mycky-logo-motion/references/formulas.json']}


def _gates(formula, anatomy, letters):
    fid = formula['id']
    proof = anatomy.get('symmetry_proof', {})
    radial = {'F24': 'rot120_iou', 'F25': 'rot90_iou'}
    if fid in radial:
        key = radial[fid]
        value = float(proof.get(key, 0))
        if value < .90:
            return _rejection(fid, key, value, '>= 0.90', f'{key} = {value:.4f} < 0.90; flip symmetry does not prove radial modules')
    elif formula.get('requires_repeated_module'):
        value = max([float(proof.get(f'rot{d}_iou', 0)) for d in (90, 120, 180)])
        if value < .90:
            return _rejection(fid, 'rotation_iou', value, '>= 0.90', f'max rotation_iou = {value:.4f} < 0.90; flips alone are insufficient')
    # Canonical F43 remains distinct from Dayu source F43 (canonical F74).
    if fid == 'F43' or fid in ('F74', 'F78'):
        if not anatomy.get('has_vertical_stem', False):
            return _rejection(fid, 'has_vertical_stem', False, True,
                              'has_vertical_stem = false (0 measured vertical stems); shared-stem formula cannot pass')
    if fid == 'F74' and letters == 'HA' and not anatomy.get('slanted_angles_deg'):
        return _rejection(fid, 'slanted_angle_count', 0, '>= 1', 'slanted_angle_count = 0 < 1; shear angle is not measurable')
    return None


def _beats(anatomy):
    parts = anatomy.get('connected_components', [])
    largest = max([float(p.get('area', 0)) for p in parts], default=0)
    accents = [p for p in parts if 0 < float(p.get('area', 0)) < largest * .12]
    annotations = anatomy.get('annotations', {})
    negative = bool(annotations.get('coffee_bean_punch') or annotations.get('negative_space_reveal') or annotations.get('negative_space_regions'))
    accent_ids = [p.get('id', index + 1) for index, p in enumerate(accents)]
    core_ids = [p.get('id', index + 1) for index, p in enumerate(parts) if p not in accents]
    beats = [{'beat': 1, 'type': 'Core Letter Morph', 'component_ids': core_ids,
              'basis': 'largest visible component and components at least 12% of its area',
              'requires_measured_source_target_correspondence': True}]
    if accents or negative:
        beats.append({'beat': 2, 'type': 'Accent / Negative-Space Reveal', 'component_ids': accent_ids,
                      'after': 1, 'negative_space_annotated': negative,
                      'basis': {'largest_component_area': largest, 'strict_area_ratio_threshold': .12,
                                'accent_area_ratios': [round(float(p['area']) / largest, 6) for p in accents],
                                'negative_space_source': 'explicit_annotation' if negative else None}})
    beats.append({'beat': 3, 'type': 'Wordmark Lockup', 'after': 2 if len(beats) == 2 else 1,
                  'basis': 'wordmark stage is separate from icon/accent; requires supplied wordmark artwork',
                  'artwork_status': 'annotated' if annotations.get('wordmark') else 'requires_artwork_if_wordmark_requested'})
    return beats


def _pair_formula(letters):
    return {'KD': 'F74', 'HA': 'F74', 'CL': 'F75', 'MT': 'F76', 'L': 'F77',
            'DD': 'F78', 'DL': 'F78', 'VM': 'F79', 'XY': 'F79', 'KM': 'F79'}.get(letters)


def _stroke_map(anatomy, letters, pair_allowed):
    measured = anatomy.get('annotations', {}).get('stroke_correspondences', [])
    by_pair = {
        'VM': [('M bottom-left terminal', 'RETRACT_TO_SERIF')],
        'XY': [('Y lower stem', 'RETRACT_TO_ZERO')],
        'KD': [('second proposed shared stem', 'SLIDE_ABSORB'), ('proposed inner region', 'PUNCH_HOLLOW')],
        'HA': [('proposed upright leg', 'SHEAR_THEN_ABSORB'), ('proposed coincident leg', 'SLIDE_ABSORB')],
        'DD': [('proposed second D module', 'FLIP_3D_Y'), ('proposed shared stem', 'SLIDE_ABSORB')],
        'DL': [('proposed D module', 'FLIP_3D_Y'), ('proposed shared stem', 'SLIDE_ABSORB')],
        'CL': [('proposed outer shell', 'DETACH_MIGRATE')],
        'MT': [('proposed T axis', 'SLIDE_ABSORB')],
        'L': [('supplied block/calligraphic artwork pair', 'FADE_SWAP_DRAWON')],
        'KM': [('proposed M stem', 'SLIDE_ABSORB')],
    }
    proposal = by_pair.get(letters, []) if pair_allowed else []
    if not proposal:
        proposal = [('visible component boundaries', 'MEASURED_CONTOUR_MORPH')]
    rows = []
    for index, (label, operator) in enumerate(proposal, 1):
        parameters = {}
        if operator == 'SHEAR_THEN_ABSORB':
            angles = anatomy.get('slanted_angles_deg', [])
            parameters['targetAngleDeg'] = min(angles, key=abs) if angles else None
            parameters['angle_basis'] = 'measured slanted tangent relative to vertical; verify source-target section assignment'
        rows.append({'stroke_id': f'proposal_{index}', 'label': label, 'operator': operator,
                     'parameters': parameters,
                     'status': 'proposed_requires_measured_correspondence',
                     'hidden_contour_inferred': False,
                     'provenance': {'kind': 'explicit_letter_pair_lesson' if letters in by_pair and pair_allowed else 'visible_geometry_only',
                                    'letters_supplied': letters, 'canonical_formula_id': _pair_formula(letters) if pair_allowed else None,
                                    'measured_correspondence_supplied': bool(measured),
                                    'claim_boundary': 'Substroke names are proposals; letter names do not prove ownership, anchors, or hidden contours.'},
                     'precondition': 'stem_overlap_iou == 1.0' if operator == 'PUNCH_HOLLOW' else 'measured source/target contour correspondence and junction ownership'})
    return rows


def _scores(formula, anatomy, letters, memories):
    fid, features = formula['id'], formula.get('features', [])
    annotation = anatomy.get('annotations', {})
    counter = int(anatomy.get('counters_count', 0))
    vertical = bool(anatomy.get('has_vertical_stem'))
    repeated = max([float(anatomy.get('symmetry_proof', {}).get(f'rot{d}_iou', 0)) for d in (90, 120, 180)]) >= .90
    signals = {'counter': counter > 0, 'counters': counter > 0, 'stem': vertical,
               'shared-stroke': vertical, 'shared_stroke': vertical,
               'radial': repeated, 'threefold': anatomy.get('symmetry_proof', {}).get('rot120_iou', 0) >= .90,
               'serif': anatomy.get('stroke_contrast_ratio', 1) >= 2,
               'block': anatomy.get('corner_sharpness', 0) >= .70}
    matches = [f for f in features if signals.get(f, False) or (f.upper() == letters and bool(letters))]
    pair_match = fid == _pair_formula(letters)
    coverage = len(matches) / max(len(features), 1)
    memory_support = max([float(m['similarity']) for m in memories if fid in m.get('formula_ids', [])], default=0)
    # Fit is explicitly a proxy unless a caller supplied a measured registration.
    static_iou = annotation.get('static_fit_iou')
    if static_iou is not None:
        fit = 100 * _number(static_iou, 'static_fit_iou')
        fit_basis = {'kind': 'caller_annotated_registration_iou', 'value': static_iou}
    else:
        fit = min(85.0, 35 + 30 * coverage + 15 * int(pair_match) + 5 * memory_support)
        fit_basis = {'kind': 'anatomy_applicability_proxy_not_registered_fit', 'matched_features': matches,
                     'coverage': round(coverage, 6), 'explicit_pair_lesson_match': pair_match}
    anatomical = min(100.0, 30 + 45 * coverage + 25 * int(pair_match))
    gap_count = len(anatomy.get('protected_halo_gaps', []))
    clean = max(25.0, 90 - 3 * min(counter, 8) - 2 * min(gap_count, 12))
    vibe = anatomy.get('brand_vibe', 'modern_minimal')
    preferred = (vibe == 'luxury_serif' and ('serif' in features or fid in ('F01', 'F43', 'F74', 'F79'))) or (
        vibe == 'modern_minimal' and (1 <= int(fid[1:]) <= 16 or fid in ('F43', 'F74', 'F79'))) or (
        vibe == 'bold_crest' and fid in ('F44', 'F45', 'F75', 'F76'))
    pacing = 90.0 if preferred else 70.0
    style = 95.0 if preferred else 55.0
    scores = {'fit': round(fit, 4), 'anatomy': round(anatomical, 4), 'clean': clean, 'pacing': pacing, 'style': style}
    basis = {'fit': fit_basis, 'anatomy': {'matched_features': matches, 'features_considered': features,
                                        'pair_lesson_match': pair_match},
             'clean': {'counters_count': counter, 'protected_halo_gap_count': gap_count,
                       'meaning': 'topology burden estimate, not rendered cleanliness validation'},
             'pacing': {'brand_vibe': vibe, 'preferred_family': bool(preferred)},
             'style': {'brand_vibe': vibe, 'geometry_heuristic_only': True},
             'memory_support': round(memory_support, 6)}
    return scores, basis


def route_formulas(anatomy, memory_dir=None, letters=None, out_dir=None):
    _validate(anatomy)
    anatomy = dict(anatomy)
    letters = _letters(anatomy.get('letters', '') if letters is None else letters)
    anatomy['letters'] = letters
    # Retrieve both resources before inspecting/scoring the formula catalog.
    memories = memory_store.find_similar_jobs(anatomy, directory=memory_dir)
    antipatterns = memory_store.get_relevant_antipatterns(anatomy, directory=memory_dir)
    formulas, aliases = _catalog()
    rejected, eligible = [], []
    for formula in formulas:
        rejection = _gates(formula, anatomy, letters)
        if rejection:
            rejected.append(rejection)
        else:
            eligible.append(formula)
    rejected_ids = {item['id'] for item in rejected}
    pair = _pair_formula(letters)
    pair_allowed = pair not in rejected_ids
    stroke_map = _stroke_map(anatomy, letters, pair_allowed)
    candidates = []
    durations = {'luxury_serif': [1.15, 1.35], 'modern_minimal': [.95, 1.15], 'bold_crest': [.85, 1.05]}
    for formula in eligible:
        scores, basis = _scores(formula, anatomy, letters, memories)
        fid = formula['id']
        formula_ids = [fid] + ([pair] if pair and pair_allowed and pair != fid else [])
        candidates.append({'id': fid, 'name': formula['name'], 'formula_ids': formula_ids,
                           'source_formula_id': formula.get('source_formula_id'),
                           'source_formula_namespace': 'Dayu' if formula.get('source_formula_id') else 'canonical_catalog',
                           'score': round(sum(scores[key] * WEIGHTS[key] for key in WEIGHTS), 4),
                           'scores': scores, 'observed_basis': basis,
                           'operators': list(dict.fromkeys(row['operator'] for row in stroke_map)),
                           'stroke_map': [dict(row) for row in stroke_map], 'invariants': list(INVARIANTS),
                           'morph_duration_range_s': durations.get(anatomy.get('brand_vibe'), [.95, 1.15]),
                           'status': 'proposal_requires_measured_registration_and_render_qa',
                           'reference_paths': ['skills/mycky-logo-motion/references/formulas.json', 'agent/formula_router.py']})
    candidates.sort(key=lambda c: (-c['score'], c['id']))
    if len(candidates) > 3:
        cutoff = candidates[2]['score']
        for candidate in candidates[3:]:
            rejected.append(_rejection(candidate['id'], 'weighted_score', candidate['score'],
                                       f'top3 cutoff {cutoff:.4f}',
                                       f'weighted_score = {candidate["score"]:.4f} <= top3 cutoff {cutoff:.4f}; '
                                       'ties resolved by canonical formula ID'))
    report = {'letters': letters, 'candidates': candidates[:3], 'counterfactual_rejections': rejected,
              'beats': _beats(anatomy), 'invariants': list(INVARIANTS), 'score_weights': WEIGHTS,
              'source_formula_aliases': aliases,
              'alias_policy': 'Only Dayu source IDs F43–F48 map to canonical F74–F79; canonical F43–F48 retain their own entries.',
              'memory_context': {'similar_jobs': memories, 'anti_patterns': antipatterns},
              'reasoning_order': ['retrieve_memory', 'measurements_hard_gates', 'weighted_ranking', 'beat_decomposition'],
              'claim_boundary': 'Rankings and substroke assignments are engineering proposals; topology/ownership and aesthetics need measured correspondence and playback review.',
              'reference_paths': ['skills/mycky-logo-motion/references/formulas.json', 'agent/formula_router.py',
                                  'agent/memory/anti_patterns.jsonl']}
    memory_store.validate_finite(report)
    if out_dir is not None:
        write_json(Path(out_dir) / '03_motion_contract.json', report)
    return report
