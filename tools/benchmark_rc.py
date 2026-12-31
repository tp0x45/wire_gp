"""Deterministic full-grid numeric workload and draw-call timing (NOT SDL FPS)."""
import argparse, json, math, platform, random, statistics, sys, tempfile, time
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'tests')]
import wire_gp as w
from test_core import headless_game
from test_visual import DrawRecorder

def run(steps=240):
    random.seed(17)
    report={'release':w.VERSION,'python':platform.python_version(),'platform':platform.platform(),'steps_per_case':steps,'cases':[]}
    with tempfile.TemporaryDirectory() as tmp:
        for circuit,c in enumerate(w.CIRCUIT_CATALOG):
            for weather in ('CLASSIC','WET'):
                g=headless_game(Path(tmp)/'profile.json',mode=4,ai=19,circuit=circuit)
                g.weekend_mode=weather; g.compound=w.wk.recommended(w.wk.wetness(weather,0.));g.start_session();g.race_started=True
                start=time.perf_counter()
                for _ in range(steps):
                    g._simulate_step(1/120,0.,0.,0.,False,False,False,False,False,'SPECTATOR GP',3)
                elapsed=time.perf_counter()-start
                assert len(g.ai_cars)==20 and all(math.isfinite(float(x)) for a in g.ai_cars for x in (a.x,a.y,a.z,a.speed)),c['id']
                case={'circuit':c['id'],'weather':weather,'cars':len(g.ai_cars),'simulated_seconds':round(g.total_session_time,4),'wall_seconds':round(elapsed,4),'steps_per_second':round(steps/elapsed,1),'draw_cases':[]}
                g.width,g.height=1280,720;g.screen=SimpleNamespace(fill=lambda *a:None,blit=lambda *a:None)
                g.font_xs=g.font_sm=g.font_md=g.font_lg=SimpleNamespace(render=lambda *a:SimpleNamespace(get_width=lambda:80,get_height=lambda:15));g.clock=SimpleNamespace(get_fps=lambda:0.)
                rec=DrawRecorder()
                with patch.object(w,'pygame',SimpleNamespace(draw=rec)):
                    for detail in (True,False):
                        for style in (0,1):
                            g.scenery_detail=detail;g.render_mode_idx=style;g.camera_mode=3
                            g.render_world() # warm cache
                            times=[]; before=rec.calls
                            for _ in range(3):
                                t=time.perf_counter();g.render_world();times.append(time.perf_counter()-t)
                            case['draw_cases'].append({'renderer':g.RENDER_MODES[style],'full_detail':detail,'median_draw_contract_ms':round(statistics.median(times)*1000,2),'calls_per_frame':round((rec.calls-before)/3)})
                report['cases'].append(case)
                print(c['id'],weather,case['steps_per_second'],'steps/s',flush=True)
    return report

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--steps',type=int,default=240);p.add_argument('--output',type=Path,default=Path('rc-benchmark.json'));a=p.parse_args()
    if a.steps<1:p.error('--steps must be positive')
    a.output.write_text(json.dumps(run(a.steps),indent=2)+'\n',encoding='utf-8')
