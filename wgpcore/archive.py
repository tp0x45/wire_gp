"""Read-only bounded archive reader for v1.9.1+ JSON.GZ / JSONL.GZ recordings."""
import gzip,json,math
from bisect import bisect_right
from pathlib import Path
from dataclasses import fields
from .replay import Frame, POSE, NUMERIC, blend
from .weekend import Strategy, COMPOUNDS

MAX_BYTES=256*1024*1024
MAX_FRAMES=18001 # 30 min at 10 Hz; explicit cap, not silent truncation

def load_archive(path,circuits):
    path=Path(path)
    with gzip.open(path,'rb') as f:
        raw=f.read(MAX_BYTES+1)
    if len(raw)>MAX_BYTES: raise ValueError('Archive exceeds 256 MiB decoded limit')
    if path.name.endswith('.jsonl.gz'):
        lines=raw.splitlines()
        if not lines: raise ValueError('Empty recording')
        meta=json.loads(lines[0]); data=(json.loads(line) for line in lines[1:] if line.strip())
        expected='wire-gp-session-1'
    elif path.name.endswith('.json.gz'):
        meta=json.loads(raw)
        if not isinstance(meta,dict) or not isinstance(meta.get('frames'),list): raise ValueError('Invalid replay document')
        data=iter(meta.pop('frames')); expected='wire-gp-replay-1'
    else: raise ValueError('Unsupported extension')
    if not isinstance(meta,dict) or meta.get('format')!=expected or meta.get('circuit') not in circuits: raise ValueError('Unknown archive format or circuit')
    if type(meta.get('pit_revision',0)) is not int or meta.get('pit_revision',0) not in (0,1): raise ValueError('Unsupported pit geometry revision')
    if type(meta.get('circuit_revision',0)) is not int or meta.get('circuit_revision',0) not in (0,1): raise ValueError('Unsupported circuit design revision')
    tags=meta.get('tags');
    if not isinstance(tags,list) or not 1<=len(tags)<=21 or any(not isinstance(t,str) or len(t)>24 for t in tags): raise ValueError('Invalid roster')
    spectator=bool(meta.get('spectator_proxy',meta.get('mode')=='SPECTATOR GP'))
    if spectator and len(tags)<2: raise ValueError('Empty spectator grid')
    frames=[]; previous=-1.
    def num(x): return type(x) in (int,float) and abs(x)<1e8 and math.isfinite(x)
    for d in data:
        if len(frames)>=MAX_FRAMES: raise ValueError('Playback limit: 30 minutes / 18001 frames')
        if not isinstance(d,dict) or not {'time','wet','cars','lights','started'}<=set(d): raise ValueError('Invalid frame fields')
        t=d['time']; wet=d['wet']; cars=d['cars']; lights=d['lights']
        if not num(t) or t<0 or t<=previous or not num(wet) or not 0<=wet<=1 or type(lights) is not int or not 0<=lights<=5 or type(d['started']) is not bool or not isinstance(cars,list) or len(cars)!=len(tags): raise ValueError('Invalid frame')
        poses=[]
        for pose in cars:
            if not isinstance(pose,list) or len(pose)!=2: raise ValueError('Invalid pose pair')
            values,strategy=pose
            if not isinstance(values,dict) or not {'x','y','z','heading','speed'}.issubset(values) or any(k not in POSE or not (isinstance(v,bool) if k in ('x_mode_active','finished','crashed_out') else num(v)) for k,v in values.items()): raise ValueError('Invalid pose')
            if 'gear' in values and (type(values['gear']) is not int or values['gear'] not in (-1,0,1,2,3,4,5,6,7,8)): raise ValueError('Invalid gear')
            if 'track_idx' in values and (type(values['track_idx']) is not int or values['track_idx']<0): raise ValueError('Invalid track index')
            if strategy is not None:
                if not isinstance(strategy,dict) or not set(strategy)<= {f.name for f in fields(Strategy)}: raise ValueError('Invalid strategy')
                strategy=Strategy(**strategy)
                if any(type(getattr(strategy,k)) is not bool for k in ('requested','serviced')): raise ValueError('Invalid pit flags')
                if strategy.compound not in COMPOUNDS or strategy.next_compound not in COMPOUNDS or not all(num(getattr(strategy,k)) for k in ('fuel','wear','service_remaining','box','stops')): raise ValueError('Invalid tyre data')
                if not (0<=strategy.wear<=1 and strategy.fuel>=0 and strategy.service_remaining>=0 and type(strategy.stops) is int and strategy.stops>=0): raise ValueError('Invalid strategy range')
            poses.append((values,strategy))
        frames.append(Frame(t,tuple(poses),wet,bool(d['started']),lights)); previous=t
    if len(frames)<2: raise ValueError('Recording has fewer than two frames')
    return meta,Playback(frames)

class Playback:
    def __init__(self,frames): self.frames=frames; self.times=[f.time for f in frames]
    def bounds(self): return self.times[0],self.times[-1]
    def sample(self,t):
        i=max(0,bisect_right(self.times,t)-1); a=self.frames[i]; b=self.frames[min(i+1,len(self.frames)-1)]
        f=max(0.,min(1.,(t-a.time)/max(1e-9,b.time-a.time)))
        return Frame(max(a.time,min(t,b.time)),tuple((blend(x[0],y[0],f),x[1]) for x,y in zip(a.cars,b.cars)),a.wet+(b.wet-a.wet)*f,a.started,a.lights)

def archive_paths(directory):
    return sorted((p for p in Path(directory).glob('*.gz') if p.is_file() and p.name.startswith(('session-','replay-')) and p.name.endswith(('.json.gz','.jsonl.gz'))),key=lambda p:p.name,reverse=True)[:100]
