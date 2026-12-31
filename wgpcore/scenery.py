"""Deterministic decorative world meshes. No gameplay state or SDL dependency."""
from dataclasses import dataclass
import math
import random
import numpy as np

# sky top, sky horizon, terrain, distant silhouette, road
PALETTES = {
    'VELOCE': ((49,108,177),(156,194,219),(65,110,53),(78,112,132),(77,79,84)),
    'ARDENNES': ((48,89,139),(167,193,205),(40,78,44),(51,83,87),(65,70,75)),
    'PACIFICA': ((65,117,177),(188,211,221),(77,116,67),(91,119,143),(75,78,82)),
    'HARBOR': ((46,113,179),(170,208,228),(92,104,112),(89,113,140),(76,78,83)),
    'HIGHLANDS': ((66,119,181),(180,207,218),(83,125,54),(81,112,111),(72,75,80)),
    'ADRIATIC': ((44,121,183),(175,216,232),(123,132,91),(103,133,148),(75,79,82)),
    'VEGAS': ((8,9,30),(51,33,70),(29,28,40),(27,22,54),(57,59,72)),
}

@dataclass(frozen=True)
class Prop:
    kind: str
    x: float
    y: float
    z: float
    heading: float
    width: float
    depth: float
    height: float
    color: tuple
    accent: tuple

    @property
    def radius(self):
        return math.hypot(self.width,self.depth)/2


def mix(a,b,t):
    t=max(0.,min(1.,t))
    return tuple(round(x+(y-x)*t) for x,y in zip(a,b))


def road_clearance(track,x,z):
    p=np.array([x,z]); rel=p-track.points
    v=track.segment_vectors
    f=np.clip(np.sum(rel*v,axis=1)/track.segment_lengths**2,0.,1.)
    return float(np.min(np.linalg.norm(rel-v*f[:,None],axis=1)))


