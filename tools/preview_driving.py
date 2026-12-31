"""Generate current menu and driving HUD previews from actual game draw calls.
Pillow adapter; staged poses, not live SDL screenshots or measured FPS.
Run from repository root after optional pip install Pillow.
"""
import random, tempfile, math
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
from preview_scenery import ROOT, w, headless_game, Surface, Font, Draw
from PIL import Image, ImageDraw

def main():
    random.seed(17)
    with tempfile.TemporaryDirectory() as tmp, patch.object(w,'pygame',SimpleNamespace(draw=Draw)):
        def game(circuit, mode, camera):
            g=headless_game(Path(tmp)/'profile.json',ai=7,circuit=circuit)
            g.width,g.height=1024,768; g.screen=Surface((g.width,g.height)); g.scenery_detail=True
            g.font_xs=Font(13); g.font_sm=Font(15); g.font_md=Font(20); g.font_lg=Font(32)
            g.wheel_mgr=SimpleNamespace(active_analog=False,device_name='KEYBOARD (preview)')
            g.clock=SimpleNamespace(get_fps=lambda:0.); g.render_mode_idx=mode; g.camera_mode=camera
            g.menu_cursor=0; g.reset_confirm_timer=0.; g.status_flash_timer=0.; g.status_flash_msg=''
            return g
        def stage(g, fraction, speed, steer, gas, brake, boost):
            dist=fraction*g.track.total_length; idx,p,nrm,yaw,y,pitch,bank=g.track.sample_at_distance(dist)
            g.track_idx=idx; g.dist_along=dist; g.car.x,g.car.z=p; g.car.y=y; g.car.heading=yaw; g.car.pitch=pitch; g.car.roll=bank
            g.car.speed=speed; g.car.gear=w.phys.automatic_gear(speed); g.car.rpm=w.phys.rpm_at(speed,g.car.gear)
            g.car.pedal_throttle=gas; g.car.pedal_brake=brake; g.car.steer_pos=steer
            g.car.update(1/120,gas,brake,steer,True,False,boost,False,False,g.track,idx,0.,dist,True)
            g._snap_camera_to_car()
            for j,ai in enumerate(g.ai_cars):
                ai.dist_along=(dist+18+j*18)%g.track.total_length; ai.lat_offset=(-1 if j%2==0 else 1)*2.4; ai.prev_lat=ai.lat_offset; ai._sync_world_pose(.016)
            # Stage timing progress consistently with displayed positions; not a recorded race.
            g.lap_tracker=w.LapTracker(g.track.total_length,dist); g.lap_tracker.started=True
            for ai in g.ai_cars:
                ai.lap_tracker=w.LapTracker(g.track.total_length,ai.dist_along); ai.lap_tracker.started=True
            g.render_world(); g.render_hud()
        def save(g,name):
            g.screen.image.save(ROOT/'images'/name,optimize=True)
        g=game(0,1,0); g.render_setup_menu(); save(g,'11_v170_weekend_setup.png')
        g=game(0,1,0); stage(g,.02,70.,0.,1.,0.,True); save(g,'12_v170_chase_ers.png')
        g=game(1,1,2); stage(g,.32,45.,-.62,0.,.8,False); save(g,'13_v170_cockpit_grip.png')
        g=game(5,0,1); stage(g,.20,55.,.12,1.,0.,False); save(g,'14_v170_wireframe_halo.png')
        # Label the montage outside the raw draw-call captures.
        canvas=Image.new('RGB',(1640,1340),(14,21,30)); d=ImageDraw.Draw(canvas); f=Font(22).font; sm=Font(15).font
        d.text((16,12),'WIRE GP v1.7.0 | Driving Physics & AI',font=f,fill=(234,243,250))
        d.text((16,42),'Offline Pillow draw-call previews; staged poses, not SDL screenshots. FPS is not measured.',font=sm,fill=(158,181,196))
        for i,(label,name) in enumerate([('Weekend setup','11_v170_weekend_setup.png'),('Chase / electrical deployment','12_v170_chase_ers.png'),('Cockpit / combined grip demand','13_v170_cockpit_grip.png'),('Halo / wireframe night','14_v170_wireframe_halo.png')]):
            x=10+(i%2)*820; y=72+(i//2)*630
            d.text((x,y),label,font=sm,fill=(234,243,250)); canvas.paste(Image.open(ROOT/'images'/name).resize((800,600),Image.Resampling.LANCZOS),(x,y+21))
        canvas.save(ROOT/'images/17_v170_driving_montage.png',optimize=True)
if __name__=='__main__': main()
