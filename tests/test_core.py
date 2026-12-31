import json
import math
import random
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import wire_gp as w
from wgpcore.collision import obb_contact
from wgpcore.racing import LapTracker, FixedClock, classify
from wgpcore.persistence import atomic_write


def headless_game(path, mode=2, ai=0, circuit=0):
    """Real session/physics methods; omit SDL initialization only."""
    g=w.WireGPGame.__new__(w.WireGPGame)
    g.profile=w.ProfileSaveManager(path)
    g.session_mode_idx=mode
    g.circuit_idx=circuit
    g.ai_count=ai
    g.ai_level_idx=w.AI_DEFAULT
    g.race_laps_idx=0
    g.crash_mode_enabled=False
    g.camera_mode=g.render_mode_idx=g.res_idx=0
    g.RENDER_MODES=['WIREFRAME','GP1 SOLID']
    g.earned_grid_pos=g.qualified_key=None
    g.fixed_clock=FixedClock()
    g.car=w.FormulaCar((0,0),0)
    g.muted=True
    g.audio=SimpleNamespace(play_crash_sfx=lambda *args:None)
    g.start_session()
    g.race_started=True
    return g


class GeometryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tracks=[w.Track(c) for c in w.CIRCUIT_CATALOG]

    def test_closed_even_sampling_and_grid(self):
        for t in self.tracks:
            with self.subTest(track=t.circuit_def['id']):
                self.assertTrue(np.isfinite(t.points).all())
                self.assertTrue(np.all((t.segment_lengths>4.7)&(t.segment_lengths<5.3)))
                self.assertAlmostEqual(t.curvatures[0],0.,places=6)
                self.assertLess(np.max(np.abs(t.curvatures[t.cum_dist>t.total_length-227])),.001)
                self.assertTrue(np.all(np.diff(t.cum_dist)>0))
                self.assertTrue(np.isfinite(t.ideal_rec_mps).all())
                self.assertGreater(t.total_length,2000)
                self.assertTrue(np.all(np.abs(t.curvatures)<.1))

    def test_no_self_intersections_or_remote_road_overlap(self):
        for t in self.tracks:
            p=t.points; n=len(p); q=np.roll(p,-1,axis=0)
            # Pairwise exact proper crossings; exclude adjacent segments.
            def cross(a,b): return a[...,0]*b[...,1]-a[...,1]*b[...,0]
            v=q-p
            a=cross(v[:,None,:],p[None,:,:]-p[:,None,:]); b=cross(v[:,None,:],q[None,:,:]-p[:,None,:])
            crossing=(a*b<0)&(a.T*b.T<0)
            self.assertFalse(crossing.any(),t.circuit_def['id'])
            k=np.arange(n); delta=np.abs(k[:,None]-k)
            d=np.linalg.norm(p[:,None,:]-p[None,:,:],axis=2)
            d[np.minimum(delta,n-delta)<12]=np.inf
            self.assertGreater(d.min(),2*t.width,t.circuit_def['id'])

    def test_projection_round_trip_and_wrap(self):
        for t in self.tracks:
            for d in np.linspace(0,t.total_length,41):
                idx,p,nrm,*_=t.sample_at_distance(d)
                for lateral in (-3.,0.,3.):
                    pos=p+nrm*lateral
                    i,lat,dist=t.project_point(*pos,idx)
                    delta=(dist-d+t.total_length/2)%t.total_length-t.total_length/2
                    self.assertLess(abs(delta),1.5)
                    self.assertLess(abs(lat-lateral),.3)

    def test_aero_zones_straight(self):
        for t in self.tracks:
            self.assertTrue(t.active_aero_zones)
            for lo,hi in t.active_aero_zones:
                self.assertGreaterEqual(hi-lo,85.)
                self.assertTrue(np.all(np.abs(t.curvatures[(t.cum_dist>=lo)&(t.cum_dist<hi)])<.0035))


