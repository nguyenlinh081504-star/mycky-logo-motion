#!/usr/bin/env python3
"""v4: strict ownership, full-canvas exports and exclusive PNG round-trip proof.

Transparent AA inherits one nearest source-core seed, including ties. Opaque
RGB/BGRA uses binary segmentation: recovering its original alpha is ambiguous.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import sys
import tempfile
import cv2
import numpy as np
from audit_logo import load_ink_mask
from raster_io import read_image, write_image

DEFAULT_COLORS_BGR = [(35,55,225),(225,115,25),(35,165,55),(0,145,245),(185,55,175),(175,160,20)]
PROVENANCE = {'measured', 'inferred', 'reconstructed'}
RESERVED = {'CON','PRN','AUX','NUL'} | {f'{x}{n}' for x in ['COM','LPT'] for n in range(1,10)}


def safe_id(value):
    if not isinstance(value,str) or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,63}',value) or value.upper() in RESERVED:
        raise ValueError(f'Unsafe or reserved ID/export name: {value!r}; use 1-64 ASCII letters, digits, _ or -')
    return value


def unique_ids(values,label):
    if not isinstance(values,list) or not values:
        raise ValueError(f'{label} must be a nonempty list')
    for value in values: safe_id(value)
    if len({v.casefold() for v in values})!=len(values):
        raise ValueError(f'{label} has duplicate IDs (Windows names are case insensitive)')
    return values


def binary_mask(value,shape,label):
    value=np.asarray(value)
    if value.shape!=shape or value.ndim!=2:
        raise ValueError(f'{label}: mask shape {value.shape} != source shape {shape}')
    if value.dtype==np.bool_: return value.copy()
    if value.dtype!=np.uint8:
        raise ValueError(f'{label}: masks must be bool or binary uint8, got {value.dtype}')
    vals=set(np.unique(value).tolist())
    if not (vals<={0,1} or vals<={0,255}):
        raise ValueError(f'{label}: uint8 masks must contain only 0/1 or 0/255')
    return value>0


def _finite_xy(value,label):
    if not isinstance(value,list) or len(value)!=2 or any(isinstance(x,bool) or not isinstance(x,(int,float)) or not np.isfinite(x) for x in value):
        raise ValueError(f'{label}: expected two finite coordinates')


def _provenance(value,label):
    if value not in PROVENANCE:
        raise ValueError(f'{label}: provenance must be measured, inferred, or reconstructed')


def validate_config(data,cfg,ink):
    if not isinstance(cfg,dict): raise ValueError('Config must be an object')
    names=unique_ids(cfg.get('exclusive_classes',list(data.keys())),'exclusive_classes')
    masks={}; shape=ink.shape
    for name in names:
        if name not in data: raise ValueError(f'Missing mask ID: {name}')
        masks[name]=binary_mask(data[name],shape,name)
        if not np.any(masks[name]): raise ValueError(f'Empty exclusive class: {name}; omit unused classes')
    key=cfg.get('scope_mask_key')
    if key is not None:
        safe_id(key)
        if key in names or key not in data: raise ValueError('scope_mask_key must name a separate existing mask')
        scope=binary_mask(data[key],shape,'scope')
    else: scope=ink.astype(bool)
    extra=set(data.keys())-set(names)-({key} if key else set())
    if extra: raise ValueError(f'Unreferenced mask IDs: {sorted(extra)}')
    if not np.any(scope) or np.any(scope&~ink.astype(bool)):
        raise ValueError('Scope must be nonempty and a subset of measured source core ink')
    shared=cfg.get('shared_owners',{})
    if not isinstance(shared,dict) or not set(shared)<=set(names):
        raise ValueError('shared_owners must map existing exclusive classes to owner IDs')
    for name,owners in shared.items():
        unique_ids(owners,f'shared_owners.{name}')
        if len(owners)<2 or any(o in shared for o in owners):
            raise ValueError('A shared class needs at least two distinct non-shared owner IDs')
    targets=cfg.get('export_targets')
    if targets is None:
        if any(owner not in names for owners in shared.values() for owner in owners):
            raise ValueError('Shared owner has no class; declare explicit export_targets for shared-only roles')
        targets={name:[name] for name in names if name not in shared}
        for name,owners in shared.items():
            for owner in owners: targets.setdefault(owner,[]).append(name)
    if not isinstance(targets,dict): raise ValueError('export_targets must be an object')
    unique_ids(list(targets),'export_targets')
    for target,pieces in targets.items():
        unique_ids(pieces,f'export_targets.{target}')
        if not set(pieces)<=set(names): raise ValueError(f'{target}: unknown export part IDs')
    for name,owners in shared.items():
        for owner in owners:
            if owner not in targets or name not in targets[owner]:
                raise ValueError(f'{name}: shared owner {owner} must export this shared piece')
    if not isinstance(cfg.get('allow_small_islands_classes',[]),list) or not isinstance(cfg.get('colors_bgr',{}),dict):
        raise ValueError('allow_small_islands_classes must be a list; colors_bgr must be an object')
    for setting in ['allow_small_islands_classes','colors_bgr']:
        if not set(cfg.get(setting,[]))<=set(names): raise ValueError(f'{setting} references unknown class IDs')
    for color in cfg.get('colors_bgr',{}).values():
        if not isinstance(color,list) or len(color)!=3 or any(type(x) is not int or not 0<=x<=255 for x in color):
            raise ValueError('colors_bgr needs three integer channels in 0..255')
    junctions=cfg.get('junction_rois',[])
    if not isinstance(junctions,list): raise ValueError('junction_rois must be a list')
    ids=[]; h,w=shape
    for junction in junctions:
        if not isinstance(junction,dict) or 'id' not in junction: raise ValueError('Every junction needs an ID and inclusive ROI')
        ids.append(junction['id']); roi=junction.get('roi')
        if not isinstance(roi,list) or len(roi)!=4 or any(type(x) is not int for x in roi):
            raise ValueError('ROI must be four integer inclusive coordinates')
        x0,y0,x1,y1=roi
        if not (0<=x0<=x1<w and 0<=y0<=y1<h): raise ValueError(f'ROI outside source canvas: {roi}')
    if ids: unique_ids(ids,'junction IDs')
    roles=cfg.get('roles',{})
    if not isinstance(roles,dict) or not set(roles)<=set(targets): raise ValueError('roles must reference export target IDs')
    for role,value in roles.items():
        if not isinstance(value,dict): raise ValueError(f'{role}: role metadata must be an object')
        safe_id(value.get('owner',role))
        if 'provenance' in value: _provenance(value['provenance'],role)
        if 'pivot' in value:
            p=value['pivot']
            if not isinstance(p,dict): raise ValueError(f'{role}: pivot must be an object')
            _finite_xy(p.get('xy'),f'{role}.pivot'); _provenance(p.get('provenance'),f'{role}.pivot')
        if not isinstance(value.get('occlusion',[]),list): raise ValueError(f'{role}: occlusion must be a list')
        for occ in value.get('occlusion',[]):
            if not isinstance(occ,dict): raise ValueError(f'{role}: occlusion entries must be objects')
            if occ.get('junction_id') not in ids or occ.get('other_role') not in targets or occ.get('relation') not in ['over','under','shared','unknown']:
                raise ValueError(f'{role}: invalid occlusion ID or relation')
            _provenance(occ.get('provenance'),f'{role}.occlusion')
    boundaries=cfg.get('boundaries',[])
    if not isinstance(boundaries,list): raise ValueError('boundaries must be a list')
    for boundary in boundaries:
        if not isinstance(boundary,dict): raise ValueError('boundary entries must be objects')
        safe_id(boundary['id']); _provenance(boundary.get('provenance'),'boundary')
        if boundary.get('provenance')=='reconstructed':
            raise ValueError('Reconstructed geometry belongs in reconstructed_assets, outside exclusive proof')
    if boundaries: unique_ids([b['id'] for b in boundaries],'boundary IDs')
    if not isinstance(cfg.get('reconstructed_assets',[]),list): raise ValueError('reconstructed_assets must be a list')
    for asset in cfg.get('reconstructed_assets',[]):
        if not isinstance(asset,dict): raise ValueError('reconstructed_assets entries must be objects')
        if asset.get('role') not in targets or asset.get('provenance')!='reconstructed' or not asset.get('evidence') or not isinstance(asset.get('file'),str):
            raise ValueError('Reconstructed assets require role, file, evidence and reconstructed provenance')
    return names,masks,scope,targets


def source_bgra(src):
    if src.dtype!=np.uint8: raise ValueError('Only uint8 source arrays supported')
    if src.ndim==2: return cv2.cvtColor(src,cv2.COLOR_GRAY2BGRA),False
    if src.ndim!=3 or src.shape[2] not in (3,4): raise ValueError('Source must be gray, BGR, or BGRA')
    if src.shape[2]==3: return cv2.cvtColor(src,cv2.COLOR_BGR2BGRA),False
    return src.copy(),bool(np.any(src[...,3]<255))


def allocate_owners(src,all_ink,masks):
    """Single labeled source-seed map. AA identity inferred; RGBA retention exact.

    OpenCV's labeled L2 transform uses a 5-pixel approximation. It selects ONE
    seed even on ties. Source seeds outside the declared scope remain blockers.
    """
    core=binary_mask(all_ink,src.shape[:2],'all_ink')
    if not np.any(core): raise ValueError('Cannot allocate AA without source core seeds')
    bgra,transparent=source_bgra(src); seed_owner=np.zeros(core.shape,np.int32)
    for idx,(name,mask) in enumerate(masks.items(),1):
        mask=binary_mask(mask,core.shape,name)
        if np.any(mask&~core): raise ValueError(f'{name}: mask outside source core')
        if np.any(seed_owner[mask]): raise ValueError('Exclusive masks overlap')
        seed_owner[mask]=idx
    if transparent:
        distances,labels=cv2.distanceTransformWithLabels((~core).astype(np.uint8),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL)
        lut=np.zeros(int(labels.max())+1,np.int32); lut[labels[core]]=seed_owner[core]
        owner=lut[labels]; owner[bgra[...,3]==0]=0
        inferred=(bgra[...,3]>0)&~core&(owner>0)
        info={'mode':'original_transparent_rgba','aa_assignment':'one labeled source-core seed; stable ties; OpenCV L2 mask=5',
              'inferred_aa_pixels':int(inferred.sum()),'max_aa_seed_distance_px':float(distances[inferred].max()) if np.any(inferred) else 0.,
              'alpha_recovery':'original alpha retained; no matte recovery'}
    else:
        owner=seed_owner
        info={'mode':'opaque_binary_mask','aa_assignment':'none','inferred_aa_pixels':0,
              'alpha_recovery':'not uniquely recoverable from opaque matte; binary source segmentation only'}
    return bgra,owner,info


def layer_rgba(bgra,keep):
    out=np.zeros_like(bgra); out[keep]=bgra[keep]; return out


def export_crisp_rgba(src_img,class_mask,all_ink,out_path):
    """Compatible v3 entry point. Unselected source seeds remain blockers."""
    bgra,owner,_=allocate_owners(src_img,all_ink,{'selected':class_mask})
    write_image(out_path,layer_rgba(bgra,owner==1))


def flatten(bgra,background):
    a=bgra[...,3:4].astype(np.float64)/255
    return np.rint(bgra[...,:3]*a+np.asarray(background)*(1-a)).clip(0,255).astype(np.uint8)


def render_raw_on_white(src_img):
    bgra,_=source_bgra(src_img); return flatten(bgra,(255,255,255))


def sha256_file(path):
    h=hashlib.sha256()
    with open(path,'rb') as stream:
        for chunk in iter(lambda:stream.read(65536),b''): h.update(chunk)
    return h.hexdigest()


def roundtrip_qa(paths,expected):
    reconstructed=np.zeros_like(expected); count=np.zeros(expected.shape[:2],np.uint16)
    for path in paths:
        layer=read_image(path)
        if layer.shape!=expected.shape: raise ValueError(f'Roundtrip layer has wrong shape: {path}')
        keep=layer[...,3]>0; count+=keep; reconstructed[keep]=layer[keep]
    diff=np.abs(reconstructed.astype(np.int16)-expected.astype(np.int16)); checks={}
    for name,color in [('black',(0,0,0)),('white',(255,255,255)),('gray',(127,127,127)),('magenta',(255,0,255))]:
        err=np.abs(flatten(reconstructed,color).astype(np.int16)-flatten(expected,color).astype(np.int16))
        checks[name]={'max_channel_error':int(err.max()),'mismatch_pixels':int(np.any(err,axis=2).sum())}
    report={'rgba_mismatch_pixels':int(np.any(diff,axis=2).sum()),'max_channel_error':int(diff.max()),
            'positive_alpha_overlap_pixels':int((count>1).sum()),'background_checks':checks,
            'comparison':'exclusive PNGs vs canonical source scope; RGB at alpha=0 normalized to zero'}
    if report['rgba_mismatch_pixels'] or report['positive_alpha_overlap_pixels']:
        raise ValueError(f'Roundtrip reconstruction failed: {report}')
    return reconstructed,report


def class_stats(mask,min_area):
    n,_,stats,centroids=cv2.connectedComponentsWithStats(mask.astype(np.uint8),connectivity=8); y,x=np.nonzero(mask)
    small=[{'area':int(stats[i,cv2.CC_STAT_AREA]),'center':centroids[i].tolist()} for i in range(1,n) if stats[i,cv2.CC_STAT_AREA]<min_area]
    return {'pixels':int(mask.sum()),'components':n-1,'bbox':[int(x.min()),int(y.min()),int(x.max()-x.min()+1),int(y.max()-y.min()+1)],
            'centroid':[float(x.mean()),float(y.mean())],'small_islands':small}


def motion_handoff(cfg,targets,masks,shape):
    roles={}
    for name,pieces in targets.items():
        union=np.logical_or.reduce([masks[p] for p in pieces]); ys,xs=np.nonzero(union); supplied=cfg.get('roles',{}).get(name,{})
        roles[name]={'owner':supplied.get('owner',name),'pieces':pieces,'provenance':supplied.get('provenance','inferred'),
                     'pivot':supplied.get('pivot',{'xy':[float(xs.mean()),float(ys.mean())],'provenance':'inferred','basis':'default from measured core centroid; animation pivot unapproved'}),
                     'occlusion':supplied.get('occlusion',[]),'occlusion_status':'specified' if supplied.get('occlusion') else 'unspecified',
                     'file':f'{name}_target_pure.png'}
    return {'schema_version':'1.0','canvas':{'width':shape[1],'height':shape[0],'origin':'top-left','coordinates':'source pixel centers'},
            'roles':roles,'junctions':cfg.get('junction_rois',[]),'shared_owners':cfg.get('shared_owners',{}),'boundaries':cfg.get('boundaries',[]),
            'reconstructed_assets':cfg.get('reconstructed_assets',[]),
            'composition_policy':'Reconstruct observed lockup from *_exclusive.png once per class. Pure role PNGs duplicate shared classes; do not stack them for a fidelity proof.'}


def render_debug(stage,src,names,masks,stats,cfg,zoom):
    h,w=src.shape[:2]; debug=np.full((h,w,3),255,np.uint8)
    for i,name in enumerate(names): debug[masks[name]]=cfg.get('colors_bgr',{}).get(name,DEFAULT_COLORS_BGR[i%len(DEFAULT_COLORS_BGR)])
    boxed=debug.copy()
    for item in cfg.get('junction_rois',[]):
        x0,y0,x1,y1=item['roi']; cv2.rectangle(boxed,(x0,y0),(x1,y1),(30,30,30),max(1,w//1200))
        cv2.putText(boxed,item['id'],(x0,max(12,y0-3)),cv2.FONT_HERSHEY_SIMPLEX,.5,(30,30,30),1)
    footer=np.full((max(50,h//22),w,3),245,np.uint8)
    text='QA | missing=0 overlap=0 outside=0 | '+' '.join(f'{k}={stats[k]["pixels"]}' for k in names)
    cv2.putText(footer,text,(8,30),cv2.FONT_HERSHEY_SIMPLEX,max(.3,min(.7,w/3500)),(20,20,20),1)
    write_image(stage/'stroke_split_debug.png',np.vstack([boxed,footer]))
    tiles=[]; raw=render_raw_on_white(src)
    for item in cfg.get('junction_rois',[]):
        x0,y0,x1,y1=item['roi']; crops=[]
        for image in [raw,debug]: crops.append(cv2.resize(image[y0:y1+1,x0:x1+1],None,fx=zoom,fy=zoom,interpolation=cv2.INTER_NEAREST))
        header=np.full((30,crops[0].shape[1],3),30,np.uint8)
        cv2.putText(header,item['id']+' RAW / SPLIT',(3,20),cv2.FONT_HERSHEY_SIMPLEX,.45,(255,255,255),1)
        tiles.append(np.vstack([header,crops[0],crops[1]]))
    if tiles:
        mh=max(t.shape[0] for t in tiles)
        tiles=[cv2.copyMakeBorder(t,0,mh-t.shape[0],0,6,cv2.BORDER_CONSTANT,value=(200,200,200)) for t in tiles]
        write_image(stage/'qa_junction_zooms.png',np.hstack(tiles))
    return 'qa_junction_zooms.png' if tiles else None


def pack(args):
    src,ink,meta=load_ink_mask(args.image); cfg=json.loads(Path(args.config).read_text(encoding='utf-8'))
    with np.load(args.masks,allow_pickle=False) as data: names,masks,scope,targets=validate_config(data,cfg,ink)
    count=np.zeros(ink.shape,np.uint16)
    for mask in masks.values(): count+=mask
    conservation={'missing':int((scope&(count==0)).sum()),'overlap':int((count>1).sum()),'outside_ink':int((~scope&(count>0)).sum())}
    if any(conservation.values()): raise ValueError(f'conservation: {conservation}')
    stats={k:class_stats(v,args.min_island_area) for k,v in masks.items()}
    warnings=[{'class':k,'islands':v['small_islands']} for k,v in stats.items() if v['small_islands'] and k not in cfg.get('allow_small_islands_classes',[])]
    bgra,owner,alpha_info=allocate_owners(src,ink,masks)
    if np.array_equal(scope,ink.astype(bool)):
        # Full-scope reference comes from the SOURCE, independently of the
        # owner map, so a dropped AA sample cannot validate its own absence.
        support=(bgra[...,3]>0) if meta['has_transparency'] else scope
        expected=layer_rgba(bgra,support)
    else:
        # Subset-scope AA extent is defined by source-seed inheritance.
        expected=layer_rgba(bgra,owner>0)
    alpha_info['reference_scope']='full source support' if np.array_equal(scope,ink.astype(bool)) else 'subset core plus inherited AA; excluded source seeds remain blockers'
    out=Path(args.out_dir).resolve()
    if out.exists(): raise ValueError(f'Output already exists; choose a new version/directory: {out}')
    out.parent.mkdir(parents=True,exist_ok=True)
    stage=Path(tempfile.mkdtemp(prefix='.'+out.name+'-staging-',dir=out.parent)).resolve()
    try:
        exclusive=[]
        for i,name in enumerate(names,1):
            path=stage/f'{name}_exclusive.png'; write_image(path,layer_rgba(bgra,owner==i)); exclusive.append(path)
        pure=[]
        for target,pieces in targets.items():
            keep=np.isin(owner,[names.index(p)+1 for p in pieces]); path=stage/f'{target}_target_pure.png'
            write_image(path,layer_rgba(bgra,keep)); pure.append(path.name)
        reconstructed,rt=roundtrip_qa(exclusive,expected); write_image(stage/'qa_reconstructed.png',reconstructed)
        (stage/'qa_roundtrip.json').write_text(json.dumps(rt,indent=2),encoding='utf-8')
        zoom=render_debug(stage,src,names,masks,stats,cfg,args.zoom_factor)
        np.savez_compressed(stage/'exclusive_masks.npz',**masks)
        motion=motion_handoff(cfg,targets,masks,ink.shape)
        spec={'version':'4.0','source':str(Path(args.image).resolve()),'source_sha256':sha256_file(args.image),
              'input_masks_sha256':sha256_file(args.masks),'input_config_sha256':sha256_file(args.config),
              'meta':meta,'conservation':conservation,'class_stats':stats,'fringe_warnings':warnings,'alpha_export':alpha_info,
              'ownership':{k:{'source_pixels':'measured','class_assignment':'inferred','shared_owners':cfg.get('shared_owners',{}).get(k,[])} for k in names},
              'geometry':cfg.get('geometry',{}),'geometry_legacy_provenance':'unspecified; use boundaries with provenance for new work',
              'exclusive_pngs':[p.name for p in exclusive],'exported_pure_pngs':pure,'roundtrip':rt,'motion_handoff':motion,
              'debug_map':'stroke_split_debug.png','qa_zoom_strip':zoom,
              'proof_scope':'Source-scope conservation and original RGBA reconstruction; does not establish letter identity or hidden topology.'}
        (stage/'geometry_spec.json').write_text(json.dumps(spec,indent=2,ensure_ascii=False,allow_nan=False),encoding='utf-8')
        (stage/'motion_handoff.json').write_text(json.dumps(motion,indent=2,ensure_ascii=False,allow_nan=False),encoding='utf-8')
        if args.sha256:
            files=sorted(p for p in stage.iterdir() if p.is_file())
            (stage/'MANIFEST_SHA256.txt').write_text(''.join(f'{sha256_file(p)}  {p.name}\n' for p in files),encoding='utf-8')
        os.replace(stage,out)
    finally:
        if stage.exists() and stage.parent==out.parent and stage.name.startswith('.'+out.name+'-staging-'): shutil.rmtree(stage)
    print('PASS conservation: missing=0, overlap=0, outside_ink=0')
    print('PASS exclusive PNG roundtrip: RGBA error=0; alpha overlap=0; four backgrounds error=0')
    if warnings: print(f'WARNING: {len(warnings)} class(es) have small islands; inspect geometry_spec.json and junction zooms')
    print(f'Saved: {out}'); return spec


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('image'); parser.add_argument('--masks',required=True); parser.add_argument('--config',required=True)
    parser.add_argument('--out-dir',default='./deliverables'); parser.add_argument('--min-island-area',type=int,default=25)
    parser.add_argument('--zoom-factor',type=int,default=5); parser.add_argument('--sha256',action='store_true'); args=parser.parse_args()
    try:
        if args.zoom_factor<1 or args.min_island_area<1: raise ValueError('zoom-factor and min-island-area must be positive')
        pack(args)
    except (ValueError,KeyError,TypeError,OSError,cv2.error) as exc:
        print(f'FAIL: {exc}',file=sys.stderr); raise SystemExit(1)


if __name__=='__main__': main()
