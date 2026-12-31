import gzip,json,math,tempfile,unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
import numpy as np
import wire_gp as w
from test_core import headless_game
from test_visual import DrawRecorder
from wgpcore.archive import load_archive,archive_paths
from wgpcore.identity import TEAMS,SHAPES,shape_point,brand_faces,emblem_edges,vector_color
from wgpcore.director import camera_anchor,interesting_target
from wgpcore.tunnel import START,END,inside,tunnel_faces
from wgpcore.replay import Recorder
from wgpcore.scenery import build_scenery

class FinalPolish(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup); self.root=Path(self.tmp.name)
    def game(self,mode=2):
        g=headless_game(self.root/'profile.json',mode=mode,ai=2,circuit=6); g.width,g.height=1024,768; g.scenery_detail=True
        g.font_xs=g.font_sm=g.font_md=g.font_lg=SimpleNamespace(render=lambda *args:SimpleNamespace(get_width=lambda:80,get_height=lambda:15))
        g.screen=SimpleNamespace(fill=lambda *a:None,blit=lambda *a:None); g.clock=SimpleNamespace(get_fps=lambda:0.)
        return g
    def test_visual_variants_stable_tags(self):
        self.assertEqual([t[0] for t in TEAMS],['FER','MCL','MER','RBR','AST','WIL','ALP','HAA','AUD','RB ']); self.assertEqual(len(w.LIVERIES),16)
        for s in SHAPES:
            self.assertEqual(shape_point((.78,.12,1.5),s),(.78,.12,1.5))
            self.assertTrue(np.isfinite(shape_point((.14,.32,1.82),s)).all())
            self.assertTrue(all(np.isfinite(pts).all() for pts,c in brand_faces((1,2,3),(5,6,7),s)))
        self.assertEqual(len({shape_point((.14,.32,1.82),s) for s in SHAPES}),4)
        self.assertEqual(vector_color((0,255,255)),(0,255,255)); self.assertGreater(max(vector_color((39,45,57))),57)
    def test_archive_roundtrip_both_formats_and_isolation(self):
        g=self.game(); r=Recorder(); path=self.root/'session-test.jsonl.gz'; meta={'circuit':'ADRIATIC','mode':'GRAND PRIX RACE','weather':'DRY','tags':['YOU',*[a.tag for a in g.ai_cars]],'livery':'PAPAYA WORKS'}
        g.weekend_mode='DRY'; g.car.strategy=w.wk.Strategy.start('SOFT',3.6,3)
        r.start_archive(path,meta)
        for i in range(4):
            g.total_session_time=i*.1; g.car.x+=1.; r.record(g,force=i==3)
        p=self.root/'replay-test.json.gz'; r.export(p,meta['circuit'],meta['mode'],meta['weather'],meta['tags'],livery='PAPAYA WORKS')
        before=g.profile.save_path.read_bytes(); original=g.car; track=g.track
        for f in (path,p):
            m,play=load_archive(f,{'ADRIATIC'}); self.assertEqual(play.bounds(),(0.,.30000000000000004)); self.assertAlmostEqual(play.sample(.15).cars[0][0]['x'],(r.frames[1].cars[0][0]['x']+r.frames[2].cars[0][0]['x'])/2)
            g._load_archive_view(f); v=g.archive_view; self.assertIsNot(v.car,original); self.assertIsNot(v.track,track); self.assertEqual(v._player_shape(),'BLADE')
            with patch.object(w,'pygame',SimpleNamespace(draw=DrawRecorder())): g.render_archive_library(.1)
            self.assertIs(g.car,original); self.assertIs(g.track,track); self.assertEqual(g.profile.save_path.read_bytes(),before)
        self.assertEqual(len(archive_paths(self.root)),2)
    def test_invalid_recording_rejected(self):
        p=self.root/'replay-bad.json.gz'
        for data in ({'format':'bogus'}, {'format':'wire-gp-replay-1','circuit':'ADRIATIC','tags':['YOU'],'frames':[{'time':0,'wet':0,'cars':[],'lights':0}]}):
            with gzip.open(p,'wt') as f: json.dump(data,f)
            with self.assertRaises(ValueError): load_archive(p,{'ADRIATIC'})
    def test_director_and_three_camera_positions(self):
        g=self.game(); a,b=g.ai_cars; a.x=a.z=0.; b.x=3.; b.z=0.; g.car.x=100.;g.car.z=100.
        self.assertIn(interesting_target([g.car,a,b]),[a,b]); a.impact_flash=1.; self.assertIs(interesting_target([g.car,a,b]),a)
        pts=[camera_anchor(g.track,780,i) for i in range(3)]; self.assertEqual(len(set(pts)),3); self.assertTrue(np.isfinite(pts).all())
    def test_tunnel_and_coastal_props(self):
        g=self.game(); t=g.track; faces=tunnel_faces(t); self.assertGreater(len(faces),100)
        self.assertTrue(inside(t,(START+END)/2)); self.assertFalse(inside(t,START-1)); self.assertFalse(inside(t,START+1,100)); self.assertTrue(all(np.isfinite(p).all() for p,c in faces))
        self.assertEqual(tunnel_faces(w.Track(w.CIRCUIT_CATALOG[0])),())
        self.assertTrue({'promenade','seawater'}<={p.kind for p in build_scenery(t)})
    def test_home_and_tunnel_render_contract(self):
        g=self.game(); g.livery_idx=7; rec=DrawRecorder()
        with patch.object(w,'pygame',SimpleNamespace(draw=rec)):
            g.render_home()
            i,pos,nrm,yaw,y,pitch,bank=g.track.sample_at_distance(START+30)
            g.car.x,g.car.z=pos; g.car.heading=yaw; g.car.y=y; g.car.pitch=pitch; g.car.roll=bank; g.track_idx=i;g.dist_along=START+30;g._snap_camera_to_car()
            for mode in (0,1):
                g.render_mode_idx=mode
                for cam in range(4): g.camera_mode=cam;g.render_world()
        self.assertFalse(rec.bad); self.assertGreater(rec.calls,100)
