"""RC8 circuit safety envelopes, shared by rendering and collision.
All dimensions in metres; fictional circuits, not FIA homologation designs.
"""
from dataclasses import dataclass
import math
import numpy as np
from .environment import Obstacle
from .pitlane import ENTRY, EXIT
from .tunnel import START, END

REVISION=1
# Profile: asphalt beyond kerb, gravel beyond asphalt, nominal barrier offset.
PROFILES={'VELOCE':(3.5,7.,23.),'ARDENNES':(3.,6.,22.),'PACIFICA':(5.,6.,24.),
          'HIGHLANDS':(4.,7.,24.),'ADRIATIC':(6.,8.,27.),'HARBOR':(0.,0.,9.8),'VEGAS':(0.,0.,9.8)}
ASPHALT=(92,98,105); GRAVEL=(164,145,112); BARRIER=(137,153,165)
CACHE={}

def excluded(t,s,side):
    signed=(s+t.total_length/2)%t.total_length-t.total_length/2
    # Leave the entire pit complex and its garage frontage unobstructed.
    return (side<0 and ENTRY-15<=signed<=EXIT+15) or (t.circuit_def['id']=='ADRIATIC' and START-15<=s<=END+15)

def clearance(t,p):
    rel=p-t.points; v=t.segment_vectors
    u=np.clip(np.sum(rel*v,axis=1)/(t.segment_lengths**2),0.,1.)
    return float(np.min(np.linalg.norm(rel-v*u[:,None],axis=1)))

def vertex(t,i,lat,up=0.):
    p=t.points[i]+t.normals[i]*lat*math.cos(float(t.bank_angles[i]))
    return (float(p[0]),float(t.surface_height_at(i,lat)+up),float(p[1]))

@dataclass
class SafetyLayout:
    asphalt:np.ndarray
    gravel:np.ndarray
    walls:dict
    obstacles:tuple
    bands:dict
    low_walls:dict
    def surface(self,idx,lat):
        side=0 if lat<0 else 1; v=abs(lat)
        if v<=self.asphalt[idx,side]: return 'asphalt_runoff'
        if v<=self.gravel[idx,side]: return 'gravel'
        return 'runoff'

