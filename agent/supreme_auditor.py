"""V6 measured continuity gates and bounded render/repair/export boundary.

Masks are supplied evidence in canvas coordinates, never inferred from a wordmark
name. Metric PASS is technical evidence; G6 separately binds a human/agent visual
review to these exact frame bytes and source hash. No metric proves aesthetics.
"""
from __future__ import annotations
import hashlib
import json
import math
from pathlib import Path
import numpy as np
import cv2
from PIL import Image, ImageDraw

DEFAULT_CONFIG = {
    "canvas": {"width":1080,"height":1920,"fps":60,"safe_box":[650,650],"center":[540,855]},
    "qa_gates": {"G1_min_adjacent_iou":.86,"G1_max_centroid_jump_px":18.,
                 "G3_min_final_target_iou":.992,"G3_max_final_center_error_px":1.5,
                 "G4_min_pure_white_bg_ratio":.999,"G5_exact_fps":60.,"G5_min_settle_hold_s":.7}}


def _frames(frames):
    fs=list(frames)
    if not fs:raise ValueError("Actual rendered frames are required")
    if not isinstance(fs[0],np.ndarray):raise ValueError("Frames must be numpy arrays")
    shape=fs[0].shape
    for f in fs:
        if not isinstance(f,np.ndarray) or f.dtype!=np.uint8 or f.ndim!=3 or f.shape[2] not in (3,4) or f.shape!=shape:
            raise ValueError("Frames must be same-sized uint8 RGB/RGBA arrays")
    return fs


def _mask(mask,shape):
    a=np.asarray(mask)
    if a.shape!=shape or a.ndim!=2:raise ValueError("Mask must have exact canvas shape")
    if a.dtype==bool:return a
    if not np.isfinite(a).all():raise ValueError("Non-finite mask")
    return a>0


def _rgb(frame):
    if frame.shape[2]==3:return frame
    a=frame[:,:,3:4].astype(np.float32)/255
    return np.rint(frame[:,:,:3]*a+255*(1-a)).astype(np.uint8)


def _iou(a,b):
    union=np.count_nonzero(a|b)
    return float(np.count_nonzero(a&b)/union) if union else 1.


def _center(mask):
    yy,xx=np.nonzero(mask)
    return np.array([xx.mean(),yy.mean()]) if len(xx) else None


def _canonical(value):return json.dumps(value,sort_keys=True,separators=(",",":"),allow_nan=False).encode()


def frame_evidence_digest(frames,target_logo_mask,source_hash):
    """Stable digest of all ordered render bytes, target mask and source revision."""
    fs=_frames(frames);m=_mask(target_logo_mask,fs[0].shape[:2]);h=hashlib.sha256()
    h.update(str(source_hash).encode());h.update(str(fs[0].shape).encode());h.update(m.tobytes())
    cache={}
    for f in fs:
        key=id(f)
        if key not in cache:cache[key]=hashlib.sha256(f.tobytes()).digest()
        h.update(cache[key])
    return h.hexdigest()


def _gate(status,**data):return {"status":status,**data}


def _records(records,n,kind):
    result={}
    allowed={"L26","L29","L30","OP_WORDMARK_SPLIT_BLUR_SNAP","OP_SHARD_MAGNETIC_LOCK","OP_RADIAL_WHIP_REVEAL","declared_entry","declared_exit"}
    for record in records or []:
        if not isinstance(record,dict) or not str(record.get("reason","")).strip():raise ValueError(kind+" needs a reason")
        if kind=="cut":indices=[record.get("frame")]
        else:
            if record.get("operator") not in allowed:raise ValueError("Unrecognized continuity exception operator")
            indices=record.get("frames",[])
            if not indices or len(indices)>18:raise ValueError("Exception must list <=18 exact boundaries")
        for i in indices:
            if type(i)!=int or not 1<=i<n:raise ValueError("Exception frame outside transition range")
            if i in result:raise ValueError("Duplicate exception boundary")
            result[i]=record
    return result


