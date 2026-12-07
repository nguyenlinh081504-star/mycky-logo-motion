"""V6 image/geometry operator kernels.

Coverage masks are 2-D float arrays in [0,1] (uint8 0..255 also accepted).
RGBA inputs/outputs use straight-alpha uint8; interpolation, blur and warps run
on premultiplied channels. No kernel infers hidden ownership from a bitmap.
Progress is bounded [0,1], with exact endpoints where declared. SDF and numeric
smoothness do not prove pleasing geometry; render and inspect intermediates.
"""
from __future__ import annotations
import math
from typing import Sequence
import cv2
import numpy as np

def _q(value):
    if isinstance(value,bool) or not np.isscalar(value) or not math.isfinite(float(value)) or not 0 <= float(value) <= 1:
        raise ValueError("progress must be finite and in [0,1]")
    return float(value)

def _mask(value, shape=None):
    a=np.asarray(value)
    if a.ndim!=2 or min(a.shape)<1 or not np.isfinite(a).all():
        raise ValueError("mask must be a finite nonempty 2-D array")
    if a.dtype==np.uint8: a=a.astype(np.float32)/255
    else: a=a.astype(np.float32)
    if a.min()<0 or a.max()>1: raise ValueError("mask coverage must be in [0,1]")
    if shape is not None and a.shape!=shape: raise ValueError("mask sizes differ")
    return a

def _rgba(value):
    a=np.asarray(value)
    if a.ndim!=3 or a.shape[2]!=4 or min(a.shape[:2])<1 or a.dtype!=np.uint8:
        raise ValueError("RGBA must be uint8 HxWx4")
    return a

def _finite_xy(value, name="point"):
    v=np.asarray(value,dtype=float)
    if v.shape!=(2,) or not np.isfinite(v).all():raise ValueError(name+" must have two finite coordinates")
    return v

def _pm(rgba):
    a=_rgba(rgba).astype(np.float32)/255
    a[:,:,:3]*=a[:,:,3:]
    return a

def _straight(pm):
    pm=np.clip(pm,0,1)
    a=pm[:,:,3:]
    rgb=np.divide(pm[:,:,:3],a,out=np.zeros_like(pm[:,:,:3]),where=a>1e-8)
    return np.uint8(np.clip(np.concatenate([rgb,a],axis=2)*255+.5,0,255))

def composite_over(foreground, background):
    """Straight RGBA foreground over background; dimensions must agree."""
    f,b=_pm(foreground),_pm(background)
    if f.shape!=b.shape:raise ValueError("RGBA sizes differ")
    return _straight(f+b*(1-f[:,:,3:]))

def _warp_pm(pm, matrix):
    h,w=pm.shape[:2]
    return cv2.warpAffine(pm,np.asarray(matrix,np.float32),(w,h),
                          flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=0)

def _translated(rgba,offset):
    x,y=_finite_xy(offset,"offset")
    return _straight(_warp_pm(_pm(rgba),[[1,0,x],[0,1,y]]))

def _ease(q):
    return q*q*(3-2*q)

def _expo(q):
    return 1 if q==1 else (0 if q==0 else 1-2**(-10*q))

def _sdf(mask):
    # Outside-positive, inside-negative; finite on empty/full masks as well.
    m=np.uint8(mask>=.5)
    padded=np.pad(m,1)
    inside=cv2.distanceTransform(padded,cv2.DIST_L2,cv2.DIST_MASK_PRECISE)[1:-1,1:-1]
    outside=cv2.distanceTransform(1-padded,cv2.DIST_L2,cv2.DIST_MASK_PRECISE)[1:-1,1:-1]
    if not m.any():return np.full(mask.shape,math.hypot(*mask.shape)+1,np.float32)
    return outside-inside

def _sdf_alpha(field,aa=1.2):
    return np.clip(.5-field/aa,0,1).astype(np.float32)

def _filled_outer(mask):
    """Fill enclosed holes before a separate compound-counter subtraction."""
    m=np.uint8(mask>=.5)
    inv=np.pad(1-m,1,constant_values=1)
    flood=inv.copy();cv2.floodFill(flood,None,(0,0),2)
    holes=(flood[1:-1,1:-1]==1)
    return np.maximum(mask,holes.astype(np.float32))

