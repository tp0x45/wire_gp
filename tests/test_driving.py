"""Force, energy, controller and migration regressions for v1.7.0."""
import math
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
import numpy as np
import wire_gp as w
from wgpcore import physics as p
from wgpcore.driver import traffic_plan
from wgpcore.persistence import atomic_write
from test_core import headless_game

class DrivingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.track=w.Track(w.CIRCUIT_CATALOG[0])
    def car(self,v=40):
        c=w.FormulaCar((0,0),0); c.speed=v; c.assist_brake=False; c.assist_auto_aero=False
        return c
    def step(self,c,gas=0,brake=0,steer=0,boost=False,lat=0):
        c.update(1/120,gas,brake,steer,True,False,boost,False,False,self.track,0,lat,0,True)
    def test_friction_circle(self):
        x,y,load=p.combined_forces(15,20,10)
        self.assertAlmostEqual(math.hypot(x,y),10); self.assertAlmostEqual(load,2.5)
        self.assertEqual(p.combined_forces(3,4,10),(3,4,.5))
    def test_surface_and_aero(self):
        self.assertGreater(p.grip(60),p.grip(60,surface='kerb'))
        self.assertGreater(p.grip(60,surface='kerb'),p.grip(60,surface='runoff'))
        self.assertGreater(p.grip(60),p.grip(60,aero=True)); self.assertGreater(p.drag(60),p.drag(60,aero=True))
        self.assertLess(p.grip(60,damage=1),p.grip(60))
    def test_signed_banking(self):
        self.assertGreater(p.corner_speed(-.02,.20),p.corner_speed(-.02,-.20))
        self.assertAlmostEqual(p.corner_speed(-.02,.20),p.corner_speed(.02,-.20))
    def test_ers_power_and_energy(self):
        dt=1/120; v=80.; f=p.ers_request(p.ERS_CAPACITY,v,dt)
        self.assertAlmostEqual(f*v,350000); self.assertEqual(p.ers_request(0,v,dt),0.)
        self.assertAlmostEqual(p.ers_request(50,v,dt)*v*dt,50.)
        self.assertAlmostEqual(p.ers_step(4e6,v,f,0,dt),4e6-350000*dt)
        self.assertAlmostEqual(p.ers_step(0,v,0,10000,1),150000)
        self.assertEqual(p.ers_step(4e6,v,0,10000,1),4e6)
    def test_player_ers_integrated(self):
        c=self.car(65); plain=self.car(65)
        for _ in range(120): self.step(c,gas=1,boost=True); self.step(plain,gas=1)
        self.assertGreater(c.speed,plain.speed); self.assertLess(c.ers_energy,p.ERS_CAPACITY)
        self.assertTrue(0<c.ers_power_kw<=350.001)
        energy=c.ers_energy
        for _ in range(30): self.step(c,brake=1,boost=True)
        self.assertGreater(c.ers_energy,energy); self.assertEqual(c.ers_power_kw,0.)
        self.assertAlmostEqual(c.ers_battery,c.ers_energy/p.ERS_CAPACITY*100)
    def test_braking_grip_and_sliding(self):
        a=self.car(55); b=self.car(55); c=self.car(55)
        for _ in range(60): self.step(a,brake=1); self.step(b,brake=1,steer=1); self.step(c,brake=1,lat=17)
        self.assertLess(a.speed,b.speed); self.assertLess(a.speed,c.speed); self.assertGreater(b.grip_load,1.)
        self.assertLess(b.lat_vel,0.)
    def test_reverse_then_forward(self):
        c=self.car(0)
        for _ in range(120): self.step(c,brake=1)
        self.assertEqual(c.gear,-1); self.assertLess(c.speed,-2.)
        for _ in range(240): self.step(c,gas=1)
        self.assertGreater(c.speed,2.); self.assertGreaterEqual(c.gear,1)
    def test_player_stress_finite(self):
        c=self.car(75)
        for i in range(2400):
            self.step(c,gas=float(i%360<180),brake=float(i%360>=180),steer=math.sin(i*.04),boost=i%100<50,lat=12 if i%200<50 else 0)
            self.assertTrue(np.isfinite([c.x,c.z,c.heading,c.speed,c.yaw_rate,c.ers_energy]).all())
            self.assertTrue(0<=c.ers_energy<=p.ERS_CAPACITY)
    def test_corner_speed_envelope(self):
        t=self.track; speeds=t.ideal_rec_mps
        self.assertTrue(np.isfinite(speeds).all()); self.assertTrue((speeds>0).all())
        self.assertTrue((speeds**2<=np.roll(speeds,-1)**2+2*11.5*t.segment_lengths+1e-5).all())

class TrafficTests(unittest.TestCase):
    def plan(self,traffic,corner=False,committed=None):
        return traffic_plan(990,0,50,0,70,16,1000,traffic,corner,'BALANCED',committed)
    def test_wrap_nearest_stopped_car(self):
        lane,speed,state=self.plan([(50,0,30),(995,0,0)],True)
        self.assertEqual(state,'FOLLOW'); self.assertEqual(speed,0.)
    def test_pass_only_clear_lane(self):
        lane,speed,state=self.plan([(12,0,30),(987,-5,50)])
        self.assertEqual(state,'PASS'); self.assertGreater(lane,0); self.assertLess(speed,50)
        lane,speed,state=self.plan([(12,0,30),(987,-5,50),(987,5,50)])
        self.assertNotEqual(state,'PASS')
    def test_commitment_and_side_by_side(self):
        self.assertEqual(self.plan([],committed=5)[2],'PASS')
        self.assertEqual(self.plan([],corner=True,committed=5)[2],'LINE')
        self.assertNotEqual(self.plan([(992,5,50)],committed=5)[2],'PASS')
    def test_ai_uses_shared_limits_and_difficulty(self):
        t=w.Track(w.CIRCUIT_CATALOG[0]); ghost=SimpleNamespace(race_inactive=True,speed=0.)
        a=w.AICar(1,'R',(1,2,3),(4,5,6),.78,t,0,0); b=w.AICar(2,'A',(1,2,3),(4,5,6),1.03,t,0,0)
        for _ in range(120):
            prev=a.speed; a.update(1/120,[a],ghost,0,0,True,3,True); b.update(1/120,[b],ghost,0,0,True,3,True)
            self.assertLessEqual((a.speed-prev)*120,18.1)
        self.assertGreater(a.speed,0); self.assertTrue(0<=b.ers_energy<=p.ERS_CAPACITY)
    def test_profile_physics_migration_once(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'p.json'; old=w.ProfileSaveManager(path); old.start_new_championship(3,1,0)
            old.data.pop('physics_revision'); old.data['records']={'VELOCE':{'qual':45.,'race':46.}}
            old.data['stats']['wins']=2; atomic_write(path,old.data)
            new=w.ProfileSaveManager(path); self.assertEqual(new.get_record('VELOCE'),(None,None))
            self.assertEqual(new.data['physics_records']['v1.5-v1.6']['VELOCE']['race'],46.)
            self.assertEqual(new.data['stats']['wins'],2); self.assertTrue(new.data['championship']['active'])
            new.update_lap_record('VELOCE',50.,True)
            restored=w.ProfileSaveManager(path); self.assertEqual(restored.get_record('VELOCE'),(None,50.))
            self.assertEqual(restored.data['physics_records']['v1.5-v1.6']['VELOCE']['race'],46.)
