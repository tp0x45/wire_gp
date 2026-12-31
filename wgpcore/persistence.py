"""Atomic JSON persistence with one previous-good backup."""
import json
import math
import os
import tempfile
from pathlib import Path


def read_json(path):
    with Path(path).open(encoding='utf-8') as f:
        def finite_float(raw):
            v=float(raw)
            if not math.isfinite(v): raise ValueError('Non-finite JSON number')
            return v
        def reject_constant(raw): raise ValueError('Non-finite JSON constant: '+raw)
        value=json.load(f,parse_float=finite_float,parse_constant=reject_constant)
    if not isinstance(value,dict):
        raise ValueError('Profile must be an object')
    return value


def atomic_write(path,data,backup=True):
    path=Path(path)
    path.parent.mkdir(parents=True,exist_ok=True)
    payload=json.dumps(data,indent=2,allow_nan=False)+'\n'
    def replace(target,content):
        fd,tmp=tempfile.mkstemp(prefix=target.name+'.',suffix='.tmp',dir=target.parent)
        try:
            with os.fdopen(fd,'w',encoding='utf-8') as f:
                f.write(content)
                f.flush()
                os.fsync(f.fileno())
            os.replace(tmp,target)
        finally:
            if os.path.exists(tmp): os.unlink(tmp)
    if backup and path.exists():
        try:
            read_json(path)
        except (ValueError,OSError,RecursionError):
            pass  # do not overwrite last good backup with corrupt primary
        else:
            replace(path.with_name(path.name+'.bak'),path.read_text(encoding='utf-8'))
    replace(path,payload)
