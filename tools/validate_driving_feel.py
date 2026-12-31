"""Numerical driving-control comparison, no SDL needed.
Run with --source pointing at a clean RC9 checkout to reproduce baseline.
"""
import argparse
import json
import sys
from pathlib import Path
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--source', type=Path, default=Path(__file__).resolve().parents[1])
args = parser.parse_args()
sys.path.insert(0, str(args.source.resolve()))
import wire_gp as w
from wgpcore.weekend import Strategy
track=w.Track(w.CIRCUIT_CATALOG[0]); dt=1/120

def car(v):
 c=w.FormulaCar((0,0),0); c.speed=v/3.6;c.gear=w.phys.automatic_gear(c.speed);c.assist_brake=c.assist_auto_aero=False;c.strategy=Strategy(compound='SOFT',fuel=37.1,wear=.34);return c

def step(c,gas,brake,steer):
 c.update(dt,gas,brake,steer,False,False,False,False,False,track,0,0.,0.,True)

results={'release':w.VERSION,'transitions':{},'steering':{}}
for v in [128,200]:
 c=car(v);c.pedal_brake=1.;speeds=[v];recovery=None
 for i in range(120):
  step(c,1,0,0);speeds.append(c.speed*3.6)
  if recovery is None and speeds[-1]>=v and min(speeds)<v:recovery=(i+1)*dt
 results['transitions'][v]={'min_kmh':round(min(speeds),3),'v_200ms':round(speeds[24],3),'v_1s':round(speeds[-1],3),'recovery_s':recovery}
for v in [80,100,128,160,200,300]:
 c=car(v); first=None; pos100=None;curve100=None
 for i in range(120):
  c.speed=v/3.6;step(c,0,0,1)
  if i==11:pos100=c.steer_pos;curve100=c.steer_angle
  if first is None and c.steer_pos>=.99999:first=(i+1)*dt
 for i in range(30):
  c.speed=v/3.6;step(c,0,0,0)
 results['steering'][v]={'full_s':round(first,4),'position_100ms':round(pos100,4),'angle_100ms_deg':round(curve100*180/3.141592653589793,3),'remaining_after_250ms':round(c.steer_pos,4)}
print(json.dumps(results,indent=2))