def _components(mask,min_area):
    n,labels,stats,centers=cv2.connectedComponentsWithStats(mask.astype(np.uint8),8)
    out=[]
    for i in range(1,n):
        if stats[i,4]>=min_area:
            x,y,w,h,area=map(int,stats[i]);out.append({"bbox":[x,y,w,h],"area":area,"center":centers[i],"mask":labels[y:y+h,x:x+w]==i})
    return out


def _component_iou(a,b):
    ax,ay,aw,ah=a['bbox'];bx,by,bw,bh=b['bbox']
    x0,y0=max(ax,bx),max(ay,by);x1,y1=min(ax+aw,bx+bw),min(ay+ah,by+bh)
    inter=0
    if x1>x0 and y1>y0:
        inter=int(np.count_nonzero(a['mask'][y0-ay:y1-ay,x0-ax:x1-ax]&b['mask'][y0-by:y1-by,x0-bx:x1-bx]))
    return inter/(a['area']+b['area']-inter)


def _blink(masks,intended_reveals,min_area=3):
    n=len(masks);allow={}
    if len({id(m) for m in masks})==1 and not intended_reveals:return []
    for r in intended_reveals or []:
        if not isinstance(r,dict) or not str(r.get("reason","")).strip():raise ValueError("Intended reveal needs reason and spatial mask")
        m=_mask(r.get("mask"),masks[0].shape)
        for i in r.get("frames",[]):
            if type(i)!=int or not 0<=i<n:raise ValueError("Reveal frame outside clip")
            allow[i]=allow.get(i,np.zeros_like(m))|m
    comp_cache={};comps=[]
    for mask in masks:
        k=id(mask)
        if k not in comp_cache:comp_cache[k]=_components(mask,min_area)
        comps.append(comp_cache[k])
    tracks=[];prev=[]
    for i,cc in enumerate(comps):
        used=set();current=[]
        for c in cc:
            matches=[]
            for ti in prev:
                if ti in used:continue
                last=tracks[ti]["last"]
                dist=float(np.linalg.norm(c["center"]-last["center"]))
                ratio=c["area"]/last["area"]
                ov=_component_iou(c,last)
                if ov>.05 or (dist<=18 and .25<=ratio<=4):matches.append((ov,-dist,ti))
            if matches:
                ti=max(matches)[2];used.add(ti);tracks[ti]["end"]=i;tracks[ti]["last"]=c;tracks[ti]["samples"].append((i,c))
            else:
                ti=len(tracks);tracks.append({"start":i,"end":i,"last":c,"samples":[(i,c)]})
            current.append(ti)
        prev=current
    faults=[]
    for t in tracks:
        if t["start"]>0 and t["end"]<n-1 and t["end"]-t["start"]+1<=2:
            rogue=[]
            for i,c in t['samples']:
                x,y,w,h=c['bbox'];allowed=allow.get(i)
                if allowed is None or np.any(c['mask']&~allowed[y:y+h,x:x+w]):rogue.append(i)
            if rogue:faults.append({"type":"transient_spatial_component","frames":rogue,"bbox":t["last"]["bbox"]})
    # Disappearance flashes can split one long track into two; detect restoration
    # after one/two frames independently from the component-count test.
    seen=set()
    for length in (1,2):
        for start in range(1,n-length):
            before=masks[start-1];after=masks[start+length]
            if all(masks[i] is before for i in range(start,start+length)) and after is before:continue
            if _iou(before,after)<.86:continue
            persistent=before&after
            if persistent.sum()<min_area:continue
            for i in range(start,start+length):
                missing=persistent&~masks[i]&~allow.get(i,np.zeros_like(persistent))
                if missing.sum()>=max(min_area,.15*persistent.sum()):
                    key=(start,length)
                    if key not in seen:faults.append({"type":"disappearance_blink","frames":list(range(start,start+length))});seen.add(key)
                    break
    return faults


