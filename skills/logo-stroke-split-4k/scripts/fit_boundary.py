#!/usr/bin/env python3
"""
fit_boundary.py — Mathematical boundary fitter (linear, local cubic, circular arc)
with built-in residual gates and JSON export for logo-stroke-split-4k.

Can be imported as a Python library or run from CLI on a JSON points file.
"""

import argparse
import json
import numpy as np


def _samples(a,b,minimum):
    a=np.asarray(a,dtype=np.float64); b=np.asarray(b,dtype=np.float64)
    if a.ndim!=1 or a.shape!=b.shape or len(a)<minimum or not np.all(np.isfinite(a)) or not np.all(np.isfinite(b)):
        raise ValueError(f'Need at least {minimum} matching finite one-dimensional samples')
    if len(np.unique(a))<minimum:
        raise ValueError('Not enough distinct independent coordinates')
    return a,b


def _error_budget(value):
    if not np.isfinite(value) or value<=0:
        raise ValueError('max_err_px must be positive and finite')


def fit_linear(t_coords, u_coords, max_err_px: float = 0.6, strict: bool = True):
    """Fit u = a*t + b on unobstructed constant-width samples."""
    _error_budget(max_err_px)
    t,u = _samples(t_coords,u_coords,2)
    coeffs = np.polyfit(t, u, 1)
    pred = np.polyval(coeffs, t)
    err = np.abs(pred - u)
    max_err = float(np.max(err))
    rmse = float(np.sqrt(np.mean(err ** 2)))
    if strict and max_err > max_err_px:
        raise ValueError(f"Linear fit max_err={max_err:.3f}px > {max_err_px}px (stroke is curving; use fit_cubic or fit_circle)")
    return {
        "model": "linear",
        "coeffs": [float(c) for c in coeffs],
        "max_err": round(max_err, 4),
        "rmse": round(rmse, 4),
        "n_samples": int(len(t)),
    }


def fit_cubic(t_coords, u_coords, max_err_px: float = 1.0, strict: bool = True):
    """Fit centered local cubic u = poly(t - t_mean) for numerical stability at 4K coordinates."""
    _error_budget(max_err_px)
    t,u = _samples(t_coords,u_coords,4)
    t_mean = float(np.mean(t))
    coeffs = np.polyfit(t - t_mean, u, 3)
    pred = np.polyval(coeffs, t - t_mean)
    err = np.abs(pred - u)
    max_err = float(np.max(err))
    rmse = float(np.sqrt(np.mean(err ** 2)))
    if strict and max_err > max_err_px:
        raise ValueError(f"Cubic fit max_err={max_err:.3f}px > {max_err_px}px (narrow the band or use fit_circle)")
    return {
        "model": "cubic",
        "t_mean": round(t_mean, 4),
        "coeffs": [float(c) for c in coeffs],
        "max_err": round(max_err, 4),
        "rmse": round(rmse, 4),
        "n_samples": int(len(t)),
    }


def fit_circle(xs, ys, max_err_px: float = 0.8, strict: bool = True):
    """Algebraic Kasa circle fit: x^2 + y^2 + D*x + E*y + F = 0 -> (cx, cy, r)."""
    _error_budget(max_err_px)
    x = np.asarray(xs, dtype=np.float64)
    y = np.asarray(ys, dtype=np.float64)
    if x.ndim!=1 or x.shape!=y.shape or len(x)<3 or not np.all(np.isfinite(x)) or not np.all(np.isfinite(y)):
        raise ValueError('Circle needs at least three finite point pairs')
    # Center coordinates before solving for 4K numerical precision
    xm, ym = float(np.mean(x)), float(np.mean(y))
    xc, yc = x - xm, y - ym
    A = np.column_stack([xc, yc, np.ones_like(xc)])
    if np.linalg.matrix_rank(A)<3:
        raise ValueError('Circle samples are collinear or degenerate')
    b = -(xc ** 2 + yc ** 2)
    sol, _, _, _ = np.linalg.lstsq(A, b, rcond=None)
    D, E, F = sol
    cx_local = -D / 2.0
    cy_local = -E / 2.0
    r = float(np.sqrt(max(0.0, cx_local ** 2 + cy_local ** 2 - F)))
    cx = cx_local + xm
    cy = cy_local + ym

    radial_err = np.abs(np.hypot(x - cx, y - cy) - r)
    max_err = float(np.max(radial_err))
    rmse = float(np.sqrt(np.mean(radial_err ** 2)))
    if strict and max_err > max_err_px:
        raise ValueError(f"Circle fit max_err={max_err:.3f}px > {max_err_px}px (arc may be elliptical; use fit_cubic)")
    return {
        "model": "circle",
        "cx": round(float(cx), 4),
        "cy": round(float(cy), 4),
        "r": round(r, 4),
        "max_err": round(max_err, 4),
        "rmse": round(rmse, 4),
        "n_samples": int(len(x)),
    }


def eval_model(model_dict: dict, t):
    """Evaluate linear or cubic model at scalar or array t."""
    m = model_dict["model"]
    if m == "linear":
        return np.polyval(model_dict["coeffs"], t)
    if m == "cubic":
        return np.polyval(model_dict["coeffs"], np.asarray(t, dtype=np.float64) - model_dict["t_mean"])
    raise ValueError(f"eval_model supports linear/cubic; for circle use radial distance to (cx, cy, r)")


