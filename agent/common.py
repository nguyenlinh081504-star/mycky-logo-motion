"""Layout-aware adapters. Existing skill code is imported, never rewritten."""
from __future__ import annotations
import hashlib, importlib.util, json, os, sys, tempfile
from pathlib import Path

_AGENT = Path(__file__).resolve().parent
_LAB = None

def skill_root():
    override = os.environ.get('MYCKY_AGENT_SKILL_ROOT')
    candidates = ([Path(override)] if override else []) + [_AGENT.parent/'skills/mycky-logo-motion', _AGENT.parent]
    for p in candidates:
        if (p/'scripts/logo_lab.py').is_file() and (p/'SKILL.md').is_file():
            return p.resolve()
    raise ValueError('Cannot locate existing mycky-logo-motion; set MYCKY_AGENT_SKILL_ROOT.')

def agent_root(): return _AGENT

def get_lab():
    global _LAB
    if _LAB is None:
        spec = importlib.util.spec_from_file_location('mycky_agent_legacy_logo_lab', skill_root()/'scripts/logo_lab.py')
        module = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = module
        spec.loader.exec_module(module)
        _LAB = module
    return _LAB

def _reject_constant(value): raise ValueError('Non-finite JSON number: '+value)

def load_json(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'), parse_constant=_reject_constant)

def write_json(path, data):
    path=Path(path); path.parent.mkdir(parents=True,exist_ok=True)
    payload=json.dumps(data,ensure_ascii=False,indent=2,allow_nan=False)+'\n'
    fd,name=tempfile.mkstemp(prefix='.'+path.name+'-',suffix='.tmp',dir=path.parent)
    try:
        with os.fdopen(fd,'w',encoding='utf-8',newline='\n') as f:
            f.write(payload);f.flush();os.fsync(f.fileno())
        os.replace(name,path)
    finally:
        if os.path.exists(name):os.unlink(name)
    return str(path.resolve())

def file_sha256(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''):h.update(chunk)
    return h.hexdigest()

def compact_summary(stage,report,paths=None):
    refs=report.get('reference_paths',[]) if isinstance(report,dict) else []
    return {'stage':stage,'status':report.get('status','PASS' if report.get('passed') else 'REVIEW_REQUIRED'),
            'reports':list(paths or []),'references_to_read':refs[:5]}