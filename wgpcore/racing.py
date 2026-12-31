"""Pure race timing and classification primitives."""
from dataclasses import dataclass

@dataclass
class LapEvent:
    time: float
    valid: bool
    crossing_offset: float = 0.

class LapTracker:
    """Ordered quarter checkpoints, forward timing-line crossings, no teleport credit.

    Grid/out-lap is untimed until first crossing. Off-track invalidates the lap
    time, not its completion when all checkpoints have been traversed.
    """
    def __init__(self,length,start,grid=False):
        self.length=float(length)
        self.previous=start%length
        self.position=self.previous-length if grid else self.previous
        self.started=False
        self.sector=0
        self.valid=True
        self.route_valid=True
        self.elapsed=0.
        self.completed=0
        self.finish_time=None
        self.dnf=False

    @property
    def progress(self):
        # Signed grid progress, then physical position within official lap.
        if not self.started:
            return self.position if self.position<0 else min(0., self.position-self.length)
        return self.completed*self.length + max(-self.length,min(self.length,self.position))

    def invalidate(self):
        self.valid=False

    def advance(self,dist,dt,on_track=True,max_delta=None,route_ok=True):
        if self.finish_time is not None or self.dnf:
            return None
        dist%=self.length
        delta=(dist-self.previous+self.length/2)%self.length-self.length/2
        old=self.position
        self.previous=dist
        if self.started:
            self.elapsed+=dt
            self.valid &= bool(on_track)
            self.route_valid &= bool(route_ok)
        if max_delta is None:
            max_delta=max(3.,dt*140.+2.)
        if abs(delta)>max_delta:
            # Re-anchor without awarding a crossing; require another full route.
            self.position=dist
            self.route_valid=False
            self.valid=False
            self.sector=0
            return None
        self.position+=delta
        if delta<=0:
            return None
        if not self.started:
            if (old<0<=self.position) or (old<self.length<=self.position):
                self.started=True
                self.position=dist
                boundary=0. if old<0 else self.length
                self.elapsed=dt*(1.-(boundary-old)/delta)
                self.sector=0
                self.valid=bool(on_track)
                self.route_valid=True
            return None
        for i in range(self.sector+1,4):
            gate=self.length*i/4
            if old<gate<=self.position:
                self.sector=i
            else:
                break
        if old<self.length<=self.position:
            event=None
            offset=dt*min(1.,max(0.,(self.length-old)/delta))
            lap_time=self.elapsed-dt+offset
            if self.sector==3 and self.route_valid:
                self.completed+=1
                event=LapEvent(lap_time,self.valid and lap_time>10.,offset)
            self.position=dist
            self.elapsed=dt-offset
            self.sector=0
            self.valid=bool(on_track)
            self.route_valid=True
            return event
        return None


def classify(entries,race):
    if race:
        return sorted(entries,key=lambda e: (
            2 if e.get('dnf') else 0 if e.get('finish_time') is not None else 1,
            -e.get('laps_completed',0) if e.get('finish_time') is not None else 0,
            e['finish_time'] if e.get('finish_time') is not None else -e['progress'],
            e['tag']))
    return sorted(entries,key=lambda e:(e.get('best_lap') is None,
        e['best_lap'] if e.get('best_lap') is not None else float('inf'),e['tag']))

class FixedClock:
    def __init__(self,hz=120,max_frame=.25):
        self.step=1./hz
        self.max_frame=max_frame
        self.pending=0.
        self.dropped=0.
    def reset(self):
        self.pending=0.
    def consume(self,seconds):
        seconds=max(0.,seconds)
        self.dropped+=max(0.,seconds-self.max_frame)
        self.pending+=min(seconds,self.max_frame)
        count=int((self.pending+1e-10)/self.step)
        self.pending=max(0.,self.pending-count*self.step)
        return count
