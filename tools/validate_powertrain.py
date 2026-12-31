"""Adriatic main-straight experiment: real 120 Hz simulation and steering harness."""
import argparse,math,json,tempfile
from pathlib import Path
from validate_pitlane import setup,place,w
from wgpcore import physics as p

def drive(path,boost=False,weather='CLASSIC',callback=None):
    g=setup(path,6,weather=weather);t=g.track;place(g,-300.,0.);c=g.car
    c.speed=200/3.6;c.gear=p.automatic_gear(c.speed);c.assist_auto_gear=True;c.assist_auto_aero=True;c.assist_brake=False;c.assist_tc_abs=True;c.crash_mode_enabled=True;c.pedal_throttle=1.
    start=g.dist_along;max_lat=0.;samples=[];gears=set()
    for k in range(120*30):
        d=(g.dist_along-start)%t.total_length
        if d>=600.:break
        _,pos,_,_,_,_,_=t.sample_at_distance(g.dist_along+max(20.,c.speed*.7))
        heading=math.atan2(pos[0]-c.x,pos[1]-c.z);err=(heading-c.heading+math.pi)%(2*math.pi)-math.pi
        steer=p.clamp(err*2.,-1.,1.)
        g._simulate_step(1/120,1.,0.,steer,True,False,boost,False,False,'PRACTICE',3)
        max_lat=max(max_lat,abs(g.lat_offset));gears.add(c.gear)
        if k%60==0:samples.append([round(d,2),round(c.speed*3.6,2),c.gear,round(c.ers_battery,2)])
    r=dict(circuit='ADRIATIC',weather=weather,boost=boost,start_s=-300.,initial_kmh=200.,distance_m=round((g.dist_along-start)%t.total_length,3),final_kmh=round(c.speed*3.6,2),gear=c.gear,gears=sorted(gears),seconds=round(k/120,3),damage=c.damage_pct,max_lat_m=round(max_lat,4),samples=samples)
    if callback:callback(g,r)
    return r

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,default=Path('powertrain-local.json'));a=parser.parse_args()
    with tempfile.TemporaryDirectory() as d:
        path=Path(d)/'profile.json';cases=[drive(path,boost,mode) for mode in ('CLASSIC','DRY') for boost in (False,True)]
    for r in cases:
        assert 600<=r['distance_m']<602 and r['damage']==0 and r['max_lat_m']<1. and r['gear']>=7 and r['final_kmh']>280.,r
    result={'release':w.VERSION,'method':'Start at -300 m on main straight with 200 km/h, full gas, automatic gears/aero, F3 off. Numerically steer along actual circuit, no teleport after placement, no SDL. Stop at +300 m, not a lap or a recommended braking point.','cases':cases};a.output.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
