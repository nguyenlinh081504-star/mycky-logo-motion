"""V6 measured pixel geometry and explicit-anchor restoration; no semantic guessing."""
from __future__ import annotations
import math
from pathlib import Path
import numpy as np
import cv2
from PIL import Image

def ink_mask(value):
    if isinstance(value,(str,Path)):
        rgba=np.asarray(Image.open(value).convert('RGBA'))
        return ((255-rgba[:,:,:3].min(2))*rgba[:,:,3].astype(float)/255)>127
    a=np.asarray(value)
    if a.ndim==2:
        if a.dtype==bool:return a.copy()
        return a>(.5 if a.max(initial=0)<=1 else 127)
    if a.ndim!=3 or a.shape[2] not in (3,4):raise ValueError('Expected mask, RGB or RGBA')
    gray=a[:,:,:3].min(2).astype(float)
    alpha=a[:,:,3]/255 if a.shape[2]==4 else 1
    return (255-gray)*alpha>127

def counter_masks(mask):
    n,l,s,_=cv2.connectedComponentsWithStats((~mask).astype('uint8'),8)
    out=[]
    for i in range(1,n):
        x,y,w,h,area=s[i]
        if x>0 and y>0 and x+w<mask.shape[1] and y+h<mask.shape[0] and area>=4:out.append(l==i)
    return out

def iou(a,b):
    u=np.count_nonzero(a|b)
    return float(np.count_nonzero(a&b)/u) if u else 1.

