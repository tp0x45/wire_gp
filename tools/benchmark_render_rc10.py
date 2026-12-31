"""Compare warm CPU world rendering, not SDL FPS, in two source trees."""
import argparse, hashlib, json, platform, random, statistics, sys, tempfile, time
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

class Draw:
    def __init__(self): self.calls=0
    def draw(self,*args): self.calls+=1
    line=aaline=lines=polygon=rect=circle=draw

class Trace(Draw):
    def __init__(self): super().__init__(); self.hash=hashlib.sha256()
    def __getattribute__(self,name):
        if name in ('line','aaline','lines','polygon','rect','circle'):
            def capture(screen,*args):
                self.calls+=1
                def norm(x):
                    if isinstance(x,(tuple,list)): return tuple(norm(v) for v in x)
                    if isinstance(x,(float,int)) or hasattr(x,'item'): return round(float(x),8)
                    return x
                self.hash.update(repr((name,norm(args))).encode())
            return capture
        return super().__getattribute__(name)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[1]);p.add_argument('--output',type=Path,required=True);p.add_argument('--frames',type=int,default=9);p.add_argument('--trace',action='store_true')
    a=p.parse_args();root=a.root.resolve();sys.path[:0]=[str(root),str(root/'tests')]
    if a.frames<3:p.error('frames must be >=3')
    import wire_gp as w
    from test_core import headless_game
    random.seed(17);out=[]
    with tempfile.TemporaryDirectory() as d:
        for circuit in range(len(w.CIRCUIT_CATALOG)):
            g=headless_game(Path(d)/'profile.json',ai=12,circuit=circuit);g.width,g.height=800,600
            g.screen=SimpleNamespace(fill=lambda *a:None,blit=lambda *a:None)
            g.font_xs=g.font_sm=g.font_md=g.font_lg=SimpleNamespace(render=lambda *a:SimpleNamespace(get_width=lambda:80,get_height=lambda:15));g.clock=SimpleNamespace(get_fps=lambda:0.)
            g.camera_mode=0
            for position in ('grid','midlap'):
                if position=='midlap':
                    g.dist_along=g.track.total_length*.42
                    idx,xy,_,yaw,y,pitch,bank=g.track.sample_at_distance(g.dist_along)
                    g.track_idx=idx;g.car.x,g.car.z=xy;g.car.y=y;g.car.heading=yaw;g.car.pitch=pitch;g.car.roll=bank;g._snap_camera_to_car()
                for mode in (0,1):
                    g.render_mode_idx=mode
                    for quality in (0,1):
                        g.quality_idx=quality;g.scenery_detail=quality>0;rec=Draw()
                        with patch.object(w,'pygame',SimpleNamespace(draw=rec)):
                            g.render_world();g.render_world();before=rec.calls;ts=[]
                            for _ in range(a.frames):
                                t=time.perf_counter();g.render_world();ts.append((time.perf_counter()-t)*1000)
                        row=dict(circuit=w.CIRCUIT_CATALOG[circuit]['id'],position=position,renderer=('WIRE','SOLID')[mode],quality=('LOW','BALANCED')[quality],median_ms=round(statistics.median(ts),4),calls=(rec.calls-before)//a.frames)
                        if a.trace:
                            tr=Trace()
                            with patch.object(w,'pygame',SimpleNamespace(draw=tr)):g.render_world()
                            row['trace']=tr.hash.hexdigest()
                        out.append(row)
            print(w.CIRCUIT_CATALOG[circuit]['id'],flush=True)
    a.output.write_text(json.dumps(dict(release=w.VERSION,platform=platform.platform(),python=platform.python_version(),frames=a.frames,resolution=[800,600],opponents=12,method='warm CPU world draw calls; grid and 42% lap; AI stays on grid; no SDL rasterization, HUD, audio or physics',cases=out),indent=2)+'\n')
if __name__=='__main__':main()
