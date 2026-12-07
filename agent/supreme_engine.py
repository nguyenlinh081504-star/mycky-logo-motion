"""V6 render-boundary integration and compact CLI. No arbitrary code from JSON is evaluated."""
from __future__ import annotations
import argparse,json,sys,hashlib
from pathlib import Path
if __package__ in (None,''):
    sys.path.insert(0,str(Path(__file__).resolve().parent.parent));__package__='agent'
from .common import load_json,write_json,get_lab
# Reuse the installed runtime's configured dependency directories before loading
# numerical modules. Do not depend on the caller's temporary PYTHONPATH.
get_lab()
from .supreme_router import FontLock,SmartRouter,PersonalitySelector,HardVetoRules,digest,load_registry,verify_opening_frames,config
from .supreme_geometry import LogoTopologyFingerprint,UnweaveDecomposer
VERSION='6.0.0-supreme'

class SupremeMotionEngine:
    def plan(self,target,letters,output_dir,*,context=None,semantic_evidence=None):
        import numpy as np
        from PIL import Image
        ctx=dict(context or {});out=Path(output_dir);out.mkdir(parents=True,exist_ok=True)
        masks=[];proofs=[]
        for i,c in enumerate(letters):
            if c.isspace():continue
            mask,proof=FontLock().render(c,160);masks.append(mask);proofs.append(proof)
            Image.fromarray(mask).save(out/f'opening_{i:02d}_alpha.png')
        ctx['opening_base_letters_scene']=bool(masks)
        if masks:
            # Combined proof is independently reproducible; individual masks remain editable.
            _,ctx['font_proof']=FontLock().render(letters,160)
            ctx['multi_element_scene']=len(masks)>1
        fp=LogoTopologyFingerprint().analyze(target,source_masks=masks,semantic_evidence=semantic_evidence)
        rationale=SmartRouter().select(fp,ctx,out=out/'SelectionRationale.json')
        write_json(out/'opening-font-proof.json',{'glyphs':proofs,'combined':ctx.get('font_proof')})
        write_json(out/'LogoTopologyFingerprint.json',fp)
        return {'version':VERSION,'status':rationale['status'],'rationale':str((out/'SelectionRationale.json').resolve()),
          'rationale_sha256':rationale['rationale_sha256'],'selected':rationale['selected'],
          'next':'Fit explicit geometry/ownership, render intermediate states, then audit through render_and_export. Never infer hidden contours from fingerprint alone.'}

    def pre_render(self,rationale):
        r=load_json(rationale) if isinstance(rationale,(str,Path)) else rationale
        expected=r.get('rationale_sha256');body={k:v for k,v in r.items() if k!='rationale_sha256'}
        if digest(body)!=expected:raise ValueError('SelectionRationale changed; plan again before rendering')
        if r.get('status')!='SELECTED' or not r.get('selected'):raise ValueError('No allowed selection')
        fresh=SmartRouter().select(r['fingerprint'],r['context'])
        eligible=next((x for x in fresh['evaluated'] if x['id']==r['selected']['id']),None)
        if not eligible or not eligible['allowed'] or r['selected']!=eligible:raise ValueError('Selection differs from current eligible registry operators/score; plan again')
        check=HardVetoRules().evaluate(r['fingerprint'],r['context'],{
            **r['selected'],'traits':self._row(r)['traits'] if 'traits' in self._row(r) else [],
            'lesson_ids':[r['selected']['id']],'font_proof':r['context'].get('font_proof'),
            'ease':r['personality']['ease'],'overshoot':1,'entry_frames':[0,6] if r['context'].get('multi_element_scene') else [0]})
        if not check['allowed']:raise ValueError('Render blocked by current veto checks: '+str(check['violations']))
        return r
    def _row(self,r):return next(x for x in load_registry() if x['id']==r['selected']['id'])

    def validate_render_evidence(self,r,bundle):
        """Bind the real renderer's glyphs and motion manifest to its approved plan."""
        if not isinstance(bundle,dict):raise ValueError('Renderer must return actual frames and authored QA evidence')
        bundle=dict(bundle)
        opening=bundle.pop('opening_evidence',None)
        manifest=bundle.pop('motion_manifest',None)
        if not manifest:raise ValueError('Actual renderer motion manifest is required before export')
        if manifest.get('operators')!=r['selected']['operators']:raise ValueError('Renderer operators differ from SelectionRationale; plan again')
        if r['context'].get('opening_base_letters_scene'):
            window=manifest.get('opening_frame_range')
            if not isinstance(window,list) or len(window)!=2 or any(type(x)!=int for x in window) or not 0<=window[0]<window[1]<=len(bundle['frames']):raise ValueError('Actual opening scene half-open frame range required')
            verify_opening_frames(bundle['frames'],opening,window)
            observed=''.join(e['proof']['text'] for e in opening)
            wanted=r['context']['font_proof']['text']
            if observed!=wanted:raise ValueError('Opening evidence must cover every base letter once in order')
        PersonalitySelector().validate_tracks(r['personality']['name'],manifest.get('tracks',[]))
        actual=HardVetoRules().evaluate(r['fingerprint'],r['context'],{**manifest,'font_proof':r['context'].get('font_proof')})
        if not actual['allowed']:raise ValueError('Actual renderer violates hard vetoes: '+str(actual['violations']))
        bundle['selection_rationale']=r
        return bundle

    def render_and_export(self,rationale,render,export,*,output_path,repair=None):
        from .supreme_auditor import audited_export
        r=self.pre_render(rationale)
        def guarded_render(attempt,prescription):
            self.pre_render(r)
            return self.validate_render_evidence(r,render(attempt,prescription))
        return audited_export(guarded_render,export,repair=repair,max_repair_passes=2,output_path=output_path,config=config())