def build(t):
    cid=t.circuit_def['id']; n=len(t.points); half=t.width/2; edge=half+1.1
    if cid in CACHE:return CACHE[cid]
    a,g,w=PROFILES[cid]; asphalt=np.full((n,2),edge); gravel=asphalt.copy(); walls={}; obstacles=[]
    if t.has_street_fences:
        result=SafetyLayout(asphalt,gravel,walls,(),{}, {}); CACHE[cid]=result; return result
    bounds=np.zeros((n,2))
    # Fit the barrier to local inside radius and global road clearance. No barrier
    # is placed if the whole chord cannot be kept clear of the racing surface.
    for i in range(n):
        for col,side in enumerate((-1,1)):
            s=float(t.cum_dist[i])
            if excluded(t,s,side):continue
            k=float(t.curvatures[i]); limit=w
            if k*side<0 and abs(k)>1e-4:limit=min(limit,max(11.8,.78/abs(k)))
            for off in np.linspace(limit,11.8,5):
                p=np.array(vertex(t,i,side*off))[[0,2]]
                if clearance(t,p)>=11.3:
                    bounds[i,col]=off; break
    # Restrict sharp transitions. Avoid long chords across tightly curved tarmac.
    for _ in range(2):
        for col in range(2):
            b=bounds[:,col]; valid=b>0
            for i in np.where(valid)[0]:
                neighbors=[b[j] for j in ((i-1)%n,(i+1)%n) if b[j]>0]
                if neighbors:b[i]=min(b[i],min(neighbors)+3.)
    for i in range(n):
        j=(i+1)%n
        for col,side in enumerate((-1,1)):
            if not bounds[i,col] or not bounds[j,col]:continue
            p=vertex(t,i,side*bounds[i,col]); q=vertex(t,j,side*bounds[j,col]); p2=np.array([p[0],p[2]]);q2=np.array([q[0],q[2]])
            if min(clearance(t,p2*(1-u)+q2*u) for u in (0,.25,.5,.75,1))<11.1:continue
            dx,dz=q[0]-p[0],q[2]-p[2]; length=math.hypot(dx,dz)
            if length<.2:continue
            walls[(i,col)]=(p,q)
            obstacles.append(Obstacle('circuit barrier',(p[0]+q[0])/2,(p[2]+q[2])/2,(p[1]+q[1])/2,math.atan2(dx,dz),.17,length/2+.035))
    for i in range(n):
        for col in range(2):
            if bounds[i,col]>0 and ((i,col) in walls or ((i-1)%n,col) in walls):
                outer=max(edge,bounds[i,col]-.5); asphalt[i,col]=min(edge+a,outer); gravel[i,col]=min(asphalt[i,col]+g,outer)
    asphalt.flags.writeable=False; gravel.flags.writeable=False
    # Cache the exact render ribbons; no numpy coordinate work in the frame loop.
    bands={}
    for i in range(n):
        j=(i+1)%n
        for col,side in enumerate((-1,1)):
            ai,aj=asphalt[i,col],asphalt[j,col]; gi,gj=gravel[i,col],gravel[j,col]
            if max(ai,aj)<=edge+.05:continue
            inner_i=vertex(t,i,side*ai,-.035);inner_j=vertex(t,j,side*aj,-.035)
            apron=(vertex(t,i,side*half),inner_i,inner_j,vertex(t,j,side*half))
            gravel_band=(inner_i,vertex(t,i,side*gi,-.055),vertex(t,j,side*gj,-.055),inner_j) if max(gi-ai,gj-aj)>.1 else None
            bands[i,col]=(apron,gravel_band)
    # Combine nearly straight contiguous wall pieces for LOW drawing only.
    # Exact short physical OBBs remain active at every quality setting.
    low={}
    for col in range(2):
        i=0
        while i<n:
            pair=walls.get((i,col))
            if pair is None:i+=1;continue
            a,b=pair;last=i
            for k in range(i+1,min(n,i+3)):
                q=walls.get((k,col))
                if not q:break
                candidate=q[1];dx=candidate[0]-a[0];dz=candidate[2]-a[2];length=math.hypot(dx,dz)
                if length<.1:break
                if any(abs((walls[m,col][1][0]-a[0])*dz-(walls[m,col][1][2]-a[2])*dx)/length>.18 for m in range(i,k)):break
                if abs(b[1]-(a[1]+(candidate[1]-a[1])*(math.hypot(b[0]-a[0],b[2]-a[2])/length)))>.15:break
                b=candidate;last=k
            low[i,col]=(a,b);i=last+1
    result=SafetyLayout(asphalt,gravel,walls,tuple(obstacles),bands,low);CACHE[cid]=result;return result

def keyboard_gain(speed,position):
    """Progressive digital steering only; analog calibration is untouched."""
    blend=max(0.,min(1.,(abs(speed)-30.)/55.))
    return (2.1+1.5*abs(position))*(1.-.38*blend)

def ai_target(nominal,ceiling,skill,straight):
    """Blend corner difficulty with straight-line pace; no hidden power multiplier."""
    s=max(0.,min(1.,straight)); corner=max(.65,min(1.10,skill))
    ratio=corner+(1.-corner)*.78*s+.10*s
    return min(ceiling*(min(1.08,corner)+(1.-min(1.08,corner))*.65*s),nominal*ratio)

def ai_profile(track,skill):
    """Per-driver target speed, forward and backward bounded by corner entry speed.
    A modestly conservative braking pass leaves room for response lag.
    """
    from . import physics as p
    raw=np.array([97.2 if abs(k)<.0025 else p.corner_speed(-float(k),float(b))*1.025 for k,b in zip(track.curvatures,track.bank_angles)])
    v=np.array([min(raw[i],ai_target(float(track.ideal_rec_mps[i]),float(track.ai_brake_mps[i]),skill,float(track.ai_straight_weight[i]))) for i in range(len(raw))])
    for _ in range(2):
        for i in range(len(v)-1,-1,-1):
            v[i]=min(v[i],math.sqrt(v[(i+1)%len(v)]**2+2*8.*track.segment_lengths[i]))
    return v


def brake_warning(speed,target,distance):
    """Advisory 9 m/s² braking distance plus 0.35 s reaction margin; no controls changed."""
    v=max(0.,speed)
    return v>target+2. and distance<=max(0.,(v*v-target*target)/18.)+.35*v
