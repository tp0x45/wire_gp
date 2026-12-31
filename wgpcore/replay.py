"""Bounded, read-only replay/telemetry data; no SDL dependency."""
from collections import deque
from dataclasses import dataclass, asdict
import gzip
import json
from bisect import bisect_right
from contextlib import contextmanager
from copy import copy
import csv
import math
from pathlib import Path
import logging
import os
import tempfile

def _json_value(v):
    if hasattr(v,"item"): return v.item()
    raise TypeError(type(v).__name__)


POSE=('x','y','z','heading','pitch','roll','speed','rpm','steer_angle','steer_pos','x_mode_active','finished','impact_flash','crashed_out','pedal_brake','pedal_throttle','gear','ers_power_kw','grip_load','damage_pct','dist_along','track_idx','lat_offset')
ANGLES={'heading','pitch','roll'}
NUMERIC={'x','y','z','speed','rpm','steer_angle','steer_pos','pedal_brake','pedal_throttle','ers_power_kw','grip_load','damage_pct'}|ANGLES

def capture_car(car):
    return ({k:getattr(car,k) for k in POSE if hasattr(car,k)},copy(getattr(car,'strategy',None)))

def blend(a,b,f):
    out=dict(a)
    for k in NUMERIC & a.keys() & b.keys():
        delta=b[k]-a[k]
        if k in ANGLES: delta=(delta+math.pi)%(2*math.pi)-math.pi
        out[k]=a[k]+f*delta
    return out

@dataclass(frozen=True)
class Frame:
    time: float
    cars: tuple
    wet: float
    started: bool
    lights: int

class Recorder:
    def __init__(self,hz=10,seconds=180):
        self.interval=1/hz; self.frames=deque(maxlen=int(hz*seconds)+1); self.next_time=0.
        self.archive=None; self.archive_path=None; self.archive_error=None
    def start_archive(self,path,metadata):
        self.close_archive()
        path=Path(path); path.parent.mkdir(parents=True,exist_ok=True)
        self.archive=gzip.open(path,"xt",encoding="utf-8",compresslevel=1)
        self.archive_path=path; self.archive_error=None
        try: self.archive.write(json.dumps({"format":"wire-gp-session-1",**metadata},default=_json_value,allow_nan=False)+"\n")
        except (OSError,ValueError,TypeError):
            self.close_archive(); raise
        return path
    def close_archive(self):
        if self.archive is not None:
            try: self.archive.close()
            except OSError as exc:
                self.archive_error=str(exc); logging.warning("Replay archive close: %s",exc)
            finally: self.archive=None
    def record(self,g,force=False):
        t=g.total_session_time
        if not force and t+1e-8<self.next_time: return
        if self.frames and t<=self.frames[-1].time:
            if force: self.close_archive()
            return
        self.frames.append(Frame(t,tuple(capture_car(c) for c in [g.car,*g.ai_cars]),g.track.wetness,g.race_started,g.red_lights_lit))
        self.next_time=t+self.interval
        if self.archive is not None:
            try: self.archive.write(json.dumps(asdict(self.frames[-1]),default=_json_value,allow_nan=False,separators=(',',':'))+'\n')
            except (OSError,ValueError,TypeError) as exc:
                self.archive_error=str(exc); logging.warning('Replay archive write: %s',exc); self.close_archive()
        if force: self.close_archive()
    def export(self,path,circuit,mode,weather,tags,**metadata):
        """Export the retained rolling history for offline analysis, not a saved game."""
        if not self.frames: raise ValueError('No recorded frames')
        path=Path(path); path.parent.mkdir(parents=True,exist_ok=True)
        fd,tmp=tempfile.mkstemp(prefix=path.name+'.',suffix='.tmp',dir=path.parent); os.close(fd)
        try:
            with gzip.open(tmp,'wt',encoding='utf-8',compresslevel=3) as f:
                meta={'format':'wire-gp-replay-1','circuit':circuit,'mode':mode,'weather':weather,'tags':tags,'interval':self.interval,**metadata}
                f.write(json.dumps(meta,separators=(',',':'))[:-1]+',"frames":[')
                for i,frame in enumerate(self.frames):
                    if i: f.write(',')
                    json.dump(asdict(frame),f,default=_json_value,allow_nan=False,separators=(',',':'))
                f.write(']}')
            os.replace(tmp,path)
        finally:
            if os.path.exists(tmp): os.unlink(tmp)
        return path

    def bounds(self):
        return (self.frames[0].time,self.frames[-1].time) if self.frames else (0.,0.)
    def sample(self,t):
        if not self.frames: return None
        frames=list(self.frames); i=max(0,bisect_right([f.time for f in frames],t)-1)
        a=frames[i]; b=frames[min(i+1,len(frames)-1)]
        f=max(0.,min(1.,(t-a.time)/max(1e-9,b.time-a.time)))
        return Frame(max(a.time,min(t,b.time)),tuple((blend(x[0],y[0],f),x[1]) for x,y in zip(a.cars,b.cars)),a.wet+(b.wet-a.wet)*f,a.started,a.lights)

