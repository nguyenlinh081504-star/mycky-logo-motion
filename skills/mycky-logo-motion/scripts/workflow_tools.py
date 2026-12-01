"""Small planning helpers for the four-step workflow; no semantic logo recognition.

All coordinates are final output pixels. Evidence and art direction remain human/
agent assessments. Screening scores never approve module fit or contour repairs.
"""
import argparse,json,math,re
from pathlib import Path

WEIGHTS100={'ancestry':30,'topology':30,'endpoint':25,'pacing':15}
GATES=('artwork_identity','topology','ancestry','connectivity','phase_order','no_spurious_strokes')

def _size(pair):
 if len(pair)!=2 or not all(isinstance(v,(int,float)) and not isinstance(v,bool) and math.isfinite(v) and v>0 for v in pair):
  raise ValueError('two positive finite dimensions required')
 return tuple(float(v) for v in pair)

def fit_layout(icon_size,lockup_size,canvas=(1080,1920),hero_limit=(560,520),lockup_limit=(900,760),hero_center=(540,960),lockup_center=(540,940),safe_margin=90):
 """Sizes share registered source units; height760 is a configurable example."""
 iw,ih=_size(icon_size);lw,lh=_size(lockup_size);cw,ch=_size(canvas)
 hw,hh=_size(hero_limit);bw,bh=_size(lockup_limit)
 if not isinstance(safe_margin,(int,float)) or not math.isfinite(safe_margin) or safe_margin<0:raise ValueError('invalid safe margin')
 for center,limit in [(hero_center,(hw,hh)),(lockup_center,(bw,bh))]:
  if len(center)!=2 or not all(math.isfinite(float(v)) for v in center):raise ValueError('finite center required')
  x,y=center;w,h=limit
  if x-w/2<safe_margin or x+w/2>cw-safe_margin or y-h/2<safe_margin or y+h/2>ch-safe_margin:
   raise ValueError('requested layout envelope exceeds safe canvas; change center/limits')
 hero=min(hw/iw,hh/ih);lock=min(bw/lw,bh/lh);rw,rh=lw*lock,lh*lock
 return {'hero_scale':hero,'lockup_scale':lock,'hero_render_size':(iw*hero,ih*hero),
  'lockup_render_size':(rw,rh),'hero_center':tuple(hero_center),'lockup_center':tuple(lockup_center),
  'horizontal_margins':(lockup_center[0]-rw/2,cw-lockup_center[0]-rw/2),
  'width_limit_active':math.isclose(lock,bw/lw,abs_tol=1e-10),
  'shrink_ratio':lock/hero,'is_shrink':lock<hero,
  'note':'Ratio assumes icon and full lockup use the same registered source units; no automatic half-scale or90px-margin claim.'}

def example_timeline(slogan=False):
 """One feasible312-frame portrait schedule, not a universal motion template."""
 if not isinstance(slogan,bool):raise ValueError('slogan must be boolean')
 last_text=225 if slogan else 213
 names=['entry','read_hold','prepare','main_motion','icon_hold','group_shrink','text_reveal','final_hold']
 edges=[0,21,51,96,138,165,189,last_text,312]
 phases=[{'name':name,'start':a,'end':b} for name,a,b in zip(names,edges,edges[1:])]
 events=[{'name':'wordmark','start':189,'end':213,'dy_from':-14}]
 if slogan:events.append({'name':'slogan','start':204,'end':225,'dy_from':-10})
 return {'fps':60,'total_frames':312,'duration_s':5.2,'frame_interval':'[start,end), last output frame311',
  'phases':phases,'text_events':events,'note':'Use only when the requested artwork/concept fits; prepare45frames can be place21+hold24 or a module transition. A different mechanism may require a different budget.'}

