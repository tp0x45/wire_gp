"""SDL-independent geometry and renderer contract tests (not a real SDL playtest)."""
import math
import random
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
import numpy as np
import wire_gp as w
from wgpcore.scenery import build_scenery, mesh, road_clearance, PALETTES
from test_core import headless_game


class DrawRecorder:
    def __init__(self): self.calls=0; self.bad=[]
    def _check(self, color, coords):
        self.calls+=1
        if not all(0<=c<=255 for c in color[:3]) or not np.isfinite(coords).all():
            self.bad.append((color,coords)); raise ValueError('invalid draw geometry')
    def polygon(self, screen, color, points, width=0): self._check(color,points)
    def line(self, screen, color, a,b,width=1): self._check(color,(a,b))
    def aaline(self,screen,color,a,b,width=1): self.line(screen,color,a,b)
    def lines(self,screen,color,closed,points,width=1): self._check(color,points)
    def rect(self,screen,color,rect,width=0): self._check(color,rect)
    def circle(self,screen,color,center,radius,width=0): self._check(color,(*center,radius))

class SceneryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.scenes=[(w.Track(c,0),None) for c in w.CIRCUIT_CATALOG]
        cls.scenes=[(t,build_scenery(t)) for t,_ in cls.scenes]

    def test_deterministic_and_isolated_randomness(self):
        for t,p in self.scenes:
            before=random.getstate(); self.assertEqual(p,build_scenery(t)); self.assertEqual(before,random.getstate())

    def test_track_clearance_and_prop_separation(self):
        for t,props in self.scenes:
            self.assertGreater(len(props),150)
            for i,p in enumerate(props):
                self.assertGreaterEqual(road_clearance(t,p.x,p.z)+1e-6,t.width/2+2.2+p.radius)
                for q in props[:i]:
                    self.assertGreaterEqual(math.hypot(p.x-q.x,p.z-q.z)+1e-6,p.radius+q.radius+.7)

    def test_unique_circuit_identity_and_night(self):
        required={'VELOCE':'tree','ARDENNES':'pine','PACIFICA':'wheel','HARBOR':'marina','HIGHLANDS':'tower','VEGAS':'hotel','ADRIATIC':'villa'}
        for t,p in self.scenes:
            self.assertTrue({'grandstand','garage',required[t.circuit_def['id']]}<={q.kind for q in p})
        self.assertLess(max(PALETTES['VEGAS'][0]),min(PALETTES['VELOCE'][0])+20)

    def test_meshes_bounded_and_finite(self):
        for t,props in self.scenes:
            for p in props:
                hi,lo=mesh(p,True),mesh(p,False)
                self.assertGreaterEqual(len(hi),len(lo)); self.assertGreater(len(lo),0)
                for pts,col in hi+lo:
                    self.assertGreaterEqual(len(pts),3)
                    self.assertTrue(np.isfinite(pts).all())
                    self.assertTrue(all(0<=x<=255 for x in col))
                    self.assertTrue(all(math.hypot(x-p.x,z-p.z)<=p.radius+.06 for x,y,z in pts))

    def test_profile_preference_no_record_migration(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'profile.json'; p=w.ProfileSaveManager(path)
            p.data['records']['VELOCE']={'qual':42.,'race':43.}; p.data['settings']['scenery_detail']=False; p.save()
            q=w.ProfileSaveManager(path)
            self.assertEqual(q.get_record('VELOCE'),(42.,43.)); self.assertFalse(q.data['settings']['scenery_detail']); self.assertEqual(q.data['track_revision'],2)

    def test_render_contract_all_tracks_styles_cameras_and_lod(self):
        font=SimpleNamespace(render=lambda *args:SimpleNamespace(get_width=lambda:80,get_height=lambda:15))
        with tempfile.TemporaryDirectory() as d:
            for circuit in range(len(w.CIRCUIT_CATALOG)):
                g=headless_game(Path(d)/'profile.json',ai=4,circuit=circuit)
                g.width,g.height=800,600; g.screen=SimpleNamespace(fill=lambda *a:None,blit=lambda *a:None)
                g.font_xs=g.font_sm=g.font_md=g.font_lg=font
                rec=DrawRecorder()
                with patch.object(w,'pygame',SimpleNamespace(draw=rec)):
                    for detail in (True,False):
                        g.scenery_detail=detail
                        for mode in range(2):
                            g.render_mode_idx=mode
                            for camera in range(len(w.WireGPGame.CAMERA_NAMES)):
                                g.camera_mode=camera; before=rec.calls; g.render_world()
                                self.assertGreater(rec.calls-before,100)
                    # Mid-lap, away from start infrastructure.
                    g.dist_along=g.track.total_length*.42
                    idx,p,nrm,yaw,y,pitch,bank=g.track.sample_at_distance(g.dist_along)
                    g.track_idx=idx; g.car.x,g.car.z=p; g.car.y=y; g.car.heading=yaw; g.car.pitch=pitch; g.car.roll=bank; g._snap_camera_to_car()
                    g.scenery_detail=True; g.render_mode_idx=1; g.camera_mode=0; g.render_world()
                self.assertEqual(rec.bad,[])
                self.assertIsNotNone(g.track._visual_scene)
