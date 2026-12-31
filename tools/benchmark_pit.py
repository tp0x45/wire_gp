"""Compare staged pit-complex world + HUD CPU draw contracts, not native SDL FPS."""
import argparse,json,sys,time,statistics,tempfile
from pathlib import Path
from unittest.mock import patch
from types import SimpleNamespace

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[1]);p.add_argument('--output',type=Path,required=True);p.add_argument('--frames',type=int,default=9);a=p.parse_args()
    if a.frames<3:p.error('frames >=3')
    sys.path[:0]=[str(a.root.resolve()),str((a.root/'tests').resolve())]
    import wire_gp as w
    from test_core import headless_game
    from test_visual import DrawRecorder
    class Font:
        def __init__(self,size):self.size=size
        def render(self,t,*args):return SimpleNamespace(get_width=lambda:round(len(t)*self.size*.60),get_height=lambda:self.size+2)
    out=[]
    with tempfile.TemporaryDirectory() as tmp:
        g=headless_game(Path(tmp)/'p.json',mode=2,ai=19,circuit=0);g.weekend_mode='DRY';g.start_session();g.width,g.height=800,600;g.quality_idx=0;g.scenery_detail=False;g.show_fps=True;g.clock=SimpleNamespace(get_fps=lambda:50.);g.wheel_mgr=SimpleNamespace(active_analog=False,device_name='KEYBOARD');g.font_xs,g.font_sm,g.font_md,g.font_lg=(Font(n) for n in (13,15,20,32));g.screen=SimpleNamespace(fill=lambda *a:None,blit=lambda *a:None)
        for renderer in (0,1):
            g.render_mode_idx=renderer
            for compact in (True,False):
                g.compact_hud=compact;rec=DrawRecorder();world=[];hud=[];calls=[];worldcalls=[]
                with patch.object(w,'pygame',SimpleNamespace(draw=rec)):
                    g.render_world();g.render_hud()
                    for _ in range(a.frames):
                        b=rec.calls;t=time.perf_counter();g.render_world();worldcalls.append(rec.calls-b);world.append((time.perf_counter()-t)*1000);b=rec.calls;t=time.perf_counter();g.render_hud();hud.append((time.perf_counter()-t)*1000);calls.append(rec.calls-b)
                out.append(dict(renderer=g.RENDER_MODES[renderer],hud='COMPACT' if compact else 'FULL',world_median_ms=round(statistics.median(world),3),hud_median_ms=round(statistics.median(hud),3),hud_draw_calls=round(statistics.mean(calls),1),world_draw_calls=round(statistics.mean(worldcalls),1)))
    a.output.write_text(json.dumps({'release':w.VERSION,'frames':a.frames,'scenario':'Veloce 800x600 LOW, DRY, 19 opponents, static race grid. Instrumented CPU calls, fake fonts, no SDL rasterization, simulation or audio.','cases':out},indent=2)+'\n')
if __name__=='__main__':main()
