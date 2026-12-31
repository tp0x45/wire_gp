"""Compare CPU draw contracts in isolated source trees. NOT native FPS.
Use --root /path/to/rc1/wire_gp to reproduce baseline; no profile changes.
"""
import argparse, time, statistics, json, tempfile, sys, platform, random
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[1]);p.add_argument('--output',type=Path,default=Path('profile-benchmark.json'));p.add_argument('--frames',type=int,default=9)
    a=p.parse_args(); root=a.root.resolve();sys.path[:0]=[str(root),str(root/'tests')]
    if a.frames<3:p.error('frames must be >=3')
    import wire_gp as w
    from test_core import headless_game
    from test_visual import DrawRecorder
    random.seed(17);out=[]
    with tempfile.TemporaryDirectory() as d:
        for circuit in (0,6):
            g=headless_game(Path(d)/'profile.json',ai=19,circuit=circuit);g.width,g.height=800,600
            g.screen=SimpleNamespace(fill=lambda *a:None,blit=lambda *a:None)
            g.font_xs=g.font_sm=g.font_md=g.font_lg=SimpleNamespace(render=lambda *a:SimpleNamespace(get_width=lambda:80,get_height=lambda:15));g.clock=SimpleNamespace(get_fps=lambda:0.)
            for camera in (0,3):
                g.camera_mode=camera
                for rm in (0,1):
                    g.render_mode_idx=rm
                    for q in (range(4) if hasattr(w,'PROFILES') else [3]):
                        g.quality_idx=q;g.scenery_detail=q>0;rec=DrawRecorder()
                        with patch.object(w,'pygame',SimpleNamespace(draw=rec)):
                            g.render_world();ts=[];before=rec.calls
                            for _ in range(a.frames):
                                t=time.perf_counter();g.render_world();ts.append((time.perf_counter()-t)*1000)
                        row=dict(circuit=w.CIRCUIT_CATALOG[circuit]['id'],camera=('CHASE' if camera==0 else 'TV'),renderer=g.RENDER_MODES[rm],quality=('LOW','BALANCED','HIGH','ULTRA')[q] if hasattr(w,'PROFILES') else 'RC1 FULL',median_ms=round(statistics.median(ts),2),calls=round((rec.calls-before)/a.frames));out.append(row);print(row,flush=True)
    a.output.write_text(json.dumps({'release':w.VERSION,'platform':platform.platform(),'python':platform.python_version(),'frames':a.frames,'resolution':[800,600],'opponents':19,'method':'Staged full grid, instrumented CPU draw calls, no SDL rasterization, no simulation or audio; all at 100% adapter resolution','cases':out},indent=2)+'\n')
if __name__=='__main__':main()