def audit_npz(npz,target,out,*,rationale,evidence):
    import numpy as np
    from PIL import Image
    from .supreme_auditor import audit_motion_continuity
    from .supreme_geometry import ink_mask
    r=SupremeMotionEngine().pre_render(rationale)
    e=load_json(evidence)
    with np.load(npz,allow_pickle=False) as d:
        if 'frames' not in d:raise ValueError('NPZ must contain actual RGB frames')
        args={k:d[k] for k in ['timestamps','background_masks','icon_masks'] if k in d}
        args.update({k:e[k] for k in ['scene_types','cut_boundaries','continuity_exceptions','intended_reveals','source_hash','visual_review','motion_manifest','opening_evidence'] if k in e})
        args.update(frames=d['frames'],target_logo_mask=ink_mask(target),output_dir=out)
        guarded=SupremeMotionEngine().validate_render_evidence(r,args)
        return audit_motion_continuity(config=config(),**guarded)

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__);s=p.add_subparsers(dest='command',required=True)
    s.add_parser('capabilities')
    a=s.add_parser('plan');a.add_argument('--logo',required=True);a.add_argument('--letters',default='');a.add_argument('--out',required=True);a.add_argument('--context');a.add_argument('--semantic-evidence')
    a=s.add_parser('font');a.add_argument('--text',required=True);a.add_argument('--size',type=int,default=160);a.add_argument('--out',required=True)
    a=s.add_parser('audit');a.add_argument('--frames-npz',required=True);a.add_argument('--target-mask',required=True);a.add_argument('--rationale',required=True);a.add_argument('--evidence',required=True);a.add_argument('--out',required=True)
    a=s.add_parser('decompose');a.add_argument('--contract',required=True);a.add_argument('--out',required=True)
    a=p.parse_args(argv)
    if a.command=='capabilities':return {'version':VERSION,'commands':['plan','font','decompose','audit'],'runtime_operators':11,'lessons':34,'vetoes':11,'gates':6,'max_auto_repairs':2,'render_contract':'Python SupremeMotionEngine.render_and_export accepts real fitted renderer callback, never generates final logo from guesses'}
    if a.command=='plan':return SupremeMotionEngine().plan(a.logo,a.letters,a.out,context=load_json(a.context) if a.context else None,semantic_evidence=load_json(a.semantic_evidence) if a.semantic_evidence else None)
    if a.command=='font':
        from PIL import Image
        alpha,proof=FontLock().render(a.text,a.size);o=Path(a.out);o.mkdir(parents=True,exist_ok=True)
        Image.fromarray(alpha).save(o/'opening-alpha.png');write_json(o/'font-proof.json',proof);return proof
    if a.command=='decompose':
        import numpy as np
        from PIL import Image
        from .supreme_geometry import ink_mask
        c=load_json(a.contract);o=Path(a.out);o.mkdir(parents=True,exist_ok=True)
        # JSON references image paths/anchors only, never eval or script commands.
        shared=[{**x,'mask':ink_mask(x['mask'])} for x in c.get('shared_masks',[])]
        holes={k:[ink_mask(x) for x in v] for k,v in c.get('counter_masks',{}).items()}
        r=UnweaveDecomposer().decompose(c['glyph_masks'],shared_masks=shared,bridges=c.get('bridges',[]),counter_masks=holes)
        for k,v in r.pop('glyphs').items():
            if not k.replace('_','').isalnum():raise ValueError('Unsafe glyph filename')
            Image.fromarray(v).save(o/(k+'-restored-alpha.png'))
        write_json(o/'restoration-evidence.json',r);return r
    if a.command=='audit':return audit_npz(a.frames_npz,a.target_mask,a.out,rationale=a.rationale,evidence=a.evidence)

if __name__=='__main__':
    try:print(json.dumps(main(),ensure_ascii=False,allow_nan=False,separators=(',',':')))
    except (ValueError,KeyError,TypeError,OSError,ImportError) as exc:
        print(json.dumps({'status':'ERROR','message':str(exc)},ensure_ascii=False),file=sys.stderr);sys.exit(2)
