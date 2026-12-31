"""Reproducible v1.9.1 staged previews; optional Pillow, not native SDL screenshots."""
import random,tempfile
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
from preview_scenery import ROOT,w,headless_game,Surface,Font,Draw
from PIL import Image,ImageDraw

def main():
    out=ROOT/'images'; random.seed(191)
    with tempfile.TemporaryDirectory() as tmp,patch.object(w,'pygame',SimpleNamespace(draw=Draw)):
        g=headless_game(Path(tmp)/'profile.json',mode=2,ai=7,circuit=6)
        g.width,g.height=1280,720; g.scenery_detail=True; g.livery_idx=1; g.dynamic_fov=True; g.archive_session=True; g.compact_hud=False
        g.font_xs,g.font_sm,g.font_md,g.font_lg=(Font(n) for n in (13,15,20,32)); g.clock=SimpleNamespace(get_fps=lambda:0.)
        g.wheel_mgr=SimpleNamespace(active_analog=False,device_name='KEYBOARD (preview)'); g.menu_cursor=1; g.reset_confirm_timer=g.status_flash_timer=0.; g.status_flash_msg=''; g.render_mode_idx=1
        def save(name,draw):
            g.screen=Surface((g.width,g.height)); draw(); g.screen.image.save(out/name,optimize=True)
        save('31_v191_setup_wide.png',g.render_setup_menu)
        g.about_open=True; save('32_v191_about.png',g.render_setup_menu); g.about_open=False
        def stage(d):
            t=g.track; idx,p,nrm,yaw,y,pitch,bank=t.sample_at_distance(d)
            g.track_idx=idx; g.dist_along=d; g.lat_offset=0.; g.car.x,g.car.z=p; g.car.y=y; g.car.heading=yaw; g.car.pitch=pitch; g.car.roll=bank; g.car.speed=70.; g.car.gear=w.phys.automatic_gear(70.); g.car.rpm=w.phys.rpm_at(70.,g.car.gear); g._snap_camera_to_car(); g.lap_tracker=w.LapTracker(t.total_length,d); g.lap_tracker.started=True
            for i,a in enumerate(g.ai_cars):
                a.dist_along=(d+18+i*19)%t.total_length; a.lat_offset=(-1 if i%2 else 1)*2.7; a.prev_lat=a.lat_offset; a.speed=64.; a._sync_world_pose(.016)
        def race(): g.render_world(); g.render_hud()
        stage(245); g.camera_mode=0; save('33_v191_adriatic_wide_full.png',race)
        g.compact_hud=True; save('34_v191_adriatic_compact.png',race)
        g.render_mode_idx=0; g.camera_mode=2; g.compact_hud=False; save('35_v191_cockpit_wire.png',race)
        # Second native-sized menu preview ensures the old 4:3 layout is also represented.
        g.width,g.height=1024,768; g.render_mode_idx=1; save('36_v191_setup_43.png',g.render_setup_menu)
        montage=Image.new('RGB',(1620,1050),(9,18,27)); dr=ImageDraw.Draw(montage); font=Font(22).font; sm=Font(16).font
        dr.text((14,12),'WIRE GP v1.9.1  |  Visual Polish & Usability',font=font,fill=(230,245,250)); dr.text((14,42),'Offline rendering of real game draw calls; staged poses, not native SDL screenshots.',font=sm,fill=(154,181,194))
        for i,(label,name) in enumerate([('Widescreen setup and circuit preview','31_v191_setup_wide.png'),('Adriatic livery / full HUD','33_v191_adriatic_wide_full.png'),('Compact HUD / dynamic Chase FOV','34_v191_adriatic_compact.png'),('Widescreen wireframe cockpit','35_v191_cockpit_wire.png')]):
            x=10+i%2*805; y=75+i//2*490; dr.text((x,y),label,font=sm,fill=(225,238,245)); montage.paste(Image.open(out/name).resize((800,450),Image.Resampling.LANCZOS),(x,y+22))
        montage.save(out/'37_v191_polish_montage.png',optimize=True)
if __name__=='__main__': main()
