"""Spline-constrained tactical AI: local traffic prediction and passing intent."""
import math
from .physics import clamp
STYLES=('BALANCED','AGGRESSIVE','DEFENSIVE','CONSISTENT')
def traffic_plan(distance,lateral,speed,desired,target_speed,width,length,traffic,corner,style,committed=None):
    limit=width*.40; horizon=clamp(18.+speed*.8,25.,95.)
    obs=sorted((((d-distance+length/2)%length-length/2,l,v) for d,l,v in traffic),key=lambda x:abs(x[0]))
    nearby=[(d,l,v) for d,l,v in obs if -22.<d<horizon]
    lead=next(((d,l,v) for d,l,v in nearby if 0.<d and abs(l-lateral)<2.55),None)
    side=[(d,l,v) for d,l,v in nearby if abs(d)<7.5]
    def free(lane):
        return all(abs(l-lane)>=2.75 or not (-max(9.,(v-speed)*.9+8.)<d<max(12.,(speed-v)*.9+8.)) for d,l,v in nearby)
    lane=clamp(desired,-limit,limit); state='LINE'
    if committed is not None and free(committed) and not corner: lane=committed; state='PASS'
    elif lead and not corner and lead[0]>7. and target_speed>lead[2]+1.5:
        for candidate in sorted([-limit*.82,limit*.82],key=lambda l:(abs(l-lead[1])<3.,abs(l-lateral))):
            if abs(candidate-lead[1])>=3. and free(candidate): lane=candidate; state='PASS'; break
    if side and any(abs(l-lane)<2.75 for _,l,_ in side): lane=clamp(lateral,-limit,limit); state='HOLD'
    elif state=='LINE' and not free(lane): lane=clamp(lateral,-limit,limit); state='HOLD'
    if lead:
        d,l,v=lead; headway={'AGGRESSIVE':.27,'DEFENSIVE':.44,'CONSISTENT':.47}.get(style,.36)
        gap=max(0.,d-6.5-speed*headway); safe=math.sqrt(max(0.,v*v+22.*gap))
        if d<6.5: safe=min(safe,max(0.,v-2.))
        target_speed=min(target_speed,safe)
        if state!='PASS': state='FOLLOW'
    return lane,max(0.,target_speed),state
