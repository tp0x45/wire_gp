"""Physics revision 2: shared powertrain, pace and backward compatibility."""
import sys,tempfile,unittest
from pathlib import Path
import numpy as np
import wire_gp as w
from wgpcore import physics as p
from wgpcore.persistence import atomic_write
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from calibrate_physics import run, straight
from validate_powertrain import drive
class RC7Tests(unittest.TestCase):
    def test_unboosted_gears_and_calibrated_performance(self):
        z=run(False,False,False);x=run(True,False,False);b=run(True,False,True)
        self.assertEqual(x['gears'],list(range(1,9)));self.assertGreaterEqual(max(z['gears']),7)
        self.assertTrue(285<z['peak_kmh']<305 and 310<x['peak_kmh']<330 and 330<b['peak_kmh']<355)
        self.assertTrue(2.5<x['threshold_seconds']['100']<3.1 and 4.5<x['threshold_seconds']['200']<5.5)
        self.assertTrue(all(a[1]==a[0]+1 for a in x['shifts']));self.assertLess(x['shifts'][3][2],225.)
    def test_shared_wheel_power_and_redline(self):
        for g in range(1,9):
            for v in range(1,105):
                if p.raw_rpm(v,g)<=p.REDLINE:self.assertLessEqual(p.drive_force(g,p.rpm_at(v,g))*v,p.WHEEL_POWER+1e-6)
            self.assertEqual(p.drive_force(g,p.REDLINE),0.)
        self.assertEqual(p.rev_factor(p.REDLINE),0.);self.assertEqual(p.shift_gear(255/3.6,4,1.),5)
    def test_hysteresis_no_immediate_reverse_shift(self):
        for g in range(1,8):
            v=p.SHIFT_UP/p.raw_rpm(1.,g)
            self.assertEqual(p.shift_gear(v+.001,g,1.),g+1);self.assertEqual(p.shift_gear(v+.001,g+1,1.),g+1)
        self.assertEqual(p.shift_gear(220/3.6,8,1.),7)
    def test_straight_400m(self):
        for v in (160,200):
            x=straight(v,False);b=straight(v,True)
            self.assertGreater(x['final_kmh'],270.);self.assertGreater(b['final_kmh'],x['final_kmh']);self.assertGreaterEqual(x['gear'],6)
    def test_pace_is_bounded_by_braking_ceiling(self):
        for c in w.CIRCUIT_CATALOG:
            t=w.Track(c);v=t.ideal_rec_mps
            self.assertTrue(np.isfinite(v).all() and (v>0).all());self.assertTrue((v<=t.brake_rec_mps+1e-8).all());self.assertTrue((v*v<=np.roll(v,-1)**2+2*11.5*t.segment_lengths+1e-5).all());self.assertTrue((v<t.brake_rec_mps-.1).any())
    def test_record_migration_once(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'p.json';p1=w.ProfileSaveManager(path);p1.data['physics_revision']=1;p1.data['records']={'ADRIATIC':{'qual':70.,'race':75.}};p1.data['stats']['wins']=3;p1.start_new_championship(3,1,0);atomic_write(path,p1.data)
            p2=w.ProfileSaveManager(path);self.assertEqual(p2.get_record('ADRIATIC'),(None,None));self.assertEqual(p2.data['physics_records']['revision-1']['ADRIATIC']['qual'],70.);self.assertEqual(p2.data['stats']['wins'],3);self.assertTrue(p2.data['championship']['active']);p2.update_lap_record('ADRIATIC',65.,False)
            p3=w.ProfileSaveManager(path);self.assertEqual(p3.get_record('ADRIATIC')[0],65.);self.assertEqual(p3.data['physics_records']['revision-1']['ADRIATIC']['qual'],70.)
    def test_adriatic_actual_straight(self):
        with tempfile.TemporaryDirectory() as d:
            for mode in ('CLASSIC','DRY'):
                for boost in (False,True):
                    r=drive(Path(d)/'p.json',boost,mode)
                    self.assertGreaterEqual(r['distance_m'],600.);self.assertLess(r['distance_m'],602.)
                    self.assertEqual(r['gear'],8);self.assertEqual(r['damage'],0.);self.assertLess(r['max_lat_m'],1.)
                    self.assertGreater(r['final_kmh'],330. if boost else 290.)