def build_scenery(track):
    """Conservative circle footprint test against every road segment and other props."""
    cid=track.circuit_def['id']; rng=random.Random('wire-gp-160-'+cid); props=[]
    def place(kind,s,side,offset,w,d,h,col,accent):
        _,pos,nrm,yaw,y,_,bank=track.sample_at_distance(s)
        x,z=pos+nrm*side*offset
        r=math.hypot(w,d)/2
        if getattr(track,'circuit_revision',0) and cid not in ('HARBOR','VEGAS') and kind not in ('garage','grandstand','marker'):
            clearance=29. if cid=='ADRIATIC' else 25.
            offset=max(offset,clearance+r+2.)
            if cid=='ADRIATIC' and kind in ('villa','stonewall','promenade'):offset=max(offset,52.+r)
            x,z=pos+nrm*side*offset
            if road_clearance(track,x,z)<clearance+r:return False
        if getattr(track,'circuit_revision',0) and kind=='marker' and cid not in ('HARBOR','VEGAS'):return False
        if road_clearance(track,x,z)<track.width/2+2.2+r: return False
        if any(math.hypot(x-q.x,z-q.z)<r+q.radius+0.7 for q in props): return False
        # Foundations follow adjacent track elevation, not extrapolated road banking.
        props.append(Prop(kind,float(x),float(y)-.25,float(z),yaw,w,d,h,col,accent)); return True
    # Grid infrastructure. Decorative garage frontage; not a driveable pit lane.
    for s in range(-214,220,32):
        place('grandstand',s,1,(39 if cid=='ADRIATIC' else 34) if getattr(track,'circuit_revision',0) and cid not in ('HARBOR','VEGAS') else 30,13,25,10,(112,126,139),(204,75,55))
        place('garage',s,-1,29,14,25,7,(156,160,164),(48,109,155))
    place('tower',250,-1,39,12,13,21,(153,158,168),(70,183,210))
    for s in range(12,int(track.total_length),28):
        for side in (-1,1):
            if cid in ('HARBOR','VEGAS'):
                place('lamp',s,side,14,2.4,2.4,7.5,(105,113,135),(255,218,141))
            elif (s//28)%2==0:
                place('marker',s,side,13,1.2,1.2,1.5,(195,205,215),(233,85,48))
    for s in range(240,int(track.total_length),30 if cid in ('ARDENNES','VELOCE') else 48):
        for side in (-1,1):
            if cid=='ARDENNES':
                place('pine',s,side,rng.uniform(19,32),7,7,rng.uniform(10,19),(40,103,64),(105,83,57))
                place('pine',s+11,side,rng.uniform(39,57),9,9,rng.uniform(15,24),(36,82,58),(105,83,57))
            elif cid=='VELOCE':
                place('tree',s,side,rng.uniform(22,36),8,8,rng.uniform(7,13),(70,124,53),(118,85,57))
            elif cid=='PACIFICA':
                if (s//48)%5==0:
                    place('pavilion',s,side,37,17,22,9,(183,168,143),(142,59,51))
                else: place('tree',s,side,25,8,8,10,(119,154,91),(108,76,57))
            elif cid=='HIGHLANDS':
                if (s//48)%3==0:
                    place('tower',s,side,48,15,17,rng.uniform(15,33),(166,162,151),(74,133,155))
                else: place('tree',s,side,24,9,9,11,(80,138,61),(120,86,56))
            elif cid=='ADRIATIC':
                if (s//48)%3==0: place('villa',s,side,32,15,18,11,(222,211,184),(170,71,48))
                elif (s//48)%3==1: place('pine',s,side,22,7,7,12,(57,108,65),(117,92,64))
                else: place('cypress',s,side,24,5,5,15,(42,91,66),(104,80,54))
            elif cid=='HARBOR':
                place('hotel',s,side,rng.uniform(27,37),15,20,rng.uniform(13,29),(211,191,160),(73,133,154))
            else:
                place('hotel',s,side,rng.uniform(31,43),19,24,rng.uniform(19,42),(61,56,88),rng.choice([(235,65,170),(60,210,243),(250,177,67)]))
    if getattr(track,'circuit_revision',0):
        for s in range(430,int(track.total_length)-320,520):
            place('grandstand',s,1,45 if cid=='ADRIATIC' else 37,12,26,8,(112,126,139),(204,75,55))
    if cid=='ADRIATIC':
        for s in range(300,int(track.total_length),160):
            place('marina',s,1,75,34,45,6,(30,129,171),(245,235,215))
        for s in (450,1350,2300): place('tower',s,-1,57,14,14,24,(184,177,151),(110,90,70))
        for s in range(90,int(track.total_length),95):
            place('stonewall',s,-1,22,3.6,13,2.8,(181,169,147),(118,111,99))
    if cid=='ADRIATIC':
        for s in range(320,int(track.total_length),70):
            place('promenade',s,1,31,6,19,1.8,(199,180,146),(223,213,190))
            if s%3==0: place('lighthouse',s,1,58,8,8,16,(230,223,197),(179,68,50))
        for s in range(390,int(track.total_length),125):
            place('seawater',s,1,105,35,43,.12,(35,119,158),(80,167,186))
    if cid=='HARBOR':
        for s in (420,900,1450,2000,2450):
            for side in (1,-1):
                if place('marina',s,side,77,34,44,6,(42,105,135),(230,230,221)): break
    if cid=='PACIFICA':
        for s in (400,800,1200,1600):
            if place('wheel',s,1,70,12,38,38,(179,184,195),(245,95,85)): break
    return tuple(props)


def mesh(prop, detail=True):
    """Return world-space (vertices, color) faces. No runtime allocations of props."""
    w,d,h=prop.width/2,prop.depth/2,prop.height; c=prop.color; a=prop.accent
    faces=[]
    def face(points,col): faces.append((tuple(points),col))
    def box(x0,x1,z0,z1,y0,y1,col):
        p=[(x0,y0,z0),(x1,y0,z0),(x1,y0,z1),(x0,y0,z1),(x0,y1,z0),(x1,y1,z0),(x1,y1,z1),(x0,y1,z1)]
        for inds,f in [((0,1,5,4),.8),((1,2,6,5),.61),((2,3,7,6),.88),((3,0,4,7),.7),((4,5,6,7),1.)]:
            face([p[i] for i in inds],mix((0,0,0),col,f))
    def pyramid(y0,y1,scale,col):
        ring=[(-w*scale,y0,-d*scale),(w*scale,y0,-d*scale),(w*scale,y0,d*scale),(-w*scale,y0,d*scale)]
        for i in range(4): face([ring[i],ring[(i+1)%4],(0,y1,0)],mix((0,0,0),col,.67+.1*i))
    k=prop.kind
    if k in ('tree','pine','cypress'):
        box(-w*.12,w*.12,-d*.12,d*.12,0,h*.45,a)
        pyramid(h*.26,h*.89,1,c)
        if detail or k in ('pine','cypress'): pyramid(h*.5,h,.69,c)
    elif k=='grandstand':
        for i in range(3 if detail else 1):
            n=3 if detail else 1
            box(-w+2*w*i/n,w,-d,d,0,h*(.22+.49*(i+1)/n),mix(c,a,.27 if i%2 else .05))
        box(-w,w,-d,d,h*.9,h,a)
        for z in (-d*.88,d*.88): box(-w*.85,-w*.72,z-.2,z+.2,0,h*.9,c)
    elif k=='seawater':
        face([(-w,.08,-d),(w,.08,-d),(w,.08,d),(-w,.08,d)],c)
        if detail:
            for i in range(5):
                z=-d+(i+.5)*2*d/5; face([(-w*.8,.09,z),(w*.8,.09,z),(w*.7,.09,z+.3),(-w*.8,.09,z+.3)],a)
    elif k=='promenade':
        box(-w,w,-d,d,0,.35,c)
        for z in (-d*.75,0,d*.75): box(w*.72,w*.96,z-.25,z+.25,.35,h,a)
        box(w*.72,w*.96,-d,d,h-.16,h,a)
    elif k=='lighthouse':
        for i in range(4): box(-w*.6,w*.6,-d*.6,d*.6,i*h*.2,(i+1)*h*.2,c if i%2==0 else a)
        box(-w,w,-d,d,h*.8,h*.93,(244,221,150)); pyramid(h*.93,h,1.,a)
    elif k=='stonewall':
        box(-w,w,-d,d,0,h*.88,c)
        box(-w,w,-d,d,h*.88,h,a)
        if detail:
            for i in range(3):
                z=-d+(i+.5)*2*d/3
                face([(-w-.015,.15,z-.06),(-w-.015,.15,z+.06),(-w-.015,h*.88,z+.06),(-w-.015,h*.88,z-.06)],a)
    elif k=='lamp':
        box(-.14,.14,-.14,.14,0,h*.92,c)
        box(-w*.85,w*.85,-.35,.35,h*.9,h,a)
    elif k=='marker':
        box(-w*.6,w*.6,-d*.6,d*.6,0,h,c); box(-w*.65,w*.65,-d*.65,d*.65,h*.68,h*.94,a)
    elif k=='marina':
        # A decorative water basin, piers and low-poly boats (not a physical route).
        box(-w,w,-d,d,0,.12,c)
        box(-w,-w*.78,-d,d,.12,.45,(147,143,130))
        for z in (-d*.55,d*.18):
            box(-w*.58,-w*.42,z-d*.22,z+d*.22,.12,.42,(147,143,130))
            for x in (-w*.24,w*.4):
                zz=z+d*.05
                face([(x-2,.2,zz-4),(x+2,.2,zz-4),(x+1,.2,zz+3),(x,.2,zz+5),(x-1,.2,zz+3)],a)
                box(x-1.4,x+1.4,zz-3,zz+1,.25,1.6,a)
                if detail: face([(x,1.5,zz),(x,h,zz),(x,1.5,zz-3)],(245,239,211))
    elif k=='wheel':
        # Polygonal Ferris wheel in the vertical longitudinal plane.
        box(-w*.2,w*.2,-d*.32,-d*.22,0,h*.5,c); box(-w*.2,w*.2,d*.22,d*.32,0,h*.5,c)
        n=16 if detail else 10
        for i in range(n):
            t=2*math.pi*i/n; u=2*math.pi*(i+1)/n
            def p(t,r): return (0,h*.52+math.sin(t)*r,math.cos(t)*r)
            r=min(d*.9,h*.45)
            face([p(t,r),p(u,r),p(u,r*.94),p(t,r*.94)],a)
            if detail:
                face([(0,h*.52,0),p(t,r),p(t+.025,r)],c)
    else:
        box(-w,w,-d,d,0,h*.78 if k=='villa' else h*.88 if k=='pavilion' else h,c)
        if k=='villa': pyramid(h*.78,h,1.,a)
        elif k=='pavilion': pyramid(h*.83,h,1.,a)
        elif detail:
            # Facade bands on all four sides; small offset avoids coplanar faces.
            rows=3 if k in ('hotel','tower') else 1
            for i in range(rows):
                y=h*(.22+i*.23); hh=h*.075 if rows>1 else h*.27
                face([(-w-.025,y,-d*.78),(-w-.025,y,d*.78),(-w-.025,y+hh,d*.78),(-w-.025,y+hh,-d*.78)],a)
                face([(w+.025,y,d*.78),(w+.025,y,-d*.78),(w+.025,y+hh,-d*.78),(w+.025,y+hh,d*.78)],a)
                face([(-w*.78,y,d+.025),(w*.78,y,d+.025),(w*.78,y+hh,d+.025),(-w*.78,y+hh,d+.025)],a)
                face([(w*.78,y,-d-.025),(-w*.78,y,-d-.025),(-w*.78,y+hh,-d-.025),(w*.78,y+hh,-d-.025)],a)
        if k=='hotel': box(-w*.83,w*.83,-d*.83,d*.83,h,h+.35,a)
    co,si=math.cos(prop.heading),math.sin(prop.heading)
    return tuple((tuple((prop.x+x*co+z*si,prop.y+y,prop.z-x*si+z*co) for x,y,z in pts),col) for pts,col in faces)