def _sheet(fs,path):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    indices=np.linspace(0,len(fs)-1,16).round().astype(int).tolist()
    sheet=Image.new("RGB",(960,4*300),(238,238,238));draw=ImageDraw.Draw(sheet)
    for j,i in enumerate(indices):
        im=Image.fromarray(_rgb(fs[i]));im.thumbnail((230,270))
        x=j%4*240+(240-im.width)//2;y=j//4*300;sheet.paste(im,(x,y));draw.text((j%4*240+6,y+278),f"F{i} {i/60:.3f}s",fill="black")
    sheet.save(path)
    return str(path.resolve()),indices


def audit_motion_continuity(frames,target_logo_mask,*,timestamps=None,background_masks=None,
        icon_masks=None,scene_types=None,cut_boundaries=None,continuity_exceptions=None,
        intended_reveals=None,selection_rationale=None,source_hash=None,visual_review=None,
        output_dir=None,config=None):
    """Measure G1–G6 on actual lossless/decoded frames; fail closed on missing evidence.

    `cut_boundaries`: [{frame:int,reason:str}]. Other continuity exceptions list
    <=18 exact boundary indices, recognized operator, and reason. They exempt G1
    only; they do not conceal G2 flashes or framing/target violations. White scene
    background masks are authored expected background, not inverse detected ink.
    `icon_masks` are observed icon-only masks; wordmark has its own layout.
    G6 review: {passed:True,reviewer:str,frame_digest:<helper digest>}.
    """
    fs=_frames(frames);n=len(fs);shape=fs[0].shape[:2];target=_mask(target_logo_mask,shape)
    cfg=config or DEFAULT_CONFIG;q=cfg["qa_gates"];canvas=cfg["canvas"]
    cache={};rgbs=[];masks=[]
    for f in fs:
        k=id(f)
        if k not in cache:
            rgb=_rgb(f);cache[k]=(rgb,np.mean(rgb,axis=2)<128)
        rgb,mask=cache[k];rgbs.append(rgb);masks.append(mask)
    cuts=_records(cut_boundaries,n,"cut");exc=_records(continuity_exceptions,n,"motion")
    gates={};bad=[];metrics=[];center_cache={};pair_cache={}
    def center(m):
        if id(m) not in center_cache:center_cache[id(m)]=_center(m)
        return center_cache[id(m)]
    for i in range(1,n):
        if i in cuts or i in exc:continue
        a,b=masks[i-1],masks[i];ca,cb=center(a),center(b)
        key=(id(a),id(b))
        if key not in pair_cache:pair_cache[key]=_iou(a,b)
        v=pair_cache[key];jump=float(np.linalg.norm(ca-cb)) if ca is not None and cb is not None else (0. if ca is cb else math.inf)
        metrics.append({"frame":i,"iou":v,"centroid_jump":jump if math.isfinite(jump) else None})
        if v<q["G1_min_adjacent_iou"] or jump>q["G1_max_centroid_jump_px"]:bad.append(i)
    gates["G1"]=_gate("FAIL" if bad else ("PASS" if metrics else "UNVERIFIED"),bad_boundaries=bad,metrics=metrics,declared_exclusions={str(k):v for k,v in {**cuts,**exc}.items()})
    blink=_blink(masks,intended_reveals)
    gates["G2"]=_gate("FAIL" if blink else "PASS",rogue_events=blink)
    cf,ct=_center(masks[-1]),_center(target);iou=_iou(masks[-1],target)
    err=np.abs(cf-ct).tolist() if cf is not None and ct is not None else [None,None]
    ok=bool(target.any()) and iou>=q["G3_min_final_target_iou"] and all(e is not None and e<=q["G3_max_final_center_error_px"] for e in err)
    gates["G3"]=_gate("PASS" if ok else "FAIL",iou=iou,center_error_xy=err)
    scenes=scene_types or ["white"]*n
    if len(scenes)!=n or any(s not in ("white","editorial") for s in scenes):raise ValueError("scene_types must identify each actual white/editorial frame")
    whites=[i for i,s in enumerate(scenes) if s=="white"]
    if not whites:gates["G4"]=_gate("PASS",scope="No white scenes; editorial backgrounds explicitly declared")
    elif background_masks is None:gates["G4"]=_gate("UNVERIFIED",reason="Expected-background masks are required; inverse observed ink can hide gray halos")
    else:
        if len(background_masks)!=n:raise ValueError("background_masks length mismatch")
        ratios=[];bg_cache={}
        for i in whites:
            bg=_mask(background_masks[i],shape);key=(id(background_masks[i]),id(rgbs[i]))
            if key not in bg_cache:
                if bg.sum()<max(1,.01*bg.size):raise ValueError("Expected background mask is empty or implausibly small")
                bg_cache[key]=float(np.all(rgbs[i][bg]==255,axis=1).mean())
            ratios.append({"frame":i,"pure_white_ratio":bg_cache[key]})
        gates["G4"]=_gate("PASS" if min(x["pure_white_ratio"] for x in ratios)>=q["G4_min_pure_white_bg_ratio"] else "FAIL",frames=ratios)
    problems=[];missing=[]
    if (shape[1],shape[0])!=(canvas["width"],canvas["height"]):problems.append("wrong_canvas")
    if timestamps is None:missing.append("actual_frame_timestamps")
    else:
        ts=np.asarray(timestamps,dtype=float)
        if ts.shape!=(n,) or not np.isfinite(ts).all():raise ValueError("Invalid timestamps")
        if n<2 or not np.allclose(np.diff(ts),1/q["G5_exact_fps"],rtol=0,atol=1e-7):problems.append("not_60fps_CFR")
    if icon_masks is None:missing.append("observed_icon_masks")
    else:
        if len(icon_masks)!=n:raise ValueError("icon_masks length mismatch")
        sw,sh=canvas["safe_box"];cx,cy=canvas["center"];unsafe=[];icon_cache={}
        for i,m in enumerate(icon_masks):
            if id(m) not in icon_cache:
                icon=_mask(m,shape);yy,xx=np.nonzero(icon)
                icon_cache[id(m)]=bool(len(xx) and (xx.min()<cx-sw/2 or xx.max()>cx+sw/2 or yy.min()<cy-sh/2 or yy.max()>cy+sh/2))
            if icon_cache[id(m)]:unsafe.append(i)
        if unsafe:problems.append("icon_outside_safe_box")
    clipped=[i for i,m in enumerate(masks) if m[0].any() or m[-1].any() or m[:,0].any() or m[:,-1].any()]
    if clipped:problems.append("ink_touches_canvas_edge")
    hold=1
    for i in range(n-2,-1,-1):
        if not np.array_equal(fs[i],fs[-1]):break
        hold+=1
    hold_s=hold/q["G5_exact_fps"]
    if hold_s+1e-9<q["G5_min_settle_hold_s"]:problems.append("short_or_moving_final_hold")
    gates["G5"]=_gate("FAIL" if problems else ("UNVERIFIED" if missing else "PASS"),problems=problems,missing=missing,hold_frames=hold,hold_seconds=hold_s,clipped_frames=clipped)
    digest=frame_evidence_digest(fs,target,source_hash);sheet=None;indices=[]
    if output_dir is not None:sheet,indices=_sheet(fs,Path(output_dir)/"qa_16frames.png")
    rationale_valid=isinstance(selection_rationale,dict) and bool(selection_rationale)
    if rationale_valid:
        try:rh=hashlib.sha256(_canonical(selection_rationale)).hexdigest()
        except (ValueError,TypeError):rationale_valid=False;rh=None
    else:rh=None
    review_ok=isinstance(visual_review,dict) and visual_review.get("passed") is True and bool(str(visual_review.get("reviewer","")).strip()) and visual_review.get("frame_digest")==digest
    reasons=[]
    if not rationale_valid:reasons.append("missing_or_invalid_selection_rationale")
    if not source_hash:reasons.append("missing_source_hash")
    if not sheet:reasons.append("missing_actual_16frame_sheet")
    if not review_ok:reasons.append("missing_or_stale_visual_review")
    gates["G6"]=_gate("UNVERIFIED" if reasons else "PASS",reasons=reasons,rationale_sha256=rh,visual_review=visual_review,frame_digest=digest)
    passed=all(g["status"]=="PASS" for g in gates.values())
    report={"passed":passed,"status":"PASS" if passed else ("FAIL" if any(g["status"]=="FAIL" for g in gates.values()) else "UNVERIFIED"),"gates":gates,"frame_digest":digest,"source_hash":source_hash,"sheet":sheet,"sheet_frame_indices":indices,"claim_boundary":"Technical metrics plus explicit visual-review evidence; not mathematical proof of aesthetic quality."}
    if output_dir is not None:
        out=Path(output_dir);out.mkdir(parents=True,exist_ok=True)
        (out/"SelectionRationale.json").write_text(json.dumps(selection_rationale,sort_keys=True,ensure_ascii=False,indent=2,allow_nan=False),encoding="utf-8")
        (out/"continuity_audit.json").write_text(json.dumps(report,ensure_ascii=False,indent=2,allow_nan=False),encoding="utf-8")
    return report


