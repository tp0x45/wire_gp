import unittest,tempfile
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
from wgpcore.input_devices import *
import wire_gp as w
from test_core import headless_game
from test_visual import DrawRecorder

class Device:
    def __init__(self,name,axes,buttons=5): self.name=name;self.axes=list(axes);self.buttons=[False]*buttons
    def init(self): pass
    def get_name(self): return self.name
    def get_guid(self): return self.name+'-guid'
    def get_numaxes(self): return len(self.axes)
    def get_numbuttons(self): return len(self.buttons)
    def get_axis(self,i): return self.axes[i]
    def get_button(self,i): return self.buttons[i]
class Backend:
    def __init__(self,*devices): self.devices=list(devices)
    def init(self): pass
    def get_count(self): return len(self.devices)
    def Joystick(self,i): return self.devices[i]

def setup():
    wheel=Device('Wheel',[0]);pedals=Device('Pedals',[1,-1]);backend=Backend(wheel,pedals); mgr=ControllerManager(backend)
    a,b=mgr.devices
    cfg=sanitize({'enabled':True,'axes':{'steering':{'device':a,'index':0,'left':-1,'rest':0,'full':1},'throttle':{'device':b,'index':0,'rest':1,'full':-1},'brake':{'device':b,'index':1,'rest':-1,'full':1}},'buttons':{'boost':{'device':a,'index':1}}})
    return wheel,pedals,backend,mgr,cfg

class ControllerTests(unittest.TestCase):
    def test_normalization(self):
        self.assertEqual(pedal(1,1,-1,.02),0); self.assertEqual(pedal(-1,1,-1,.02),1)
        self.assertEqual(steering(.8,.8,.1,-.9,.03,1),-1); self.assertEqual(steering(-.9,.8,.1,-.9,.03,1),1)
        self.assertEqual(steering(.02,-1,0,1,.03,1),0); self.assertLess(steering(.5,-1,0,1,0,2),.5)
        self.assertAlmostEqual(steering(.45,-.7,.1,.8,0,1),.5)
    def test_capture_rejects_noise_and_ambiguity(self):
        self.assertEqual(capture_axis([0,1,0],[0,-1,.02]),1)
        for end in ([.1,.1],[.8,.9],[1]):
            with self.assertRaises(ValueError): capture_axis([0,0],end)
    def test_multi_device_arm_and_disconnect(self):
        wheel,pedals,backend,m,cfg=setup();m.apply(cfg);pedals.axes[0]=-1
        self.assertEqual(m.read_controls(),NEUTRAL); self.assertFalse(m.active_analog)
        pedals.axes[0]=1;m.read_controls();self.assertTrue(m.active_analog)
        wheel.axes[0]=.5;pedals.axes[:]=[-1,1];wheel.buttons[1]=True
        self.assertEqual(m.read_controls()[1:3],(1,1));self.assertTrue(m.read_controls()[4]);self.assertGreater(m.read_controls()[0],0)
        backend.devices.pop();m.rescan();self.assertEqual(m.read_controls(),NEUTRAL);self.assertFalse(m.active_analog)
        backend.devices.append(pedals);m.rescan();self.assertEqual(m.read_controls(),NEUTRAL)
        wheel.axes[0]=0;pedals.axes[:]=[1,-1];wheel.buttons[1]=False;m.read_controls();self.assertTrue(m.active_analog)
    def test_shared_axis_and_conflict(self):
        wheel,pedals,backend,m,cfg=setup(); b=cfg['axes']['brake'];b.update(index=0,rest=0,full=1);cfg['axes']['throttle'].update(rest=0,full=-1)
        self.assertIsNone(mapping_conflict(cfg));pedals.axes[0]=0;m.apply(cfg);m.read_controls();pedals.axes[0]=.8
        self.assertEqual(m.read_controls()[1],0);self.assertGreater(m.read_controls()[2],.7)
        cfg['axes']['brake']['full']=-1; self.assertIsNotNone(mapping_conflict(cfg));m.apply(cfg);self.assertEqual(m.read_controls(),NEUTRAL)
    def test_invalid_profile_and_keyboard_default(self):
        self.assertFalse(sanitize(None)['enabled']);self.assertEqual(sanitize({'enabled':'true','steer_exponent':10**1000,'axes':{'steering':[]}}),sanitize(None))
        _,_,_,m,cfg=setup();m.apply(cfg);m.read_controls();m.apply(None);self.assertEqual(m.read_controls(),NEUTRAL)
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'p.json';profile=w.ProfileSaveManager(p);profile.update_lap_record('VELOCE',42.,True);profile.data['settings']['controller']=cfg;profile.save()
            loaded=w.ProfileSaveManager(p);self.assertEqual(loaded.data['settings']['controller'],cfg);self.assertEqual(loaded.get_record('VELOCE')[1],42.)
    def test_controller_panel_calibration_save_cancel_and_render(self):
        wheel,pedals,backend,m,cfg=setup()
        with tempfile.TemporaryDirectory() as tmp:
            g=headless_game(Path(tmp)/'p.json');g.wheel_mgr=m;g.width,g.height=800,600
            g.screen=SimpleNamespace(fill=lambda *a:None,blit=lambda *a:None);g.font_xs=g.font_sm=g.font_md=g.font_lg=SimpleNamespace(render=lambda *a:SimpleNamespace(get_width=lambda:80,get_height=lambda:15));g.home_cursor=g.HOME_ITEMS.index('CONTROLLER SETUP')
            k=SimpleNamespace(**{'K_'+name:i for i,name in enumerate(('UP','DOWN','LEFT','RIGHT','RETURN','ESCAPE','f','F11','F12','j','BACKSPACE','F1'))},draw=DrawRecorder())
            with patch.object(w,'pygame',k):
                g._home_key(k.K_RETURN);g._controller_key(k.K_RETURN);self.assertTrue(g.controller_draft['enabled']);self.assertFalse(m.config['enabled']);g._controller_key(k.K_ESCAPE);self.assertFalse(m.config['enabled'])
                g._open_controller();g.controller_cursor=2;g._controller_key(k.K_RETURN);g._controller_key(k.K_RETURN);wheel.axes[0]=-1;g._controller_key(k.K_RETURN);wheel.axes[0]=1;g._controller_key(k.K_RETURN);wheel.axes[0]=0
                self.assertEqual(g.controller_draft['axes']['steering'],cfg['axes']['steering'])
                g.controller_device=1;g.controller_cursor=3;g._controller_key(k.K_RETURN);g._controller_key(k.K_RETURN);pedals.axes[0]=-1;g._controller_key(k.K_RETURN);pedals.axes[0]=1
                g.controller_cursor=4;g._controller_key(k.K_RETURN);g._controller_key(k.K_RETURN);pedals.axes[1]=1;g._controller_key(k.K_RETURN);pedals.axes[1]=-1
                g.controller_device=0;g.controller_cursor=6;g._controller_key(k.K_RETURN);wheel.buttons[1]=True;g._controller_key(k.K_RETURN);wheel.buttons[1]=False
                g.controller_cursor=0;g._controller_key(k.K_RETURN);g.render_controller();g.width,g.height=1920,1080;g.render_controller();g.controller_cursor=13;g._controller_key(k.K_RETURN)
                self.assertEqual(m.config,cfg);self.assertIsNone(g.home_panel);self.assertEqual(w.ProfileSaveManager(g.profile.save_path).data['settings']['controller'],cfg);self.assertFalse(k.draw.bad)
