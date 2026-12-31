"""Uncapped real Pygame frame benchmark on the target machine. Staged grid, not playtest."""
import argparse, json, time, statistics, tempfile, platform, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
import wire_gp as w

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--circuit',type=int,choices=range(1,8),default=1);p.add_argument('--frames',type=int,default=90);p.add_argument('--resolution',type=int,choices=range(6),default=0);p.add_argument('--output',type=Path,default=Path('native-benchmark.json'));p.add_argument('--ai',type=int,choices=range(20),default=19);a=p.parse_args()
    if a.frames<10:p.error('frames must be >=10')
    if w.pygame is None:p.error('Pygame required: install requirements.txt')
    pg=w.pygame; orig=w.ProfileSaveManager;rows=[]
    try:
        with tempfile.TemporaryDirectory() as tmp:
            profile=orig(Path(tmp)/'profile.json');profile.data['settings']['res_idx']=a.resolution;w.ProfileSaveManager=lambda:profile
            g=w.WireGPGame();g.ai_count=a.ai;g.circuit_idx=a.circuit-1;g.start_session();g.race_started=True;g.muted=True;g.camera_mode=0;g.scenery_detail=True;g.perf_overlay=False
            for renderer in (0,1):
                g.render_mode_idx=renderer
                for q in range(4):
                    g.quality_idx=q;g.render_scale_idx=0;g.render_world();g.render_hud();pg.display.flip();samples=[]
                    for _ in range(a.frames):
                        for e in pg.event.get():
                            if e.type==pg.QUIT or (e.type==pg.KEYDOWN and e.key==pg.K_ESCAPE):return
                        t=time.perf_counter();g.render_world();g.render_hud();pg.display.flip();samples.append((time.perf_counter()-t)*1000)
                    median=statistics.median(samples);row={'renderer':g.RENDER_MODES[renderer],'quality':w.PROFILES[q],'actual_3d_scale':g._perf_scale,'median_ms':round(median,2),'p95_ms':round(sorted(samples)[min(len(samples)-1,int(.95*len(samples)))],2),'uncapped_render_fps':round(1000/median,1)};rows.append(row);print(row,flush=True)
            g.recorder.close_archive()
            a.output.write_text(json.dumps({'release':w.VERSION,'platform':platform.platform(),'pygame':pg.version.ver,'sdl':pg.get_sdl_version(),'driver':pg.display.get_driver(),'resolution':list(w.RESOLUTIONS[a.resolution]),'circuit':a.circuit,'ai':a.ai,'frames':a.frames,'method':'Native SDL staged start grid including HUD and flip; excludes physics and audio; not gameplay FPS','cases':rows},indent=2)+'\n')
    finally:w.ProfileSaveManager=orig;pg.quit()
if __name__=='__main__':main()
