"""Optional staged RC screen previews; native --smoke-test provides SDL captures separately."""
from preview_scenery import ROOT,w,headless_game,Surface,Font,Draw
from PIL import Image,ImageDraw
from types import SimpleNamespace
from unittest.mock import patch
from pathlib import Path
import tempfile

def main():
    out=ROOT/'images'; items=[]
    with tempfile.TemporaryDirectory() as tmp,patch.object(w,'pygame',SimpleNamespace(draw=Draw)):
        g=headless_game(Path(tmp)/'profile.json',ai=19,circuit=6)
        g.width,g.height=1280,720;g.livery_idx=7;g.garage_angle=.67;g.garage_spin=False;g.garage_aero=False;g.render_mode_idx=1;g.home_cursor=0;g.settings_cursor=0;g.help_page=0;g.res_idx=3;g.fullscreen=False;g.compact_hud=False;g.dynamic_fov=True;g.archive_session=False;g.scenery_detail=True;g.show_fps=False
        g.font_xs,g.font_sm,g.font_md,g.font_lg=(Font(n) for n in (13,15,20,32));g.clock=SimpleNamespace(get_fps=lambda:0.)
        g.wheel_mgr=SimpleNamespace(active_analog=False,device_name='OFFLINE');g.menu_cursor=0;g.reset_confirm_timer=0.;g.status_flash_timer=0.
        def capture(name,label,draw):
            g.screen=Surface((g.width,g.height));draw();g.screen.image.save(out/name,optimize=True);items.append((label,g.screen.image.copy()))
        capture('56_rc1_home.png','Home',g.render_home);capture('57_rc1_setup.png','Race Weekend',g.render_setup_menu)
        capture('58_rc1_controls.png','Controls',g.render_controls)
        g.camera_mode=0;g.car.speed=0.;g.race_started=True
        def driving():g.render_world();g.render_hud()
        capture('59_rc1_adriatic_grid.png','Adriatic / 20-car grid',driving)
    canvas=Image.new('RGB',(1620,1010),(8,16,25));d=ImageDraw.Draw(canvas);d.text((15,10),'WIRE GP v'+w.VERSION+' | Release Candidate',font=Font(23).font,fill=(226,242,247));d.text((15,44),'Staged actual game draw calls via Pillow (not native SDL captures).',font=Font(16).font,fill=(156,183,196))
    for i,(label,im) in enumerate(items):
        x=10+i%2*805;y=70+i//2*468;d.text((x,y),label,font=Font(16).font,fill=(226,242,247));canvas.paste(im.resize((800,450),Image.Resampling.LANCZOS),(x,y+19))
    canvas.save(out/'60_rc1_montage.png',optimize=True)
if __name__=='__main__': main()
