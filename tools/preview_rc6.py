"""Actual offline game draw calls; use Pillow, not native SDL or a concept image."""
from preview_scenery import ROOT,w,Surface,Font,Draw
from validate_pitlane import setup,place,drive
from types import SimpleNamespace
from unittest.mock import patch
from pathlib import Path
from PIL import Image,ImageDraw
import tempfile
from wgpcore import pitlane as pl

def main():
    tiles=[];out=ROOT/'images'
    with tempfile.TemporaryDirectory() as tmp,patch.object(w,'pygame',SimpleNamespace(draw=Draw)):
        g=setup(Path(tmp)/'profile.json',0);g.width,g.height=800,600;g.render_mode_idx=1;g.res_idx=0;g.quality_idx=0;g.scenery_detail=False;g.compact_hud=True;g.show_fps=True;g.perf_overlay=False;g.fullscreen=False
        g.font_xs,g.font_sm,g.font_md,g.font_lg=(Font(n) for n in (13,15,20,32));g.clock=SimpleNamespace(get_fps=lambda:0.);g.wheel_mgr=SimpleNamespace(active_analog=False,device_name='OFFLINE')
        def capture(name,label,cam=0,quality=0,rm=1):
            old=g.camera_mode,g.quality_idx,g.render_mode_idx;g.camera_mode=cam;g.quality_idx=quality;g.render_mode_idx=rm;g._snap_camera_to_car()
            g.screen=Surface((800,600));g.render_world();g.render_hud();g.screen.image.save(out/name,optimize=True);tiles.append((label,g.screen.image.copy()));g.camera_mode,g.quality_idx,g.render_mode_idx=old
        seen=set()
        def sample(g,s):
            st=g.car.strategy
            for name,label,condition,cam,q,rm in [
                ('83_rc6_entry.png','Pit entry: left before timing line',-208<s<-202,0,0,1),
                ('84_rc6_fastlane.png','Separated fast lane / physical wall',-40<s<-35,0,0,1),
                ('85_rc6_box.png','Approach player box 10',95<s<100,0,0,1),
                ('86_rc6_tv_service.png','TV pit camera / actual service countdown',0.8<st.service_remaining<1.8,3,2,1),
                ('87_rc6_fitted.png','SOFT fitted / actual completed service',st.stops==1,0,0,1),
                ('88_rc6_exit.png','Pit exit / Wireframe',205<s<212 and st.stops==1,0,0,0)]:
                if condition and name not in seen:
                    seen.add(name);capture(name,label,cam,q,rm)
        r=drive(g,sample);assert r['stops']==1 and len(seen)==6
    canvas=Image.new('RGB',(1620,1920),(8,16,25));d=ImageDraw.Draw(canvas);d.text((12,8),'WIRE GP RC6 | Pit Lane & Race Strategy',font=Font(24).font,fill=(226,242,247));d.text((12,40),'Actual offline draw calls; continuous test-driver entry, tyre service and exit. SDL playtest pending.',font=Font(15).font,fill=(156,183,196))
    for i,(label,im) in enumerate(tiles):
        x=8+i%2*805;y=66+i//2*616;d.text((x,y),label,font=Font(14).font,fill=(226,242,247));canvas.paste(im,(x,y+17))
    canvas.save(out/'89_rc6_montage.png',optimize=True)
if __name__=='__main__':main()
