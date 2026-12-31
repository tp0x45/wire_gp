"""RC8 real game render calls through the optional Pillow preview adapter."""
from preview_scenery import ROOT,w,Surface,Font,Draw
from validate_pitlane import place
from test_core import headless_game
from types import SimpleNamespace
from unittest.mock import patch
from pathlib import Path
from PIL import Image,ImageDraw
import tempfile,random,math

def main():
    out=ROOT/'images';tiles=[];random.seed(17)
    with tempfile.TemporaryDirectory() as tmp,patch.object(w,'pygame',SimpleNamespace(draw=Draw)):
        for i,c in enumerate(w.CIRCUIT_CATALOG):
            g=headless_game(Path(tmp)/'p.json',mode=0,ai=3,circuit=i);g.weekend_mode='DRY';g.start_session();g.race_started=True
            t=g.track
            # Mid-lap identity views, selected before a significant curve; use
            # the open waterfront on Adriatic rather than concealing it in a tunnel.
            targets={'VELOCE':.24,'ARDENNES':.32,'PACIFICA':.19,'HARBOR':.29,'HIGHLANDS':.38,'VEGAS':.20,'ADRIATIC':.42}
            dist=t.total_length*targets[c['id']];place(g,dist,0.)
            g.car.speed=62.;g.car.gear=6;g.car.rpm=11000.;g.car.assist_brake=False
            for j,a in enumerate(g.ai_cars):
                a.dist_along=(dist+24+j*22)%t.total_length;a.lat_offset=(-1 if j%2==0 else 1)*2.2;a.prev_lat=a.lat_offset;a._sync_world_pose(.016)
            g.width,g.height=800,600;g.res_idx=0;g.render_mode_idx=1;g.quality_idx=1;g.scenery_detail=True;g.compact_hud=True;g.show_fps=False;g.perf_overlay=False;g.fullscreen=False;g.camera_mode=0
            g.font_xs,g.font_sm,g.font_md,g.font_lg=(Font(n) for n in (13,15,20,32));g.clock=SimpleNamespace(get_fps=lambda:0.);g.wheel_mgr=SimpleNamespace(active_analog=False,device_name='OFFLINE')
            g._snap_camera_to_car();g.screen=Surface((800,600));g.render_world();g.render_hud()
            name=f'{93+i:02d}_rc8_{c["id"].lower()}.png';g.screen.image.save(out/name,optimize=True);tiles.append((c['id'],g.screen.image.copy()))
            if c['id']=='ADRIATIC':
                # second actual coastal/straight scene, with visible race infrastructure
                place(g,-65.,0.);g._snap_camera_to_car();g.screen=Surface((800,600));g.render_world();g.render_hud();g.screen.image.save(out/'100_rc8_adriatic_straight.png',optimize=True);tiles.append(('ADRIATIC | pit straight',g.screen.image.copy()))
    canvas=Image.new('RGB',(1224,4*474+66),(14,21,30));d=ImageDraw.Draw(canvas);d.text((16,9),'WIRE GP RC8 | Circuit Design',font=Font(23).font,fill=(234,243,250));d.text((16,39),'Actual offline game render calls at staged poses; not native SDL screenshots.',font=Font(14).font,fill=(158,181,196))
    for j,(name,im) in enumerate(tiles):
        x=12+(j%2)*606;y=66+(j//2)*474;d.text((x,y),name,font=Font(15).font,fill=(234,243,250));canvas.paste(im.resize((600,450),Image.Resampling.LANCZOS),(x,y+22))
    canvas.save(out/'101_rc8_montage.png',optimize=True)
if __name__=='__main__':main()
