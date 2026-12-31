"""Bounded visual-only caches and quality policy. No simulation dependencies."""
import math
from functools import lru_cache
PROFILES=('LOW','BALANCED','HIGH','ULTRA')
# full model distance, medium model distance, distant silhouette distance, tire segments
QUALITY=((10.,18.,65.,6),(18.,32.,115.,8),(40.,75.,180.,10),(75.,250.,300.,12))
@lru_cache(maxsize=256)
def trig(a): return math.cos(a),math.sin(a)
@lru_cache(maxsize=8)
def ring(n): return tuple((math.sin(math.tau*k/n),math.cos(math.tau*k/n)) for k in range(n))

def lod(distance,quality):
    a,b,c,_=QUALITY[quality]
    return 0 if distance<a else 1 if distance<b else 2 if distance<c else 3

def visible_sphere(cp,focal,width,height,radius=4.):
    x,y,z=cp
    if z+radius<.4 or z-radius>520: return False
    # Conservative plane/sphere test with asymmetric vertical projection center.
    if z<=radius: return True
    for coord,slope in ((x,width*.5/focal),(-x,width*.5/focal),(y,height*.48/focal),(-y,height*.52/focal)):
        if coord-z*slope>radius*math.hypot(1.,slope): return False
    return True

def camera_sources(cars,camera,limit=3):
    """Stereo/Doppler relative to stationary trackside camera, not followed car."""
    x,y,z,yaw,_=camera; c,s=trig(yaw); out=[]
    for car in cars:
        dx,dy,dz=car.x-x,car.y-y,car.z-z; d=math.sqrt(dx*dx+dy*dy+dz*dz)
        if d>=85 or d<.01: continue
        ch,sh=trig(car.heading)
        closing=-(dx*sh+dz*ch)*car.speed/d
        pan=max(-1.,min(1.,(dx*c-dz*s)/max(4.,d)))
        rpm=max(1000.,min(15000.,getattr(car,'rpm',4200.)))
        out.append((getattr(car,'car_id',-1),d,closing,pan,rpm))
    return sorted(out,key=lambda a:a[1])[:limit]

class AdaptiveQuality:
    """Opt-in, presentation-only governor. Selected profile is a ceiling."""
    def __init__(self): self.level=None; self.elapsed=0.;self.slow=0.;self.fast=0.;self.ema=0.
    def update(self,dt,ceiling):
        if self.level is None or self.level>ceiling:self.level=ceiling
        if not 0.<dt<=.25:return self.level
        self.ema=dt if not self.ema else self.ema+.12*(dt-self.ema)
        self.elapsed+=dt
        self.slow=self.slow+dt if self.ema>1/38 else 0.
        self.fast=self.fast+dt if self.ema<1/54 else 0.
        if self.elapsed>=2. and self.slow>=1.5 and self.level>0:
            self.level-=1;self.elapsed=self.slow=self.fast=0.
        elif self.elapsed>=6. and self.fast>=5. and self.level<ceiling:
            self.level+=1;self.elapsed=self.slow=self.fast=0.
        return self.level
