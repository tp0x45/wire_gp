"""Static physical footprints shared with visual props; no renderer dependency."""
from dataclasses import dataclass
import math
from .tunnel import START, END
CELL=24.
CAR_HALF=(.96,2.68)
SOLID_KINDS=frozenset(('tree','pine','cypress','garage','grandstand','tower','villa','pavilion','hotel','stonewall','lighthouse','lamp','marker'))
@dataclass(frozen=True)
class Obstacle:
    kind: str
    x: float
    z: float
    y: float
    heading: float
    half_width: float
    half_length: float
    @property
    def radius(self): return math.hypot(self.half_width,self.half_length)

def footprint(p):
    if p.kind not in SOLID_KINDS: return None
    w,d=p.width/2,p.depth/2
    if p.kind in ('tree','pine','cypress'): w,d=w*.12,d*.12
    elif p.kind=='lamp': w=d=.14
    elif p.kind=='marker': w,d=w*.65,d*.65
    # Other structures use conservative full foundation bounds.
    return Obstacle(p.kind,p.x,p.z,p.y,p.heading,w,d)

def contact(x,z,h,o):
    """SAT, minimum translation normal from static obstacle toward car."""
    a=((math.cos(h),-math.sin(h)),(math.sin(h),math.cos(h)))
    b=((math.cos(o.heading),-math.sin(o.heading)),(math.sin(o.heading),math.cos(o.heading)))
    dx,dz=x-o.x,z-o.z; best=None
    for nx,nz in a+b:
        ra=sum(k*abs(nx*u+nz*v) for k,(u,v) in zip(CAR_HALF,a))
        rb=sum(k*abs(nx*u+nz*v) for k,(u,v) in zip((o.half_width,o.half_length),b))
        q=dx*nx+dz*nz; pen=ra+rb-abs(q)
        if pen<=0:return None
        if best is None or pen<best[2]:
            s=1. if q>=0 else -1.;best=(nx*s,nz*s,pen)
    return best

class StaticIndex:
    def __init__(self,obstacles):
        self.obstacles=tuple(obstacles); self.cells={}
        for i,o in enumerate(self.obstacles):
            r=o.radius+math.hypot(*CAR_HALF)
            for ix in range(math.floor((o.x-r)/CELL),math.floor((o.x+r)/CELL)+1):
                for iz in range(math.floor((o.z-r)/CELL),math.floor((o.z+r)/CELL)+1):self.cells.setdefault((ix,iz),[]).append(i)
    def contacts(self,x,z,y,h):
        for i in self.cells.get((math.floor(x/CELL),math.floor(z/CELL)),()):
            o=self.obstacles[i]
            if abs(y-o.y)>4. or (x-o.x)**2+(z-o.z)**2>(o.radius+2.85)**2:continue
            c=contact(x,z,h,o)
            if c:yield o,c

def tunnel_obstacles(track):
    """Thin oriented strips along the rendered side walls, open portals."""
    if track.circuit_def['id']!='ADRIATIC':return
    half=track.width/2+2.5
    for s in range(int(START),int(END),5):
        _,a,na,_,ya,*_=track.sample_at_distance(s)
        _,b,nb,_,yb,*_=track.sample_at_distance(min(s+5,END))
        for side in (-1,1):
            ax,az=a+na*half*side; bx,bz=b+nb*half*side
            dx,dz=bx-ax,bz-az
            yield Obstacle('tunnel wall',float((ax+bx)/2),float((az+bz)/2),(ya+yb)/2,math.atan2(dx,dz),.16,math.hypot(dx,dz)/2+.04)

def build_index(props,track=None):
    obs=[o for p in props if (o:=footprint(p)) is not None]
    if track is not None:obs.extend(tunnel_obstacles(track))
    return StaticIndex(obs)

def resolve_velocity(speed,lat_vel,heading,nx,nz):
    f=(math.sin(heading),math.cos(heading)); r=(f[1],-f[0])
    vx=speed*f[0]+lat_vel*r[0]; vz=speed*f[1]+lat_vel*r[1]
    closing=max(0.,-(vx*nx+vz*nz))
    if closing:
        vx+=1.15*closing*nx;vz+=1.15*closing*nz
        vx*=.88;vz*=.88
    return vx*f[0]+vz*f[1],vx*r[0]+vz*r[1],closing
