"""Optional Pillow previews and original source-based explanatory plates; not SDL captures."""
from preview_scenery import ROOT,w,headless_game,Surface,Font,Draw
from PIL import Image,ImageDraw
from types import SimpleNamespace
from unittest.mock import patch
from pathlib import Path
import tempfile,math
from wgpcore.garage import SPONSORS,HELP_PAGES,aero_flap

def main():
    out=ROOT/'images'
    with tempfile.TemporaryDirectory() as tmp,patch.object(w,'pygame',SimpleNamespace(draw=Draw)):
        g=headless_game(Path(tmp)/'profile.json',ai=3,circuit=6)
        g.width,g.height=1280,720;g.livery_idx=7;g.garage_angle=.67;g.garage_spin=False;g.garage_aero=False;g.render_mode_idx=1;g.home_cursor=1;g.settings_cursor=0;g.help_page=0;g.res_idx=3;g.fullscreen=False;g.compact_hud=False;g.dynamic_fov=True;g.archive_session=False;g.scenery_detail=True;g.show_fps=True
        g.font_xs,g.font_sm,g.font_md,g.font_lg=(Font(n) for n in (13,15,20,32));g.clock=SimpleNamespace(get_fps=lambda:0.)
        def save(name,draw):
            g.screen=Surface((g.width,g.height));draw();g.screen.image.save(out/name,optimize=True)
        save('46_v193_home.png',g.render_home);save('47_v193_garage_solid.png',g.render_garage)
        g.garage_angle=2.5;g.garage_aero=True;g.render_mode_idx=0;g.livery_idx=10
        save('48_v193_garage_wire.png',g.render_garage);g.render_mode_idx=1
        save('49_v193_settings.png',g.render_settings);g.help_page=2;save('50_v193_controls.png',g.render_controls)
        g.width,g.height=800,600;g.help_page=0;save('51_v193_controls_800.png',g.render_controls);save('52_v193_settings_800.png',g.render_settings)
        # Source-based branding plate with actual swatches and actual car drawing.
        canvas=Image.new('RGB',(1500,800),(8,16,25));d=ImageDraw.Draw(canvas);d.text((20,15),'WIRE GP | GRID IDENTITY / 10 fictional teams',font=Font(25).font,fill=(210,241,247));d.text((20,50),'Actual renderer models and RGB swatches. Partners are original in-game labels.',font=Font(17).font,fill=(152,181,195))
        g.width,g.height=286,265;g._studio_offset=(0,0);g.camera_mode=0
        for i,((tag,name,primary,accent,shape),partner) in enumerate(zip(w.TEAMS,SPONSORS)):
            g.screen=Surface((286,265));g.screen.fill((20,34,45));cam=(3.6,3.4,-6.7,math.atan2(-3.6,6.7),math.atan2(3.0,7.6));g._render_gp1_car_solid(0,0,0,0,0,0,primary,accent,8,cam,shape=shape)
            x=15+i%5*296;y=84+i//5*352;canvas.paste(g.screen.image,(x,y));d.text((x+7,y+6),name,font=Font(16).font,fill=(237,246,249));d.text((x+7,y+28),shape+' / '+tag.strip(),font=Font(14).font,fill=(145,181,195));d.rectangle((x+7,y+272,x+136,y+290),fill=primary);d.rectangle((x+143,y+272,x+272,y+290),fill=accent);d.text((x+7,y+298),partner,font=Font(15).font,fill=(237,211,145));d.text((x+7,y+320),' / '.join('#%02X%02X%02X'%c for c in (primary,accent)),font=Font(14).font,fill=(155,180,195))
        canvas.save(out/'53_v193_branding_plate.png',optimize=True)
        # Technical illustration: actual X/Z geometry, front flap inset sourced from aero_flap.
        plate=Image.new('RGB',(1200,690),(13,23,32));d=ImageDraw.Draw(plate);d.text((24,18),'ACTIVE AERO | visual geometry',font=Font(25).font,fill=(224,243,248));d.text((24,55),'Game-local coordinates (metres). X/Z are discrete states, not continuous animation.',font=Font(16).font,fill=(164,186,198))
        g.width,g.height=580,420;g.render_mode_idx=1;g.dynamic_fov=False
        for i,mode in enumerate((False,True)):
            g.screen=Surface((580,420));g.screen.fill((23,35,45));cam=(3.4,2.8,6.6,math.atan2(-3.4,-6.6),math.atan2(2.3,7.4));g._render_gp1_car_solid(0,0,0,0,0,0,(255,128,24),(39,45,57),8,cam,x_mode=mode,shape='BLADE');x=12+i*596;plate.paste(g.screen.image,(x,102));d.text((x+12,110),('X-MODE / LOW DRAG' if mode else 'Z-MODE / NORMAL'),font=Font(20).font,fill=(96,235,189) if mode else (240,207,139));pts=aero_flap(mode);d.text((x+12,540),f'Front flap: y={pts[0][1]:.2f}m, z={pts[0][2]:.2f}m',font=Font(18).font,fill=(220,238,244));d.text((x+12,574),'Rear upper flap: '+('0.83 m / -2.36 m' if mode else '0.91 m / -2.33 m'),font=Font(16).font,fill=(169,194,208))
        d.text((24,635),'Visual-only display in Garage: A toggles X/Z. Driving still uses the existing assist/zone rules.',font=Font(16).font,fill=(165,192,206));plate.save(out/'54_v193_aero_guide.png',optimize=True)
        montage=Image.new('RGB',(1620,1010),(8,16,25));d=ImageDraw.Draw(montage);d.text((15,10),'WIRE GP v1.9.3 | Motorsport Identity & Final Polish',font=Font(23).font,fill=(226,242,247));d.text((15,44),'Offline game draw-call previews, not native SDL screenshots.',font=Font(16).font,fill=(156,183,196))
        for i,(label,file) in enumerate((('Home','46_v193_home.png'),('Team Garage','47_v193_garage_solid.png'),('Settings','49_v193_settings.png'),('Controls','50_v193_controls.png'))):
            x=10+i%2*805;y=70+i//2*468;d.text((x,y),label,font=Font(16).font,fill=(226,242,247));montage.paste(Image.open(out/file).resize((800,450),Image.Resampling.LANCZOS),(x,y+19))
        montage.save(out/'55_v193_montage.png',optimize=True)
if __name__=='__main__': main()
