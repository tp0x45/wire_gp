"""Bounded digital corner braking; RC10-dev4 is the proportional reference."""
import math
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import wire_gp as w
from wgpcore import physics as p
from wgpcore.persistence import atomic_write
from wgpcore.weekend import Strategy

DT=1/120

class CornerBrakingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.track=w.Track(w.CIRCUIT_CATALOG[5])

    def run_car(self,speed,steer,abs_on=True,analog=False,brake=1.,baseline=False):
        c=w.FormulaCar((0,0),0)
        c.speed=speed/3.6; c.gear=p.automatic_gear(c.speed)
        c.assist_brake=c.assist_auto_aero=False; c.assist_tc_abs=abs_on
        c.strategy=Strategy(compound='SOFT',fuel=37.1,wear=.34)
        c.steer_pos=steer; c.pedal_brake=brake
        def old(x,y,l,b): return p.combined_forces(x,y,l)
        with patch.object(p,'keyboard_braking_forces',old if baseline else p.keyboard_braking_forces):
            for _ in range(120):
                c.update(DT,0.,brake,steer,analog,False,False,False,False,self.track,0,0.,0.,True)
        return c

    def test_force_budget_and_symmetry(self):
        for limit in (5.,16.,30.):
            for x in (-50.,-20.,-5.,0.,10.):
                for y in (0.,5.,30.,100.):
                    for brake in (0.,.25,1.):
                        a,b,l=p.keyboard_braking_forces(x,y,limit,brake)
                        aa,bb,ll=p.keyboard_braking_forces(x,-y,limit,brake)
                        old=p.combined_forces(x,y,limit)
                        self.assertLessEqual(math.hypot(a,b),limit+1e-9)
                        self.assertAlmostEqual(a,aa); self.assertAlmostEqual(b,-bb)
                        self.assertEqual(l,ll); self.assertEqual(l,old[2])
                        if x>=0 or brake==0 or l<=1 or y==0:
                            self.assertAlmostEqual(a,old[0]); self.assertAlmostEqual(b,old[1])
                        else:
                            self.assertLessEqual(a,old[0]+1e-9)
                            self.assertGreaterEqual(a,max(x,-limit)-1e-9)
                            self.assertLessEqual(abs(b),abs(old[1])+1e-9)

    def test_forward_corner_braking(self):
        for speed in (80,100,128,170,200):
            for abs_on in (True,False):
                a=self.run_car(speed,1.,abs_on,baseline=True)
                b=self.run_car(speed,1.,abs_on)
                straight=self.run_car(speed,0.,abs_on)
                self.assertLess(b.speed,a.speed-.2/3.6)
                self.assertGreater(b.speed,straight.speed)
                self.assertGreater(b.yaw_rate,0.)
                self.assertLessEqual(abs(b.lat_vel),5.)

    def test_straight_analog_and_coasting_unchanged(self):
        for speed in (100,170,200):
            for steer,analog,brake in ((0.,False,1.),(1.,True,1.),(1.,False,0.)):
                a=self.run_car(speed,steer,analog=analog,brake=brake,baseline=True)
                b=self.run_car(speed,steer,analog=analog,brake=brake)
                for attr in ('speed','yaw_rate','lat_vel','heading','ers_energy'):
                    self.assertEqual(getattr(a,attr),getattr(b,attr))

    def test_revision_four_records_preserved(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'p.json'; m=w.ProfileSaveManager(path)
            m.data['physics_revision']=4
            m.data['records']={'VELOCE':{'qual':70.,'race':75.}}
            m.data['physics_records']={'revision-3':{'VELOCE':{'qual':72.,'race':77.}}}
            m.data['stats']['wins']=3; atomic_write(path,m.data)
            n=w.ProfileSaveManager(path)
            self.assertEqual(n.data['physics_revision'],5)
            self.assertEqual(n.get_record('VELOCE'),(None,None))
            self.assertEqual(n.data['physics_records']['revision-4']['VELOCE']['qual'],70.)
            self.assertEqual(n.data['physics_records']['revision-3']['VELOCE']['qual'],72.)
            self.assertEqual(n.data['stats']['wins'],3)
