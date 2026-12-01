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

def _degree(k):
 if isinstance(k,bool) or not isinstance(k,int) or k<2:raise ValueError('integer radial degree>=2 required')
 return k

def radial_point(prepared_point,pivot,k,index):
 k=_degree(k)
 if not isinstance(index,int) or not 0<=index<k:raise ValueError('index outside radial degree')
 return rotate(prepared_point,pivot,1,2*math.pi*index/k)

def sequential_phase(prepared_point,pivot,k,step,q):
 """One new child starts at the previous stopped parent; earlier modules freeze."""
 k=_degree(k);q=_q(q)
 if not isinstance(step,int) or not 1<=step<k:raise ValueError('step must be within1..k-1')
 static=[radial_point(prepared_point,pivot,k,i) for i in range(step)]
 return {'static':static,'moving':rotate(static[-1],pivot,q,2*math.pi/k),'parent_index':step-1}

def binary_phase(prepared_point,pivot,stage,q):
 """Copy the entire existing1,2,4,...cohort, then rotate its copy180/n degrees."""
 q=_q(q)
 if isinstance(stage,bool) or not isinstance(stage,int) or not 0<=stage<=12:raise ValueError('integer binary stage0..12 required')
 n=2**stage
 static=[rotate(prepared_point,pivot,1,2*math.pi*i/n) for i in range(n)]
 return {'static':static,'moving':[rotate(p,pivot,q,math.pi/n) for p in static],
         'parent_indices':list(range(n)),'delta_radians':math.pi/n}

def orbit_metrics(anchor,pivot,D_box,D_circle=None):
 """The caller declares anchor and extent definitions; no automatic glyph inference."""
 a=_point(anchor);c=_point(pivot)
 if not math.isfinite(D_box) or D_box<=0:raise ValueError('positive finite bbox extent required')
 radius=math.dist(a,c);result={'radius':radius,'R_over_D_box':radius/D_box}
 if D_circle is not None:
  if not math.isfinite(D_circle) or D_circle<=0:raise ValueError('positive finite circle extent required')
  result['R_over_D_circle']=radius/D_circle
 return result
