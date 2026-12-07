"""V9 Anti-Amnesia Preflight: measure logo, route archetype+taste+reflections, and emit <=60-line active brief."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

if __package__ in (None, ''):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    __package__ = 'agent'

from .anatomy_vision import analyze_logo
from .formula_router import route_formulas


def render_active_brief_markdown(anatomy: dict, contract: dict, channel: str = '@mycky1508') -> str:
    """Sinh bản chỉ thị chống quên 03_active_brief_FOR_AGENT.md cam kết cứng <= 60 dòng."""
    arch = contract.get('selected_archetype', {})
    arch_id = arch.get('id', 'ARCH_H_CUSTOM_ANATOMY')
    sec = arch.get('precision_ref_section', 'H')
    cases = ', '.join(arch.get('matched_case_lessons', [])[:2]) or 'ROUTER_MATRIX.md'
    taste = contract.get('taste_applied') or {}
    dur = taste.get('preferred_duration_s', arch.get('recommended_duration_s', 4.20))
    ring_dir = taste.get('ring_direction', 'single_loop_cw_12h')
    wm_style = taste.get('wordmark_style', 'fade_lift_10px')
    top_fids = ', '.join(c['id'] for c in contract.get('candidates', [])[:3])
    vetoes = ', '.join(contract.get('hard_vetoes', []))
    flags = anatomy.get('dna_flags', {})
    active_flags = ', '.join(k for k, v in flags.items() if v is True) or 'monoline_core'
    phases = ' -> '.join(p['phase'] for p in contract.get('phase_blueprint', []))
    recalled = list(contract.get('recalled_reflections', []))[:3]

    lines = [
        f"# V9 ACTIVE BRIEF FOR AGENT — {contract.get('letters') or 'LOGO'} ({channel})",
        '',
        '## 1. Archetype & Single Required Reference (DO NOT dump full catalog)',
        f'- **Selected Archetype:** `{arch_id}` (Top formulas: `{top_fids}`)',
        f'- **Read ONLY:** `ROUTER_MATRIX.md` + `precision-refinements.md` **Section {sec}** + `case-lessons.md` (`{cases}`)',
        f'- **Measured DNA Flags:** `{active_flags}`',
        f'- **Phase Blueprint:** `{phases}`',
        '',
        f'## 2. Learned Channel Taste (`{channel}`)',
        f'- **Target Duration:** `{dur:.2f}s` @ `60fps CFR` (`-color_range pc -colorspace bt709`, `#FFFFFF >= 0.999`)',
        f'- **Ring & Wordmark Style:** `{ring_dir}` | `{wm_style}` | `0% bounce`',
        f'- **Opening Lock:** `SPOTIFYMIXUI BOLD.TTF`, equal `290px` cap-height, shared baseline, `f000 = 0px` ink',
        '',
        '## 3. Top Recalled Reflections & Hard Vetoes (Anti-Amnesia Lock)',
        f'- **Hard Vetoes:** `{vetoes}`',
    ]
    if recalled:
        for idx, ref in enumerate(recalled, 1):
            rule_short = str(ref.get('transferable_rule', '')).replace('\n', ' ').strip()
            if len(rule_short) > 160:
                rule_short = rule_short[:157] + '...'
            lines.append(f"- **[{ref['id']}] (`{ref.get('defect_tag')}`, score={ref.get('recall_score', 0):.2f}):** {rule_short}")
    else:
        lines.append('- No prior failure reflection matched `score >= 0.70`; enforce Archetype hard vetoes above.')

    lines.extend([
        '',
        '## 4. Mandatory Verification Hooks (Checked at Stage 4 — Violation = `REPEAT_OFFENSE`)',
        '- [ ] `self_critique:F000_NOT_BLANK` & `self_critique:TV_RANGE_WHITE_CLIP` (`#FFFFFF >= 0.999`)',
        '- [ ] `self_critique:UNEQUAL_OPENING_LETTERS` (`|h1-h2| <= 3px`, `|base1-base2| <= 3px`)',
        '- [ ] `vlm_critic:all_5_axes` (`min >= 8.0`, `avg >= 8.5`, `0 hard_failures` on `vlm_critic_board.png`)',
    ])
    for ref in recalled:
        lines.append(f"- [ ] `{ref.get('verification_hook')}` (from `{ref['id']}` — `{ref.get('defect_tag')}`)")

    # Khóa cứng trần <= 60 dòng
    lines = lines[:59]
    return '\n'.join(lines) + '\n'


def run_preflight(logo: str | Path, out_dir: str | Path, letters: str = '',
                  channel: str = '@mycky1508', memory_dir=None, annotations: dict | None = None) -> dict:
    out = Path(out_dir).resolve()
    out.mkdir(parents=True, exist_ok=True)
    anat_dir = out / '01_anatomy'
    contract_dir = out / '03_contract'
    anatomy = analyze_logo(logo, out_dir=anat_dir, letters=letters, annotations=annotations)
    token = f"preflight_{Path(logo).stem}_{anatomy['source_sha256'][:8]}"
    contract = route_formulas(
        anatomy,
        memory_dir=memory_dir,
        letters=letters,
        out_dir=contract_dir,
        channel=channel,
        record_recall=True,
        job_id=token,
    )
    brief_md = render_active_brief_markdown(anatomy, contract, channel=channel)
    line_count = len(brief_md.splitlines())
    if line_count > 60:
        raise AssertionError(f'Active brief exceeded 60-line limit: {line_count}')
    brief_path = out / '03_active_brief_FOR_AGENT.md'
    brief_path.write_text(brief_md, encoding='utf-8', newline='\n')
    return {
        'status': 'PREFLIGHT_READY',
        'channel': channel,
        'archetype_id': contract['selected_archetype']['id'],
        'precision_section': contract['selected_archetype']['precision_ref_section'],
        'recommended_duration_s': contract['selected_archetype']['recommended_duration_s'],
        'recalled_reflection_ids': [r['id'] for r in contract.get('recalled_reflections', [])],
        'active_brief_path': str(brief_path.resolve()),
        'active_brief_lines': line_count,
        'anatomy_report': str((anat_dir / '01_anatomy_report.json').resolve()),
        'motion_contract': str((contract_dir / '03_motion_contract.json').resolve()),
        'active_brief_markdown': brief_md,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description='V9 Preflight: generate <=60-line 03_active_brief_FOR_AGENT.md before coding.')
    parser.add_argument('logo', help='Input target logo PNG/JPG/WebP')
    parser.add_argument('--letters', default='', help='Declared monogram letters (e.g. DA, JB)')
    parser.add_argument('--channel', default='@mycky1508', help='Creator channel taste profile (@mycky1508, @linhthietkelogo)')
    parser.add_argument('--out', '--out-dir', dest='out_dir', required=True, help='Output job directory')
    parser.add_argument('--memory-dir', default=None, help='Optional memory directory')
    args = parser.parse_args(argv)
    res = run_preflight(
        logo=args.logo,
        out_dir=args.out_dir,
        letters=args.letters,
        channel=args.channel,
        memory_dir=args.memory_dir,
    )
    sys.stdout.write(res['active_brief_markdown'])
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
