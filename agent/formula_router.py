"""Evidence-ranked formula proposals with V8 archetype routing, V9 taste & reflection recall, and phase blueprints."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import sys

if __package__ in (None, ''):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    __package__ = 'agent'

from .common import load_json, skill_root, write_json
from . import memory_store


WEIGHTS = {'fit': .30, 'anatomy': .25, 'clean': .20, 'pacing': .15, 'style': .10}
INVARIANTS = [
    'measured_source_and_target_artwork_only',
    'opening_font_locked_spotify_mix_ui_bold_equal_cap_height',
    'no_hidden_contour_inference_from_letter_names',
    'static_registration_before_render',
    'counter_topology_and_protected_halo_gaps_preserved',
    'punch_only_after_stem_overlap_iou_equals_1',
    'vector_native_only_no_sdf_on_closed_counters_no_minterpolate',
    'pull_or_retract_complete_before_swash_draw_on',
    'blank_f000_and_pure_white_255_full_range_bt709_background',
    'final_target_registered_iou_gte_0.985',
]

SHARED_STEM_PAIRS = {'KD', 'HA', 'MT', 'KM', 'TH', 'VH', 'DL', 'DD'}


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
    path = skill_root() / 'references' / 'formulas.json'
    with path.open(encoding='utf-8') as handle:
        catalog = json.load(handle)
    return catalog['formulas'], catalog.get('dayu_source_formula_id_map', {})


def _rejection(fid, metric, value, requirement, message):
    return {'id': fid, 'formula_id': fid, 'metric': metric, 'observed': value,
            'required': requirement, 'reason': message,
            'reference_paths': ['skills/mycky-logo-motion/references/formulas.json']}


def _arch_spec(arch_id, matched_case_lessons, precision_ref_section, recommended_formula_ids,
               recommended_duration_s, required_operators, hard_vetoes, core_phases, basis):
    return {
        'id': arch_id,
        'matched_case_lessons': list(matched_case_lessons),
        'precision_ref_section': precision_ref_section,
        'recommended_formula_ids': list(recommended_formula_ids),
        'recommended_duration_s': float(recommended_duration_s),
        'required_operators': list(required_operators),
        'hard_vetoes': list(hard_vetoes),
        'core_phases': list(core_phases),
        'decision_basis': basis,
    }


def classify_archetype(anatomy: dict, letters: str = '') -> dict:
    """Cây quyết định cứng 8 Archetype (first-match-wins) dựa trên số đo thật của emblem_core."""
    letters = _letters(letters if letters else anatomy.get('letters', ''))
    proof = anatomy.get('symmetry_proof', {}) if isinstance(anatomy.get('symmetry_proof'), dict) else {}
    flags = anatomy.get('dna_flags', {}) if isinstance(anatomy.get('dna_flags'), dict) else {}
    regions = anatomy.get('regions', {}) if isinstance(anatomy.get('regions'), dict) else {}

    rot90 = float(proof.get('rot90_iou', 0.0))
    rot120 = float(proof.get('rot120_iou', 0.0))
    rot180 = float(proof.get('rot180_iou', 0.0))
    flip_x = float(proof.get('flip_x_iou', 0.0))
    counters = int(anatomy.get('counters_count', 0))
    halo_n = len(anatomy.get('protected_halo_gaps', []))
    v_stem = bool(anatomy.get('has_vertical_stem', False))
    contrast = float(anatomy.get('stroke_contrast_ratio', 1.0))
    slanted = bool(anatomy.get('slanted_angles_deg'))
    has_frame = bool(flags.get('has_outer_frame', False) or int(regions.get('outer_ring_count', 0)) > 0)
    has_double = bool(flags.get('has_double_frame', False) or int(regions.get('outer_ring_count', 0)) >= 2)
    base_dur = 4.20 if has_frame else 3.80

    # 1. Radial 3-fold / 4-fold
    if rot90 >= 0.90 or rot120 >= 0.90:
        fids = ['F25', 'F40', 'F68', 'F70'] if rot90 >= 0.90 else ['F24', 'F40', 'F69']
        return _arch_spec(
            'ARCH_B_RADIAL_CLONE',
            ['FANTASHION V7'],
            'A',
            fids,
            base_dur,
            ['PREPARE_PARENT_MODULE', 'QUARTER_OR_THIRD_CLONE_FROM_STOPPED_PARENT', 'VECTOR_NATIVE_MORPH_LOCK'],
            ['AP01', 'AP04', 'AP05', 'AP12'],
            ['P3_MODULE_PREP_OR_MORPH', 'P4_RADIAL_CLONE_FROM_STOPPED_PARENT', 'P5_EXACT_ICON_LOCK'],
            {'rot90_iou': rot90, 'rot120_iou': rot120, 'rule': 'rot90>=0.90 or rot120>=0.90'},
        )

    # 2. Horizontal mirror (Flip Y around vertical axis)
    if flip_x >= 0.88 and rot90 < 0.85:
        return _arch_spec(
            'ARCH_A_FLIP_Y_SYMMETRIC',
            ['GX STUDIO V17 + sửa user', 'BÍCH BELLA V22/biến thể'],
            'G',
            ['F23', 'F63', 'F66', 'F78'],
            base_dur,
            ['VECTOR_NATIVE_HALF_MODULE', 'ORTHOGRAPHIC_FLIP_Y_0_TO_180', 'SHARED_AXIS_LOCK'],
            ['AP01', 'AP04', 'AP05', 'AP07', 'AP12'],
            ['P3_VECTOR_NATIVE_MODULE_MORPH', 'P4_CLONE_FLIP_Y_0_TO_180', 'P5_EXACT_ICON_LOCK'],
            {'flip_x_iou': flip_x, 'rot90_iou': rot90, 'rule': 'flip_x>=0.88 and rot90<0.85'},
        )

    # 3. 180-degree rotational twin
    if rot180 >= 0.90 and rot90 < 0.85:
        return _arch_spec(
            'ARCH_C_ROT180_TWIN',
            ['LUMI V14 + sửa user', 'GX STUDIO V17 + sửa user'],
            'G',
            ['F22', 'F26', 'F64', 'F65', 'F67'],
            base_dur,
            ['VECTOR_NATIVE_PRIMARY_GLYPH', 'CLONE_ROTATE_Z_180', 'CENTER_PIVOT_LOCK'],
            ['AP01', 'AP04', 'AP05', 'AP07', 'AP12'],
            ['P3_PRIMARY_GLYPH_VECTOR_MORPH', 'P4_CLONE_ROTATE_Z_180', 'P5_EXACT_ICON_LOCK'],
            {'rot180_iou': rot180, 'rot90_iou': rot90, 'rule': 'rot180>=0.90 and rot90<0.85'},
        )

    # 4. Interwoven serif / monogram with halo gaps (e.g. Danilova Anna DA, Nail Art Theory NA)
    if halo_n >= 1 and (contrast >= 2.0 or has_frame or slanted):
        dur_d = 4.20 if not has_double else 4.20
        return _arch_spec(
            'ARCH_D_INTERLOCK_SWASH_HALO',
            ['DANILOVA ANNA V7.5', 'NAIL ART THEORY V12'],
            'H',
            ['F10', 'F19', 'F27', 'F01', 'F02'],
            dur_d,
            [
                'F10_RETRACT_BAR',
                'VECTOR_NATIVE_STEM_BOWL_18PX_OVERLAP',
                'EXACT_ICON_LOCK_NO_EXTRA_SERIF',
                'PULL_STEM_UP_100PCT_FIRST',
                'PROJECT_ARC_SWASH_1PX',
            ],
            ['AP01', 'AP04', 'AP05', 'AP07', 'AP08', 'AP09', 'AP10', 'AP11', 'AP12'],
            [
                'P3_RETRACT_BAR_AND_VECTOR_MORPH',
                'P4_EXACT_ICON_LOCK',
                'P5A_PULL_STEM_UP_100PCT',
                'P5B_SWASH_DRAW_ON_1PX',
            ],
            {'halo_gaps': halo_n, 'stroke_contrast_ratio': contrast, 'has_outer_frame': has_frame, 'slanted': slanted},
        )

    # 5. Two-letter shared stem / absorb
    if v_stem and len(letters) >= 2 and (letters in SHARED_STEM_PAIRS or (counters == 0 and (slanted or contrast < 1.8))):
        return _arch_spec(
            'ARCH_F_SHARED_STEM_ABSORB',
            ['PHONG LAN V14', 'OHANA V10'],
            'G',
            ['F74', 'F76', 'F78', 'F79', 'F16', 'F18', 'F43'],
            base_dur,
            ['SHEAR_OR_TRANSLATE_TO_SHARED_AXIS', 'SLIDE_ABSORB', 'PUNCH_AFTER_FULL_STEM_OVERLAP'],
            ['AP01', 'AP03', 'AP04', 'AP05', 'AP07', 'AP08', 'AP12'],
            ['P3_ALIGN_OR_SHEAR_TO_AXIS', 'P4_SLIDE_ABSORB_SHARED_STEM', 'P5_EXACT_ICON_LOCK'],
            {'has_vertical_stem': v_stem, 'letters': letters, 'counters_count': counters},
        )

    # 6. Clean two-letter architectural serif with closed counters (e.g. Juliane Bergmann JB)
    if counters >= 1 and (contrast >= 1.8 or len(letters) >= 2):
        return _arch_spec(
            'ARCH_E_TWO_LETTER_SERIF_CLEAN',
            ['JIA V24–V26', 'KANJO V4 + sửa nhịp'],
            'B',
            ['F01', 'F02', 'F19', 'F32', 'F43'],
            base_dur,
            ['VECTOR_NATIVE_OUTER_AND_COUNTER_PAIRING', 'VECTOR_NATIVE_STEM_BOWL_18PX_OVERLAP', 'BRIDGE_CLEANUP_AFTER_LOCK'],
            ['AP01', 'AP04', 'AP05', 'AP07', 'AP08', 'AP12'],
            ['P3_REGISTRATION_TRANSLATE', 'P4_VECTOR_NATIVE_COUNTER_MORPH', 'P5_EXACT_ICON_LOCK'],
            {'counters_count': counters, 'stroke_contrast_ratio': contrast, 'letters_len': len(letters)},
        )

    # 7. Monoline / one-pen calligraphy (e.g. The Phia, Hoa Do)
    if contrast < 1.8 and counters == 0:
        return _arch_spec(
            'ARCH_G_ONE_PEN_CALLIGRAPHY',
            ['THE PHIA', 'HOA ĐỎ V3'],
            'D',
            ['F28', 'F27', 'F77', 'F06', 'F07'],
            base_dur,
            ['ARC_LENGTH_CONTINUOUS_PEN', 'PROJECT_ARC_1PX_FRONT', 'TOP_DOWN_TERMINAL_ORDER'],
            ['AP01', 'AP04', 'AP05', 'AP12'],
            ['P3_SOURCE_TO_SPINE_ALIGNMENT', 'P4_ONE_PEN_CONTINUOUS_DRAW_1PX', 'P5_EXACT_ICON_LOCK'],
            {'stroke_contrast_ratio': contrast, 'counters_count': counters, 'rule': 'contrast<1.8 and counters==0'},
        )

    # 8. Safe fallback requiring explicit human/agent role table
    return _arch_spec(
        'ARCH_H_CUSTOM_ANATOMY',
        ['DR.SHE V2', 'KANJO V4 + sửa nhịp'],
        'C',
        ['F01', 'F16', 'F17'],
        base_dur,
        ['EXPLICIT_ROLE_TABLE_REQUIRED', 'VECTOR_NATIVE_SECTION_CORRESPONDENCE'],
        ['AP01', 'AP03', 'AP04', 'AP05', 'AP07', 'AP12'],
        ['P3_EXPLICIT_ROLE_REGISTRATION', 'P4_VECTOR_NATIVE_CONTOUR_MORPH', 'P5_EXACT_ICON_LOCK'],
        {'fallback': True, 'counters_count': counters, 'stroke_contrast_ratio': contrast},
    )


def build_phase_blueprint(selected_archetype: dict, anatomy: dict, taste: dict | None = None) -> list[dict]:
    """Tự động lắp ghép chuỗi pha chuyển động chuẩn hóa V8/V9 dựa trên selected_archetype, dna_flags và gu kênh."""
    flags = anatomy.get('dna_flags', {}) if isinstance(anatomy.get('dna_flags'), dict) else {}
    regions = anatomy.get('regions', {}) if isinstance(anatomy.get('regions'), dict) else {}
    ring_count = int(flags.get('outer_ring_count', regions.get('outer_ring_count', 0)))
    has_frame = bool(flags.get('has_outer_frame', False) or ring_count > 0)
    has_accent = bool(flags.get('has_accent_elements', False) or len(regions.get('accent_ids', [])) > 0)
    has_wm = bool(
        flags.get('has_wordmark', False)
        or len(regions.get('wordmark_line1_ids', [])) > 0
        or bool(anatomy.get('annotations', {}).get('wordmark'))
    )
    has_two_wm = bool(flags.get('has_two_line_wordmark', False) or len(regions.get('wordmark_line2_ids', [])) > 0)
    entry_dur = float(taste.get('entry_duration_s', 0.33)) if isinstance(taste, dict) else 0.33
    ring_dir = str(taste.get('ring_direction', 'single_loop_cw_12h')) if isinstance(taste, dict) else 'single_loop_cw_12h'
    wm_style = str(taste.get('wordmark_style', 'fade_lift_10px')) if isinstance(taste, dict) else 'fade_lift_10px'

    blueprint = [
        {
            'phase': 'P1_ENTRY',
            'window_s': [0.00, round(entry_dur, 2)],
            'rule': 'f000=0px ink; SPOTIFYMIXUI BOLD.TTF equal 290px cap-height and shared baseline',
        },
        {
            'phase': 'P2_READ_HOLD',
            'window_s': [round(entry_dur, 2), round(entry_dur + 0.22, 2)],
            'rule': 'static readable hold before morph/reposition',
        },
    ]
    for phase_name in selected_archetype.get('core_phases', []):
        blueprint.append({
            'phase': phase_name,
            'archetype_id': selected_archetype['id'],
            'render_mode': 'vector_native_only',
        })
    if has_frame:
        blueprint.append({
            'phase': 'P6_RING_DRAW_CW_12H',
            'outer_ring_count': max(1, ring_count),
            'inner_ring_delay_ms': 100 if ring_count >= 2 else 0,
            'ring_direction': ring_dir,
            'formula': 'cw_prog = mod(atan2(x-cx, -(y-cy)), 2*pi)/(2*pi); block 12h seam leak',
        })
    if has_accent:
        blueprint.append({
            'phase': 'P6B_ACCENT_BLOOM',
            'duration_s': 0.20,
            'bounce_pct': 0,
            'order': 'immediately_after_ring_and_before_parent_shrink',
        })
    blueprint.append({
        'phase': 'P7_PARENT_SHRINK',
        'duration_s': 0.36,
        'rule': 'single parent matrix to max_box 650x650 @ (540, 820)',
    })
    if has_wm:
        blueprint.append({
            'phase': 'P8_WORDMARK_FADE_LIFT',
            'style': wm_style,
            'line1_lift_px': 10,
            'two_line': has_two_wm,
            'line2_delay_ms': 130 if has_two_wm else 0,
            'line2_lift_px': 8 if has_two_wm else 0,
            'forbid_horizontal_blur': True,
        })
    blueprint.append({
        'phase': 'P9_STATIC_HOLD',
        'min_duration_s': 1.00,
        'min_target_iou': 0.992,
        'encoding': 'full_range_pc_bt709_pure_white_255',
    })
    return blueprint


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
    if fid == 'F43' or fid in ('F74', 'F78'):
        if not anatomy.get('has_vertical_stem', False):
            return _rejection(fid, 'has_vertical_stem', False, True,
                              'has_vertical_stem = false (0 measured vertical stems); shared-stem formula cannot pass')
    if fid == 'F74' and letters == 'HA' and not anatomy.get('slanted_angles_deg'):
        return _rejection(fid, 'slanted_angle_count', 0, '>= 1', 'slanted_angle_count = 0 < 1; shear angle is not measurable')
    return None


def _beats(anatomy):
    parts = anatomy.get('connected_components', [])
    annotations = anatomy.get('annotations', {})
    negative = bool(annotations.get('coffee_bean_punch') or annotations.get('negative_space_reveal') or annotations.get('negative_space_regions'))
    regions = anatomy.get('regions') if isinstance(anatomy.get('regions'), dict) else None

    if regions is not None and (regions.get('emblem_core_ids') or regions.get('outer_frame_ids')):
        core_ids = list(regions.get('emblem_core_ids', [])) + list(regions.get('outer_frame_ids', []))
        accent_ids = list(regions.get('accent_ids', []))
        wm_ids = list(regions.get('wordmark_line1_ids', [])) + list(regions.get('wordmark_line2_ids', []))
        by_id = {int(p.get('id', i + 1)): p for i, p in enumerate(parts)}
        largest = max([float(by_id[cid]['area']) for cid in regions.get('emblem_core_ids', []) if cid in by_id], default=1.0)
        accents = [by_id[cid] for cid in accent_ids if cid in by_id]
        wm_status = 'detected_in_regions' if wm_ids else ('annotated' if annotations.get('wordmark') else 'requires_artwork_if_wordmark_requested')
    else:
        largest = max([float(p.get('area', 0)) for p in parts], default=0)
        accents = [p for p in parts if 0 < float(p.get('area', 0)) < largest * .12]
        accent_ids = [p.get('id', index + 1) for index, p in enumerate(accents)]
        core_ids = [p.get('id', index + 1) for index, p in enumerate(parts) if p not in accents]
        wm_ids = []
        wm_status = 'annotated' if annotations.get('wordmark') else 'requires_artwork_if_wordmark_requested'

    beats = [{'beat': 1, 'type': 'Core Letter Morph', 'component_ids': core_ids,
              'basis': 'emblem_core + outer_frame isolated by _partition_regions' if regions is not None else 'largest visible component and components at least 12% of its area',
              'requires_measured_source_target_correspondence': True}]
    if accent_ids or negative:
        beats.append({'beat': 2, 'type': 'Accent / Negative-Space Reveal', 'component_ids': accent_ids,
                      'after': 1, 'negative_space_annotated': negative,
                      'basis': {'largest_component_area': largest, 'strict_area_ratio_threshold': .12,
                                'accent_area_ratios': [round(float(p['area']) / max(largest, 1.0), 6) for p in accents],
                                'negative_space_source': 'explicit_annotation' if negative else None}})
    beats.append({'beat': 3, 'type': 'Wordmark Lockup', 'after': 2 if len(beats) == 2 else 1,
                  'component_ids': wm_ids,
                  'basis': 'wordmark stage is separate from icon/accent; requires supplied wordmark artwork',
                  'artwork_status': wm_status})
    return beats


def _pair_formula(letters):
    return {'KD': 'F74', 'HA': 'F74', 'CL': 'F75', 'MT': 'F76', 'L': 'F77',
            'DD': 'F78', 'DL': 'F78', 'VM': 'F79', 'XY': 'F79', 'KM': 'F79'}.get(letters)


def _stroke_map(anatomy, letters, pair_allowed, archetype=None):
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
    from_archetype = False
    if not proposal and archetype and archetype.get('required_operators'):
        proposal = [(f"emblem_core role for {op.lower()}", op) for op in archetype['required_operators']]
        from_archetype = True
    if not proposal:
        proposal = [('visible component boundaries', 'MEASURED_CONTOUR_MORPH')]
    rows = []
    for index, (label, operator) in enumerate(proposal, 1):
        parameters = {}
        if operator in ('SHEAR_THEN_ABSORB', 'SHEAR_OR_TRANSLATE_TO_SHARED_AXIS'):
            angles = anatomy.get('slanted_angles_deg', [])
            parameters['targetAngleDeg'] = min(angles, key=abs) if angles else None
            parameters['angle_basis'] = 'measured slanted tangent relative to vertical; verify source-target section assignment'
        elif operator == 'VECTOR_NATIVE_STEM_BOWL_18PX_OVERLAP':
            parameters['min_polar_overlap_px'] = 18
        rows.append({'stroke_id': f'proposal_{index}', 'label': label, 'operator': operator,
                     'parameters': parameters,
                     'status': 'proposed_requires_measured_correspondence',
                     'hidden_contour_inferred': False,
                     'provenance': {'kind': 'explicit_letter_pair_lesson' if letters in by_pair and pair_allowed else ('v8_archetype_geometry_route' if from_archetype else 'visible_geometry_only'),
                                    'letters_supplied': letters,
                                    'archetype_id': archetype.get('id') if archetype else None,
                                    'canonical_formula_id': _pair_formula(letters) if pair_allowed else (archetype['recommended_formula_ids'][0] if from_archetype and archetype.get('recommended_formula_ids') else None),
                                    'measured_correspondence_supplied': bool(measured),
                                    'claim_boundary': 'Substroke names are proposals; letter names do not prove ownership, anchors, or hidden contours.'},
                     'precondition': 'stem_overlap_iou == 1.0' if operator in ('PUNCH_HOLLOW', 'PUNCH_AFTER_FULL_STEM_OVERLAP') else 'measured source/target contour correspondence and junction ownership'})
    return rows


def _scores(formula, anatomy, letters, memories, archetype=None, taste=None):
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
    matches = [
        f for f in features
        if signals.get(f, False) or (bool(letters) and (f.upper() == letters or (len(f) == 1 and f.upper() in letters)))
    ]
    pair_match = fid == _pair_formula(letters)
    rec_ids = list(archetype.get('recommended_formula_ids', [])) if archetype else []
    arch_match = fid in rec_ids
    arch_order_bonus = (len(rec_ids) - rec_ids.index(fid)) * 0.5 if arch_match else 0.0
    arch_boost = (20.0 + arch_order_bonus) if arch_match else 0.0

    taste_active = isinstance(taste, dict) and int(taste.get('sample_count', 0)) >= 1
    taste_fids = list(taste.get('preferred_formulas', [])) if taste_active else []
    taste_match = fid in taste_fids
    taste_boost = 8.0 if taste_match else 0.0

    coverage = len(matches) / max(len(features), 1)
    memory_support = max([float(m['similarity']) for m in memories if fid in m.get('formula_ids', [])], default=0)
    static_iou = annotation.get('static_fit_iou')
    if static_iou is not None:
        fit = 100 * _number(static_iou, 'static_fit_iou')
        fit_basis = {'kind': 'caller_annotated_registration_iou', 'value': static_iou}
    else:
        fit = min(99.0, 35 + 30 * coverage + 15 * int(pair_match) + 5 * memory_support + arch_boost + taste_boost)
        fit_basis = {'kind': 'anatomy_applicability_proxy_not_registered_fit', 'matched_features': matches,
                     'coverage': round(coverage, 6), 'explicit_pair_lesson_match': pair_match,
                     'archetype_recommended_match': arch_match, 'archetype_priority_boost': round(arch_boost, 4),
                     'taste_preferred_match': taste_match, 'taste_priority_boost': round(taste_boost, 4)}
    anatomical = min(100.0, 30 + 45 * coverage + 25 * int(pair_match) + arch_boost + taste_boost)
    gap_count = len(anatomy.get('protected_halo_gaps', []))
    clean = max(25.0, 90 - 3 * min(counter, 8) - 2 * min(gap_count, 12))
    vibe = anatomy.get('brand_vibe', 'modern_minimal')
    preferred = arch_match or taste_match or (vibe == 'luxury_serif' and ('serif' in features or fid in ('F01', 'F43', 'F74', 'F79'))) or (
        vibe == 'modern_minimal' and (1 <= int(fid[1:]) <= 16 or fid in ('F43', 'F74', 'F79'))) or (
        vibe == 'bold_crest' and fid in ('F44', 'F45', 'F75', 'F76'))
    pacing = 90.0 if preferred else 70.0
    style = 95.0 if preferred else 55.0
    scores = {'fit': round(fit, 4), 'anatomy': round(anatomical, 4), 'clean': clean, 'pacing': pacing, 'style': style}
    basis = {'fit': fit_basis, 'anatomy': {'matched_features': matches, 'features_considered': features,
                                           'pair_lesson_match': pair_match, 'archetype_match': arch_match,
                                           'taste_match': taste_match},
             'clean': {'counters_count': counter, 'protected_halo_gap_count': gap_count,
                       'meaning': 'topology burden estimate, not rendered cleanliness validation'},
             'pacing': {'brand_vibe': vibe, 'preferred_family': bool(preferred)},
             'style': {'brand_vibe': vibe, 'geometry_heuristic_only': True},
             'memory_support': round(memory_support, 6)}
    return scores, basis


def route_formulas(anatomy, memory_dir=None, letters=None, out_dir=None,
                   channel: str = '@mycky1508', record_recall: bool = False, job_id: str | None = None):
    _validate(anatomy)
    anatomy = dict(anatomy)
    letters = _letters(anatomy.get('letters', '') if letters is None else letters)
    anatomy['letters'] = letters
    store = memory_store.MemoryStore(memory_dir)
    memories = store.find_similar_jobs(anatomy)
    antipatterns = store.get_relevant_antipatterns(anatomy)
    selected_archetype = classify_archetype(anatomy, letters)

    taste = store.get_channel_taste(channel, selected_archetype['id'])
    taste_applied = None
    if isinstance(taste, dict) and int(taste.get('sample_count', 0)) >= 1:
        selected_archetype['recommended_duration_s'] = float(taste['preferred_duration_s'])
        taste_applied = {
            'channel': channel,
            'sample_count': int(taste['sample_count']),
            'preferred_duration_s': float(taste['preferred_duration_s']),
            'ring_direction': taste.get('ring_direction', 'single_loop_cw_12h'),
            'wordmark_style': taste.get('wordmark_style', 'fade_lift_10px'),
            'preferred_formulas': list(taste.get('preferred_formulas', [])),
        }

    recalled_reflections = store.recall_reflections(
        anatomy,
        selected_archetype['id'],
        channel=channel,
        limit=3,
        min_score=0.70,
        record_recall=record_recall,
        recall_token=job_id,
    )
    promoted_vetoes = [r['id'] for r in antipatterns if re.fullmatch(r'AP\d{2,4}', str(r.get('id', ''))) and int(r['id'][2:]) >= 13]
    for ap_id in promoted_vetoes:
        if ap_id not in selected_archetype['hard_vetoes']:
            selected_archetype['hard_vetoes'].append(ap_id)

    phase_blueprint = build_phase_blueprint(selected_archetype, anatomy, taste=taste_applied)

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
    stroke_map = _stroke_map(anatomy, letters, pair_allowed, archetype=selected_archetype)
    candidates = []
    durations = {'luxury_serif': [1.15, 1.35], 'modern_minimal': [.95, 1.15], 'bold_crest': [.85, 1.05]}
    for formula in eligible:
        scores, basis = _scores(formula, anatomy, letters, memories, archetype=selected_archetype, taste=taste_applied)
        fid = formula['id']
        formula_ids = [fid] + ([pair] if pair and pair_allowed and pair != fid else [])
        candidates.append({'id': fid, 'name': formula['name'], 'formula_ids': formula_ids,
                           'source_formula_id': formula.get('source_formula_id'),
                           'source_formula_namespace': 'Dayu' if formula.get('source_formula_id') else 'canonical_catalog',
                           'archetype_id': selected_archetype['id'],
                           'score': round(sum(scores[key] * WEIGHTS[key] for key in WEIGHTS), 4),
                           'scores': scores, 'observed_basis': basis,
                           'operators': list(dict.fromkeys(row['operator'] for row in stroke_map)),
                           'stroke_map': [dict(row) for row in stroke_map], 'invariants': list(INVARIANTS),
                           'morph_duration_range_s': durations.get(anatomy.get('brand_vibe'), [.95, 1.15]),
                           'status': 'proposal_requires_measured_registration_and_render_qa',
                           'reference_paths': [
                               'skills/mycky-logo-motion/references/ROUTER_MATRIX.md',
                               'skills/mycky-logo-motion/references/precision-refinements.md',
                               'skills/mycky-logo-motion/references/case-lessons.md',
                           ]})
    candidates.sort(key=lambda c: (-c['score'], c['id']))
    if len(candidates) > 3:
        cutoff = candidates[2]['score']
        for candidate in candidates[3:]:
            rejected.append(_rejection(candidate['id'], 'weighted_score', candidate['score'],
                                       f'top3 cutoff {cutoff:.4f}',
                                       f'weighted_score = {candidate["score"]:.4f} <= top3 cutoff {cutoff:.4f}; '
                                       'ties resolved by canonical formula ID'))
    report = {'letters': letters,
              'channel': channel,
              'selected_archetype': selected_archetype,
              'taste_applied': taste_applied,
              'recalled_reflections': recalled_reflections,
              'phase_blueprint': phase_blueprint,
              'hard_vetoes': list(selected_archetype['hard_vetoes']),
              'candidates': candidates[:3],
              'counterfactual_rejections': rejected,
              'beats': _beats(anatomy),
              'invariants': list(INVARIANTS),
              'score_weights': WEIGHTS,
              'source_formula_aliases': aliases,
              'alias_policy': 'Only Dayu source IDs F43–F48 map to canonical F74–F79; canonical F43–F48 retain their own entries.',
              'memory_context': {'similar_jobs': memories, 'anti_patterns': antipatterns, 'recalled_reflections': recalled_reflections},
              'reasoning_order': ['retrieve_memory', 'classify_archetype', 'apply_taste_and_reflections', 'measurements_hard_gates', 'weighted_ranking', 'beat_decomposition', 'phase_blueprint_assembly'],
              'claim_boundary': 'Rankings, archetype routes, and substroke assignments are engineering proposals; topology/ownership and aesthetics need measured correspondence and playback review.',
              'reference_paths': [
                  'skills/mycky-logo-motion/references/ROUTER_MATRIX.md',
                  'skills/mycky-logo-motion/references/precision-refinements.md',
                  'skills/mycky-logo-motion/references/case-lessons.md',
                  'agent/formula_router.py',
                  'agent/memory/anti_patterns.jsonl',
              ]}
    memory_store.validate_finite(report)
    if out_dir is not None:
        write_json(Path(out_dir) / '03_motion_contract.json', report)
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description='V9 Smart Archetype Router: route anatomy JSON (or logo image) with channel taste & reflections.')
    parser.add_argument('input', help='Path to 01_anatomy_report.json (or directly to a logo image file)')
    parser.add_argument('--out-dir', '--out', dest='out_dir', default=None, help='Directory to write 03_motion_contract.json')
    parser.add_argument('--letters', default=None, help='Optional declared monogram letters (e.g. DA, JB, KD)')
    parser.add_argument('--memory-dir', default=None, help='Optional episodic memory directory')
    parser.add_argument('--channel', default='@mycky1508', help='Target creator channel profile (e.g. @mycky1508, @linhthietkelogo)')
    args = parser.parse_args(argv)
    inp = Path(args.input).resolve()
    if not inp.is_file():
        raise ValueError('Input file does not exist: ' + str(inp))
    if inp.suffix.lower() in {'.png', '.jpg', '.jpeg', '.webp', '.bmp'}:
        from .anatomy_vision import analyze_logo
        anatomy = analyze_logo(inp, out_dir=args.out_dir, letters=args.letters or '')
    else:
        anatomy = load_json(inp)
    report = route_formulas(anatomy, memory_dir=args.memory_dir, letters=args.letters, out_dir=args.out_dir, channel=args.channel)
    print(json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
