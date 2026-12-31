"""RC6 alternative route regressions, no SDL needed."""
import math, tempfile, unittest, sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
import numpy as np
import wire_gp as w
from wgpcore import pitlane as pl, weekend as wk
from wgpcore.archive import load_archive
from wgpcore.replay import Recorder
from test_visual import DrawRecorder
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from validate_pitlane import setup,place,drive,queue

class PitLaneTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.path=Path(self.tmp.name)/'p.json'
    def test_geometry_all_tracks(self):
        for c in w.CIRCUIT_CATALOG:
            t=w.Track(c);base=t.points.copy();t.configure_pit('DRY');p=t.pit
            self.assertTrue(np.array_equal(t.points,base)); self.assertEqual(len(t.pit_mesh[2]),10)
            self.assertEqual(len([o for o in t.environment.obstacles if o.kind=='pit wall']),1)
            for s in range(int(pl.ENTRY),int(pl.EXIT)+1,2):
                lat=p.fast_lat(s);x,y,z=p.point(t,s,lat);i,_,_,h,*_=t.sample_at_distance(s);_,l,d=t.project_point(x,z,i)
                self.assertLess(abs(p.signed(d)-s),.3);self.assertLess(abs(l-lat),.3)
                self.assertFalse(list(t.environment.contacts(x,z,y,h)),(c['id'],s))
            for s in pl.BOXES:
                x,y,z=p.point(t,s,pl.SERVICE);_,_,_,h,*_=t.sample_at_distance(s)
                self.assertFalse(list(t.environment.contacts(x,z,y,h)))
            self.assertFalse(p.contains(120,6.35));self.assertTrue(p.in_box(120,pl.SERVICE,120));self.assertFalse(p.in_box(120,pl.FAST,120))
            self.assertFalse(w.Track(c).pit)
    def test_player_service_and_exit(self):
        for i in range(7):
            g=setup(self.path,i,weather='WET' if i%2 else 'DRY');r=drive(g)
            self.assertTrue(r['visited']);self.assertEqual(r['stops'],1);self.assertEqual(r['compound'],'SOFT');self.assertGreaterEqual(r['exit_s'],248);self.assertEqual(r['damage'],0)
    def test_two_ai_shared_box(self):
        r=queue(self.path,n=2);self.assertEqual(r['completed'],2);self.assertEqual(r['exited'],2);self.assertTrue(r['all_hard'])
    def test_wall_and_limiter_without_request(self):
        g=setup(self.path,3);p=g.track.pit;g.track.pit_reservations[g.car.strategy.box]=g.car;g.reset_car();self.assertEqual(g.car.strategy.box,pl.BOXES[-1]);self.assertFalse(g.track.pit_reservations);place(g,50,pl.WALL+.7);c=g.car;c.crash_mode_enabled=True;c.heading-=math.pi/2;c.speed=20;g._resolve_environment();self.assertTrue(abs(g.lat_offset-pl.WALL)>.4)
        place(g,50,pl.FAST);c.speed=30.;c.pedal_throttle=1.;c.strategy.requested=False
        for _ in range(120):c.update(1/120,1,0,0,True,False,True,False,False,g.track,g.track_idx,pl.FAST,50,True)
        self.assertLess(c.speed,23.);self.assertEqual(c.ers_power_kw,0.)
    def test_timing_crossing_valid_for_count_not_best(self):
        g=setup(self.path);t=g.lap_tracker;length=g.track.total_length
        t.started=True;t.sector=3;t.position=length-.25;t.previous=length-.25;t.elapsed=60.
        place(g,.25,pl.FAST);g.total_session_time=60.1;g._update_race_timing(.1,'PRACTICE',3)
        self.assertEqual(t.completed,1);self.assertIsNone(g.best_lap_time);self.assertIsNone(g.last_lap_time)
    def test_replay_revision_old_and_new(self):
        g=setup(self.path);r=Recorder();g.total_session_time=1;r.record(g);g.total_session_time=2;r.record(g)
        for rev in (0,1):
            p=self.path.parent/f'replay-{rev}.json.gz';metadata={'pit_revision':1} if rev else {}
            r.export(p,g.track.circuit_def['id'],'PRACTICE','DRY',['YOU'],**metadata)
            g._load_archive_view(p);self.assertEqual(g.archive_view.track.pit_revision,rev);self.assertEqual(bool(g.archive_view.track.pit),bool(rev));self.assertTrue(g.track.pit)
        p=self.path.parent/'replay-bad.json.gz';r.export(p,'VELOCE','PRACTICE','DRY',['YOU'],pit_revision=88)
        with self.assertRaises(ValueError):load_archive(p,{'VELOCE'})
    def test_render_both_modes_and_service_audio(self):
        pcm=pl.service_pcm();self.assertEqual(pcm.shape,(8820,2));self.assertTrue(np.any(pcm));self.assertTrue(np.array_equal(pcm,pl.service_pcm()))
        g=setup(self.path,ai=0);place(g,120,pl.SERVICE);g.car.strategy.service_remaining=1.5
        g.width,g.height=800,600;g.quality_idx=0;g.scenery_detail=False;g.screen=SimpleNamespace(fill=lambda *a:None,blit=lambda *a:None)
        g.font_xs=g.font_sm=g.font_md=g.font_lg=SimpleNamespace(render=lambda *a:SimpleNamespace(get_width=lambda:75,get_height=lambda:15));g.clock=SimpleNamespace(get_fps=lambda:0.);g.wheel_mgr=SimpleNamespace(active_analog=False,device_name='KEYBOARD')
        rec=DrawRecorder()
        with patch.object(w,'pygame',SimpleNamespace(draw=rec)):
            for rm in (0,1):
                for cam in range(4):g.render_mode_idx=rm;g.camera_mode=cam;g.render_world();g.render_hud()
        self.assertEqual(rec.bad,[])
