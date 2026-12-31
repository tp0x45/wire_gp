"""RC5 controls, recovery, pit approach and timing regressions (no SDL)."""
import math,tempfile,unittest
from pathlib import Path
from types import SimpleNamespace
from test_core import headless_game
from wgpcore.driving_control import keyboard_controls,power_turn_allowed
from wgpcore.racing import FixedClock
from wgpcore import weekend as wk
import wire_gp as w

class RC5Tests(unittest.TestCase):
    def setup_game(self,circuit=0,mode='DRY'):
        tmp=tempfile.TemporaryDirectory(); self.addCleanup(tmp.cleanup)
        g=headless_game(Path(tmp.name)/'p.json',mode=0,ai=0,circuit=circuit)
        g.legacy_pit=True;g.weekend_mode=mode;g.start_session();g.race_started=True;g.pit_assist=True
        return g
    def place(self,g,d,lat):
        i,p,n,h,y,sl,b=g.track.sample_at_distance(d);g.track_idx=i;g.dist_along=d;g.lat_offset=lat
        g.car.x,g.car.z=p+n*lat;g.car.y=y+lat*math.sin(b);g.car.heading=h;g.car.pitch=sl;g.car.roll=b;g._snap_camera_to_car()
    def step(self,g,throttle=1,brake=0,steer=0):
        g._simulate_step(1/120,throttle,brake,steer,False,False,False,False,False,'PRACTICE',3)
    def test_az_layout_and_legacy(self):
        pg=SimpleNamespace(**{'K_'+k:i for i,k in enumerate(('UP','DOWN','LEFT','RIGHT','w','s','d','a','q','z'))}); keys=[False]*10;keys[pg.K_a]=True
        self.assertEqual(keyboard_controls(keys,pg,False),(0.,0.,0.,True,False));self.assertEqual(keyboard_controls(keys,pg,True),(0.,0.,-1.,False,False));keys[pg.K_z]=True
        self.assertTrue(keyboard_controls(keys,pg,False)[4]);keys[pg.K_LEFT]=True;self.assertEqual(keyboard_controls(keys,pg,False)[2],-1.)
    def test_power_turn_arc_release_and_lap(self):
        g=self.setup_game(mode='CLASSIC');self.place(g,100,0);g.lap_tracker.started=True; c=g.car;h=c.heading;x,z=c.x,c.z
        for _ in range(240):self.step(g,1,1,1)
        self.assertTrue(c.power_turn);self.assertGreater(c.heading-h,math.pi);self.assertLess(math.hypot(c.x-x,c.z-z),2);self.assertFalse(g.lap_tracker.valid)
        for _ in range(240):self.step(g,1,1,1)
        self.assertGreater(c.heading-h,2*math.pi);self.step(g,0,0,0);self.assertFalse(c.power_turn)
    def test_turn_guards(self):
        self.assertFalse(power_turn_allowed(10,1,1,1));self.assertFalse(power_turn_allowed(0,1,0,1));self.assertFalse(power_turn_allowed(0,1,1,0))
        g=self.setup_game(mode='CLASSIC');g.race_started=False;h=g.car.heading;self.step(g,1,1,1);self.assertEqual(g.car.heading,h);self.assertFalse(g.car.power_turn)
        g.race_started=True;g.car.crashed_out=True;self.step(g,1,1,1);self.assertFalse(g.car.power_turn)
    def test_pit_full_approach_all_circuits(self):
        for circuit in range(len(w.CIRCUIT_CATALOG)):
            with self.subTest(circuit=circuit):
                g=self.setup_game(circuit,'WET' if circuit%2 else 'DRY');self.place(g,110,6.35);st=g.car.strategy;st.requested=True;st.next_compound='HARD';st.wear=.7;g.car.speed=22.;g.car.damage_pct=10
                for i in range(120*25):
                    self.step(g)
                    if st.stops:break
                self.assertEqual((st.stops,st.compound,st.wear,g.car.damage_pct),(1,'HARD',0.,0.));self.assertLess(abs(g.dist_along-st.box),4);self.assertIn('HARD FITTED',g.presentation_msg)
                for _ in range(120): self.step(g)
                self.assertEqual(st.stops,1)
    def test_pit_guidance_and_no_assist_outside_strip(self):
        g=self.setup_game();s=g.car.strategy;s.requested=True
        self.assertEqual(wk.pit_guidance(s,100,0,22,g.track.total_length)[0],'MOVE RIGHT');self.assertEqual(wk.pit_guidance(s,198,6.35,1,g.track.total_length)[0],'BOX MISSED');self.assertEqual(wk.pit_guidance(s,190,6.35,0,g.track.total_length)[0],'STOP IN BOX')
        self.place(g,160,0);g.car.speed=22;self.step(g);self.assertNotEqual(g.car.drive_limit,'PIT ASSIST')
        self.place(g,160,6.35);g.pit_assist=False;self.step(g);self.assertNotEqual(g.car.drive_limit,'PIT ASSIST')
    def test_reverse_then_forward(self):
        g=self.setup_game(mode='CLASSIC');self.place(g,100,0)
        for _ in range(120):self.step(g,0,1,0)
        self.assertEqual(g.car.gear,-1);self.assertLess(g.car.speed,0)
        for _ in range(240):self.step(g,1,0,0)
        self.assertGreaterEqual(g.car.gear,1);self.assertGreater(g.car.speed,0)
    def test_fixed_clock_wall_time(self):
        for fps in (15,30,50,60):
            clock=FixedClock();steps=sum(clock.consume(1/fps) for _ in range(fps*10));self.assertEqual(steps,1200);self.assertEqual(clock.dropped,0)
        clock=FixedClock();self.assertEqual(clock.consume(.5),30);self.assertAlmostEqual(clock.dropped,.25)
