"""Offline staged previews of v1.9.0 draw calls, not live SDL screenshots."""
import math, random, tempfile
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
from preview_scenery import ROOT,w,headless_game,Surface,Font,Draw
from PIL import Image, ImageDraw
from wgpcore.replay import LapSample

def main():
    random.seed(19)
    out=ROOT/'images'
    with tempfile.TemporaryDirectory() as tmp,patch.object(w,'pygame',SimpleNamespace(draw=Draw)):
        def game(mode=2,style=1):
            g=headless_game(Path(tmp)/'profile.json',mode=mode,ai=7,circuit=6)
            g.width,g.height=1024,768; g.screen=Surface((g.width,g.height)); g.scenery_detail=True
            g.font_xs,g.font_sm,g.font_md,g.font_lg=(Font(n) for n in (13,15,20,32)); g.clock=SimpleNamespace(get_fps=lambda:0.)
            g.wheel_mgr=SimpleNamespace(active_analog=False,device_name='KEYBOARD (preview)')
            g.menu_cursor=1; g.reset_confirm_timer=g.status_flash_timer=0.; g.status_flash_msg=''
            g.render_mode_idx=style
            return g
        def stage(g,d,speed=65):
            t=g.track; idx,p,nrm,yaw,y,pitch,bank=t.sample_at_distance(d)
            g.track_idx=idx; g.dist_along=d; g.lat_offset=0.; g.car.x,g.car.z=p; g.car.y=y; g.car.heading=yaw; g.car.pitch=pitch; g.car.roll=bank; g.car.speed=speed; g.car.gear=w.phys.automatic_gear(speed); g.car.rpm=w.phys.rpm_at(speed,g.car.gear); g._snap_camera_to_car()
            g.lap_tracker=w.LapTracker(t.total_length,d); g.lap_tracker.started=True
            for i,a in enumerate(g.ai_cars):
                a.dist_along=(d+14+i*17)%t.total_length; a.lat_offset=(-1 if i%2 else 1)*2.4; a.prev_lat=a.lat_offset; a.speed=speed-2+i%3; a.rpm=w.phys.rpm_at(a.speed,w.phys.automatic_gear(a.speed)); a._sync_world_pose(.016)
                a.lap_tracker=w.LapTracker(t.total_length,a.dist_along); a.lap_tracker.started=True
        def save(g,name): g.screen.image.save(out/name,optimize=True)
        g=game(); g.render_setup_menu(); save(g,'24_v190_adriatic_setup.png')
        g=game(); stage(g,245); g.camera_mode=0; g.render_world(); g.render_hud(); save(g,'25_v190_adriatic_chase.png')
        g=game(4); stage(g,210); g.tv_focus=1; g.render_world(); g.render_hud(); save(g,'26_v190_spectator_tv.png')
        g=game(style=0); g.camera_mode=3; g.tv_focus=0
        for j in range(31):
            stage(g,90+j*6); g.total_session_time=j/10; g.recorder.record(g)
        g._toggle_replay(); g.replay_time=1.6; g.replay_paused=True; g._render_replay(0); save(g,'27_v190_replay.png')
        g=game(); t=g.track
        # Synthetic, explicitly labelled sample traces for the graph UI, not driver performance.
        for lap in range(2):
            elapsed=0.; samples=[]
            for i,d in enumerate(t.cum_dist):
                v=max(15.,float(t.ideal_rec_mps[i])*(.93 if lap==0 else .88+.045*math.sin(i*.09)))
                _,p,nrm,hd,y,pi,ro=t.sample_at_distance(d); throttle=max(0.,min(1.,(v-15)/50)); brake=max(0.,min(1.,(65-v)/65))
                samples.append(LapSample(elapsed,float(d),float(p[0]),float(y),float(p[1]),hd,pi,ro,v*3.6,throttle,brake,350. if v>65 and i%50<20 else 0.,w.phys.automatic_gear(v)))
                elapsed+=float(t.segment_lengths[i])/v
            g.lap_log.last=tuple(samples); g.lap_log.last_time=elapsed
            if lap==0: g.lap_log.best=tuple(samples); g.lap_log.best_time=elapsed
        g._render_telemetry(); save(g,'28_v190_telemetry.png')
        # Track map generated from actual track coordinates and elevation.
        t=g.track; im=Image.new('RGB',(1024,768),(8,18,27)); dr=ImageDraw.Draw(im); f=Font(25).font; sm=Font(16).font
        dr.text((25,20),'ADRIATIC GP | fictional coastal circuit',font=f,fill=(220,240,245))
        dr.text((25,58),f'{t.total_length/1000:.3f} km | {len(t.points)} nodes | {len(t.active_aero_zones)} aero zones | 20-car grid',font=sm,fill=(132,187,202))
        pts=t.points; mn=pts.min(axis=0); mx=pts.max(axis=0); sc=min(620/(mx[0]-mn[0]),500/(mx[1]-mn[1])); mid=(mn+mx)/2
        xy=[(440+(p[0]-mid[0])*sc,350-(p[1]-mid[1])*sc) for p in pts]; dr.line(xy+[xy[0]],fill=(81,102,114),width=15,joint='curve'); dr.line(xy+[xy[0]],fill=(48,183,190),width=3,joint='curve')
        for lo,hi in t.active_aero_zones:
            line=[xy[i] for i,d in enumerate(t.cum_dist) if lo<=d<=hi]
            if len(line)>1:dr.line(line,fill=(226,190,69),width=5)
        x,y=xy[0]; dr.ellipse((x-6,y-6,x+6,y+6),fill=(237,89,71)); dr.text((x+12,y-10),'START / FINISH',font=sm,fill=(237,89,71)); dr.text((790,125),'AERO ZONES',font=sm,fill=(226,190,69))
        dr.text((25,630),'Elevation profile (m)',font=sm,fill=(132,187,202)); el=t.elevations; ep=[(25+970*i/(len(el)-1),735-65*(float(v)-min(el))/(max(el)-min(el))) for i,v in enumerate(el)]; dr.line(ep,fill=(65,195,178),width=3)
        im.save(out/'29_v190_adriatic_map.png',optimize=True)
        montage=Image.new('RGB',(1640,1340),(14,21,30)); dr=ImageDraw.Draw(montage)
        dr.text((16,12),'WIRE GP v1.9.0 | Adriatic GP & Race Presentation',font=Font(24).font,fill=(234,243,250)); dr.text((16,43),'Offline draw-call previews; staged driving poses and synthetic telemetry, not SDL screenshots.',font=sm,fill=(158,181,196))
        for i,(label,name) in enumerate([('Adriatic GP / Chase','25_v190_adriatic_chase.png'),('Spectator GP / TV focus','26_v190_spectator_tv.png'),('Replay / TV wireframe','27_v190_replay.png'),('Telemetry / illustrative sample traces','28_v190_telemetry.png')]):
            x=10+i%2*820; y=72+i//2*630; dr.text((x,y),label,font=sm,fill=(234,243,250)); montage.paste(Image.open(out/name).resize((800,600),Image.Resampling.LANCZOS),(x,y+21))
        montage.save(out/'30_v190_presentation_montage.png',optimize=True)
if __name__=='__main__': main()