def audited_export(render,export,repair=None,max_repair_passes=2,config=None,*,output_path=None):
    """Render/audit/re-render at most twice, exporting only after six gates pass.

    render(attempt,prescription) returns audit kwargs (actual arrays and evidence).
    repair(report,next_attempt) returns a unique JSON prescription or None.
    output_path must be a new .mp4 destination, checked before export.
    export(artifact,report) returns that path. The wrapper then decodes the entire
    actual MP4 and checks dimensions/count/60fps/CFR timestamps against audited
    render evidence. It additionally checks decoded foreground/color equivalence
    to every audited source frame and rechecks encoded final G3 against target.
    Small codec differences are tolerated; final visual QA remains necessary.
    """
    if type(max_repair_passes)!=int or not 0<=max_repair_passes<=2:raise ValueError("At most two repair passes")
    attempts=[];prescription=None;used=set()
    for attempt in range(max_repair_passes+1):
        artifact=render(attempt,prescription)
        if not isinstance(artifact,dict):raise ValueError("render must return audit evidence dict")
        args=dict(artifact)
        if config is not None:args["config"]=config
        report=audit_motion_continuity(**args);attempts.append({"attempt":attempt,"prescription":prescription,"report":report})
        if report["passed"]:
            if output_path is None:raise ValueError("A planned new output_path is required before export")
            planned=Path(output_path).resolve()
            if planned.suffix.lower()!=".mp4" or planned.exists():raise ValueError("Export destination must be a new MP4, never overwrite")
            expected_digest=report['frame_digest']
            expected_rationale=hashlib.sha256(_canonical(artifact.get('selection_rationale'))).hexdigest()
            # Callbacks may encode but must not rewrite the render evidence used
            # by the audit. Keep the pre-callback digest outside mutable report.
            result=export(artifact,report)
            if frame_evidence_digest(artifact['frames'],artifact['target_logo_mask'],artifact.get('source_hash'))!=expected_digest or hashlib.sha256(_canonical(artifact.get('selection_rationale'))).hexdigest()!=expected_rationale:
                raise ValueError("Export callback mutated audited content/evidence")
            if result is None:raise ValueError("Export callback did not return MP4")
            path=Path(result).resolve()
            if path!=planned:raise ValueError("Export returned a different destination")
            if path.suffix.lower()!=".mp4" or not path.is_file() or path.stat().st_size==0:raise ValueError("Exported MP4 missing or empty")
            decoded=_verify_export(path,artifact["frames"],config or DEFAULT_CONFIG,artifact["target_logo_mask"])
            return {"exported":True,"path":str(path),"attempts":attempts,"report":report,"container_decode":decoded}
        if attempt==max_repair_passes or repair is None:break
        prescription=repair(report,attempt+1)
        if not prescription:break
        token=hashlib.sha256(_canonical(prescription)).hexdigest()
        if token in used:break
        used.add(token)
    return {"exported":False,"path":None,"attempts":attempts,"report":attempts[-1]["report"],"status":"BLOCKED_BY_QA"}