def _circle_as_function(model,t,axis,branch):
    ct,cu=(model['cy'],model['cx']) if axis=='h' else (model['cx'],model['cy'])
    radicand=model['r']**2-(np.asarray(t)-ct)**2
    if np.any(radicand < -1e-6):
        raise ValueError('Circle does not cover sample domain')
    return cu+branch*np.sqrt(np.maximum(0,radicand))


def select_boundary(points,axis='auto',max_err_px=1.0):
    """Select the simplest passing measured boundary using held-out samples.

    Deterministic every-fourth-point holdout, after sorting along the tangent.
    All candidates use dependent-coordinate pixel error (not radial error).
    This tests visible samples, not the truth of an occluded continuation.
    """
    pts=np.asarray(points,dtype=np.float64)
    if pts.ndim!=2 or pts.shape[1]!=2 or len(pts)<12 or not np.all(np.isfinite(pts)):
        raise ValueError('Auto selection needs at least 12 finite visible [x,y] samples')
    if not np.isfinite(max_err_px) or max_err_px<=0:
        raise ValueError('max_err_px must be positive and finite')
    if axis=='auto':
        spans=np.ptp(pts,axis=0); axis='h' if spans[1]>=spans[0] else 'v'
    if axis not in ['h','v']: raise ValueError('axis must be auto, h, or v')
    ti,ui=(1,0) if axis=='h' else (0,1)
    pts=pts[np.argsort(pts[:,ti],kind='stable')]; t=pts[:,ti]; u=pts[:,ui]
    if len(np.unique(t))!=len(t): raise ValueError('Each scanline needs one visible boundary sample; remove duplicate coordinates')
    held=np.arange(len(pts))%4==2; train=~held; candidates=[]; passing=[]
    for kind,complexity in [('linear',2),('circle',3),('cubic',4)]:
        record={'model':kind,'parameters':complexity}
        try:
            def fit_on(which):
                if kind=='linear': return fit_linear(t[which],u[which],strict=False)
                if kind=='cubic': return fit_cubic(t[which],u[which],strict=False)
                return fit_circle(pts[which,0],pts[which,1],strict=False)
            fitted=fit_on(train)
            branch=None
            if kind=='circle':
                cu=fitted['cx'] if axis=='h' else fitted['cy']
                signs=np.sign(u-cu)
                if np.any(signs>0) and np.any(signs<0): raise ValueError('Circle edge is not a single-valued branch on this axis')
                branch=1 if np.median(signs)>=0 else -1
                pred=_circle_as_function(fitted,t,axis,branch)
            else: pred=eval_model(fitted,t)
            err=np.abs(pred-u); train_max=float(err[train].max()); held_max=float(err[held].max())
            full=fit_on(np.ones(len(t),bool))
            fullpred=_circle_as_function(full,t,axis,branch) if kind=='circle' else eval_model(full,t)
            full_max=float(np.max(np.abs(fullpred-u)))
            eligible=max(train_max,held_max,full_max)<=max_err_px
            record.update(train_max_err_px=train_max,heldout_max_err_px=held_max,refit_max_err_px=full_max,eligible=bool(eligible))
            if eligible:
                full.update(axis=axis,domain=[float(t.min()),float(t.max())])
                if branch is not None: full['branch']=branch
                passing.append((complexity,held_max,full))
        except (ValueError,np.linalg.LinAlgError) as exc:
            record.update(eligible=False,reason=str(exc))
        candidates.append(record)
    if not passing:
        raise ValueError('No boundary meets training and held-out gates; inspect the local ROI, resample, or request local ownership clarification. '+json.dumps(candidates))
    chosen=min(passing,key=lambda item:(item[0],item[1]))[2]
    chosen['selection']={'rule':'fewest parameters among candidates meeting train, held-out and refit gates',
                         'max_err_px':max_err_px,'train_samples':int(train.sum()),'heldout_samples':int(held.sum()),'candidates':candidates,
                         'provenance':'measured visible edge fit; any occluded continuation remains inferred'}
    return chosen


def main():
    parser = argparse.ArgumentParser(description="Fit linear, cubic, or circular boundary from JSON points [[x,y], ...].")
    parser.add_argument("--points", required=True, help="JSON file with list of [x, y] points")
    parser.add_argument("--model", choices=["auto", "linear", "cubic", "circle"], required=True)
    parser.add_argument("--axis", choices=["auto", "h", "v"], default="h", help="h: x=f(y), v: y=f(x); auto supported with --model auto")
    parser.add_argument("--max-err", type=float, default=None, help="Override max error threshold in px")
    parser.add_argument("--out", default=None, help="Optional JSON output path")
    args = parser.parse_args()

    with open(args.points, "r", encoding="utf-8") as f:
        pts = np.asarray(json.load(f), dtype=np.float64)

    if args.model == "auto":
        res=select_boundary(pts,axis=args.axis,max_err_px=args.max_err if args.max_err is not None else 1.0)
    elif args.axis=='auto':
        parser.error('--axis auto requires --model auto')
    elif args.model == "circle":
        res = fit_circle(pts[:, 0], pts[:, 1], max_err_px=args.max_err if args.max_err is not None else 0.8)
    else:
        t = pts[:, 1] if args.axis == "h" else pts[:, 0]
        u = pts[:, 0] if args.axis == "h" else pts[:, 1]
        if args.model == "linear":
            res = fit_linear(t, u, max_err_px=args.max_err if args.max_err is not None else 0.6)
        else:
            res = fit_cubic(t, u, max_err_px=args.max_err if args.max_err is not None else 1.0)
        res["axis"] = args.axis

    print(json.dumps(res, indent=2))
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump(res, f, indent=2)


if __name__ == "__main__":
    main()
