"""Offline Pillow previews of real draw calls, not native screenshots or FPS tests."""
from preview_scenery import ROOT,w,headless_game,Surface,Font,Draw
from PIL import Image,ImageDraw
from types import SimpleNamespace
from unittest.mock import patch
from pathlib import Path
import tempfile

def main():
    out=ROOT/'images'; tiles=[]
    with tempfile.TemporaryDirectory() as tmp,patch.object(w,'pygame',SimpleNamespace(draw=Draw)):
        g=headless_game(Path(tmp)/'profile.json',ai=19,circuit=0);g.width,g.height=800,600;g.render_mode_idx=1;g.res_idx=0;g.fullscreen=False;g.compact_hud=False;g.dynamic_fov=False;g.archive_session=False;g.scenery_detail=True;g.show_fps=False;g.perf_overlay=False;g.render_scale_idx=0;g.settings_cursor=7;g.adaptive_quality=True;g.quality_idx=1;g.muted=False
        g.font_xs,g.font_sm,g.font_md,g.font_lg=(Font(n) for n in (13,15,20,32));g.clock=SimpleNamespace(get_fps=lambda:0.);g.wheel_mgr=SimpleNamespace(active_analog=False,device_name='OFFLINE')
        def capture(name,label,fn):
            g.screen=Surface((g.width,g.height));fn();g.screen.image.save(out/name,optimize=True);tiles.append((label,g.screen.image.copy()))
        capture('66_rc3_settings.png','Graphics settings / 800 x 600',g.render_settings)
        g.quality_idx=0;g.camera_mode=0;g.car.speed=0.;g.race_started=True
        def driving():g.render_world();g.render_hud()
        capture('67_rc3_low_solid.png','LOW / Solid / 20 cars',driving)
        g.quality_idx=3;capture('68_rc3_ultra_solid.png','ULTRA / Solid / same grid',driving)
        g.quality_idx=0;g.render_mode_idx=0;capture('69_rc3_low_wire.png','LOW / Wireframe / same grid',driving)
    canvas=Image.new('RGB',(1620,1300),(8,16,25));d=ImageDraw.Draw(canvas);d.text((12,8),'WIRE GP '+w.VERSION+' | Driving experience / adaptive quality',font=Font(22).font,fill=(226,242,247));d.text((12,39),'Offline actual draw calls; scaling and FPS require native SDL. All car grids unchanged.',font=Font(15).font,fill=(156,183,196))
    for i,(label,im) in enumerate(tiles):
        x=10+i%2*805;y=68+i//2*615;d.text((x,y),label,font=Font(15).font,fill=(226,242,247));canvas.paste(im,(x,y+17))
    canvas.save(out/'70_rc3_montage.png',optimize=True)
if __name__=='__main__':main()
