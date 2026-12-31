"""RC2 performance and replay-audio regressions (no SDL required)."""
import tempfile, unittest, math
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch, Mock
import numpy as np
import wire_gp as w
from wgpcore.performance import QUALITY, lod, visible_sphere, camera_sources, trig, ring
from test_core import headless_game
from test_visual import DrawRecorder

class PerformanceTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.path=Path(self.tmp.name)/'profile.json'
    def game(self,ai=19,circuit=0):
        g=headless_game(self.path,ai=ai,circuit=circuit)
        g.width,g.height=800,600; g.scenery_detail=True
        g.screen=SimpleNamespace(fill=lambda *a:None,blit=lambda *a:None)
        g.font_xs=g.font_sm=g.font_md=g.font_lg=SimpleNamespace(render=lambda *a:SimpleNamespace(get_width=lambda:80,get_height=lambda:15))
        g.clock=SimpleNamespace(get_fps=lambda:0.)
        return g
    def test_lod_and_frustum(self):
        for i,(a,b,c,n) in enumerate(QUALITY):
            self.assertEqual([lod(d,i) for d in (0,a,b,c)],[0,1,2,3])
            self.assertEqual(len(ring(n)),n)
        self.assertTrue(visible_sphere((0,0,20),576,800,600))
        self.assertTrue(visible_sphere((16,0,20),576,800,600)) # center outside, car intersects view
        self.assertFalse(visible_sphere((0,0,-10),576,800,600))
        self.assertFalse(visible_sphere((100,0,20),576,800,600))
        self.assertFalse(visible_sphere((0,100,20),576,800,600))
    def test_quality_persistence_and_records(self):
        p=w.ProfileSaveManager(self.path);p.data['records']['VELOCE']={'qual':42.,'race':43.};p.data['settings'].update(quality_idx=0,render_scale_idx=3,perf_overlay=True);self.assertTrue(p.save())
        p=w.ProfileSaveManager(self.path);self.assertEqual(p.get_record('VELOCE'),(42.,43.));self.assertEqual(p.data['settings']['quality_idx'],0);self.assertEqual(p.data['settings']['render_scale_idx'],3);self.assertTrue(p.data['settings']['perf_overlay'])
    def test_all_profiles_render_full_grid_and_reduce_calls(self):
        for circuit in range(7):
            g=self.game(circuit=circuit);self.assertEqual(len(g.ai_cars),19); before=[(a.x,a.z,a.speed) for a in g.ai_cars]
            for mode in (0,1):
                g.render_mode_idx=mode
                for cam in range(4):
                    g.camera_mode=cam; counts=[]
                    for quality in range(4):
                        g.quality_idx=quality; rec=DrawRecorder()
                        with patch.object(w,'pygame',SimpleNamespace(draw=rec)):g.render_world()
                        self.assertFalse(rec.bad);self.assertGreater(rec.calls,0);counts.append(rec.calls)
                    if circuit==0 and cam==0:self.assertLess(counts[0],counts[3])
            self.assertEqual([(a.x,a.z,a.speed) for a in g.ai_cars],before)
    def test_camera_audio_pan_and_doppler(self):
        def car(i,x,z,heading):return SimpleNamespace(car_id=i,x=x,y=0.,z=z,heading=heading,speed=50.,rpm=11000.)
        sources=camera_sources([car(1,-3,10,math.pi),car(2,3,20,0.),car(3,0,30,0.),car(4,0,200,0.)],(0.,0.,0.,0.,0.))
        self.assertEqual([s[0] for s in sources],[1,2,3]);self.assertGreater(sources[0][2],0);self.assertLess(sources[1][2],0);self.assertLess(sources[0][3],0);self.assertGreater(sources[1][3],0)
    def test_replay_uses_recorded_audio_not_live_and_mutes_pause(self):
        g=self.game(ai=3);g.muted=False;g.audio=SimpleNamespace(update=Mock());g.camera_mode=0
        g.car.rpm=8000.;g.car.pedal_throttle=.4;g.recorder.record(g)
        g.car.rpm=12000.;g.car.pedal_throttle=.8;g.total_session_time=1.;g.recorder.record(g)
        g.replay_active=True;g.replay_time=.25;g.replay_paused=False
        with patch.object(w,'pygame',SimpleNamespace(draw=DrawRecorder())):
            g._render_replay(0.)
            args,kwargs=g.audio.update.call_args;self.assertAlmostEqual(args[0],9000.);self.assertAlmostEqual(args[1],.5);self.assertFalse(args[6]);self.assertFalse(kwargs['external']);self.assertEqual(g.car.rpm,12000.)
            g.replay_paused=True;g._render_replay(0.);self.assertTrue(g.audio.update.call_args.args[6])
            g.camera_mode=3;g.replay_paused=False;g._render_replay(0.);self.assertTrue(g.audio.update.call_args.kwargs['external'])
    def test_external_pcm_silent_without_sources_and_stereo_with_sources(self):
        audio=w.EngineAudio();audio.enabled=True;audio.channels=2; captured=[]
        audio.channel=SimpleNamespace(get_queue=lambda:None,get_busy=lambda:False,play=lambda s:captured.append(s))
        with patch.object(w,'pygame',SimpleNamespace(sndarray=SimpleNamespace(make_sound=lambda x:x))):
            audio.update(12000,.8,True,.5,False,[],external=True)
            audio.update(12000,.8,True,.5,False,[(1,10.,30.,-.8,11000)],external=True)
        self.assertEqual(captured[0].shape,(3969,2));self.assertFalse(np.any(captured[0]));self.assertTrue(np.any(captured[1]));self.assertTrue(np.any(captured[1][:,0]!=captured[1][:,1]))
    def test_scaled_scene_restores_native_canvas_and_cockpit(self):
        class Surface:
            def __init__(self,size): self.size=size
            def convert(self,other):return self
            def get_bitsize(self):return 32
            def get_masks(self):return (1,2,3,0)
        g=self.game(ai=0);g.quality_idx=0;g.render_scale_idx=0;g.camera_mode=2;original=Surface((800,600));g.screen=original
        calls=[];g._render_world_impl=lambda:calls.append(('world',g.width,g.height,g.screen.size));g.render_f1_cockpit_overlay=lambda:calls.append(('cockpit',g.width,g.height,g.screen.size))
        fake=SimpleNamespace(Surface=Surface,error=RuntimeError,transform=SimpleNamespace(scale=lambda src,size,dst:calls.append(('scale',src.size,size))))
        with patch.object(w,'pygame',fake): g.render_world()
        self.assertEqual(calls,[('world',600,450,(600,450)),('scale',(600,450),(800,600)),('cockpit',800,600,(800,600))]);self.assertIs(g.screen,original)
