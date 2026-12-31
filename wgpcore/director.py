"""Deterministic broadcast decisions, independent of simulation state."""
import math
from .tunnel import inside, START, END

def interesting_target(cars, previous=None):
    active=[c for c in cars if not getattr(c,'finished',False) and not getattr(c,'crashed_out',False)]
    if not active: return previous if previous in cars else (cars[0] if cars else None)
    def score(c):
        rivals=[math.hypot(c.x-a.x,c.z-a.z) for a in active if a is not c]
        gap=min(rivals,default=100.)
        pit=getattr(getattr(c,'strategy',None),'service_remaining',0.)>0
        impact=getattr(c,'impact_flash',0.)>0
        return (100 if impact else 0)+(35 if pit else 0)+max(0.,24-gap)*2+abs(c.speed)*.04+(1 if c is previous else 0)
    return max(active,key=score)

def camera_anchor(track,dist,style):
    # 0 conventional trackside, 1 elevated wide, 2 low kerbside
    spacing,lead,offset,height,side=((100.,55.,5.,4.8,1),(145.,78.,12.,14.,-1),(70.,40.,3.5,1.65,1))[style%3]
    anchor=(math.floor(dist/spacing)*spacing+lead)%track.total_length
    if inside(track,dist):
        anchor=max(START+5.,min(END-5.,dist+26.)); offset=-1.4; height=min(height,4.5)
    _,pos,nrm,_,y,_,_=track.sample_at_distance(anchor)
    x,z=pos+nrm*side*(track.width/2+offset)
    return float(x),float(y+height),float(z)