def _verify_export(path,frames,config,target_logo_mask):
    fs=_frames(frames);expected=len(fs);h,w=fs[0].shape[:2]
    cap=cv2.VideoCapture(str(path))
    if not cap.isOpened():raise ValueError("Exported file is not a decodable MP4")
    fps=float(cap.get(cv2.CAP_PROP_FPS));times=[];count=0;content_metrics=[];ref_cache={};final_mask=None
    target=_mask(target_logo_mask,(h,w))
    try:
        while True:
            ok,frame=cap.read()
            if not ok:break
            if frame.shape[:2]!=(h,w):raise ValueError("Encoded dimensions differ from audited frames")
            if count>=expected:raise ValueError("Encoded frame count exceeds audited render")
            decoded=cv2.cvtColor(frame,cv2.COLOR_BGR2RGB)
            reference=fs[count];key=id(reference)
            if key not in ref_cache:
                rgb=_rgb(reference);mask=np.mean(rgb,axis=2)<128
                # Dilating the authored foreground includes antialiased edge pixels;
                # it is a color-equivalence ROI, not a way to mask background QA.
                roi=cv2.dilate(mask.astype(np.uint8),np.ones((5,5),np.uint8))>0
                ref_cache[key]=(rgb,mask,roi)
            rgb,mask,roi=ref_cache[key];actual=np.mean(decoded,axis=2)<128
            overlap=_iou(mask,actual)
            ca,cb=_center(mask),_center(actual)
            center_error=float(np.linalg.norm(ca-cb)) if ca is not None and cb is not None else (0. if ca is cb else math.inf)
            delta=np.abs(decoded.astype(np.int16)-rgb.astype(np.int16))
            whole_mae=float(delta.mean());ink_mae=float(delta[roi].mean()) if roi.any() else whole_mae
            # Lossy codecs may alter a few edge/range values; they cannot replace,
            # retime, translate or recolor the audited ink. Both shape and color
            # must match the corresponding source frame, including cut frames.
            if overlap<.98 or center_error>1.5 or whole_mae>6 or ink_mae>8:
                raise ValueError(f"Encoded content differs from audited frame {count}: IoU={overlap:.6f}, center={center_error:.4f}, whole_MAE={whole_mae:.4f}, ink_MAE={ink_mae:.4f}")
            content_metrics.append({"frame":count,"source_iou":overlap,"center_error_px":center_error,"whole_mae":whole_mae,"ink_mae":ink_mae})
            final_mask=actual
            times.append(float(cap.get(cv2.CAP_PROP_POS_MSEC))/1000);count+=1
    finally:cap.release()
    exact=config["qa_gates"]["G5_exact_fps"]
    if count!=expected or abs(fps-exact)>1e-8:raise ValueError("Encoded frame count/fps differ from audited render")
    if len(times)<2 or not np.isfinite(times).all() or not np.allclose(np.diff(times),1/exact,atol=2e-5,rtol=0):
        raise ValueError("Decoded frame timestamps do not prove 60fps CFR")
    final_iou=_iou(final_mask,target);ca,cb=_center(final_mask),_center(target)
    final_center=np.abs(ca-cb).tolist() if ca is not None and cb is not None else [math.inf,math.inf]
    if final_iou<config['qa_gates']['G3_min_final_target_iou'] or max(final_center)>config['qa_gates']['G3_max_final_center_error_px']:
        raise ValueError("Encoded final target no longer passes G3")
    return {"status":"PASS","decoded_frames":count,"width":w,"height":h,"fps":fps,"cfr_timestamps_checked":True,"content_frame_metrics":content_metrics,"encoded_final_target_iou":final_iou,"encoded_final_center_error_xy":final_center,
            "output_sha256":hashlib.sha256(path.read_bytes()).hexdigest()}
