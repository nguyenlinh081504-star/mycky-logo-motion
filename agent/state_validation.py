"""Small JSON Schema subset used by our checked-in schema; no extra package."""
from __future__ import annotations
import math, re
from pathlib import Path
from .common import load_json

_TYPES={'object':dict,'array':list,'string':str,'boolean':bool,'null':type(None),'integer':int,'number':(int,float)}

def validate_state(value):
    schema=load_json(Path(__file__).with_name('pipeline.schema.json'))
    def check(v,s,path):
        if '$ref' in s:
            target=schema
            for part in s['$ref'].split('/')[1:]:target=target[part]
            return check(v,target,path)
        if 'const' in s and v!=s['const']:raise ValueError(path+': wrong constant')
        if 'enum' in s and v not in s['enum']:raise ValueError(path+': outside allowed values')
        if 'type' in s:
            types=s['type'] if isinstance(s['type'],list) else [s['type']]
            valid=any(isinstance(v,_TYPES[t]) and not(t in ['number','integer'] and isinstance(v,bool)) for t in types)
            if not valid:raise ValueError(path+': invalid type')
        if isinstance(v,float) and not math.isfinite(v):raise ValueError(path+': non-finite')
        if isinstance(v,(int,float)) and not isinstance(v,bool):
            if 'minimum' in s and v<s['minimum']:raise ValueError(path+': below minimum')
            if 'maximum' in s and v>s['maximum']:raise ValueError(path+': above maximum')
        if isinstance(v,str):
            if len(v)<s.get('minLength',0) or len(v)>s.get('maxLength',len(v)):raise ValueError(path+': invalid length')
            if 'pattern' in s and not re.fullmatch(s['pattern'],v):raise ValueError(path+': invalid format')
        if isinstance(v,list):
            if len(v)<s.get('minItems',0) or len(v)>s.get('maxItems',len(v)):raise ValueError(path+': invalid array length')
            for i,x in enumerate(v):check(x,s.get('items',{}),path+f'[{i}]')
        if isinstance(v,dict):
            for k in s.get('required',[]):
                if k not in v:raise ValueError(path+': missing '+k)
            props=s.get('properties',{});extra=s.get('additionalProperties',True)
            for k,x in v.items():
                if k in props:check(x,props[k],path+'.'+k)
                elif extra is False:raise ValueError(path+': unexpected '+k)
                elif isinstance(extra,dict):check(x,extra,path+'.'+k)
    check(value,schema,'job_state')
    if value['status']=='COMPLETED' and value['stage']!=6:raise ValueError('COMPLETED requires stage6')
    if value['status']=='AWAITING_USER_SELECTION' and value['stage']!=3:raise ValueError('Selection requires stage3')
    window=value['config']['morph_window']
    if window is not None and window[1]<=window[0]+1:raise ValueError('morph_window must contain at least2 frames')
    return value