def _crosses(path):
    def cross(a,b,c):
        u,v=b-a,c-a
        return u[0]*v[1]-u[1]*v[0]
    for i in range(len(path)-1):
        for j in range(i+2,len(path)-1):
            a,b,c,d=path[i],path[i+1],path[j],path[j+1]
            if cross(a,b,c)*cross(a,b,d)<0 and cross(c,d,a)*cross(c,d,b)<0:return True
    return False

def trim_path_interlock(mask, path_xy, progress, halo=None, ownership=None):
    """L25: reveal exact silhouette by projected cumulative arc length.

    path_xy is an ORDERED nondegenerate polyline. halo is a static coverage
    subtraction applied from the first revealed frame. At crossings, provide
    an HxW integer segment-ownership map (-1 means nearest) derived from fitted
    strand layers; this kernel refuses self-crossing paths without ownership.
    """
    a=_mask(mask);q=_q(progress);p=np.asarray(path_xy,dtype=np.float64)
    if p.ndim!=2 or p.shape[1]!=2 or len(p)<2 or not np.isfinite(p).all():raise ValueError("ordered path Nx2 required")
    vectors=np.diff(p,axis=0);lens=np.linalg.norm(vectors,axis=1)
    if np.any(lens<=1e-8):raise ValueError("path has repeated/degenerate segments")
    if _crosses(p) and ownership is None:raise ValueError("crossing path requires strand ownership")
    if ownership is not None:
        owner=np.asarray(ownership)
        if owner.shape!=a.shape or not np.issubdtype(owner.dtype,np.integer) or owner.min() < -1 or owner.max()>=len(lens):
            raise ValueError("invalid branch ownership")
    cut=np.zeros_like(a) if halo is None else _mask(halo,a.shape)
    end=a*(1-cut)
    if q==0:return np.zeros_like(a)
    if q==1:return end
    yy,xx=np.indices(a.shape,dtype=np.float64);pos=np.stack([xx,yy],axis=-1)
    best=np.full(a.shape,np.inf);sfield=np.zeros_like(a);cum=0.
    for i,(v,L) in enumerate(zip(vectors,lens)):
        u=np.clip(np.sum((pos-p[i])*v,axis=-1)/(L*L),0,1)
        dist=np.sum((pos-(p[i]+u[:,:,None]*v))**2,axis=-1)
        eligible=(owner==i)|(owner==-1) if ownership is not None else np.ones_like(a,dtype=bool)
        choose=(dist<best)&eligible
        sfield[choose]=cum+u[choose]*L;best[choose]=dist[choose];cum+=L
    reveal=np.clip((q*cum-sfield)+.5,0,1)
    return (end*reveal).astype(np.float32)

def _directional_blur(pm,vector,blur_px):
    if not math.isfinite(blur_px) or blur_px<0:raise ValueError("blur_px must be nonnegative")
    vec=_finite_xy(vector);length=np.linalg.norm(vec)
    if blur_px<.01 or length<1e-8:return pm
    unit=vec/length
    taps=min(39,max(3,int(math.ceil(blur_px))|1))
    result=np.zeros_like(pm)
    for t in np.linspace(-.5,.5,taps):
        result+=_warp_pm(pm,[[1,0,t*blur_px*unit[0]],[0,1,t*blur_px*unit[1]]])
    return result/taps

def wordmark_split_blur_snap(layers, progress, offsets=None, variant="split_horizontal", duration_s=.28):
    """L26: transform supplied wordmark layers, blur PM-alpha along travel.

    Each layer is a full-canvas RGBA piece already at its final coordinates.
    For split_horizontal pass the two pre-split pieces. counter_slide_2line
    accepts main line and tagline. No font substitutions or opaque white mats.
    """
    q=_q(progress)
    if variant not in ("split_horizontal","counter_slide_2line"):raise ValueError("unknown wordmark variant")
    if not layers or not math.isfinite(duration_s) or duration_s<=0:raise ValueError("layers and positive duration required")
    images=[_rgba(x) for x in layers]
    if any(x.shape!=images[0].shape for x in images):raise ValueError("layer sizes differ")
    if offsets is None:offsets=[((-360 if i%2==0 else 360),0) for i in range(len(images))]
    if len(offsets)!=len(images):raise ValueError("one offset per layer required")
    e=_expo(q);result=np.zeros_like(images[0])
    for layer,offset in zip(images,offsets):
        offset=_finite_xy(offset,"offset");delta=offset*(1-e)
        pm=_warp_pm(_pm(layer),[[1,0,delta[0]],[0,1,delta[1]]])
        speed=np.linalg.norm(offset)*10*math.log(2)*2**(-10*q)/duration_s
        blur=0 if q==1 else min(39,speed*.016)
        pm=_directional_blur(pm,offset,blur)
        result=composite_over(_straight(pm),result)
    return result

