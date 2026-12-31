"""RC8 geometry, AI calibration, keyboard and profile compatibility."""
import math,tempfile,unittest
from pathlib import Path
import numpy as np
import wire_gp as w
from wgpcore import circuit_design as cd, physics as p
from wgpcore.scenery import road_clearance
from wgpcore.persistence import atomic_write
from wgpcore.replay import Recorder
from test_core import headless_game

class RC8Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.tracks=[w.Track(c) for c in w.CIRCUIT_CATALOG]
    def test_layout_profiles_and_unchanged_centerline(self):
        for t in self.tracks:
            old=w.Track(t.circuit_def,0);np.testing.assert_array_equal(old.points,t.points);np.testing.assert_array_equal(old.elevations,t.elevations)
            self.assertEqual(t.width,old.width);self.assertIsNone(old.safety);self.assertIsNotNone(t.safety)
            if t.has_street_fences:self.assertFalse(t.safety.obstacles)
            else:
                self.assertGreater(len(t.safety.obstacles),500)
                self.assertTrue((t.safety.gravel>=t.safety.asphalt).all());self.assertTrue((t.safety.asphalt>t.width/2+1.1).any())
    def test_barrier_clearance_and_pit_openings(self):
        for t in self.tracks:
            for (i,col),(a,b) in t.safety.walls.items():
                self.assertFalse(cd.excluded(t,float(t.cum_dist[i]),(-1,1)[col]));self.assertFalse(cd.excluded(t,float(t.cum_dist[(i+1)%len(t.points)]),(-1,1)[col]))
                for f in (0.,.5,1.): self.assertGreaterEqual(cd.clearance(t,np.array([a[0]*(1-f)+b[0]*f,a[2]*(1-f)+b[2]*f])),11.1-1e-7)
            for s in np.linspace(0,t.total_length,150,endpoint=False):
                _,pos,n,h,y,*_=t.sample_at_distance(s)
                self.assertFalse(list(t.environment.contacts(float(pos[0]),float(pos[1]),y,h)),(t.name,s))
            if t.safety.obstacles:
                o=t.safety.obstacles[len(t.safety.obstacles)//2];self.assertTrue(any(a.kind=='circuit barrier' for a,_ in t.environment.contacts(o.x,o.z,o.y,o.heading)))
    def test_adriatic_props_outside_safety_envelope(self):
        t=self.tracks[-1]
        for q in t.scenery_props:
            if q.kind in ('villa','pine','cypress','stonewall','promenade','tree'):
                self.assertGreaterEqual(road_clearance(t,q.x,q.z),29.+q.radius-1e-6)
        self.assertTrue(any(q.kind=='villa' for q in t.scenery_props));self.assertTrue(any(q.kind=='marina' for q in t.scenery_props))
    def test_surfaces_and_digital_steering(self):
        self.assertGreater(p.grip(60,surface='asphalt'),p.grip(60,surface='asphalt_runoff'))
        self.assertGreater(p.grip(60,surface='asphalt_runoff'),p.grip(60,surface='gravel'))
        self.assertGreater(p.drag(60,surface='gravel'),p.drag(60,surface='runoff'))
        t=self.tracks[0]; i,col=np.argwhere(t.safety.gravel-t.safety.asphalt>3)[0];sign=(-1,1)[col]
        self.assertEqual(t.safety.surface(i,sign*(t.safety.asphalt[i,col]-.1)),'asphalt_runoff');self.assertEqual(t.safety.surface(i,sign*(t.safety.asphalt[i,col]+.1)),'gravel')
        self.assertAlmostEqual(cd.keyboard_gain(10,.4),2.7);self.assertLess(cd.keyboard_gain(85,.4),cd.keyboard_gain(10,.4));self.assertTrue(cd.brake_warning(85.,40.,200.));self.assertFalse(cd.brake_warning(40.,40.,10.))
    def test_ai_profile_monotonic_and_braking(self):
        for t in self.tracks:
            a,b,c=(cd.ai_profile(t,skill) for skill in (.70,.88,1.10))
            self.assertTrue((a<=b+1e-9).all() and (b<=c+1e-9).all());self.assertTrue((a<c-.01).any())
            self.assertTrue((c*c<=np.roll(c,-1)**2+16*t.segment_lengths+1e-7).all())
            self.assertLessEqual(float(np.max(c)),97.2)
    def test_profile_migration_and_archive_revision(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'p.json';m=w.ProfileSaveManager(path);m.data.pop('ai_scale_revision');m.data['settings']['ai_level_idx']=1;m.start_new_championship(3,3,0);m.data['physics_revision']=2;m.data['records']={'VELOCE':{'qual':51.,'race':52.}};atomic_write(path,m.data)
            m=w.ProfileSaveManager(path);self.assertEqual(w.AI_LEVELS[m.data['settings']['ai_level_idx']][1],.88);self.assertEqual(w.AI_LEVELS[m.data['championship']['ai_level_idx']][1],1.03);self.assertEqual(m.data['physics_records']['revision-2']['VELOCE']['qual'],51.);m.save();self.assertEqual(w.ProfileSaveManager(path).data['settings']['ai_level_idx'],w.AI_DEFAULT)
            g=headless_game(path,mode=0,ai=0);r=Recorder();g.total_session_time=1.;r.record(g);g.total_session_time=2.;r.record(g)
            for rev in (0,1):
                f=Path(d)/f'{rev}.json.gz';r.export(f,'VELOCE','PRACTICE','CLASSIC',['YOU'],circuit_revision=rev);g._load_archive_view(f);self.assertEqual(g.archive_view.track.circuit_revision,rev);self.assertEqual(bool(g.archive_view.track.safety),bool(rev))
    def test_distance_boards(self):
        for t in self.tracks:
            signs={sign[4] for sign in t.turn_signs};self.assertTrue({'200','150','100','50'}<=signs)