@contextmanager
def replay_view(g,frame):
    """Temporarily substitute visual fields only; restore even on draw failure."""
    cars=[g.car,*g.ai_cars]; old=[(capture_car(c)[0],getattr(c,"strategy",None)) for c in cars]
    fields=('total_session_time','race_started','red_lights_lit','track_idx','dist_along','lat_offset','particles','cam_x_smooth','cam_y_smooth','cam_z_smooth','cam_yaw_smooth','cam_pitch_smooth')
    state={k:getattr(g,k) for k in fields}; wet=g.track.wetness
    try:
        for car,(values,strategy) in zip(cars,frame.cars):
            for k,v in values.items(): setattr(car,k,v)
            car.strategy=copy(strategy)
        g.total_session_time=frame.time; g.track.wetness=frame.wet; g.race_started=frame.started; g.red_lights_lit=frame.lights
        g.track_idx,g.lat_offset,g.dist_along=g.track.project_point(g.car.x,g.car.z,g.track_idx)
        g.particles=[]; g._snap_camera_to_car()
        yield
    finally:
        for car,(values,strategy) in zip(cars,old):
            for k,v in values.items(): setattr(car,k,v)
            car.strategy=strategy
        for k,v in state.items(): setattr(g,k,v)
        g.track.wetness=wet

@dataclass(frozen=True)
class LapSample:
    time: float; distance: float; x: float; y: float; z: float; heading: float; pitch: float; roll: float
    speed: float; throttle: float; brake: float; ers_kw: float; gear: int

class LapLog:
    def __init__(self):
        self.current=[]; self.last=(); self.best=(); self.best_time=None; self.last_time=None; self.next_time=0.
    def sample(self,g,force=False):
        t=g.lap_tracker.elapsed
        if not force and t+1e-8<self.next_time: return
        if len(self.current)>=18000: return # 30-minute cap at 10 Hz
        c=g.car
        self.current.append(LapSample(t,g.dist_along,c.x,c.y,c.z,c.heading,c.pitch,c.roll,c.speed*3.6,c.pedal_throttle,c.pedal_brake,c.ers_power_kw,c.gear))
        self.next_time=t+.1
    def reset_lap(self): self.current=[]; self.next_time=0.
    def complete(self,elapsed,valid):
        # Discard incomplete logs rather than generating a misleading ghost.
        if valid and len(self.current)>2 and self.current[0].time<.2 and self.current[-1].time>=elapsed-.3:
            self.last=tuple(self.current); self.last_time=elapsed
            if self.best_time is None or elapsed<self.best_time:
                self.best=self.last; self.best_time=elapsed
        self.reset_lap()
    def ghost(self,t):
        a=self.best
        if not a or t<a[0].time or t>a[-1].time: return None
        i=max(0,bisect_right([s.time for s in a],t)-1); p=a[i]; q=a[min(i+1,len(a)-1)]
        f=max(0.,min(1.,(t-p.time)/max(1e-9,q.time-p.time)))
        return blend(vars(p),vars(q),f)
    def export(self,path):
        if not self.last: raise ValueError('No valid recorded lap')
        path=Path(path); path.parent.mkdir(parents=True,exist_ok=True)
        with path.open('x',newline='',encoding='utf-8') as f:
            writer=csv.DictWriter(f,fieldnames=list(vars(self.last[0]))); writer.writeheader(); writer.writerows(vars(s) for s in self.last)
        return path
