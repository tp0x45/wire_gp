"""Reproducible headless real-player-integrator and simultaneous AI pit validation."""
from pathlib import Path
import sys, tempfile, math, random, json, argparse
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT),str(ROOT/'tests')]
from test_core import headless_game
import wire_gp as w
from wgpcore import pitlane as pl

def setup(path,circuit=0,ai=0,mode=0,weather='DRY'):
    g=headless_game(path,mode=mode,ai=ai,circuit=circuit);g.weekend_mode=weather;g.start_session();g.race_started=True;g.pit_assist=True
    return g

def place(g,s,lat):
    d=s%g.track.total_length; i,p,n,h,y,sl,b=g.track.sample_at_distance(d)
    g.track_idx=i;g.dist_along=d;g.lat_offset=lat;g.car.x,g.car.z=p+n*lat;g.car.heading=h;g.car.y=y+lat*math.sin(b);g.car.pitch=sl;g.car.roll=b;g._snap_camera_to_car()

def drive(g,callback=None):
    """Test-driver follows a look-ahead steering target; gameplay has no autosteer."""
    p=g.track.pit;t=g.track;place(g,-250,-5.5);g.car.speed=16.;g.car.assist_brake=False;st=g.car.strategy;st.requested=True;st.next_compound='SOFT';st.wear=.7;g.car.damage_pct=10.
    visited=False
    for k in range(120*65):
        cur=p.signed(g.dist_along);look=cur+max(5.,g.car.speed*.6)
        if callback: callback(g,cur)
        if st.stops:
            if cur>=248: break
            lat=p.fast_lat(look) if look<pl.EXIT else -5.5
            if cur<132: lat=pl.SERVICE+(pl.FAST-pl.SERVICE)*pl.smooth((look-120)/18)
        else:
            lat=p.fast_lat(look) if look>=pl.ENTRY else -5.5
            if look>80: lat=pl.FAST+(pl.SERVICE-pl.FAST)*pl.smooth((look-80)/28)
        x,y,z=p.point(t,look,lat);heading=math.atan2(x-g.car.x,z-g.car.z);err=(heading-g.car.heading+math.pi)%(2*math.pi)-math.pi
        steer=max(-1.,min(1.,err*3.5));target=16.;throttle=max(.05,min(.8,(target-g.car.speed)*.4+.15));brake=max(0.,min(1.,(g.car.speed-target)*.4))
        g._simulate_step(1/120,throttle,brake,steer,True,False,False,False,False,'PRACTICE',3)
        visited|=p.contains(g.dist_along,g.lat_offset)
    return dict(circuit=t.circuit_def['id'],visited=visited,stops=st.stops,compound=st.compound,exit_s=round(p.signed(g.dist_along),3),exit_lat=round(g.lat_offset,3),elapsed_s=round(k/120,3),damage=g.car.damage_pct)

def queue(path,circuit=0,n=20):
    random.seed(17);g=setup(path,circuit,19,4);g.ai_cars=g.ai_cars[:n]
    for i,a in enumerate(g.ai_cars):
        a.dist_along=(g.track.total_length-275-i*11)%g.track.total_length;a.lat_offset=-3.4 if i%2==0 else 3.4;a.speed=35.;a.strategy.requested=True;a.strategy.next_compound='HARD';a._sync_world_pose(.01)
    for k in range(120*120):
        for a in g.ai_cars:a.update(1/120,g.ai_cars,g.car,0,0,True,3,False)
        g._resolve_ai_contacts(1/120)
        if all(a.strategy.stops and not a.pit_route for a in g.ai_cars):break
    return dict(circuit=g.track.circuit_def['id'],cars=n,completed=sum(a.strategy.stops==1 for a in g.ai_cars),exited=sum(not a.pit_route for a in g.ai_cars),all_hard=all(a.strategy.compound=='HARD' for a in g.ai_cars),elapsed_s=round(k/120,3))

def main():
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('--output',type=Path,default=Path('pit-validation.json'));a=a.parse_args()
    with tempfile.TemporaryDirectory() as d:
        path=Path(d)/'profile.json'; players=[drive(setup(path,i,weather='WET' if i%2 else 'DRY')) for i in range(7)]; stress=queue(path)
    result={'release':w.VERSION,'method':'120 Hz real simulation; test steering controller, no teleport after starting pose; no native SDL','player':players,'simultaneous_requests':stress}
    a.output.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
    assert all(r['visited'] and r['stops']==1 and r['compound']=='SOFT' and r['exit_s']>=248 and r['damage']==0 for r in players)
    assert stress['completed']==stress['exited']==20 and stress['all_hard']
if __name__=='__main__':main()
