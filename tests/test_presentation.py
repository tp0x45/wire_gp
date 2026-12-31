import csv, math, tempfile, unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
import wire_gp as w
from wgpcore.replay import Recorder, LapLog, replay_view
from test_core import headless_game
from test_visual import DrawRecorder

class PresentationTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.path=Path(self.tmp.name)/'profile.json'
    def game(self,mode=2,ai=2,circuit=6):
        return headless_game(self.path,mode,ai,circuit)
    def test_adriatic_identity(self):
        g=self.game(); self.assertEqual(g.track.circuit_def['id'],'ADRIATIC'); self.assertGreater(g.track.total_length,3000)
        self.assertGreater(max(g.track.elevations)-min(g.track.elevations),10)
    def test_old_season_stays_six_new_seven(self):
        p=w.ProfileSaveManager(self.path); c=p.start_new_championship(1,1,0)
        c.update(total_rounds=6,round_idx=6,active=False,completed=True); p.save()
        p=w.ProfileSaveManager(self.path); self.assertTrue(p.data['championship']['completed']); self.assertEqual(p.data['championship']['total_rounds'],6)
        c=p.start_new_championship(1,1,0); self.assertEqual(c['total_rounds'],7)
    def test_replay_bounds_and_interpolation(self):
        g=self.game(); r=Recorder(hz=10,seconds=1)
        for i in range(21):
            g.total_session_time=i/10; g.car.x=float(i); r.record(g)
        self.assertEqual(len(r.frames),11); self.assertAlmostEqual(r.bounds()[0],1.)
        self.assertAlmostEqual(r.sample(1.55).cars[0][0]['x'],15.5)
        self.assertAlmostEqual(r.sample(5).time,2.)
    def test_replay_restores_even_on_error(self):
        g=self.game(); g.weekend_mode='WET'; g.start_session(); g.race_started=True
        r=g.recorder; r.record(g); initial=g.car.x; g.car.x+=20; g.total_session_time=1.; r.record(g)
        strategy=g.car.strategy; stats=dict(g.profile.data['stats']); track_wet=g.track.wetness; old_x=g.car.x
        with self.assertRaises(RuntimeError):
            with replay_view(g,r.sample(0)):
                self.assertEqual(g.car.x,initial); raise RuntimeError('test')
        self.assertEqual(g.car.x,old_x); self.assertEqual(g.total_session_time,1.); self.assertIs(g.car.strategy,strategy)
        self.assertEqual(g.track.wetness,track_wet); self.assertEqual(g.profile.data['stats'],stats)
    def test_lap_log_and_csv(self):
        g=self.game(); log=LapLog()
        for i in range(121):
            g.lap_tracker.elapsed=i/10; g.dist_along=i/120*g.track.total_length; g.car.speed=40+i/10; log.sample(g,force=True)
        log.complete(12.,True); self.assertEqual(log.best_time,12.); self.assertEqual(len(log.last),121)
        self.assertIsNotNone(log.ghost(4.25)); self.assertIsNone(log.ghost(20))
        out=log.export(self.path.parent/'export.csv')
        with out.open() as f: rows=list(csv.DictReader(f))
        self.assertEqual(len(rows),121); self.assertIn('ers_kw',rows[0]); self.assertIn('distance',rows[0])
        log.complete(1.,False); self.assertEqual(log.best_time,12.)
    def test_lap_log_rejects_partial(self):
        g=self.game(); log=LapLog(); g.lap_tracker.elapsed=2.; log.sample(g,True); log.complete(20.,True)
        self.assertFalse(log.best)
    def test_spectator_grid_no_player_no_profile_effect(self):
        g=self.game(4,ai=0); self.assertEqual(len(g.ai_cars),20); self.assertEqual(len(g.compute_live_standings()),20)
        self.assertTrue(all(not e['is_player'] for e in g.compute_live_standings())); self.assertTrue(g.car.race_inactive)
        before=dict(g.profile.data['stats']); g.race_started=False
        g._simulate_step(1/120,1,0,0,False,False,False,False,False,'SPECTATOR GP',3)
        self.assertTrue(all(a.speed==0 for a in g.ai_cars)); g.race_started=True
        for _ in range(120): g._simulate_step(1/120,0,0,0,False,False,False,False,False,'SPECTATOR GP',3)
        self.assertGreater(g.ai_cars[0].speed,0); self.assertEqual(g.profile.data['stats'],before)
        self.assertTrue(g.recorder.frames)
        for a in g.ai_cars: a.finished=True; a.lap_tracker.finish_time=1.
        g._update_race_timing(.01,'SPECTATOR GP',3); self.assertTrue(g.session_finished); self.assertEqual(len(g.final_standings),20)
        self.assertEqual(g.profile.data['stats'],before)
    def test_tv_and_replay_render_contract(self):
        font=SimpleNamespace(render=lambda *args:SimpleNamespace(get_width=lambda:80,get_height=lambda:15))
        for mode in (2,4):
            g=self.game(mode,ai=3); g.width,g.height=800,600; g.screen=SimpleNamespace(fill=lambda *a:None,blit=lambda *a:None)
            g.font_xs=g.font_sm=g.font_md=g.font_lg=font; g.scenery_detail=True; g.camera_mode=3
            rec=DrawRecorder()
            with patch.object(w,'pygame',SimpleNamespace(draw=rec)):
                for style in (0,1):
                    g.render_mode_idx=style; g.render_world()
                    g.recorder.record(g); g.total_session_time+=1.; g.recorder.record(g); g._toggle_replay(); g._render_replay(.1); g._toggle_replay()
                if mode==4: g.render_hud()
                else: g._render_telemetry()
            self.assertFalse(rec.bad); self.assertGreater(rec.calls,100)
    def test_rival_audio_selects_three(self):
        g=self.game(ai=5)
        for i,a in enumerate(g.ai_cars): a.x=g.car.x+3+i*2; a.z=g.car.z
        info=g._audio_rivals(g.car); self.assertEqual(len(info),3); self.assertEqual([round(i[1],6) for i in info],[3,5,7])
        self.assertTrue(all(-1<=i[3]<=1 for i in info))

    def test_real_timing_hooks_valid_lap_and_ghost(self):
        g=self.game(mode=0,ai=0); t=g.track; g.lap_tracker=w.LapTracker(t.total_length,t.total_length-2.,grid=True)
        g.dist_along=0.; g._update_race_timing(.1,'PRACTICE',3)
        self.assertTrue(g.lap_tracker.started)
        for i in range(1,733):
            g.dist_along=(i*t.total_length/730)%t.total_length
            _,p,_,hd,y,pi,ro=t.sample_at_distance(g.dist_along)
            g.car.x,g.car.z=p; g.car.y=y; g.car.heading=hd; g.car.pitch=pi; g.car.roll=ro; g.car.speed=50.
            g._update_race_timing(.1,'PRACTICE',3)
        self.assertEqual(g.lap_tracker.completed,1); self.assertIsNotNone(g.lap_log.best_time); self.assertIsNotNone(g.lap_log.ghost(10.))
    def test_damage_geometry_is_visual_and_bounded(self):
        from wgpcore.car_detail import damaged_point
        p=(.88,.14,2.50); self.assertEqual(damaged_point(p,0),p); self.assertNotEqual(damaged_point(p,100),p)
        self.assertEqual(damaged_point((0,.2,1.),100),(0,.2,1.))
    def test_procedural_multirival_pcm(self):
        import numpy as np
        g=self.game(ai=5); audio=w.EngineAudio(); audio.enabled=True; audio.channels=2
        captured=[]; audio.channel=SimpleNamespace(get_queue=lambda:None,get_busy=lambda:False,play=lambda s:captured.append(s))
        with patch.object(w,'pygame',SimpleNamespace(sndarray=SimpleNamespace(make_sound=lambda pcm:pcm))):
            audio.update(12000,.8,True,.4,False,[(1,12.,5.,-.8,11000),(2,20.,-4.,.7,10500),(3,25.,0.,0.,9000)],False,4,70.,.5)
        self.assertEqual(captured[0].shape,(int(audio.sample_rate*.090),2)); self.assertEqual(captured[0].dtype,np.int16)
        self.assertEqual(len(audio.rival_phases),3); self.assertTrue(np.any(captured[0][:,0]!=captured[0][:,1]))