def sans_to_luxury_serif_sculpt(source, target, progress, counters=None, slit=None):
    """L27: per-glyph SDF morph, optional explicit compound counter pairs.

    Source and target must be registered per glyph, never whole interwoven
    logos. Counters are [(source_mask,target_mask),...]; their independent SDFs
    are subtracted from filled outer fields. A target optical slit is a real
    alpha cutter, not white paint. The caller must validate intermediate fit.
    """
    a=_mask(source);b=_mask(target,a.shape);q=_q(progress);e=_ease(q)
    if counters is None:counters=[]
    pairs=[(_mask(x,a.shape),_mask(y,a.shape)) for x,y in counters]
    cut=np.zeros_like(a) if slit is None else _mask(slit,a.shape)
    if q==0:return a.copy()
    if q==1:return (b*(1-cut)).astype(np.float32)
    aa=_filled_outer(a) if pairs else a;bb=_filled_outer(b) if pairs else b
    result=_sdf_alpha((1-e)*_sdf(aa)+e*_sdf(bb))
    for ca,cb in pairs:
        hole=_sdf_alpha((1-e)*_sdf(ca)+e*_sdf(cb))
        result*=1-hole
    return (result*(1-cut*e)).astype(np.float32)

def subtractive_shard_carve(mask, progress, stem_mask=None, cutters=None):
    """L28a: subtract source-owned stem and supplied diagonal cutter masks.

    cutters may be masks or (mask,local_progress) pairs to stagger channels.
    Negative space is represented by coverage subtraction, never white RGB.
    """
    a=_mask(mask);q=_q(progress);result=a.copy()
    if stem_mask is not None:result*=1-_mask(stem_mask,a.shape)*(q*q)
    for entry in cutters or []:
        cm,cq=entry if isinstance(entry,tuple) else (entry,q)
        result*=1-_mask(cm,a.shape)*(1-(1-_q(cq))**3)
    return result.astype(np.float32)

def _contour(points,name):
    p=np.asarray(points,dtype=float)
    if p.ndim!=2 or p.shape[1]!=2 or len(p)<3 or not np.isfinite(p).all():raise ValueError(name+" must be finite Nx2, N>=3")
    return p

def _landmark_sample(points,landmarks,allocations,preserve_vertices=False):
    out=[]
    for k,start in enumerate(landmarks):
        end=landmarks[(k+1)%len(landmarks)]
        indices=list(range(start,end+1)) if end>start else list(range(start,len(points)))+list(range(0,end+1))
        chain=points[indices];lengths=np.linalg.norm(np.diff(chain,axis=0),axis=1)
        cum=np.r_[0,np.cumsum(lengths)]
        if cum[-1]<=1e-8:raise ValueError("degenerate semantic section")
        samples=np.arange(allocations[k])*cum[-1]/allocations[k]
        if preserve_vertices:
            if len(chain)-1>allocations[k]:raise ValueError("insufficient samples to preserve target corners")
            occupied={0}
            for distance in cum[1:-1]:
                options=[j for j in range(1,len(samples)) if j not in occupied]
                if not options:raise ValueError("insufficient target section samples")
                index=min(options,key=lambda j:abs(samples[j]-distance))
                occupied.add(index);samples[index]=distance
            samples.sort()
        out.extend(np.column_stack([np.interp(samples,cum,chain[:,0]),np.interp(samples,cum,chain[:,1])]))
    return np.asarray(out)

