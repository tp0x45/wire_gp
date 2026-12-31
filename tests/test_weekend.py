"""Strategy, tyre, weather, pit integration and visual regressions."""
import math, tempfile, unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
import numpy as np
import wire_gp as w
from wgpcore import weekend as wk
from wgpcore.car_detail import detail_faces
from test_core import headless_game
from test_visual import DrawRecorder

class WeekendTests(unittest.TestCase):
    def test_compounds(self):
        self.assertGreater(wk.speed_factor('SOFT',0,0),wk.speed_factor('HARD',0,0))
        self.assertGreater(wk.speed_factor('WET',.85,0),wk.speed_factor('SOFT',.85,0))
        self.assertLess(wk.speed_factor('MEDIUM',0,1),wk.speed_factor('MEDIUM',0,0))
        self.assertEqual(wk.recommended(.55),'INTER')
    def test_wear_fuel(self):
        a=wk.Strategy.start('SOFT',3,3); b=wk.Strategy.start('HARD',3,3)
        fuel=a.fuel
        for s in (a,b): s.consume(20,50,1,1,0)
        self.assertGreater(a.wear,b.wear); self.assertAlmostEqual(fuel-a.fuel,1.9)
        a.consume(1e5,50,1,1,1); self.assertEqual((a.fuel,a.wear),(0,1))
    def test_weather(self):
        self.assertEqual(wk.wetness('CLASSIC',100),0); self.assertEqual(wk.wetness('WET',0),.85)
        self.assertEqual(wk.wetness('CHANGEABLE',0),0); self.assertGreater(wk.wetness('CHANGEABLE',90),.3)
        self.assertEqual(wk.wetness('CHANGEABLE',350),0)
    def test_pit_constraints_and_once(self):
        s=wk.Strategy(wear=.8,next_compound='WET',requested=True); f=s.fuel
        for dist,lat,v in [(0,6.3,0),(190,0,0),(190,6.3,20)]: self.assertFalse(s.tick_pit(.1,dist,lat,v,0))
        for i in range(300): self.assertTrue(s.tick_pit(1/120,190,6.35,0,0))
        self.assertEqual((s.stops,s.compound,s.wear,s.fuel),(1,'WET',0,f))
        self.assertFalse(s.tick_pit(.1,190,6.35,0,0)); self.assertEqual(s.stops,1)
    def test_pit_straight_all_circuits(self):
        for c in w.CIRCUIT_CATALOG:
            t=w.Track(c); mask=(t.cum_dist>=wk.PIT_START)&(t.cum_dist<=wk.PIT_END+5)
            self.assertLess(np.max(np.abs(t.curvatures[mask])),.001)
            self.assertLess(wk.PIT_LANE+1,t.width/2)
    def game(self,d,mode='WET',ai=0,circuit=0):
        g=headless_game(Path(d)/'p.json',ai=ai,circuit=circuit); g.legacy_pit=True; g.weekend_mode=mode; g.compound='WET'; g.start_session(); g.race_started=True; return g
    def place(self,g,d,lat):
        idx,p,n,h,y,sl,b=g.track.sample_at_distance(d); g.dist_along=d; g.track_idx=idx; g.lat_offset=lat
        g.car.x,g.car.z=p+n*lat; g.car.y=y+lat*math.sin(b); g.car.heading=h; g.car.pitch=sl; g.car.roll=b; g._snap_camera_to_car()
    def test_service_in_game(self):
        with tempfile.TemporaryDirectory() as d:
            g=self.game(d); self.place(g,190,6.35); s=g.car.strategy; s.requested=True; s.next_compound='HARD'; s.wear=.5; g.car.damage_pct=10
            g.lap_tracker=w.LapTracker(g.track.total_length,190); g.lap_tracker.started=True
            for _ in range(360): g._simulate_step(1/120,1,0,0,False,False,False,False,False,'GRAND PRIX RACE',3)
            self.assertEqual(s.stops,1); self.assertEqual(s.compound,'HARD'); self.assertEqual(g.car.damage_pct,0); self.assertFalse(g.lap_tracker.valid)
            self.assertLess(abs(g.dist_along-190),1)
    def test_pit_limiter(self):
        with tempfile.TemporaryDirectory() as d:
            g=self.game(d,'DRY'); self.place(g,65,6.35); c=g.car; c.strategy.requested=True; c.speed=27.; c.pedal_throttle=1.
            for _ in range(120): c.update(1/120,1,0,0,True,False,True,False,False,g.track,g.track_idx,6.35,65,True)
            self.assertLess(c.speed,23); self.assertEqual(c.ers_power_kw,0)
    def test_ai_pit_approach(self):
        with tempfile.TemporaryDirectory() as d:
            g=self.game(d,'DRY',1); a=g.ai_cars[0]; a.strategy.requested=True; a.strategy.next_compound='HARD'; a.dist_along=g.track.total_length-100; a.speed=55; a._sync_world_pose(.01); g.car.race_inactive=True
            for i in range(120*35):
                a.update(1/120,[a],g.car,0,0,True,3,True)
                if a.strategy.stops: break
            self.assertEqual(a.strategy.stops,1); self.assertEqual(a.strategy.compound,'HARD')
    def test_classic_profile_retained(self):
        with tempfile.TemporaryDirectory() as d:
            p=w.ProfileSaveManager(Path(d)/'p.json'); p.data['version']='1.7'; p.data['records']={'VELOCE':{'qual':40.,'race':41.}}; p.save()
            q=w.ProfileSaveManager(p.save_path); self.assertEqual(q.get_record('VELOCE'),(40.,41.)); self.assertEqual(q.data['settings']['weekend_mode'],'CLASSIC')
    def test_detail_faces(self):
        f=detail_faces((0,100,100),(255,0,0),True); self.assertGreater(len(f),15)
        for pts,col in f: self.assertTrue(np.isfinite(pts).all()); self.assertGreaterEqual(len(pts),3); self.assertTrue(all(0<=x<=255 for x in col))
    def test_wet_render_contract(self):
        with tempfile.TemporaryDirectory() as d:
            g=self.game(d,'WET',3); self.place(g,65,0); g.width,g.height=800,600; g.scenery_detail=True
            g.screen=SimpleNamespace(fill=lambda *a:None,blit=lambda *a:None)
            g.font_xs=g.font_sm=g.font_md=g.font_lg=SimpleNamespace(render=lambda *a:SimpleNamespace(get_width=lambda:100,get_height=lambda:15))
            g.wheel_mgr=SimpleNamespace(active_analog=False,device_name='KEYBOARD'); g.clock=SimpleNamespace(get_fps=lambda:0)
            rec=DrawRecorder()
            with patch.object(w,'pygame',SimpleNamespace(draw=rec)):
                for mode in range(2):
                    for camera in range(len(w.WireGPGame.CAMERA_NAMES)):
                        g.render_mode_idx=mode; g.camera_mode=camera; g.render_world(); g.render_hud()
            self.assertEqual(rec.bad,[])
