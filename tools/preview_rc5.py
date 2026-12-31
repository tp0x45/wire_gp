"""Actual draw-call previews using the Pillow adapter (not native SDL screenshots)."""
from preview_scenery import ROOT,w,headless_game,Surface,Font,Draw
from types import SimpleNamespace
from unittest.mock import patch
from pathlib import Path
from PIL import Image,ImageDraw
import tempfile,math

def place(g,d,lat):
    i,p,n,h,y,sl,b=g.track.sample_at_distance(d);g.track_idx=i;g.dist_along=d;g.lat_offset=lat
    g.car.x,g.car.z=p+n*lat;g.car.y=y+lat*math.sin(b);g.car.heading=h;g.car.pitch=sl;g.car.roll=b;g._snap_camera_to_car()

def main():
    tiles=[];out=ROOT/'images'
    with tempfile.TemporaryDirectory() as tmp,patch.object(w,'pygame',SimpleNamespace(draw=Draw)):
        g=headless_game(Path(tmp)/'profile.json',mode=0,ai=19,circuit=0);g.width,g.height=800,600;g.render_mode_idx=1;g.res_idx=0;g.quality_idx=0;g.scenery_detail=False;g.compact_hud=True;g.show_fps=True;g.perf_overlay=False;g.pit_assist=True;g.keyboard_wasd=False;g.fullscreen=False
        g.font_xs,g.font_sm,g.font_md,g.font_lg=(Font(n) for n in (13,15,20,32));g.clock=SimpleNamespace(get_fps=lambda:0.);g.wheel_mgr=SimpleNamespace(active_analog=False,device_name='OFFLINE')
        def capture(name,label,fn):
            g.screen=Surface((800,600));fn();g.screen.image.save(out/name,optimize=True);tiles.append((label,g.screen.image.copy()))
        def driving(): g.render_world();g.render_hud()
        g.car.speed=53;g.car.gear=5;g.car.rpm=10850
        capture('75_rc5_compact.png','Compact HUD / 20-car practice grid',driving)
        g.compact_hud=False;capture('76_rc5_full.png','Full HUD / same scene',driving)
        g.ai_count=0;g.legacy_pit=True;g.weekend_mode='DRY';g.compound='MEDIUM';g.start_session();g.race_started=True;g.compact_hud=True;g.camera_mode=0;place(g,145,6.35);g.car.speed=15;st=g.car.strategy;st.next_compound='SOFT';st.requested=True;st.wear=.42
        capture('77_rc5_pit_approach.png','Pit approach / requested SOFT tyres',driving)
        for _ in range(120*20):
            g._simulate_step(1/120,1,0,0,False,False,False,False,False,'PRACTICE',3)
            if st.service_remaining>0:break
        assert st.service_remaining>0
        capture('78_rc5_pit_service.png','Actual service countdown / stationary car',driving)
        while not st.stops:g._simulate_step(1/120,0,0,0,False,False,False,False,False,'PRACTICE',3)
        capture('79_rc5_pit_complete.png','Actual service complete / SOFT fitted',driving)
        g.camera_mode=2;g.screen=Surface((800,600));driving();g.screen.image.save(out/'82_rc5_pit_cockpit.png',optimize=True);g.camera_mode=0
        g.weekend_mode='CLASSIC';g.start_session();g.race_started=True;place(g,100,0);g.car.speed=0
        for _ in range(120):g._simulate_step(1/120,1,1,1,False,False,False,False,False,'PRACTICE',3)
        capture('80_rc5_power_turn.png','Low-speed Power Turn / actual simulated pose',driving)
    canvas=Image.new('RGB',(1620,1920),(8,16,25));d=ImageDraw.Draw(canvas);d.text((12,8),'WIRE GP RC5 | Driving Control, Pit Service & HUD',font=Font(24).font,fill=(226,242,247));d.text((12,40),'Actual offline draw calls and simulated pit service. Native SDL playtest pending.',font=Font(15).font,fill=(156,183,196))
    for i,(label,im) in enumerate(tiles):
        x=8+i%2*805;y=66+i//2*616;d.text((x,y),label,font=Font(14).font,fill=(226,242,247));canvas.paste(im,(x,y+17))
    canvas.save(out/'81_rc5_montage.png',optimize=True)
if __name__=='__main__':main()
