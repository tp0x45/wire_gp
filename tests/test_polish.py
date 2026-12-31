"""Presentation-only regression tests, independent of native SDL."""
import gzip, json, tempfile, unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
import numpy as np
import wire_gp as w
from test_core import headless_game
from test_visual import DrawRecorder
from wgpcore.presentation import LIVERIES, RESOLUTIONS, focal_length, map_points, rear_number_edges
from wgpcore.replay import Recorder
from wgpcore.scenery import build_scenery

class PolishTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.path=Path(self.tmp.name)/'profile.json'
    def test_preferences_and_classic_records(self):
        p=w.ProfileSaveManager(self.path); p.update_lap_record('ADRIATIC',72.,False)
        p.data['settings'].update(res_idx=5,livery_idx=4,compact_hud=True,dynamic_fov=True,archive_session=True); p.save()
        p=w.ProfileSaveManager(self.path); self.assertEqual(p.get_record('ADRIATIC')[0],72.)
        self.assertEqual(p.data['settings']['res_idx'],5); self.assertEqual(p.data['settings']['livery_idx'],4)
        self.assertTrue(p.data['settings']['archive_session']); self.assertTrue(p.data['settings']['compact_hud'])
        self.assertEqual(p.data['physics_revision'],w.phys.REVISION); self.assertEqual(p.data['track_revision'],2)
    def test_focal_preserves_vertical_scale_and_optional_widening(self):
        self.assertAlmostEqual(focal_length(600),576.); self.assertAlmostEqual(focal_length(720),691.2)
        self.assertEqual(focal_length(720,95,False),focal_length(720)); self.assertAlmostEqual(focal_length(720,95,True),.92*focal_length(720))
        self.assertEqual(RESOLUTIONS[:3],((800,600),(1024,768),(1280,960)))
    def test_map_fits_all_tracks(self):
        for c in w.CIRCUIT_CATALOG:
            t=w.Track(c); xy=np.array(map_points(t.points,(10,20,300,180)))
            self.assertTrue((xy[:,0]>=10-1e-8).all() and (xy[:,0]<=310+1e-8).all()); self.assertTrue((xy[:,1]>=20-1e-8).all() and (xy[:,1]<=200+1e-8).all())
    def test_liveries_numbers_and_adriatic_walls(self):
        self.assertEqual(len({x[0] for x in LIVERIES}),16)
        self.assertEqual([x[0] for x in LIVERIES[:6]],["VECTOR","ADRIATIC","SCARLET","MIDNIGHT","EMERALD","SILVER"])
        for i in range(21): self.assertTrue(np.isfinite(rear_number_edges(i)).all())
        t=w.Track(w.CIRCUIT_CATALOG[-1],0); self.assertTrue(any(p.kind=='stonewall' for p in build_scenery(t)))
    def test_rolling_export_and_full_archive(self):
        g=headless_game(self.path,ai=2,circuit=6); r=Recorder(hz=10,seconds=1)
        target=self.path.parent/'full.jsonl.gz'; r.start_archive(target,{'circuit':'ADRIATIC','tags':['YOU','A','B']})
        for i in range(31): g.total_session_time=i/10; r.record(g,force=i==30)
        self.assertIsNone(r.archive); self.assertEqual(len(r.frames),11)
        with gzip.open(target,'rt') as f: records=[json.loads(line) for line in f]
        self.assertEqual(records[0]['format'],'wire-gp-session-1'); self.assertEqual(len(records),32); self.assertEqual(records[1]['time'],0.)
        target2=self.path.parent/'rolling.json.gz'; r.export(target2,'ADRIATIC','GRAND PRIX RACE','CLASSIC',['YOU','A','B'])
        with gzip.open(target2,'rt') as f: data=json.load(f)
        self.assertEqual(len(data['frames']),11); self.assertEqual(data['frames'][0]['time'],2.)
        self.assertEqual(len(data['frames'][0]['cars']),3)
    def test_menu_key_context_and_rendering(self):
        g=headless_game(self.path,ai=2,circuit=6); g.width,g.height=1280,720; g.screen=SimpleNamespace(fill=lambda *a:None,blit=lambda *a:None)
        g.font_xs=g.font_sm=g.font_md=g.font_lg=SimpleNamespace(render=lambda *args:SimpleNamespace(get_width=lambda:80,get_height=lambda:15))
        g.wheel_mgr=SimpleNamespace(active_analog=False,device_name='TEST'); g.clock=SimpleNamespace(get_fps=lambda:0.); g.scenery_detail=True; g.menu_cursor=1; g.reset_confirm_timer=0.; g.status_flash_timer=0.; g.in_setup_menu=True
        rec=DrawRecorder(); mock=SimpleNamespace(draw=rec,K_f=1,K_F11=2,K_F12=3,K_h=4,K_i=5,K_o=6,K_u=7,K_F9=8,K_F4=9,K_F5=10)
        with patch.object(w,'pygame',mock):
            self.assertTrue(g._presentation_key(mock.K_i)); self.assertEqual(g.livery_idx,1)
            self.assertTrue(g._presentation_key(mock.K_F4)); self.assertTrue(g.dynamic_fov)
            self.assertTrue(g._presentation_key(mock.K_F5)); self.assertTrue(g.archive_session)
            g.render_setup_menu(); g._presentation_key(mock.K_o)
            with patch.object(g,"_render_about",wraps=g._render_about) as about:
                g.render_setup_menu(); about.assert_called_once()
            g._presentation_key(mock.K_o)
            g.in_setup_menu=False; self.assertFalse(g._presentation_key(mock.K_F4)); self.assertFalse(g._presentation_key(mock.K_F5))
            self.assertTrue(g._presentation_key(mock.K_h)); self.assertTrue(g.compact_hud)
            for style in (0,1):
                g.render_mode_idx=style; g.camera_mode=0; g.render_world(); g.render_hud()
        self.assertFalse(rec.bad); self.assertGreater(rec.calls,100)
    def test_archive_closes_on_duplicate_final_frame(self):
        g=headless_game(self.path,ai=0); r=Recorder(); target=self.path.parent/'a.jsonl.gz'; r.start_archive(target,{})
        r.record(g); r.record(g,force=True); self.assertIsNone(r.archive)