def qa_frames(total_frames,windows,boundaries,minimum=20):
 """Keep all boundary triplets and dense difficult-window samples, then fill gaps."""
 if isinstance(total_frames,bool) or not isinstance(total_frames,int) or total_frames<1:raise ValueError('positive integer frame count required')
 if isinstance(minimum,bool) or not isinstance(minimum,int) or minimum<1:raise ValueError('positive minimum required')
 frames={0,total_frames-1}
 for start,end in windows:
  if not isinstance(start,int) or not isinstance(end,int) or not 0<=start<end<=total_frames:raise ValueError('windows use valid half-open frame ranges')
  for j in range(5):frames.add(round(start+(end-1-start)*j/4))
 for b in boundaries:
  if not isinstance(b,int) or not 0<=b<=total_frames:raise ValueError('invalid boundary frame')
  frames.update(f for f in (b-1,b,b+1) if 0<=f<total_frames)
 target=min(total_frames,minimum)
 pool=sorted({f for start,end in windows for f in range(start,end)}-frames)
 # Prefer more difficult-window points, but never prune a mandatory boundary.
 while len(frames)<target and pool:
  f=max(pool,key=lambda x:min(abs(x-y) for y in frames));frames.add(f);pool.remove(f)
 while len(frames)<target:
  f=max((x for x in range(total_frames) if x not in frames),key=lambda x:min(abs(x-y) for y in frames));frames.add(f)
 return sorted(frames)

def _evidence(value):
 return isinstance(value,str) and bool(value.strip()) and re.match(r'^(pending|todo|unknown|tbd|replace|chưa)\b',value.strip(),re.I) is None

def score_candidate(assessments,checks,visual_review):
 """Explicit30/30/25/15 profile; does not change logo_lab's legacy selector."""
 rejected=[key for key in GATES if checks.get(key) is False]
 if visual_review.get('status')=='fail':rejected.append('visual_review')
 pending=[key for key in GATES if checks.get(key) is not True and checks.get(key) is not False]
 evidence=visual_review.get('evidence')
 if visual_review.get('status')!='pass' or not isinstance(evidence,list) or not evidence or not all(_evidence(x) for x in evidence):pending.append('frame_and_playback_evidence')
 total=0
 for key,weight in WEIGHTS100.items():
  item=assessments.get(key,{})
  value=item.get('value')
  if isinstance(value,bool) or not isinstance(value,(float,int)) or not math.isfinite(value) or not 0<=value<=1 or not _evidence(item.get('basis')):
   pending.append(key)
  else:total+=value*weight
 status='rejected' if rejected else 'pending' if pending else 'eligible'
 return {'status':status,'score100':0 if rejected else None if pending else round(total,4),
  'weights':dict(WEIGHTS100),'rejected':rejected,'pending':pending,
  'claim_boundary':'Scores rank only submitted visually tested candidates; no autonomous semantic judgment or guaranteed optimum.'}

def symmetry_hint(iou):
 if isinstance(iou,bool) or not isinstance(iou,(int,float)) or not math.isfinite(iou) or not 0<=iou<=1:raise ValueError('IoU must be finite within0..1')
 return {'screening_band':'strong_silhouette' if iou>=.95 else 'candidate' if iou>=.70 else 'ambiguous' if iou>=.55 else 'weak',
  'module_verified':False,'automatic_optical_settle':False,'route_status':'unresolved',
  'next':'Register semantic modules, compare alternate transforms and inspect full outer/inner overlays; whole-icon self-IoU alone selects no formula.'}

def main():
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument('--icon',nargs=2,type=float,metavar=('W','H'))
 parser.add_argument('--lockup',nargs=2,type=float,metavar=('W','H'))
 parser.add_argument('--slogan',action='store_true');parser.add_argument('--out',type=Path)
 args=parser.parse_args();result={'timeline_example':example_timeline(args.slogan)}
 if args.icon or args.lockup:
  if not args.icon or not args.lockup:parser.error('provide both --icon and --lockup')
  result['layout_example']=fit_layout(args.icon,args.lockup)
 phase=result['timeline_example']['phases'];boundaries={p['end'] for p in phase[:-1]}
 for event in result['timeline_example']['text_events']:boundaries.update([event['start'],event['end']])
 result['qa_frame_indices']=qa_frames(312,[(96,138)],sorted(boundaries))
 if args.out:
  args.out.parent.mkdir(parents=True,exist_ok=True);args.out.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
 print(json.dumps(result,ensure_ascii=False,separators=(',',':')))

if __name__=='__main__':main()
