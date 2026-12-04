# Mycky Logo Motion Agent V4.5

Run `python agent/orchestrator.py capabilities` first. Default output is compact
JSON: status, report files, candidate IDs, next action, exact references_to_read.
Do not preload the entire skill, catalog, lesson library, or all references.

## Six stages

1. Measure source anatomy: ink polarity/alpha, 5-degree boundary-tangent angle
   bins (0 degrees is vertical), components, counters, halo candidates, width
   contrast and actual padded-canvas rotation/flip IoUs. Brand vibe is a heuristic.
2. Preserve observed source ink and report ownership uncertainty. A connected
   raster component is not a complete letter layer. Hidden contours are not
   manufactured. Use the precise geometry reference returned by the CLI when
   static fitting/splitting is required.
3. Retrieve similar measured episodes and anti-patterns, rank compatible
   proposals using 30/25/20/15/10 weights, log quantitative rejections, and separate
   core/accent/wordmark beats. Ideation stops at AWAITING_USER_SELECTION.
4. Decode the supplied native candidate, measure eight sensors, plot velocity,
   and apply only actionable repairs. SDF/packaging run existing tested CLIs;
   missing anchors/native geometry return NEEDS_RENDER_INPUT, never pretend PASS.
5. Package TikTok/CapCut at max650, center540/820, 1080x1920/60fps and verify the
   decoded result. Output safezone_qa.png and delivery_qa.json. Reels use 228-frame
   slots (3.80s), separate silent/pure beat-SFX versions and a local publish card.
6. Append a technical-success episode with measured final IoU and repair history.
   Preserve pending colored-ink reviews and label selected formulas as proposals
   unless native correspondence evidence independently validates them.
   This records technical QA only; client/visual approval is not inferred.

## Five hard gates

1. **Artwork fidelity:** preserve source SHA-256, counters and local ownership.
   Letter names and a high score do not prove hidden geometry or aesthetic fit.
2. **Evidence before selection:** matching rotation IoU must meet its gate for a
   radial proposal. Flip symmetry alone does not justify a 4x90-degree assembly.
   Source Dayu F43-F48 aliases map to catalog F74-F79; old IDs keep their meaning.
3. **Measured output:** no successful delivery without actual decoded QA. The
   2.5% gray metric includes legitimate AA and is not proof of zero ghosting.
   Colored ink requires separate interpretation; style is not machine approval.
4. **Bounded correction:** never retry the same failed fingerprint for an error;
   at most three repair rounds, then ESCALATED_TO_USER with a 4x frame crop.
   A repair requiring unavailable native paths/anchors stops for that input.
5. **Local/private state:** preserve old code/tests, write new jobs to a fresh
   authorized work directory, never overwrite unrelated results or publish
   client media/history. No automatic social posting, dependency installation,
   external API calls or hidden model use.

## Minimal CLI

```powershell
python agent/orchestrator.py capabilities
python agent/orchestrator.py init --logo D:/input/logo.png --candidate D:/input/candidate.mp4 --letters VM --out D:/work/job-v1 --mode auto --target capcut --memory-dir D:/work/private-memory
python agent/orchestrator.py run --job D:/work/job-v1/job_state.json
python agent/orchestrator.py status --job D:/work/job-v1/job_state.json
python agent/orchestrator.py lookup --job D:/work/job-v1/job_state.json --candidate F74
python agent/orchestrator.py resume --job D:/work/job-v1/job_state.json --selection CANDIDATE_ID
python agent/orchestrator.py resume --job D:/work/job-v1/job_state.json --candidate D:/input/repaired.mp4
python agent/orchestrator.py compile-reel --jobs D:/work/j1/job_state.json,D:/work/j2/job_state.json,D:/work/j3/job_state.json --out D:/work/reel-v1
python agent/orchestrator.py record-memory --job D:/work/job-v1/job_state.json
```

`--annotations FILE.json` may provide explicit role/negative-space facts. Those
facts remain supplied annotations, not machine observations. `--morph-window
START END` uses decoded frame indices, end exclusive. The existing runtime is
reused through runtime.local.json or MYCKY_* environment variables; no secrets or
machine-local config are published. MYCKY_AGENT_SKILL_ROOT supports either the
Git repository layout (skills/mycky-logo-motion) or the installed skill layout.
Checked-in memory/job_history.jsonl is an empty seed, never the default runtime
store. MemoryStore uses MYCKY_AGENT_MEMORY_DIR or private D:/.../_work memory on
Windows; a missing D drive is an explicit error, with no C fallback.
Set MYCKY_SCRATCH_ROOT, MYCKY_TEST_SCRATCH and MYCKY_AGENT_MEMORY_DIR to authorized
private work locations. Reports carry exact paths; open only what the next step
needs. Default summaries do not include anatomy arrays or the whole catalog.

Auto mode executes measured stages without reopening the concept. A candidate
video is a required render artifact, not a font-generated surrogate. If absent,
stage3 returns AWAITING_RENDER_INPUT with precise geometry references. Codex can
then fit/render native paths in the existing motion workflow and resume with the
result. JSON operators are engineering recipes, not recovered author source.

The machine state is validated against pipeline.schema.json before use/save.
A lock prevents concurrent writes; after a crash inspect the lock PID and job
state before manually removing a stale lock. Do not bypass a live lock. Source
changes require a fresh job. Verified candidate hashes are checked again before
packaging; an externally modified render must be supplied again through resume. No repair attempt rewrites the old skill functions.

Reel production is 3-5 jobs; two fixtures are supported for the specified test.
Long clips are trimmed and short clips held to 3.80s, reported explicitly; choose
jobs whose actual motion fits the slot. Pure SFX are synthesized per boundary,
not downloaded music. The card's 19:08 UTC+7 is a scheduling suggestion from the
brief, not a measured engagement claim. Publishing remains a user action.

Verification: all existing Node/Python tests plus
`python -m unittest agent/tests/test_agent_orchestrator.py -v`.