def arc_to_wedge_morph(source_points,target_points,progress,source_landmarks,target_landmarks,n=64,stem_removed=True):
    """L28b: landmark-aligned closed outline interpolation to a wedge.

    Both landmark lists contain corresponding indices in the SAME contour
    winding order. Every section is resampled separately, retaining each
    pinned landmark. The obsolete source stem must already be removed.
    Returns Nx2 editable geometry, not a raster shape or a topology guarantee.
    """
    q=_q(progress)
    if stem_removed is not True:raise ValueError("remove redundant stem before arc-to-wedge")
    a=_contour(source_points,"source");b=_contour(target_points,"target")
    area=lambda p:float(np.sum(p[:,0]*np.roll(p[:,1],-1)-p[:,1]*np.roll(p[:,0],-1)))/2
    if abs(area(a))<1e-9 or abs(area(b))<1e-9 or area(a)*area(b)<0:
        raise ValueError("source/target must have the same nonzero contour winding")
    sa=list(source_landmarks);sb=list(target_landmarks)
    if len(sa)!=len(sb) or len(sa)<3 or type(n)!=int or n<len(sa)*2:raise ValueError("at least three corresponding landmarks and sufficient samples required")
    for lm,p in [(sa,a),(sb,b)]:
        if any(type(x)!=int or not 0<=x<len(p) for x in lm) or len(set(lm))!=len(lm):raise ValueError("invalid landmark indices")
        shifted=[(x-lm[0])%len(p) for x in lm]
        if shifted!=sorted(shifted):raise ValueError("landmarks must follow contour winding")
    # Shared section allocation guarantees target/source landmarks correspond.
    allocation=[n//len(sa)]*len(sa)
    for k in range(n%len(sa)):allocation[k]+=1
    src=_landmark_sample(a,sa,allocation);dst=_landmark_sample(b,sb,allocation,preserve_vertices=True)
    return src*(1-_ease(q))+dst*_ease(q)

def shard_magnetic_lock(rgba,progress,start_offset,target_offset=(0,0),blur_px=12):
    """L29: diagonal rigid travel + blur aligned with its actual travel vector."""
    im=_rgba(rgba);q=_q(progress);start=_finite_xy(start_offset);end=_finite_xy(target_offset)
    offset=start*(1-_expo(q))+end*_expo(q)
    if q==1:return _translated(im,end)
    pm=_warp_pm(_pm(im),[[1,0,offset[0]],[0,1,offset[1]]])
    return _straight(_directional_blur(pm,end-start,blur_px*(1-_expo(q))))

def radial_whip_reveal(rgba,progress,center=None):
    """L30: 0.62->1 scale with seven premultiplied concentric zoom taps."""
    im=_rgba(rgba);q=_q(progress)
    if q==1:return im.copy()
    h,w=im.shape[:2];c=_finite_xy(center if center is not None else (w/2,h/2))
    e=_expo(q);scale=.62+.38*e;blur=.14*(1-e)**2;pm=_pm(im);result=np.zeros_like(pm)
    for k in range(-3,4):
        s=scale*(1+k*blur)
        result+=_warp_pm(pm,[[s,0,c[0]*(1-s)],[0,s,c[1]*(1-s)]])
    return _straight(result/7)

def dual_mockup_match_cut(background_a,background_b,logo_rgba,progress):
    """L31: beat match-cut backgrounds only; supplied logo pose never changes."""
    q=_q(progress);a=_rgba(background_a);b=_rgba(background_b);logo=_rgba(logo_rgba)
    if a.shape!=b.shape or a.shape!=logo.shape:raise ValueError("background/logo canvas sizes differ")
    return composite_over(logo,a if q<.5 else b)

def negative_space_window_wipe(rgba,counter_mask,progress,color=(255,77,77)):
    """L32: accent pulse INSIDE a verified counter; original ink stays intact."""
    im=_rgba(rgba);cm=_mask(counter_mask,im.shape[:2]);q=_q(progress)
    col=np.asarray(color)
    if col.shape!=(3,) or not np.isfinite(col).all() or col.min()<0 or col.max()>255:raise ValueError("RGB color in 0..255 required")
    if q==0 or q==1:return im.copy()
    # Prevent accidental overpaint of original ink; counter is transparent region.
    cm=cm*(1-im[:,:,3]/255)
    pulse=.9*math.sin(math.pi*q)**2
    layer=np.zeros_like(im);layer[:,:,:3]=col.astype(np.uint8);layer[:,:,3]=np.uint8(cm*pulse*255+.5)
    return composite_over(im,layer)

def stroke_weight_breathe(mask,progress,start_radius=0,end_radius=-1):
    """L33: shift an outside-positive SDF threshold; negative radius thins ink."""
    a=_mask(mask);q=_q(progress)
    if not all(math.isfinite(float(v)) for v in (start_radius,end_radius)):raise ValueError("radii must be finite")
    radius=(1-_ease(q))*start_radius+_ease(q)*end_radius
    if abs(radius)<1e-12:return a.copy()
    return _sdf_alpha(_sdf(a)-radius)

def _principal_axis(alpha):
    yy,xx=np.where(alpha>0)
    if len(xx)<2:raise ValueError("each shard must have measured ink")
    p=np.column_stack([xx,yy]).astype(float);p-=p.mean(axis=0)
    cov=p.T@p/max(1,len(p)-1);values,vectors=np.linalg.eigh(cov);axis=vectors[:,np.argmax(values)]
    # Resolve PCA sign ambiguity deterministically, including isotropic shards.
    if abs(values[1]-values[0])<1e-10:axis=np.array([1.,0.])
    j=int(np.argmax(np.abs(axis)))
    if axis[j]<0:axis=-axis
    return axis

def staggered_shard_assembly(layers,progress,distance=180,stagger_s=.08,duration_s=.75):
    """L34: supplied 4–7 final shard layers travel along deterministic PCA axes.

    VETO_08's hard 60–120ms stagger takes precedence over the lesson's 35ms
    suggestion. The 0.75s default leaves positive travel time for seven pieces.
    """
    q=_q(progress)
    if not 4<=len(layers)<=7:raise ValueError("L34 requires 4..7 disconnected shard layers")
    ims=[_rgba(x) for x in layers]
    if any(x.shape!=ims[0].shape for x in ims):raise ValueError("shard canvas sizes differ")
    if not all(math.isfinite(float(x)) for x in (distance,stagger_s,duration_s)) or distance<0 or stagger_s<0:raise ValueError("invalid timing/distance")
    if not .06<=stagger_s<=.12:raise ValueError("VETO_08 requires 60–120ms stagger")
    travel=duration_s-stagger_s*(len(ims)-1)
    if travel<=0:raise ValueError("stagger leaves no travel time")
    result=np.zeros_like(ims[0]);t=q*duration_s
    for i,im in enumerate(ims):
        axis=_principal_axis(im[:,:,3]);local=max(0,min(1,(t-i*stagger_s)/travel))
        result=composite_over(shard_magnetic_lock(im,local,-axis*distance,blur_px=min(20,distance/12)),result)
    return result

OPERATORS={
 "OP_TRIM_PATH_INTERLOCK":trim_path_interlock,
 "OP_WORDMARK_SPLIT_BLUR_SNAP":wordmark_split_blur_snap,
 "OP_SANS_TO_LUXURY_SERIF_SCULPT":sans_to_luxury_serif_sculpt,
 "OP_SUBTRACTIVE_SHARD_CARVE":subtractive_shard_carve,
 "OP_ARC_TO_WEDGE_MORPH":arc_to_wedge_morph,
 "OP_SHARD_MAGNETIC_LOCK":shard_magnetic_lock,
 "OP_RADIAL_WHIP_REVEAL":radial_whip_reveal,
 "OP_DUAL_MOCKUP_MATCH_CUT":dual_mockup_match_cut,
 "OP_NEGATIVE_SPACE_WINDOW_WIPE":negative_space_window_wipe,
 "OP_STROKE_WEIGHT_BREATHE":stroke_weight_breathe,
 "OP_STAGGERED_SHARD_ASSEMBLY":staggered_shard_assembly,
}
LESSON_OPERATORS={
 "L25":["OP_TRIM_PATH_INTERLOCK"],"L26":["OP_WORDMARK_SPLIT_BLUR_SNAP"],
 "L27":["OP_SANS_TO_LUXURY_SERIF_SCULPT"],
 "L28":["OP_SUBTRACTIVE_SHARD_CARVE","OP_ARC_TO_WEDGE_MORPH"],
 "L29":["OP_SHARD_MAGNETIC_LOCK"],"L30":["OP_RADIAL_WHIP_REVEAL"],
 "L31":["OP_DUAL_MOCKUP_MATCH_CUT"],"L32":["OP_NEGATIVE_SPACE_WINDOW_WIPE"],
 "L33":["OP_STROKE_WEIGHT_BREATHE"],"L34":["OP_STAGGERED_SHARD_ASSEMBLY"],
}
