"""Presentation-only cache contracts; no SDL required."""
import unittest, tempfile
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import patch
import wire_gp as w
from test_core import headless_game
from test_visual import DrawRecorder

class RenderCacheTests(unittest.TestCase):
    def test_camera_cache_isolated_and_exact(self):
        g=w.WireGPGame.__new__(w.WireGPGame)
        pt=(2.,3.,15.); a=(0.,1.,0.,.2,-.1); b=(1.,2.,3.,-.2,.3)
        expected_a=g._cam_space_pt(pt,a); expected_b=g._cam_space_pt(pt,b)
        self.assertNotEqual(expected_a,expected_b)
        g._frame_vertices={};g._frame_camera=None
        self.assertEqual(g._cam_space_pt(pt,a),expected_a)
        self.assertIs(g._cam_space_pt(pt,a),g._frame_vertices[pt])
        self.assertEqual(g._cam_space_pt(pt,b),expected_b)
        self.assertEqual(g._cam_space_pt(pt,a),expected_a)
        self.assertEqual(len(g._frame_vertices),1)
        # A non-tuple input remains supported by the uncached path.
        self.assertEqual(g._cam_space_pt(list(pt),a),expected_a)

    def test_frame_cache_released_even_on_error(self):
        g=w.WireGPGame.__new__(w.WireGPGame)
        def failed():
            g._cam_space_pt((1.,2.,3.),(0.,0.,0.,0.,0.))
            self.assertEqual(len(g._frame_vertices),1)
            raise RuntimeError('render failure')
        g._render_world_scaled=failed
        with self.assertRaises(RuntimeError):g.render_world()
        self.assertIsNone(g._frame_vertices);self.assertIsNone(g._frame_camera)
        g._render_world_scaled=lambda: self.assertEqual(g._frame_vertices,{})
        g.render_world();self.assertIsNone(g._frame_vertices)

    def test_static_caches_reused_and_draw_contract_stable(self):
        with tempfile.TemporaryDirectory() as tmp:
            g=headless_game(Path(tmp)/'profile.json',ai=4,circuit=5)
            g.width,g.height=800,600;g.quality_idx=1;g.scenery_detail=True
            g.screen=NS(fill=lambda *a:None,blit=lambda *a:None)
            g.font_xs=g.font_sm=g.font_md=g.font_lg=NS(render=lambda *a:NS(get_width=lambda:80,get_height=lambda:15))
            for mode in (0,1):
                g.render_mode_idx=mode; rec=DrawRecorder()
                with patch.object(w,'pygame',NS(draw=rec)):
                    g.render_world(); ribbon=g.track._render_ribbon; scene=g.track._visual_scene
                    calls=rec.calls;g.render_world()
                self.assertIs(g.track._render_ribbon,ribbon);self.assertIs(g.track._visual_scene,scene)
                self.assertEqual(rec.calls,2*calls);self.assertEqual(rec.bad,[])
                self.assertEqual(len(ribbon),len(g.track.points));self.assertIsNone(g._frame_vertices)
