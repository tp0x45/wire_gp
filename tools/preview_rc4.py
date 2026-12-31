"""Actual panel draw calls through Pillow; illustrative simulated USB devices, not SDL screenshots."""
from preview_scenery import ROOT,w,headless_game,Surface,Font,Draw
from types import SimpleNamespace
from unittest.mock import patch
from pathlib import Path
from PIL import Image,ImageDraw
import tempfile
from wgpcore.input_devices import ControllerManager

class Device:
    def __init__(self,name,axes): self.name=name;self.axes=axes
    def init(self): pass
    def get_name(self): return self.name
    def get_guid(self): return 'demo-'+self.name
    def get_numaxes(self): return len(self.axes)
    def get_axis(self,i): return self.axes[i]
    def get_numbuttons(self): return 8
    def get_button(self,i): return False

def main():
    out=ROOT/'images'; wheel=Device('Demo Racing Wheel',[.35]);pedals=Device('Demo USB Pedals',[-.4,-.65]);devs=[wheel,pedals]
    manager=ControllerManager(SimpleNamespace(init=lambda:None,get_count=lambda:len(devs),Joystick=lambda i:devs[i])); a,b=manager.devices
    cfg={'enabled':True,'axes':{'steering':{'device':a,'index':0,'rest':0,'left':-1,'full':1},'throttle':{'device':b,'index':0,'rest':1,'full':-1},'brake':{'device':b,'index':1,'rest':-1,'full':1}},'buttons':{k:{'device':a,'index':i} for i,k in enumerate(('aero','boost','gear_up','gear_down','camera'))}}
    manager.apply(cfg)
    with tempfile.TemporaryDirectory() as tmp,patch.object(w,'pygame',SimpleNamespace(draw=Draw)):
        g=headless_game(Path(tmp)/'profile.json',ai=19,circuit=0);g.width,g.height=800,600;g.wheel_mgr=manager;g.font_xs,g.font_sm,g.font_md,g.font_lg=(Font(n) for n in (13,15,20,32));g.livery_idx=7;g.home_cursor=g.HOME_ITEMS.index('CONTROLLER SETUP');g.home_panel=None;g.screen=Surface((800,600));g.render_home();g.screen.image.save(out/'71_rc4_home.png',optimize=True)
        g._open_controller();g.controller_cursor=3;g.controller_device=1;g.controller_message='Demo calibrated inputs (simulated USB devices).';g.screen=Surface((800,600));g.render_controller();g.screen.image.save(out/'72_rc4_controller.png',optimize=True)
        g.controller_capture={'action':'steering','device':a,'stage':'right'};g.controller_cursor=2;g.controller_device=0;g.controller_message='Turn fully RIGHT and press Enter.';g.screen=Surface((800,600));g.render_controller();g.screen.image.save(out/'73_rc4_calibration.png',optimize=True)
    canvas=Image.new('RGB',(1620,666),(8,16,25));d=ImageDraw.Draw(canvas);d.text((12,8),'WIRE GP RC4 | Analog Driving & Controller Support',font=Font(23).font,fill=(226,242,247));d.text((12,38),'Offline actual draw calls with simulated devices; physical hardware validation pending.',font=Font(15).font,fill=(156,183,196));canvas.paste(Image.open(out/'71_rc4_home.png'),(5,60));canvas.paste(Image.open(out/'72_rc4_controller.png'),(815,60));canvas.save(out/'74_rc4_montage.png',optimize=True)
if __name__=='__main__': main()
