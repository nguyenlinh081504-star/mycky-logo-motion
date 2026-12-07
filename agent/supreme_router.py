"""V6 personality lock, hash-verified opening typography and veto-first lesson routing."""
from __future__ import annotations
import copy,hashlib,json,math,struct
from pathlib import Path
import numpy as np
from PIL import Image,ImageFont,ImageDraw
from .common import skill_root,load_json,write_json
CONFIG_PATH='references/supreme-v6/supreme_brain_config.json'
def config():return load_json(skill_root()/CONFIG_PATH)
def load_registry():return load_json(skill_root()/'references/lesson_registry.json')['lessons']
def digest(value):return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
def finite(value):
    if isinstance(value,float) and not math.isfinite(value):raise ValueError('Nonfinite engine input')
    if isinstance(value,dict):
        for x in value.values():finite(x)
    elif isinstance(value,(list,tuple)):
        for x in value:finite(x)

class FontLock:
    bold_rel='assets/fonts/SPOTIFYMIXUI BOLD.TTF'
    bold_sha256='c327bf2c7af55be2fed580a822db4a31c04cff235c8fffa02bd02b4ef165bac1'
    def __init__(self,root=None):self.root=Path(root or skill_root())
    def _check(self,path):
        path=Path(path)
        try:return path.resolve()==(self.root/self.bold_rel).resolve() and hashlib.sha256(path.read_bytes()).hexdigest()==self.bold_sha256
        except OSError:return False
    def _glyph(self,cp):
        data=(self.root/self.bold_rel).read_bytes()
        n=struct.unpack_from('>H',data,4)[0]
        tables={data[12+16*i:16+16*i]:struct.unpack_from('>II',data,20+16*i) for i in range(n)}
        off,_=tables[b'cmap'];num=struct.unpack_from('>H',data,off+2)[0]
        for i in range(num):
            _,_,sub=struct.unpack_from('>HHI',data,off+4+i*8);pos=off+sub;fmt=struct.unpack_from('>H',data,pos)[0]
            if fmt==12:
                groups=struct.unpack_from('>I',data,pos+12)[0]
                for j in range(groups):
                    start,end,gid=struct.unpack_from('>III',data,pos+16+j*12)
                    if start<=cp<=end and gid+cp-start:return True
            elif fmt==4 and cp<65536:
                seg=struct.unpack_from('>H',data,pos+6)[0]//2;e=pos+14;s=e+2*seg+2;delta=s+2*seg;r=delta+2*seg
                for j in range(seg):
                    end=struct.unpack_from('>H',data,e+j*2)[0];start=struct.unpack_from('>H',data,s+j*2)[0]
                    if start<=cp<=end:
                        de=struct.unpack_from('>h',data,delta+j*2)[0];ro=struct.unpack_from('>H',data,r+j*2)[0]
                        gid=(cp+de)&65535 if ro==0 else struct.unpack_from('>H',data,r+j*2+ro+2*(cp-start))[0]
                        if ro and gid:gid=(gid+de)&65535
                        if gid:return True
        return False
    def render(self,text,size=160):
        if not self._check(self.root/self.bold_rel):raise ValueError('Locked Bold TTF missing or hash mismatch; no fallback permitted')
        if not isinstance(text,str) or not text.strip() or len(text)>100:raise ValueError('Opening letters must be bounded nonempty text')
        if type(size)!=int or not 1<=size<=2048:raise ValueError('Invalid glyph size')
        for c in text:
            if not self._glyph(ord(c)):raise ValueError('Locked font has no glyph for U+%04X'%ord(c))
        font=ImageFont.truetype(str(self.root/self.bold_rel),size)
        box=font.getbbox(text);im=Image.new('L',(max(1,box[2]-box[0]+8),max(1,box[3]-box[1]+8)))
        ImageDraw.Draw(im).text((4-box[0],4-box[1]),text,font=font,fill=255)
        mask=np.asarray(im)
        return mask,{'font_path':str((self.root/self.bold_rel).resolve()),'font_sha256':self.bold_sha256,'text':text,'size':size,
          'glyph_mask_sha256':hashlib.sha256(mask.tobytes()).hexdigest(),'glyph_shape':list(mask.shape),'renderer':'Pillow FreeType explicit TTF, no fallback'}
    def validate(self,proof):
        if not isinstance(proof,dict):return {'passed':False,'reason':'Missing render font proof'}
        path=proof.get('font_path','')
        if not self._check(path) or proof.get('font_sha256')!=self.bold_sha256:return {'passed':False,'reason':'Wrong/missing/tampered Bold font; no fallback'}
        try:
            _,fresh=self.render(proof['text'],proof['size'])
            ok=all(proof.get(k)==fresh[k] for k in ['glyph_mask_sha256','glyph_shape'])
        except (KeyError,ValueError,OSError):ok=False
        return {'passed':ok,'reason':'Font bytes and rendered glyph verified' if ok else 'Glyph render proof mismatch'}
    def browser_css(self):
        # Embedded font ensures explicit offline loading. Rendering adapter must await document.fonts.load and record proof.
        import base64
        if not self._check(self.root/self.bold_rel):raise ValueError('Font lock')
        return "@font-face{font-family:MyckyOpeningLocked;src:url(data:font/ttf;base64,"+base64.b64encode((self.root/self.bold_rel).read_bytes()).decode()+") format('truetype');font-weight:700;font-display:block}.opening-base-letter{font-family:MyckyOpeningLocked;font-weight:700;font-synthesis:none}"

