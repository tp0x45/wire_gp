import math,tempfile,unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
import numpy as np
import wire_gp as w
from wgpcore.garage import SETTINGS,HELP_PAGES,SPONSORS,aero_flap,close_detail_faces,sponsor_for
from test_core import headless_game
from test_visual import DrawRecorder

class GarageTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory(); self.addCleanup(tmp.cleanup); self.path=Path(tmp.name)/'profile.json'
        self.g=headless_game(self.path); g=self.g
        g.width,g.height=800,600; g.screen=SimpleNamespace(fill=lambda *a:None,blit=lambda *a:None)
        g.font_xs=g.font_sm=g.font_md=g.font_lg=SimpleNamespace(render=lambda *a:SimpleNamespace(get_width=lambda:80,get_height=lambda:15))
        g.home_cursor=0;g.home_panel=None;g.settings_cursor=0;g.help_page=0;g.livery_idx=0;g.garage_saved=0;g.garage_angle=.55;g.garage_spin=True;g.garage_aero=False;g.fullscreen=False
        g.compact_hud=False;g.dynamic_fov=False;g.archive_session=False;g.scenery_detail=True;g.show_fps=True;g.in_setup_menu=True
        self.keys=SimpleNamespace(**{'K_'+k:i for i,k in enumerate(('UP','DOWN','LEFT','RIGHT','RETURN','ESCAPE','F1','f','F11','F12','SPACE','a','v','x','F10'))},draw=DrawRecorder())
    def test_all_settings_and_record_preservation(self):
        g=self.g;g.profile.update_lap_record('VELOCE',42.,True)
        with patch.object(g,'_apply_display') as display:
            for label,key in SETTINGS: g._change_setting(key,1); self.assertIsInstance(g._setting_value(key),str)
            self.assertEqual(display.call_count,2)
        data=w.ProfileSaveManager(self.path).data
        self.assertEqual(data['records']['VELOCE']['race'],42.); self.assertFalse(data['settings']['show_fps']);self.assertFalse(data['settings']['muted']); self.assertEqual(data['settings']['res_idx'],1)
    def test_garage_cancel_and_confirm(self):
        g=self.g;k=self.keys
        with patch.object(w,'pygame',k):
            g.home_cursor=g.HOME_ITEMS.index('TEAM GARAGE');g._home_key(k.K_RETURN)
            g._panel_key(k.K_RIGHT);g._panel_key(k.K_v)
            self.assertEqual(w.ProfileSaveManager(self.path).data['settings']['livery_idx'],0)
            g._panel_key(k.K_ESCAPE); self.assertEqual(g.livery_idx,0)
            g._home_key(k.K_RETURN);g._panel_key(k.K_LEFT);g._panel_key(k.K_RETURN)
            self.assertEqual(w.ProfileSaveManager(self.path).data['settings']['livery_idx'],15)
    def test_settings_and_controls_navigation(self):
        g=self.g;k=self.keys
        with patch.object(w,'pygame',k):
            g.home_cursor=g.HOME_ITEMS.index('SETTINGS');g._home_key(k.K_RETURN);g._panel_key(k.K_UP);self.assertEqual(g.settings_cursor,len(SETTINGS)-1)
            g._panel_key(k.K_RETURN);self.assertFalse(g.show_fps);g._panel_key(k.K_ESCAPE)
            g._home_key(k.K_F1);g._panel_key(k.K_LEFT);self.assertEqual(g.help_page,len(HELP_PAGES)-1);g._panel_key(k.K_F1);self.assertIsNone(g.home_panel)
    def test_all_panel_render_contracts(self):
        g=self.g;k=self.keys
        with patch.object(w,'pygame',k):
            for g.width,g.height in ((800,600),(1920,1080)):
                g.render_home();g.render_settings()
                for g.help_page in range(len(HELP_PAGES)):g.render_controls()
                for g.render_mode_idx in (0,1):
                    for g.livery_idx in range(len(w.LIVERIES)):
                        g.render_garage(.2)
                        self.assertEqual(g._studio_offset,(0,0))
        self.assertFalse(k.draw.bad);self.assertGreater(k.draw.calls,100)
    def test_geometry_and_branding(self):
        self.assertEqual(len(set(SPONSORS)),10);self.assertEqual(sponsor_for('VECTOR'),'WIRE GP')
        self.assertNotEqual(aero_flap(True),aero_flap(False));self.assertTrue(np.isfinite(aero_flap(True)).all())
        for shape in ('ARROW','BLADE','SCULPT'):
            self.assertTrue(all(np.isfinite(p).all() for p,c in close_detail_faces((255,0,0),(0,255,0),shape)))
        self.assertEqual(close_detail_faces((1,2,3),(4,5,6),'CLASSIC'),[])
