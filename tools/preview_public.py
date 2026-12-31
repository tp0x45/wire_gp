"""Generate three public README images from staged game draw calls (not SDL)."""
from preview_scenery import ROOT, w, Surface, Font, Draw
from validate_pitlane import place
from test_core import headless_game
from types import SimpleNamespace
from unittest.mock import patch
from pathlib import Path
import tempfile, random

def main():
    random.seed(17)
    with tempfile.TemporaryDirectory() as tmp, patch.object(w, 'pygame', SimpleNamespace(draw=Draw)):
        for circuit, fraction, renderer, camera, name in ((0,.24,0,0,'102_rc9_wireframe.png'),(6,.42,1,0,'103_rc9_solid.png'),(1,.32,1,2,'104_rc9_cockpit.png')):
            g=headless_game(Path(tmp)/'p.json',mode=0,ai=5,circuit=circuit); g.weekend_mode='DRY'; g.start_session(); g.race_started=True
            t=g.track; dist=t.total_length*fraction; place(g,dist,0.)
            g.car.speed=62.; g.car.gear=6; g.car.rpm=11000.; g.car.assist_brake=False
            for j,a in enumerate(g.ai_cars):
                a.dist_along=(dist+19+j*18)%t.total_length; a.lat_offset=(-1 if j%2==0 else 1)*2.2; a.prev_lat=a.lat_offset; a._sync_world_pose(.016)
            g.width,g.height=1024,768; g.res_idx=1; g.render_mode_idx=renderer; g.quality_idx=2
            g.scenery_detail=True; g.compact_hud=True; g.show_fps=False; g.perf_overlay=False; g.fullscreen=False; g.camera_mode=camera
            g.font_xs,g.font_sm,g.font_md,g.font_lg=(Font(n) for n in (13,15,20,32)); g.clock=SimpleNamespace(get_fps=lambda:0.)
            g.wheel_mgr=SimpleNamespace(active_analog=False,device_name='OFFLINE')
            g._snap_camera_to_car(); g.screen=Surface((g.width,g.height)); g.render_world(); g.render_hud(); g.screen.image.save(ROOT/'images'/name,optimize=True)
if __name__=='__main__': main()
