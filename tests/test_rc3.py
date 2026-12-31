import math,tempfile,unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock,patch
import numpy as np
import wire_gp as w
from test_core import headless_game
from wgpcore.environment import Obstacle,contact,footprint,StaticIndex,tunnel_obstacles,resolve_velocity
from wgpcore.performance import AdaptiveQuality
from wgpcore.scenery import Prop

class RC3Tests(unittest.TestCase):
    def test_static_index_and_rotated_obb(self):
        o=Obstacle('villa',-26.,-40.,0.,math.pi/4,4.,6.)
        idx=StaticIndex([o]);self.assertTrue(list(idx.contacts(o.x,o.z,0.,0.)));self.assertFalse(list(idx.contacts(0,0,0,0)));self.assertFalse(list(idx.contacts(o.x,o.z,8,0.)))
        self.assertIsNone(contact(o.x+30,o.z,0,o))
        p=Prop('tree',0,0,0,0,8,8,10,(0,0,0),(1,1,1));self.assertAlmostEqual(footprint(p).half_width,.48)
        self.assertIsNone(footprint(Prop('seawater',0,0,0,0,8,8,.1,(0,0,0),(1,1,1))))
    def test_clear_track_and_tunnel(self):
        for c in w.CIRCUIT_CATALOG:
            t=w.Track(c)
            for s in np.linspace(0,t.total_length,80,endpoint=False):
                _,p,n,h,y,*_=t.sample_at_distance(s)
                self.assertFalse(list(t.environment.contacts(float(p[0]),float(p[1]),y,h)))
            if c['id']=='ADRIATIC':
                walls=list(tunnel_obstacles(t));self.assertEqual(len(walls),52)
                o=walls[20];self.assertTrue(any(k.kind=='tunnel wall' for k,_ in t.environment.contacts(o.x,o.z,o.y,o.heading)))
                _,p,n,h,y,*_=t.sample_at_distance(780);self.assertFalse(list(t.environment.contacts(float(p[0]),float(p[1]),y,h)))
    def test_response(self):
        speed,lat,closing=resolve_velocity(50,0,0,0,-1)
        self.assertAlmostEqual(closing,50);self.assertLess(speed,0);self.assertAlmostEqual(lat,0)
        self.assertEqual(resolve_velocity(50,0,0,0,1),(50.,0.,0.))
    def test_actual_player_impact_and_damage_toggle(self):
        with tempfile.TemporaryDirectory() as d:
            for damage in (True,False):
                g=headless_game(Path(d)/'profile.json',mode=0);c=g.car;t=g.track
                o=next(o for o in t.environment.obstacles if o.kind=='garage');c.heading=o.heading;c.x=o.x-math.sin(c.heading)*(o.half_length+2.5);c.z=o.z-math.cos(c.heading)*(o.half_length+2.5);c.y=o.y;c.speed=50.;c.crash_mode_enabled=damage
                g.track_idx,g.lat_offset,g.dist_along=t.project_point(c.x,c.z,0);g.audio.play_crash_sfx=Mock();g._resolve_environment()
                self.assertLess(c.speed,50);self.assertFalse(g.lap_tracker.valid);self.assertEqual(c.damage_pct>0,damage);g.audio.play_crash_sfx.assert_called_once()
                self.assertFalse(list(t.environment.contacts(c.x,c.z,c.y,c.heading)))
    def test_adaptive_hysteresis_and_ceiling(self):
        a=AdaptiveQuality();self.assertEqual(a.update(.016,3),3)
        for _ in range(180):a.update(.05,3)
        self.assertEqual(a.level,0)
        for _ in range(1900):a.update(.016,2)
        self.assertEqual(a.level,2);self.assertEqual(a.update(.016,0),0)
    def test_audio_shift_timer_and_external_pcm(self):
        a=w.EngineAudio();a.enabled=True;a.channels=2;out=[]
        a.channel=SimpleNamespace(get_queue=lambda:None,get_busy=lambda:False,play=out.append)
        with patch.object(w,'pygame',SimpleNamespace(sndarray=SimpleNamespace(make_sound=lambda x:x))):
            a.update(11000,.8,False,0.,False,[(1,12.,20.,.4,11000)],external=True)
            a.update(11000,.8,False,0.,False,[],gear=2)
        self.assertEqual(out[0].shape,(3969,2));self.assertTrue(np.any(out[0]));self.assertTrue(np.any(out[0][:,0]!=out[0][:,1]));self.assertEqual(a.shift_blip_timer,0.)