def verify_opening_frames(frames,evidence,allowed_range=None):
    """Compare lossless opening pixels to the actual locked TTF glyph, not a family label."""
    if not evidence:raise ValueError('Missing actual opening frame font evidence')
    lock=FontLock()
    for e in evidence:
        proof=e['proof']
        if not lock.validate(proof)['passed']:raise ValueError('VETO_11: invalid opening font')
        alpha,_=lock.render(proof['text'],proof['size'])
        i=e['frame_index'];x,y=e['xy']
        if type(i)!=int or not 0<=i<len(frames):raise ValueError('Opening frame index outside actual render')
        if allowed_range is not None and not allowed_range[0]<=i<allowed_range[1]:raise ValueError('Font evidence is not in the opening scene')
        frame=np.asarray(frames[i])
        if type(i)!=int or type(x)!=int or type(y)!=int:raise ValueError('Opening evidence uses exact pixel registration')
        h,w=alpha.shape
        if x<0 or y<0 or y+h>frame.shape[0] or x+w>frame.shape[1]:raise ValueError('Opening proof clipped')
        crop=frame[y:y+h,x:x+w,:3].astype('int16')
        expected=np.repeat((255-alpha)[:,:,None],3,axis=2).astype('int16')
        if np.abs(crop-expected).max(initial=0)>2:raise ValueError('VETO_11: opening pixels do not match locked glyph')
    return True

class PersonalitySelector:
    def validate_tracks(self,personality,tracks):
        spec=self.select({},requested=personality)
        if not tracks:raise ValueError('Actual visible-motion tracks are required')
        for t in tracks:
            finite(t)
            if not t.get('ease') or t.get('ease') in ['linear','none']:raise ValueError('Visible motion requires personality easing')
            if t.get('overshoot',1)>spec['overshoot_max']:raise ValueError('Overshoot exceeds personality cap')
        heroes=[t for t in tracks if t.get('role')=='hero']
        for i,a in enumerate(heroes):
            for b in heroes[i+1:]:
                if max(a['peak_start'],b['peak_start'])<min(a['peak_end'],b['peak_end']):raise ValueError('More than one hero at peak velocity')
        return True
    def select(self,fp,*,requested=None,brand_vibe=''):
        finite(fp)
        if requested is not None and requested not in config()['personalities']:raise ValueError('Choose exactly one locked personality')
        vibe=brand_vibe.casefold()
        name=requested or ('PLAYFUL_LIFESTYLE' if any(w in vibe for w in ['kids','cute','playful']) else
          'ENERGETIC_BRUTALIST' if fp.get('angularity_score',0)>=.65 or any(w in vibe for w in ['sport','streetwear','brutalist']) else
          'PREMIUM_LUXURY' if fp.get('stroke_contrast_ratio',0)>=2.2 or any(w in vibe for w in ['luxury','beauty','fashion','jewelry']) else 'MINIMAL_TECH')
        return {'name':name,**copy.deepcopy(config()['personalities'][name]),'max_heroes':1,'hierarchy':['hero','support','texture'],
          'micro_hold_s':.15,'settle_hold_s':.7,'exit_to_entry_duration_ratio':.5,'camera_motion':'editorial_only; locked during final hold'}

