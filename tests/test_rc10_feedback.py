"""Presentation-only feedback tests, without SDL."""
import unittest
from types import SimpleNamespace as NS
from unittest.mock import patch
import numpy as np
import wire_gp as w
from wgpcore import physics as phys

class FeedbackTests(unittest.TestCase):
    def test_audio_restored_threshold_and_external_silence(self):
        def sample(speed, slip, external=False):
            a=w.EngineAudio(); a.enabled=True; a.channels=2; chunks=[]
            a.channel=NS(get_queue=lambda:None,get_busy=lambda:False,play=chunks.append)
            np.random.seed(7)
            a.update(9000,.4,False,slip,False,[],speed=speed,external=external)
            return chunks[0].astype(float)
        with patch.object(w,'pygame',NS(sndarray=NS(make_sound=lambda x:x))):
            slow=sample(60/3.6,0.)
            fast=sample(250/3.6,0.)
            below=sample(250/3.6,.25)
            scrub=sample(250/3.6,.9)
            quiet=sample(250/3.6,.9,True)
            self.assertTrue(np.array_equal(fast,below))
            self.assertGreater(np.sqrt(np.mean((fast-slow)**2)),0.)
            self.assertGreater(np.sqrt(np.mean((scrub-fast)**2)),100.)
            self.assertFalse(np.any(quiet))
            self.assertLessEqual(np.max(np.abs(scrub)),32767.)

    def test_pace_note_toggle_and_pit_suppression(self):
        g=w.WireGPGame.__new__(w.WireGPGame); g.height=600; g.width=800; g.track_idx=0; g.compact_hud=True
        g.car=NS(assist_pace_notes=True,strategy=None,speed=200/3.6)
        g.track=NS(circuit_revision=1,get_pace_note=lambda *a:('SHARP LEFT',80,3,35))
        rendered=[]; blits=[]
        font=NS(render=lambda text,*a:(rendered.append(text) or NS(get_width=lambda:100,get_height=lambda:20,set_alpha=lambda a:None)))
        g._feedback_font=lambda size:font; g.screen=NS(blit=lambda *a:blits.append(a))
        g._draw_pace_feedback(62)
        self.assertIn('BRAKE NOW!',rendered); self.assertEqual(len(blits),4)
        g.car.assist_pace_notes=False; g._draw_pace_feedback(62); self.assertEqual(len(blits),4)
        g.car.assist_pace_notes=True; g.car.strategy=NS(requested=True)
        g._draw_pace_feedback(62); self.assertEqual(len(blits),4)

    def test_chase_speed_uses_road_speed_and_current_gear(self):
        g=w.WireGPGame.__new__(w.WireGPGame); g.width=800; g.height=600
        g.car=NS(speed=170/3.6,gear=4,rpm=10000)
        rendered=[]; blits=[]; sizes=[]
        font=NS(render=lambda text,*a:(rendered.append(text) or NS(get_width=lambda:80,get_height=lambda:20)))
        g.font_xs=font; g._feedback_font=lambda size:(sizes.append(size) or font)
        g.screen=NS(blit=lambda surf,pos:blits.append(pos))
        with patch.object(w,'pygame',NS(draw=NS(rect=lambda *a:None))):
            g._draw_chase_speed(510)
        self.assertIn('170',rendered); self.assertIn('4',rendered); self.assertIn('KM/H',rendered)
        self.assertGreaterEqual(sizes[0],38)
        self.assertTrue(all(0<=x<800 and 0<=y<600 for x,y in blits))
        self.assertEqual(phys.REVISION,5)

    def test_pause_panel_contains_all_text(self):
        for width,height in ((640,480),(800,600),(1280,720)):
            g=w.WireGPGame.__new__(w.WireGPGame); g.width=width; g.height=height
            def font(size):
                return NS(render=lambda text,*a:NS(get_width=lambda:len(text)*size//2,get_height=lambda:size+3))
            g.font_sm=font(15); g.font_md=font(20)
            rects=[]; blits=[]
            g.screen=NS(blit=lambda surf,pos:blits.append((surf,pos)))
            with patch.object(w,'pygame',NS(draw=NS(rect=lambda screen,col,rect,*a:rects.append(rect)))):
                g.render_freeze_pause_banner()
            x,y,bw,bh=rects[0]
            self.assertTrue(0<=x and x+bw<=width and 0<=y and y+bh<=height)
            for surf,(sx,sy) in blits:
                self.assertTrue(x<sx and sx+surf.get_width()<x+bw)
                self.assertTrue(y<sy and sy+surf.get_height()<y+bh)
