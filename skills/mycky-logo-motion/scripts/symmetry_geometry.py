"""Screen-space symmetry helpers; fitting landmarks never replaces contour QA.

Coordinates have x right and y down. Positive planar angles turn clockwise.
Pass linear q for a raw projection, or smootherstep(q) for eased choreography.
These are reconstruction tools, not recovered authoring data from a raster video.
"""
import math

def _q(q):
 q=float(q)
 if not math.isfinite(q) or not 0<=q<=1:raise ValueError('q must be finite and within0..1')
 return q

def _point(p):
 if len(p)!=2 or not all(math.isfinite(float(x)) for x in p):raise ValueError('finite2D point required')
 return tuple(float(x) for x in p)

def smootherstep(q):
 q=_q(q);return q*q*q*(q*(6*q-15)+10)

def rotate(point,pivot,q,angle=math.pi):
 x,y=_point(point);cx,cy=_point(pivot);q=_q(q)
 if not math.isfinite(angle):raise ValueError('finite angle required')
 c,s=math.cos(angle*q),math.sin(angle*q)
 return (cx+c*(x-cx)-s*(y-cy),cy+s*(x-cx)+c*(y-cy))

def mirror_y(point,axis,q):
 x,y=_point(point);axis=float(axis);q=_q(q)
 if not math.isfinite(axis):raise ValueError('finite axis required')
 return (axis+math.cos(math.pi*q)*(x-axis),y)

def _pairs(source,target,tolerance):
 a=[_point(p) for p in source];b=[_point(p) for p in target]
 if len(a)!=len(b) or len(a)<3 or len(set(a))<3:raise ValueError('at least3 distinct paired landmarks required')
 if not math.isfinite(tolerance) or tolerance<0:raise ValueError('nonnegative finite tolerance required')
 return a,b

def _residuals(errors,tolerance):
 return {'rms_residual':math.sqrt(sum(e*e for e in errors)/len(errors)),
         'max_residual':max(errors),'landmarks_fit':max(errors)<=tolerance,
         'claim_boundary':'Landmarks only; full outer/inner contour and intermediate-frame checks still required.'}

def fit_half_turn(source,target,tolerance=1):
 a,b=_pairs(source,target,tolerance)
 cx=sum((p[0]+r[0])/2 for p,r in zip(a,b))/len(a);cy=sum((p[1]+r[1])/2 for p,r in zip(a,b))/len(a)
 errors=[math.dist((2*cx-p[0],2*cy-p[1]),r) for p,r in zip(a,b)]
 return {'pivot':(cx,cy),**_residuals(errors,tolerance)}

def fit_mirror_axis(source,target,tolerance=1):
 a,b=_pairs(source,target,tolerance);axis=sum((p[0]+r[0])/2 for p,r in zip(a,b))/len(a)
 errors=[math.dist((2*axis-p[0],p[1]),r) for p,r in zip(a,b)]
 return {'axis':axis,**_residuals(errors,tolerance)}

def axis_from_gap(source_facing_edge,gap,clone_side):
 edge=float(source_facing_edge);gap=float(gap)
 if not math.isfinite(edge) or not math.isfinite(gap) or gap<0:raise ValueError('finite edge and nonnegative gap required')
 if clone_side not in ('left','right'):raise ValueError('clone_side must be left or right')
 return edge+(-1 if clone_side=='left' else 1)*gap/2

def parent_and_clone(prepared_point,pivot,q,centering_delta=(0,0),angle=math.pi):
 """Prepared geometry includes any pre-rotation; both branches share translation."""
 p=_point(prepared_point);d=_point(centering_delta);q=_q(q);child=rotate(p,pivot,q,angle)
 return ((p[0]+d[0]*q,p[1]+d[1]*q),(child[0]+d[0]*q,child[1]+d[1]*q))