class HardVetoRules:
    def evaluate(self,fp,context,candidate):
        finite([fp,context,candidate]);f=fp;c=context;p=candidate
        sym=f.get('symmetry',{});loops=f.get('source_closed_loops')
        triggers=[
          (f.get('crossing_count') or 0)>=1 or f.get('has_precarved_halo_gaps',False),
          f.get('stroke_contrast_ratio',0)>=2.2,
          loops is not None and loops>f.get('target_closed_loops',0) and f.get('angularity_score',0)>=.6,
          f.get('n_components',0)>=4 and f.get('angularity_score',0)>=.65,
          sym.get('rot180',0)>=.88 or sym.get('vertical',0)>=.88,
          f.get('negative_space_holes_between_letters',0)>=1,
          c.get('any_visible_motion',True),c.get('multi_element_scene',False) or 'OP_STAGGERED_SHARD_ASSEMBLY' in p.get('operators',[]),
          c.get('personality') in ['PREMIUM_LUXURY','MINIMAL_TECH'],True,c.get('opening_base_letters_scene',False)]
        traits=set(p.get('traits',[]))
        operators=set(p.get('operators',[]));all_bans={v for rule in config()['hard_vetoes'] for v in rule['ban']}
        traits|=operators.intersection(all_bans)
        known={v for row in load_registry() for v in row['operators']}|all_bans
        unknown=operators-known
        lessons=set(p.get('lesson_ids',[p.get('id')]))
        violations=([{'id':'INPUT_CONTRACT','unknown_operators':sorted(unknown)}] if unknown else []);active=[]
        for i,rule in enumerate(config()['hard_vetoes']):
            if not triggers[i]:continue
            active.append(rule['id']);bad=bool(traits.intersection(rule['ban']))
            if i==6:bad|=p.get('ease') in ['linear','none'] or any(x=='linear' for x in p.get('eases',[]))
            if i==7:
                starts=p.get('entry_frames',[]);fps=c.get('fps',60)
                bad|=len(starts)>1 and (len(set(starts))!=len(starts) or any(not .06-1e-8<=(b-a)/fps<=.12+1e-8 for a,b in zip(sorted(starts),sorted(starts)[1:])))
                if len(starts)<2:bad=True
                required=f.get('n_components',0) if 'OP_STAGGERED_SHARD_ASSEMBLY' in operators else c.get('entry_element_count',0)
                if required and len(starts)!=required:bad=True
            if i==8:bad|=p.get('overshoot',1)>min(1.02,c.get('overshoot_max',1.02))
            if i==9:
                bad|=p.get('random_seed_required',False) and p.get('seed') is None
                bad|=p.get('shadow_parented') is False or p.get('alpha_mode')=='white_paint'
            if i==10:bad|=not FontLock().validate(p.get('font_proof',c.get('font_proof')))['passed']
            if bad:violations.append({'id':rule['id'],'banned':rule['ban'],'required_safe_alternatives':rule['force']})
        return {'allowed':not violations,'active_vetoes':active,'violations':violations}

