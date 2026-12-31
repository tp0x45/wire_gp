"""Offline actual game draw calls at the endpoint of the Adriatic numerical test."""
from preview_scenery import ROOT,w,Surface,Font,Draw
from validate_powertrain import drive
from types import SimpleNamespace
from unittest.mock import patch
from pathlib import Path
from PIL import Image,ImageDraw
import tempfile

def main():
    tiles=[];out=ROOT/'images'
    with tempfile.TemporaryDirectory() as tmp,patch.object(w,'pygame',SimpleNamespace(draw=Draw)):
        def capture(g,r):
            g.width,g.height=800,600;g.render_mode_idx=1;g.res_idx=0;g.quality_idx=0;g.scenery_detail=False;g.compact_hud=False;g.show_fps=False;g.perf_overlay=False;g.fullscreen=False
            g.font_xs,g.font_sm,g.font_md,g.font_lg=(Font(n) for n in (13,15,20,32));g.clock=SimpleNamespace(get_fps=lambda:0.);g.wheel_mgr=SimpleNamespace(active_analog=False,device_name='OFFLINE')
            g.camera_mode=0 if not r['boost'] else 2;g._snap_camera_to_car();g.screen=Surface((800,600));g.render_world();g.render_hud()
            name='90_rc7_adriatic_no_ers.png' if not r['boost'] else '91_rc7_adriatic_ers.png';g.screen.image.save(out/name,optimize=True);tiles.append((f'{r["final_kmh"]:.1f} km/h | G{r["gear"]} | '+('ERS held' if r['boost'] else 'No ERS'),g.screen.image.copy()))
        for boost in (False,True):drive(Path(tmp)/'profile.json',boost,'CLASSIC',capture)
    canvas=Image.new('RGB',(1620,686),(8,16,25));d=ImageDraw.Draw(canvas);d.text((12,8),'WIRE GP RC7 | Powertrain & Driving Dynamics',font=Font(24).font,fill=(226,242,247));d.text((12,40),'Actual simulation endpoint and offline game draw calls; native SDL playtest pending.',font=Font(15).font,fill=(156,183,196))
    for i,(label,im) in enumerate(tiles):x=8+i*805;d.text((x,62),label,font=Font(14).font,fill=(226,242,247));canvas.paste(im,(x,78))
    canvas.save(out/'92_rc7_montage.png',optimize=True)
if __name__=='__main__':main()