class TimingTests(unittest.TestCase):
    def tick(self,t,d,dt=.1,**kw): return t.advance(d,dt,**kw)
    def full_lap(self,t,invalid=False,route=True):
        events=[]
        for i in range(1,201):
            ev=self.tick(t,i*5%1000,on_track=not(invalid and i==100),route_ok=not(not route and i==100))
            if ev: events.append(ev)
        return events

    def start(self):
        t=LapTracker(1000,995,grid=True)
        self.assertIsNone(self.tick(t,0)); self.assertTrue(t.started)
        return t

    def test_grid_first_crossing_is_not_lap(self):
        t=LapTracker(1000,982,grid=True)
        self.assertEqual(t.progress,-18)
        for d in (987,992,997,2): self.assertIsNone(self.tick(t,d))
        self.assertEqual(t.completed,0); self.assertTrue(t.started)

    def test_progress_no_70_percent_discontinuity(self):
        t=self.start()
        for d in range(5,720,5):
            self.tick(t,d)
            self.assertAlmostEqual(t.progress,d)

    def test_outlap_and_two_full_laps(self):
        t=LapTracker(1000,500)
        for i in range(505,1001,5): self.assertIsNone(self.tick(t,i%1000))
        self.assertTrue(t.started)
        for _ in range(2):
            events=self.full_lap(t); self.assertEqual(len(events),1); self.assertTrue(events[0].valid)
        self.assertEqual(t.completed,2)

    def test_reverse_crossings_no_credit(self):
        t=self.start()
        for _ in range(20):
            self.assertIsNone(self.tick(t,995)); self.assertIsNone(self.tick(t,0))
        self.assertEqual(t.completed,0)
        self.assertTrue(self.full_lap(t)[0].valid)

    def test_jump_cannot_complete_lap(self):
        t=self.start(); self.tick(t,990,max_delta=5)
        self.tick(t,995); self.assertIsNone(self.tick(t,0))
        self.assertEqual(t.completed,0)
        self.assertTrue(self.full_lap(t)[0].valid)

    def test_offtrack_invalidates_record_not_lap(self):
        t=self.start(); ev=self.full_lap(t,invalid=True)[0]
        self.assertFalse(ev.valid); self.assertEqual(t.completed,1)
        self.assertTrue(self.full_lap(t)[0].valid)

    def test_severe_shortcut_invalidates_route(self):
        t=self.start(); self.assertEqual(self.full_lap(t,route=False),[]); self.assertEqual(t.completed,0)
        self.assertTrue(self.full_lap(t)[0].valid)

    def test_finish_frozen(self):
        t=self.start(); self.full_lap(t); t.finish_time=22.
        for d in range(5,100,5): self.tick(t,d)
        self.assertEqual(t.progress,1000)

    def test_classification(self):
        def e(tag,progress,finish=None,dnf=False): return dict(tag=tag,progress=progress,finish_time=finish,dnf=dnf,best_lap=30.)
        entries=[e('DNF',9999,None,True),e('C',2999),e('B',3000,90.),e('A',3000,80.)]
        self.assertEqual([x['tag'] for x in classify(entries,True)],['A','B','C','DNF'])

    def test_fixed_clock_fps_independence(self):
        for fps in (20,30,60,144):
            c=FixedClock(); self.assertEqual(sum(c.consume(1/fps) for _ in range(fps*2)),240)
        c=FixedClock(); self.assertEqual(c.consume(1.),30); self.assertAlmostEqual(c.dropped,.75)
        c.consume(.004); c.reset(); self.assertEqual(c.pending,0.)


class CollisionTests(unittest.TestCase):
    def test_parallel_touch_and_separation(self):
        self.assertIsNone(obb_contact(1.93,0,0,0,0,0))
        nx,nz,pen=obb_contact(1.5,0,0,0,0,0)
        self.assertAlmostEqual(pen,.42); self.assertAlmostEqual(nx,1.)
        self.assertIsNone(obb_contact(1.5+nx*(pen+.01),nz*(pen+.01),0,0,0,0))

    def test_crossed_oriented_boxes(self):
        hit=obb_contact(2.5,0,math.pi/2,0,0,0)
        self.assertIsNotNone(hit)
        nx,nz,pen=hit
        self.assertIsNone(obb_contact(2.5+nx*(pen+.01),nz*(pen+.01),math.pi/2,0,0,0))
        self.assertIsNone(obb_contact(4.,0,math.pi/2,0,0,0))


class ProfileTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.path=Path(self.tmp.name)/'profile.json'

    def test_roundtrip_and_backup_recovery(self):
        p=w.ProfileSaveManager(self.path); self.assertTrue(p.save())
        self.assertTrue(p.update_lap_record('VELOCE',40.,True))
        self.assertTrue(p.save())
        self.assertEqual(w.ProfileSaveManager(self.path).get_record('VELOCE'),(None,40.))
        self.path.write_text('{broken')
        self.assertEqual(w.ProfileSaveManager(self.path).get_record('VELOCE'),(None,40.))

    def test_legacy_migration_preserves_stats_and_championship(self):
        p=w.ProfileSaveManager(self.path); p.start_new_championship(3,1,0)
        legacy=p.data.copy(); legacy.pop('track_revision'); legacy['records']={'VELOCE':{'qual':40.,'race':42.}}
        legacy['stats']['wins']=7; atomic_write(self.path,legacy)
        p=w.ProfileSaveManager(self.path)
        self.assertEqual(p.get_record('VELOCE'),(None,None)); self.assertEqual(p.data['legacy_records']['VELOCE']['race'],42.)
        self.assertEqual(p.data['stats']['wins'],7); self.assertTrue(p.data['championship']['active'])
        p.save(); self.assertEqual(w.ProfileSaveManager(self.path).data['legacy_records']['VELOCE']['race'],42.)

    def test_invalid_settings(self):
        atomic_write(self.path,{'settings':{'ai_count':999,'res_idx':'bad','render_mode':'bad'},'stats':{'wins':-5},'records':{'x':4}})
        p=w.ProfileSaveManager(self.path)
        self.assertEqual(p.data['settings']['ai_count'],19); self.assertEqual(p.data['settings']['res_idx'],1)
        self.assertEqual(p.data['stats']['wins'],0); self.assertEqual(p.data['records'],{})

    def test_save_failure_visible(self):
        p=w.ProfileSaveManager(self.path/'nested.json'); self.path.write_text('file not dir')
        self.assertFalse(p.save()); self.assertIsNotNone(p.last_error)

    def test_championship_seven_rounds_and_dnf_points(self):
        p=w.ProfileSaveManager(self.path); p.start_new_championship(1,1,0)
        result=[dict(is_player=False,tag='FER01',finish_time=60.,dnf=False),dict(is_player=True,tag='YOU (DNF)',finish_time=None,dnf=True)]
        for _ in range(len(w.CIRCUIT_CATALOG)): p.record_championship_round(result)
        c=w.ProfileSaveManager(self.path).data['championship']
        self.assertEqual(c['round_idx'],7); self.assertTrue(c['completed']); self.assertEqual(c['standings']['FER01'],175); self.assertEqual(c['standings']['YOU'],0)
        self.assertIsNone(p.record_championship_round(result))


class SessionTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.path=Path(self.tmp.name)/'profile.json'
        random.seed(17)

    def test_twenty_car_grid_and_fixed_step(self):
        g=headless_game(self.path,ai=19)
        self.assertEqual(len(g.ai_cars),19)
        before=g.compute_live_standings(); self.assertEqual(len(before),20)
        self.assertEqual(next(i for i,e in enumerate(before) if e['is_player']),10)
        for _ in range(240):
            g._simulate_step(1/120,1.,0.,0.,False,False,False,False,False,'GRAND PRIX RACE',3)
        self.assertAlmostEqual(g.total_session_time,2.)
        self.assertTrue(np.isfinite([g.car.x,g.car.z,g.car.speed]).all())
        self.assertTrue(all(np.isfinite([a.x,a.z,a.speed]).all() for a in g.ai_cars))
        self.assertEqual(len(g.compute_live_standings()),20)

    def test_qualifying_position_consumed_and_scoped(self):
        g=headless_game(self.path,ai=5)
        g.earned_grid_pos=1; g.qualified_key=g._grid_key(); g.start_session()
        self.assertTrue(g.compute_live_standings()[0]['is_player']); self.assertIsNone(g.earned_grid_pos)
        g.earned_grid_pos=1; g.qualified_key=g._grid_key(); g.circuit_idx=1; g.start_session()
        self.assertFalse(g.compute_live_standings()[0]['is_player'])

    def test_terminal_dnf_and_no_double_accounting(self):
        g=headless_game(self.path)
        g.car.crashed_out=True; g._update_race_timing(.01,'GRAND PRIX RACE',3)
        self.assertTrue(g.session_finished); self.assertTrue(g.final_standings[0]['dnf'])
        g.reset_car(); self.assertTrue(g.car.crashed_out)
        g._update_race_timing(.01,'GRAND PRIX RACE',3)
        self.assertEqual(g.profile.data['stats']['wins'],0)

    def test_practice_reset_does_not_resurrect_race(self):
        g=headless_game(self.path,mode=0); g.car.crashed_out=True
        g._update_race_timing(.01,'PRACTICE',3); self.assertFalse(g.session_finished)
        g.reset_car(); self.assertFalse(g.car.crashed_out); self.assertFalse(g.lap_tracker.valid)

    def test_wait_for_rivals_and_finish_order(self):
        g=headless_game(self.path,mode=3,ai=2)
        g.lap_tracker.completed=3; g.lap_tracker.started=True; g.lap_tracker.finish_time=10.; g.checkered_at=10.
        g._update_race_timing(.01,'CHAMPIONSHIP (7 GP)',3)
        self.assertFalse(g.session_finished)
        for i,a in enumerate(g.ai_cars):
            a.lap_tracker.finish_time=8.+i; a.lap_tracker.completed=3; a.finished=True
        g._update_race_timing(.01,'CHAMPIONSHIP (7 GP)',3)
        self.assertTrue(g.session_finished); self.assertTrue(g.final_standings[2]['is_player'])
        self.assertEqual(g.profile.data['championship']['round_idx'],1)
        g._update_race_timing(.01,'CHAMPIONSHIP (7 GP)',3)
        self.assertEqual(g.profile.data['championship']['round_idx'],1)

    def test_timeout_marks_unfinished_rivals_dnf(self):
        g=headless_game(self.path,ai=1); g.car.crashed_out=True
        g._update_race_timing(.01,'GRAND PRIX RACE',3)
        g._update_race_timing(2000.,'GRAND PRIX RACE',3)
        self.assertTrue(g.session_finished); self.assertTrue(all(e['dnf'] for e in g.final_standings))

    def test_checkered_flag_and_lapped_player(self):
        g=headless_game(self.path,ai=1)
        L=g.track.total_length; a=g.ai_cars[0]
        for t,completed in ((a.lap_tracker,2),(g.lap_tracker,1)):
            t.started=True; t.completed=completed; t.sector=3; t.previous=L-1.; t.position=L-1.; t.elapsed=40.
        a.dist_along=1.; g.dist_along=L-1.
        g._update_race_timing(.05,'GRAND PRIX RACE',3)
        self.assertIsNotNone(g.checkered_at); self.assertTrue(a.finished); self.assertFalse(g.session_finished)
        g.dist_along=1.
        g._update_race_timing(.05,'GRAND PRIX RACE',3)
        self.assertTrue(g.session_finished); self.assertEqual(g.lap_tracker.completed,2)
        self.assertFalse(g.final_standings[0]['is_player'])

    def test_early_dnf_does_not_truncate_long_race(self):
        g=headless_game(self.path,ai=1)
        g.car.crashed_out=True; g._update_race_timing(.01,'GRAND PRIX RACE',20)
        g._update_race_timing(91.,'GRAND PRIX RACE',20)
        self.assertFalse(g.session_finished); self.assertFalse(g.ai_cars[0].finished)

    def test_full_three_lap_championship_after_early_dnf(self):
        g=headless_game(self.path,mode=3,ai=3)
        g.car.crashed_out=True
        for _ in range(120*300):
            g._simulate_step(1/120,0.,0.,0.,False,False,False,False,False,'CHAMPIONSHIP (7 GP)',3)
            if g.session_finished: break
        self.assertTrue(g.session_finished)
        self.assertTrue(g.final_standings[-1]['dnf'])
        self.assertEqual([e['laps_completed'] for e in g.final_standings[:3]],[3,3,3])
        c=w.ProfileSaveManager(self.path).data['championship']
        self.assertEqual(c['round_idx'],1)
        self.assertEqual(sorted(c['standings'].values()),[0,15,18,25])

    def test_ai_real_lap_each_circuit(self):
        for i,c in enumerate(w.CIRCUIT_CATALOG):
            with self.subTest(circuit=c['id']):
                t=w.Track(c); a=w.AICar(1,'AI',(1,2,3),(4,5,6),.88,t,t.total_length-18,0.)
                a.lap_tracker=LapTracker(t.total_length,a.dist_along,grid=True)
                ghost=SimpleNamespace(race_inactive=True,speed=0.)
                for _ in range(4000):
                    a.update(.05,[a],ghost,0.,0.,True,1,True)
                    ev=a.lap_tracker.advance(a.dist_along,.05)
                    if ev: break
                else: self.fail('AI did not complete a lap')
                self.assertTrue(ev.valid); self.assertGreater(ev.time,10.)

if __name__=='__main__': unittest.main()