class SmartRouter:
    def select(self,fp,context=None,*,out=None):
        finite(fp);ctx=dict(context or {})
        personality=PersonalitySelector().select(fp,requested=ctx.get('personality'),brand_vibe=ctx.get('brand_vibe',''))
        ctx.update(personality=personality['name'],overshoot_max=personality['overshoot_max'])
        evaluated=[];survivors=[]
        cross=(fp.get('crossing_count') or 0)>0 or fp.get('has_precarved_halo_gaps',False)
        for row in load_registry():
            p={**copy.deepcopy(row),'lesson_ids':[row['id']],'ease':personality['ease'],'overshoot':1.,
               'font_proof':ctx.get('font_proof'),'entry_frames':[0,6] if ctx.get('multi_element_scene') else [0]}
            if row['id']=='L34':p['entry_frames']=[i*6 for i in range(max(2,int(fp.get('n_components',0))))]
            # Do not force combined triggered "force" arrays as mutually incompatible universal pipelines.
            # Each ban is hard; safe alternatives still require artwork preconditions.
            guard=HardVetoRules().evaluate(fp,ctx,p)
            reasons=[];kind=row.get('kind','legacy')
            if cross and fp.get('stroke_contrast_ratio',0)>=2.2 and fp.get('angularity_score',0)>=.6 and fp.get('loop_topology_delta',0):
                reasons.append('Conflicting interlock/loop-to-shard geometry requires explicit composite decomposition; do not guess a single lesson')
            if cross and row['id']!='L25' and not ctx.get('decomposition_verified'):reasons.append('Crossings require L25 or verified per-letter decomposition')
            if row['id'] in ['L06','L18']:
                need='vertical' if row['id']=='L06' else 'rot180'
                if fp.get('symmetry',{}).get(need,0)<.88:reasons.append('Missing matching '+need+' symmetry proof; L06/L18 are not interchangeable')
            if row['id']=='L26' and not ctx.get('wordmark_supplied'):reasons.append('Missing original wordmark artwork')
            if row['id']=='L33' and not (fp.get('is_monoline') or ctx.get('stroke_weight_transition')):reasons.append('Stroke-weight breathe needs measured monoline geometry or explicit weight-transition intent')
            if kind=='legacy' and not ctx.get('legacy_geometry_verified',{}).get(row['id']):reasons.append('Legacy lesson requires its measured geometry contract, not a letter-name guess')
            if kind=='mockup' and not ctx.get('mockups_supplied'):reasons.append('Missing two real mockup assets')
            if row['id']=='L32' and not ctx.get('counter_mask_supplied'):reasons.append('Missing explicit negative-space owner mask')
            if row['id'] in ['L28','L29','L34'] and fp.get('angularity_score',0)<.6:reasons.append('Not measured angular shard geometry')
            if row['id']=='L34' and not 4<=fp.get('n_components',0)<=7:reasons.append('L34 requires 4 to 7 measured disconnected shards')
            if row['id']=='L27' and fp.get('stroke_contrast_ratio',0)<2.2:reasons.append('No measured high contrast')
            # Symmetric outline alone does not prove cloned semantic modules; these remain proposals.
            top=1. if ((cross and row['id']=='L25') or (not cross and row['id']=='L27' and fp.get('stroke_contrast_ratio',0)>=2.2) or (not cross and row['id']=='L34' and fp.get('n_components',0)>=4) or (row['id']=='L33' and (fp.get('is_monoline') or ctx.get('stroke_weight_transition'))) or (row['id'] in ['L28','L29'] and fp.get('angularity_score',0)>=.6)) else .45
            lo,hi=row.get('component_range',[1,10000]);comp=1. if lo<=fp.get('n_components',1)<=hi else .1
            sty=1. if (row.get('style')=='angular' and fp.get('angularity_score',0)>=.6) or (row.get('style')=='contrast' and fp.get('stroke_contrast_ratio',0)>=2.2) else .5
            parts={'topology_match':top,'component_count_match':comp,'style_contrast_angularity_match':sty,
              'logic_readability':row.get('logic_readability',.7),'transition_synergy':1. if ctx.get('wordmark_type') is not None and ctx.get('wordmark_type')==row.get('wordmark_type') else .5}
            score=round(100*sum(config()['scorer_weights'][k]*v for k,v in parts.items()),6)
            e={'id':row['id'],'operators':row['operators'],'allowed':guard['allowed'] and not reasons,'score':score,
               'score_terms':parts,'active_vetoes':guard['active_vetoes'],'violations':guard['violations'],'precondition_rejections':reasons}
            evaluated.append(e)
            if e['allowed']:survivors.append(e)
        survivors.sort(key=lambda x:(-x['score'],x['id']))
        body={'schema':'SelectionRationale','version':'6.0.0-supreme','status':'SELECTED' if survivors else 'BLOCKED',
          'personality':personality,'fingerprint':fp,'context':ctx,'evaluated':evaluated,'selected':survivors[0] if survivors else None,
          'selection_status':'deterministic_engineering_proposal_requires_fitted_geometry_and_visual_QA'}
        body['rationale_sha256']=digest(body)
        if out:write_json(out,body)
        return body
