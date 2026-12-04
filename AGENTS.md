# Mycky Logo Motion Agent V4.5

- Use the additive agent CLI first; preserve existing skills/** code and tests.
- No job yet: `python agent/orchestrator.py capabilities`.
- Existing job: `python agent/orchestrator.py status --job ABS/job_state.json`.
- Work: use CLI init/run/resume; read its compact JSON before opening documents.
- Candidate details: use `lookup --job JOB --candidate ID`; do not dump the catalog.
- Read only exact files returned in references_to_read for the current step.
- Do not preload SKILL.md, agent/AGENT.md, formulas.json or the lesson library.
- Ideation stops after stage3; Auto proceeds with a fitted candidate render.
- Missing render/native anchors must produce an explicit waiting status, not PASS.
- Numeric QA is technical evidence; keep visual/client approval separate.
- At most3 repair rounds; never repeat a failed prescription fingerprint.
- Keep client media, job state and runtime memory in authorized private work paths.
- Never commit runtime.local.json, job history, client renders, caches or secrets.
- Run existing suites and agent/tests/test_agent_orchestrator.py before publishing.