class LogoTopologyFingerprint:
    def analyze(self,target,source_masks=(),*,semantic_evidence=None):
        m=ink_mask(target)
        if m.ndim!=2 or m.size>32_000_000 or not m.any():raise ValueError('Empty or oversized logo; isolate icon ROI first')
        h,w=m.shape;n,l,s,_=cv2.connectedComponentsWithStats(m.astype('uint8'),8)
        threshold=.004*int(m.sum());components=[{'label':i,'bbox':list(map(int,s[i,:4])),'area':int(s[i,4])} for i in range(1,n) if s[i,4]>=threshold]
        ys,xs=np.where(m);crop=m[ys.min():ys.max()+1,xs.min():xs.max()+1]
        dt=cv2.distanceTransform(m.astype('uint8'),cv2.DIST_L2,5)
        ridge=(dt>=cv2.dilate(dt,np.ones((3,3),np.uint8))-1e-5)&m
        radii=dt[ridge];p15,p90=np.percentile(radii,[15,90])
        ratio=float(p90/max(p15,1e-9));median_width=float(2*np.median(radii))
        contours,_=cv2.findContours(m.astype('uint8'),cv2.RETR_LIST,cv2.CHAIN_APPROX_NONE)
        per=0.;angular=0.
        for c in contours:
            a=cv2.approxPolyDP(c,1.5,True)[:,0,:].astype(float)
            if len(a)<3:continue
            for j,p in enumerate(a):
                prev=a[j-1]-p;nxt=a[(j+1)%len(a)]-p
                length=float(np.linalg.norm(nxt));den=float(np.linalg.norm(prev)*np.linalg.norm(nxt))
                angle=math.degrees(math.acos(float(np.clip(prev.dot(nxt)/den,-1,1)))) if den else 180
                # Perimeter carried by fitted straight segments incident to sharp corners.
                per+=length
                if angle<110:angular+=length
        angularity=angular/per if per else 0.
        # Skeleton junction clusters are geometric candidates, not over/under ownership.
        skeleton=np.zeros_like(m,np.uint8);work=m.astype('uint8')*255;cross=cv2.getStructuringElement(cv2.MORPH_CROSS,(3,3))
        for _ in range(max(h,w)):
            er=cv2.erode(work,cross);skeleton|=cv2.subtract(work,cv2.dilate(er,cross));work=er
            if not work.any():break
        sk=skeleton>0;neighbors=cv2.filter2D(sk.astype('uint8'),-1,np.ones((3,3),np.uint8))-sk
        ring=[np.roll(np.roll(sk,dy,0),dx,1) for dy,dx in [(-1,0),(-1,1),(0,1),(1,1),(1,0),(1,-1),(0,-1),(-1,-1)]]
        transitions=sum((~ring[i]&ring[(i+1)%8]).astype('uint8') for i in range(8))
        jmask=(transitions>=3)&sk
        jn,_,js,_=cv2.connectedComponentsWithStats(cv2.dilate(jmask.astype('uint8'),np.ones((3,3),np.uint8)),8)
        junctions=max(0,jn-1)
        holes=counter_masks(m);sources=[ink_mask(x) for x in source_masks]
        src_loops=sum(len(counter_masks(x)) for x in sources) if sources else None
        # Measured narrow white strips with ink on either side; candidates only.
        gaps=[]
        maxgap=max(1,int(.35*median_width))
        for trans,scan in [(False,m),(True,m.T)]:
            for y in range(0,scan.shape[0],max(1,scan.shape[0]//128)):
                row=scan[y];changes=np.diff(np.pad(row.astype(int),(1,1)));starts=np.where(changes==1)[0];ends=np.where(changes==-1)[0]
                for a,b in zip(ends[:-1],starts[1:]):
                    if 1<=b-a<=maxgap:gaps.append({'axis':'y' if trans else 'x','scan':y,'start':int(a),'end':int(b)})
        ev=semantic_evidence or {}
        verified=ev.get('crossings',[])
        for x in verified:
            if not x.get('evidence') or not x.get('owners') or 'point' not in x:raise ValueError('Crossing needs owners/point/evidence')
        sym={'vertical':iou(crop,np.fliplr(crop)),'horizontal':iou(crop,np.flipud(crop)),'rot180':iou(crop,np.flip(crop,(0,1)))}
        return {'schema':'LogoTopologyFingerprint','letter_count':len(sources) if sources else None,'n_components':len(components),'components':components,
          'crossing_count':len(verified) if 'crossings' in ev else None,'crossing_count_status':'verified_owner_anchors' if 'crossings' in ev else 'skeleton_junction_candidates_not_semantic_proof',
          'junction_candidates':junctions,'has_precarved_halo_gaps':bool(ev.get('halo_gaps')),'halo_gap_candidates':gaps[:256],
          'stroke_contrast_ratio':round(ratio,6),'median_stroke_width':round(median_width,6),'angularity_score':round(angularity,6),'curvature_score':round(1-angularity,6),
          'symmetry':{k:round(v,6) for k,v in sym.items()},'negative_space_holes':len(holes),'negative_space_holes_between_letters':int(ev.get('negative_space_holes_between_letters',0)),
          'source_closed_loops':src_loops,'target_closed_loops':len(holes),'loop_topology_delta':abs(src_loops-len(holes)) if src_loops is not None else None,
          'is_monoline':ratio<=1.45,'aspect_ratio':round(crop.shape[1]/crop.shape[0],6),'bbox':[int(xs.min()),int(ys.min()),int(xs.max()+1),int(ys.max()+1)],
          'measurement_resolution':[w,h],'ownership_status':'requires_explicit_glyph_layers_or_anchors','hidden_geometry_not_inferred':True}

def analyze_logo_topology(target_png,source_letters=(),**kwargs):
    return LogoTopologyFingerprint().analyze(target_png,source_masks=source_letters,**kwargs)

class UnweaveDecomposer:
    """Restore only caller-identified owners with cubic anchors; preserve open hooks."""
    def decompose(self,glyph_masks,*,shared_masks=(),bridges=(),counter_masks=None,allow_topology_change=()):
        if not glyph_masks:raise ValueError('Supply observed owner masks; flattened artwork cannot prove hidden strokes')
        glyphs={k:ink_mask(v).astype('uint8')*255 for k,v in glyph_masks.items()}
        shapes={x.shape for x in glyphs.values()}
        if len(shapes)!=1:raise ValueError('Owners need the same coordinate frame')
        shape=next(iter(shapes));restored=[];original_holes={o:globals()['counter_masks'](v>127) for o,v in glyphs.items()}
        for shared in shared_masks:
            owners=shared['owners'];m=ink_mask(shared['mask'])
            if m.shape!=shape or not owners or any(o not in glyphs for o in owners):raise ValueError('Invalid shared owner geometry')
            for o in owners:glyphs[o]=np.maximum(glyphs[o],m.astype('uint8')*255)
        for b in bridges:
            if not b.get('evidence') or b.get('owner') not in glyphs:raise ValueError('Restoration requires owner and explicit anchor evidence')
            ps=np.asarray(b['points'],float);width=float(b['width'])
            if ps.shape!=(4,2) or not np.isfinite(ps).all() or not math.isfinite(width) or width<=0:raise ValueError('Four finite cubic anchors and positive width required')
            if np.linalg.norm(ps[-1]-ps[0])<1e-6:raise ValueError('Do not close an open hook by a zero-span bridge')
            u=np.linspace(0,1,max(64,int(np.linalg.norm(np.diff(ps,axis=0),axis=1).sum()*2)))[:,None]
            points=(1-u)**3*ps[0]+3*(1-u)**2*u*ps[1]+3*(1-u)*u*u*ps[2]+u**3*ps[3]
            canvas=np.zeros((shape[0]*4,shape[1]*4),np.uint8)
            cv2.polylines(canvas,[np.rint(points*4).astype('int32')],False,255,max(1,round(width*4)),cv2.LINE_AA)
            mask=cv2.resize(canvas,(shape[1],shape[0]),interpolation=cv2.INTER_AREA)
            glyphs[b['owner']]=np.maximum(glyphs[b['owner']],mask)
            restored.append({'owner':b['owner'],'points':ps.tolist(),'width':width,'evidence':b['evidence'],'status':'inferred_from_explicit_anchors'})
        # Restore original counters by default; a bridge may never paint through a known hole.
        protected={o:list(v) for o,v in original_holes.items()}
        for o,holes in (counter_masks or {}).items():protected.setdefault(o,[]).extend(holes)
        for owner,holes in protected.items():
            if owner not in glyphs:raise ValueError('Unknown counter owner')
            for hole in holes:
                h=np.asarray(hole,bool)
                if h.shape!=shape:raise ValueError('Counter must match registered glyph')
                glyphs[owner][h]=0
        for owner,v in glyphs.items():
            if owner not in allow_topology_change and len(globals()['counter_masks'](v>127))>len(original_holes[owner]):raise ValueError('Restoration would close an intentional open hook; explicit topology-change authorization required')
        return {'glyphs':glyphs,'restorations':restored,'shared_ownership':[{'owners':s['owners']} for s in shared_masks],
          'status':'explicit_geometry_prepared','visual_validation':'pending','fill_rule':'evenodd','open_hooks':'unchanged unless explicitly bridged'}
