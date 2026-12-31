"""Staged offline render previews (actual game rendering through optional Pillow)."""
import tempfile,random,math
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
from preview_scenery import ROOT,w,headless_game,Surface,Font,Draw
from PIL import Image,ImageDraw
from wgpcore.tunnel import START
from wgpcore.replay import Recorder

def main():
    out=ROOT/'images'; random.seed(192)
    with tempfile.TemporaryDirectory() as tmp,patch.object(w,'pygame',SimpleNamespace(draw=Draw)):
        g=headless_game(Path(tmp)/'profile.json',mode=2,ai=7,circuit=6)
        g.width,g.height=1280,720; g.scenery_detail=True; g.livery_idx=7; g.dynamic_fov=True; g.archive_session=False; g.compact_hud=False
        g.font_xs,g.font_sm,g.font_md,g.font_lg=(Font(n) for n in (13,15,20,32)); g.clock=SimpleNamespace(get_fps=lambda:0.)
        g.wheel_mgr=SimpleNamespace(active_analog=False,device_name='KEYBOARD (preview)'); g.menu_cursor=1; g.reset_confirm_timer=g.status_flash_timer=0.; g.status_flash_msg=''; g.render_mode_idx=1; g.home_cursor=0
        def save(name,draw):
            g.screen=Surface((g.width,g.height)); draw(); g.screen.image.save(out/name,optimize=True)
        save('38_v192_home.png',g.render_home)
        def stage(d):
            t=g.track; idx,p,nrm,yaw,y,pitch,bank=t.sample_at_distance(d)
            g.track_idx=idx; g.dist_along=d; g.lat_offset=0.; g.car.x,g.car.z=p; g.car.y=y; g.car.heading=yaw; g.car.pitch=pitch; g.car.roll=bank; g.car.speed=65.; g.car.gear=w.phys.automatic_gear(65.); g.car.rpm=w.phys.rpm_at(65.,g.car.gear); g._snap_camera_to_car(); g.lap_tracker=w.LapTracker(t.total_length,d); g.lap_tracker.started=True
            for i,a in enumerate(g.ai_cars):
                a.dist_along=(d+18+i*19)%t.total_length; a.lat_offset=(-1 if i%2 else 1)*2.7; a.prev_lat=a.lat_offset; a.speed=64.; a._sync_world_pose(.016)
        def race(): g.render_world(); g.render_hud()
        stage(START+28); g.camera_mode=0; save('39_v192_adriatic_tunnel.png',race)
        g.render_mode_idx=0; g.camera_mode=1; save('40_v192_tunnel_wire.png',race)
        g.render_mode_idx=1; stage(365); g.camera_mode=3; g.tv_focus=1; g.tv_style=1
        save('41_v192_high_tv.png',lambda:(g.render_world(),g._draw_tv_label()))
        stage(365); g.camera_mode=0; g.livery_idx=8; g.track.weekend_mode='CLASSIC'; g.track.wetness=0.; r=Recorder(); path=Path(tmp)/'session-demo.jsonl.gz'
        r.start_archive(path,{'circuit':'ADRIATIC','mode':'GRAND PRIX RACE','weather':'CLASSIC','tags':['YOU',*[a.tag for a in g.ai_cars]],'livery':g._livery()[0]})
        for i in range(21):
            stage(365+i*6); g.total_session_time=i/10; r.record(g,force=i==20)
        g.archive_files=[path];g.archive_index=0;g.archive_view=None;g.archive_message='Staged recording from actual pose recorder.'
        save('42_v192_replay_library.png',lambda:g.render_archive_library(0.))
        g._load_archive_view(path);g.archive_view.replay_time=1.;g.archive_view.replay_paused=True
        save('43_v192_archive_playback.png',lambda:g.render_archive_library(0.));g.archive_view=None
        # Team showroom: same actual renderer with team-specific colors and shape.
        grid=Image.new('RGB',(1400,770),(8,16,25)); dr=ImageDraw.Draw(grid); dr.text((15,10),'WIRE GP | 10 fictional team identities / actual solid car geometry',font=Font(22).font,fill=(230,245,250))
        g.width,g.height=270,330; g.camera_mode=0
        for i,(tag,name,primary,accent,shape) in enumerate(w.TEAMS):
            g.screen=Surface((270,330));g.screen.fill((18,30,40));cam=(3.3,3.,-6.3,math.atan2(-3.3,6.3),math.atan2(2.5,7.1))
            g._render_gp1_car_solid(0.,0.,0.,0.,0.,0.,primary,accent,8.,cam,shape=shape)
            x=10+(i%5)*278;y=48+(i//5)*355
            grid.paste(g.screen.image,(x,y));dr.text((x+9,y+8),name,font=Font(15).font,fill=(230,240,245));dr.text((x+9,y+30),shape,font=Font(13).font,fill=(155,185,200));dr.rectangle((x+9,y+302,x+110,y+312),fill=primary);dr.rectangle((x+120,y+302,x+220,y+312),fill=accent)
        grid.save(out/'44_v192_team_showroom.png',optimize=True)
        montage=Image.new('RGB',(1620,1050),(9,18,27)); dr=ImageDraw.Draw(montage); dr.text((14,12),'WIRE GP v1.9.2 | Grid Identity & Broadcast',font=Font(22).font,fill=(230,245,250));dr.text((14,42),'Offline rendering of game draw calls; staged scene, not native SDL screenshots.',font=Font(16).font,fill=(154,181,194))
        for i,(label,name) in enumerate([('New home screen','38_v192_home.png'),('Adriatic drive-through tunnel','39_v192_adriatic_tunnel.png'),('High TV camera','41_v192_high_tv.png'),('Archived race playback','43_v192_archive_playback.png')]):
            x=10+i%2*805;y=75+i//2*490;dr.text((x,y),label,font=Font(16).font,fill=(225,238,245));montage.paste(Image.open(out/name).resize((800,450),Image.Resampling.LANCZOS),(x,y+22))
        montage.save(out/'45_v192_montage.png',optimize=True)
if __name__=='__main__': main()
