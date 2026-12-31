"""Controlled flat-road experiment using the actual FormulaCar.update (no SDL)."""
import argparse,json,math,sys
from pathlib import Path
from types import SimpleNamespace
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import wire_gp as w
DT=1/120

def run(aero,assist,boost,seconds=45):
    track=SimpleNamespace(width=16.5,wetness=0.,pit=None,ideal_rec_mps=[72.2222 if assist else 88.],is_in_aero_zone=lambda d:aero)
    car=w.FormulaCar((0.,0.),0.);car.assist_brake=assist
    hits={str(k):None for k in (100,200,260,300)};peak=0.;samples=[];gears=set();shifts=[];last=car.gear
    for i in range(round(seconds/DT)):
        car.update(DT,1.,0.,0.,False,False,boost,False,False,track,0,0.,car.z)
        v=car.speed*3.6;peak=max(peak,v);gears.add(car.gear)
        if car.gear!=last: shifts.append([last,car.gear,round(v,2)]);last=car.gear
        for k in hits:
            if hits[k] is None and v>=int(k):hits[k]=round((i+1)*DT,3)
        if (i+1)%120==0:samples.append([round((i+1)*DT,2),round(v,2),car.gear,round(car.ers_battery,1)])
    return dict(aero=aero,brake_assist=assist,boost_held=boost,threshold_seconds=hits,peak_kmh=round(peak,2),final_kmh=round(car.speed*3.6,2),distance_m=round(car.z,2),samples=samples,gears=sorted(gears),shifts=shifts)

def straight(initial_kmh,boost,meters=400.):
    track=SimpleNamespace(width=16.5,wetness=0.,pit=None,ideal_rec_mps=[88.],is_in_aero_zone=lambda d:True)
    c=w.FormulaCar((0.,0.),0.);c.assist_brake=False;c.speed=initial_kmh/3.6;c.gear=w.phys.automatic_gear(c.speed);c.pedal_throttle=1.
    for i in range(120*60):
        c.update(DT,1.,0.,0.,False,False,boost,False,False,track,0,0.,c.z)
        if c.z>=meters:break
    return dict(initial_kmh=initial_kmh,boost=boost,distance_m=round(c.z,2),final_kmh=round(c.speed*3.6,2),gear=c.gear,seconds=round((i+1)*DT,3))

def brake():
    track=SimpleNamespace(width=16.5,wetness=0.,pit=None,ideal_rec_mps=[88.],is_in_aero_zone=lambda d:False)
    c=w.FormulaCar((0.,0.),0.);c.assist_brake=False;c.speed=300/3.6;c.gear=8
    for i in range(1200):
        c.update(DT,0.,1.,0.,False,False,False,False,False,track,0,0.,c.z)
        if c.speed<=.35:return dict(seconds=round((i+1)*DT,3),distance_m=round(c.z,2),threshold_kmh=1.26)
    raise RuntimeError('Brake test did not stop')

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=Path,default=Path('physics-calibration.json'));a=p.parse_args()
    data=dict(release=w.VERSION,method='Flat infinite synthetic road, keyboard input, Classic, no opponents, no damage, 120 Hz; brake assist scenario target 260 km/h (synthetic), boost held from rest; not real circuit lap times',cases=[run(False,False,False),run(True,False,False),run(True,False,True),run(True,True,False)],braking_from_300=brake(),straight_400m=[straight(v,b) for v in (160,200) for b in (False,True)])
    a.output.write_text(json.dumps(data,indent=2)+'\n');print([(c['aero'],c['brake_assist'],c['boost_held'],c['threshold_seconds'],c['peak_kmh'],c['final_kmh']) for c in data['cases']]);print(data['braking_from_300'])
if __name__=='__main__':main()
