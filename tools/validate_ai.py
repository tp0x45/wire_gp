"""Isolated AI laps at exact skill factors; real AICar integrator, no SDL or human claims."""
import argparse,json,random,sys,math
from pathlib import Path
from types import SimpleNamespace
ROOT=Path(__file__).resolve().parents[1]

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,default=ROOT);p.add_argument('--output',type=Path,required=True);p.add_argument('--levels',type=float,nargs='+',default=[.70,.88,1.,1.10]);args=p.parse_args();sys.path.insert(0,str(args.root.resolve()))
    import wire_gp as w
    from wgpcore import physics as phys
    cases=[]; dt=1/120; ghost=SimpleNamespace(race_inactive=True,speed=0.)
    for c in w.CIRCUIT_CATALOG:
        t=w.Track(c)
        for skill in args.levels:
            random.seed(171);a=w.AICar(1,'TEST',(100,100,100),(220,220,220),skill,t,0,0);a.skill_mult=skill;a.driver_style='BALANCED';a.speed=50.;a._sync_world_pose(dt)
            elapsed=0.;lap=0;distance=0.;peak=0.;minspeed=1e6;consumed=0.;max_lateral=0.;gears=set();last=a.dist_along
            for k in range(120*400):
                old=a.ers_energy; a.update(dt,[a],ghost,0.,0.,True,3,False)
                d=(a.dist_along-last)%t.total_length;last=a.dist_along;distance+=d
                if lap:
                    elapsed+=dt;peak=max(peak,a.speed*3.6);minspeed=min(minspeed,a.speed*3.6);consumed+=max(0.,old-a.ers_energy);gears.add(a.gear)
                    lateral=abs(-float(t.curvatures[a.track_idx])*a.speed**2+phys.G*math.sin(a.roll));max_lateral=max(max_lateral,lateral/phys.grip(a.speed,a.roll,a.x_mode_active))
                if distance>=t.total_length*(lap+1):
                    if lap:break
                    lap=1
            assert lap and distance>=2*t.total_length,(c['id'],skill,distance)
            r=dict(circuit=c['id'],skill=skill,lap_s=round(elapsed,3),max_kmh=round(peak,2),min_kmh=round(minspeed,2),mean_kmh=round(t.total_length/elapsed*3.6,2),ers_deployed_mj=round(consumed/1e6,3),gears=sorted(gears),peak_lateral_demand_ratio=round(max_lateral,3));cases.append(r);print(r,flush=True)
    result={'release':w.VERSION,'method':'One warm-up lap, second lap measured at 120 Hz. One BALANCED spline AI, exact difficulty (random variation removed), CLASSIC, no traffic; not a human-vs-AI full-lap comparison. Peak lateral demand ratio diagnostic; spline AI is not a fully dynamic vehicle.','cases':cases};args.output.write_text(json.dumps(result,indent=2)+'\n')
    if w.VERSION in ('2.0.0-rc8', '2.0.0-rc9', '2.0.0-rc10-dev3', '2.0.0-rc10-dev4', '2.0.0-rc10'): assert max(r['peak_lateral_demand_ratio'] for r in cases)<=1., 'Lateral demand exceeded model limit'
    for c in w.CIRCUIT_CATALOG:
        r=sorted((r for r in cases if r['circuit']==c['id']),key=lambda x:x['skill']); assert all(a['lap_s']>b['lap_s'] for a,b in zip(r,r[1:])),r
if __name__=='__main__':main()
