"""RC6 alternate route. Signed main-track metres, negative offsets are left.
The straight is shared for timing, never for the separated service surface.
"""
import math
from dataclasses import dataclass
from .environment import Obstacle
from .scenery import Prop

REVISION=1
ENTRY=-220.; SPLIT=-130.; MERGE=145.; EXIT=245.
CENTER=-15.; HALF=4.; FAST=-13.2; SERVICE=-17.2
BOXES=tuple(float(-105+25*i) for i in range(10))
LIMIT=80/3.6
WALL=-9.6

def smooth(t):
    t=max(0.,min(1.,t)); return t*t*(3-2*t)

@dataclass
class PitLane:
    length:float
    def signed(self,d): return (d+self.length/2)%self.length-self.length/2
    def remaining(self,d,box): return self.signed(box)-self.signed(d)
    def active(self,d): return ENTRY<=self.signed(d)<=EXIT
    def center(self,d):
        s=self.signed(d)
        if s<SPLIT: return -5.5+(CENTER+5.5)*smooth((s-ENTRY)/(SPLIT-ENTRY))
        if s>MERGE: return CENTER+(-5.5-CENTER)*smooth((s-MERGE)/(EXIT-MERGE))
        return CENTER
    def contains(self,d,lat):
        return self.active(d) and abs(lat-self.center(d))<=HALF+.15 and lat<-8.25
    def in_box(self,d,lat,box): return self.contains(d,lat) and abs(self.signed(d)-self.signed(box))<=4 and abs(lat-SERVICE)<=1.1
    def fast_lat(self,d):
        s=self.signed(d)
        if SPLIT<=s<=MERGE: return FAST
        # Smoothly join the main route, keeping within the physical ribbon.
        return self.center(d)+1.8*smooth((s-ENTRY)/30)*smooth((EXIT-s)/30)
    def street_left(self,d):
        return min(-9.1,self.center(d)-HALF-.15) if self.active(d) else -9.1
    def clamp_ai(self,d,lat,pitting,width):
        if pitting and self.active(d):
            c=self.center(d); return max(c-HALF+1.02,min(max(c+HALF-1.02,-width*.44) if not SPLIT<=self.signed(d)<=MERGE else c+HALF-1.02,lat))
        return max(-width*.44,min(width*.44,lat))
    def point(self,t,d,lat,up=0.):
        _,p,n,_,y,_,b=t.sample_at_distance(d)
        return (float(p[0]+n[0]*lat),float(y+lat*math.sin(b)+up),float(p[1]+n[1]*lat))
    def obstacles(self,t):
        # All seven certified pit complexes occupy a straight. A single OBB
        # avoids SAT end-face normals at joins between adjacent wall segments.
        p=self.point(t,SPLIT,WALL); q=self.point(t,MERGE,WALL)
        dx=q[0]-p[0]; dz=q[2]-p[2]
        yield Obstacle('pit wall',(p[0]+q[0])/2,(p[2]+q[2])/2,(p[1]+q[1])/2,math.atan2(dx,dz),.20,math.hypot(dx,dz)/2)
    def scenery(self,t,props):
        # Clearance from the actual alternate route, including garage frontage.
        samples=[self.point(t,s,self.center(s)) for s in range(int(ENTRY),int(EXIT)+1,5)]
        keep=[]
        for p in props:
            if any((p.x-x)**2+(p.z-z)**2 < (p.radius+HALF+2.5)**2 for x,_,z in samples): continue
            # Replace old grid garages with the numbered row.
            if p.kind=='garage' and any((p.x-x)**2+(p.z-z)**2 < 27**2 for x,_,z in samples): continue
            keep.append(p)
        for s in BOXES:
            x,y,z=self.point(t,s,-26.); _,_,_,h,*_=t.sample_at_distance(s)
            garage=Prop('garage',x,y-.25,z,h,10.,21.,6.,(151,159,164),(52,126,163))
            keep=[p for p in keep if math.hypot(p.x-x,p.z-z)>p.radius+garage.radius+.5 or p.kind=='garage' and math.hypot(p.x-x,p.z-z)>24]
            keep.append(garage)
        return tuple(keep)
    def mesh(self,t):
        # Precomputed 10 m ribbons, wall, and 10 amber service rectangles.
        road=[]; walls=[]; boxes=[]
        for a in range(int(ENTRY),int(EXIT),10):
            b=min(a+10,EXIT)
            quad=tuple(self.point(t,s,self.center(s)+side*HALF,.025) for s,side in ((a,-1),(a,1),(b,1),(b,-1)))
            road.append((a,b,quad))
        for a in range(int(SPLIT),int(MERGE),10):
            b=min(a+10,MERGE); p=self.point(t,a,WALL);q=self.point(t,b,WALL)
            walls.append((p,(p[0],p[1]+1.2,p[2]),(q[0],q[1]+1.2,q[2]),q))
        for s in BOXES:
            boxes.append(tuple(self.point(t,s+ds,SERVICE+dl,.08) for ds,dl in ((-4,-1.3),(-4,1.3),(4,1.3),(4,-1.3))))
        return road,walls,boxes


def target_speed(remaining,decel=3.5):
    return min(LIMIT,math.sqrt(2*decel*max(0.,remaining-1.5)))


def service_pcm(sample_rate=44100,channels=2):
    """Small deterministic pneumatic-tool chirp; cached by the SDL audio owner."""
    import numpy as np
    n=int(sample_rate*.20); t=np.arange(n,dtype=np.float64)/sample_rate
    noise=np.random.default_rng(606).uniform(-1,1,n)
    envelope=np.minimum(1.,t*80)*np.exp(-t*9.)*(.55+.45*np.sin(2*math.pi*42*t)**2)
    sig=.26*envelope*np.tanh(1.2*noise+.8*np.sin(2*math.pi*(980*t-120*t*t)))
    mono=(sig*32767).astype(np.int16)
    return np.column_stack((mono,mono)) if channels==2 else mono
