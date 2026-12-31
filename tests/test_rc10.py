"""Driving feel regressions: digital transitions, steering and compatibility."""
import math
import tempfile
import unittest
from pathlib import Path
import wire_gp as w
from wgpcore.driving_control import digital_pedals, digital_steering
from wgpcore.circuit_design import keyboard_gain
from wgpcore.persistence import atomic_write
from wgpcore.weekend import Strategy

DT = 1/120

class DrivingFeelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.track = w.Track(w.CIRCUIT_CATALOG[0])

    def car(self, speed=128):
        c = w.FormulaCar((0, 0), 0)
        c.speed = speed/3.6
        c.assist_brake = c.assist_auto_aero = False
        c.strategy = Strategy(compound='SOFT', fuel=37.1, wear=.34)
        return c

    def step(self, c, gas=0., brake=0., steer=0., analog=False):
        c.update(DT, gas, brake, steer, analog, False, False, False, False,
                 self.track, 0, 0., 0., True)

    def test_brake_to_gas_clears_released_brake(self):
        c = self.car(); c.pedal_brake = 1.
        speeds = [c.speed*3.6]
        for _ in range(120):
            self.step(c, gas=1.)
            self.assertEqual(c.effective_brake, 0.)
            speeds.append(c.speed*3.6)
        self.assertGreater(min(speeds), 127.7)
        self.assertGreater(speeds[24], 128.)
        self.assertGreater(speeds[-1], 150.)

    def test_explicit_brake_priority_and_power_turn(self):
        c = self.car(); c.pedal_throttle = 1.
        for _ in range(15):
            self.step(c, gas=1., brake=1.)
            self.assertEqual(c.effective_throttle, 0.)
        self.assertLess(c.speed*3.6, 128.)
        c = self.car(0.)
        self.step(c, gas=1., brake=1., steer=1.)
        self.assertTrue(c.power_turn)

    def test_neutral_decay_and_symmetry(self):
        a,b = digital_pedals(1.,1.,0.,0.,DT)
        self.assertTrue(0.<a<1. and 0.<b<1.)
        for speed in (0,80,128,160,300):
            for pos in (-.8,0.,.4):
                x,y = digital_steering(speed/3.6,pos,1.,DT)
                u,v = digital_steering(speed/3.6,-pos,-1.,DT)
                self.assertAlmostEqual(x,-u); self.assertAlmostEqual(y,-v)
                self.assertLessEqual(abs(x),1.)

    def test_low_speed_turn_in_and_center(self):
        pos = 0.
        for i in range(30):
            pos,_ = digital_steering(100/3.6,pos,1.,DT)
            if i == 11: self.assertGreater(pos,.35)
        self.assertEqual(pos,1.)
        for _ in range(30): pos,_ = digital_steering(100/3.6,pos,0.,DT)
        self.assertLess(pos,.1)

    def test_high_speed_steering_matches_rc9(self):
        for speed in (200.,250.,300.,350.,-200.):
            for pos in (-1.,-.4,0.,.2,1.):
                for steer in (-1.,0.,1.):
                    old = pos
                    if steer: old=max(-1.,min(1.,old+steer*keyboard_gain(speed/3.6,old)*DT))
                    else:
                        old*=max(0.,1.-5.2*DT)
                        if abs(old)<.015: old=0.
                    actual,curve=digital_steering(speed/3.6,pos,steer,DT)
                    self.assertAlmostEqual(actual,old)
                    self.assertAlmostEqual(curve,old*(.45+.55*abs(old)))

    def test_analog_path_and_brake_assist_remain_active(self):
        c=self.car(); c.pedal_brake=.8; c.pedal_throttle=.2; c.steer_pos=.1
        self.step(c,gas=.7,brake=.1,steer=.5,analog=True)
        self.assertAlmostEqual(c.pedal_throttle,.2+(.7-.2)*22*DT)
        self.assertAlmostEqual(c.pedal_brake,.8+(.1-.8)*22*DT)
        self.assertAlmostEqual(c.steer_pos,.1+(.5-.1)*26*DT)
        c=self.car(350); c.assist_brake=True
        self.step(c,gas=1.)
        self.assertEqual(c.drive_limit,'BRAKE ASSIST')
        self.assertGreater(c.effective_brake,0.)

    def test_rc9_records_archived_without_losing_progress(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'p.json'; m=w.ProfileSaveManager(path)
            m.data['physics_revision']=3
            m.data['records']={'VELOCE':{'qual':70.,'race':75.}}
            m.data['stats']['wins']=3
            m.start_new_championship(3,1,0)
            atomic_write(path,m.data)
            n=w.ProfileSaveManager(path)
            self.assertEqual(n.get_record('VELOCE'),(None,None))
            self.assertEqual(n.data['physics_records']['revision-3']['VELOCE']['qual'],70.)
            self.assertEqual(n.data['stats']['wins'],3)
            self.assertTrue(n.data['championship']['active'])
            n.save()
            self.assertEqual(w.ProfileSaveManager(path).data['physics_records']['revision-3']['VELOCE']['race'],75.)
