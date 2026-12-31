"""Optional real Pygame/SDL dummy-video smoke test; never touches a user profile."""
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import wire_gp as w

@unittest.skipIf(w.pygame is None,'Pygame/SDL unavailable')
class RenderSmokeTests(unittest.TestCase):
    def test_all_circuits_modes_and_cameras(self):
        with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ,{'SDL_VIDEODRIVER':'dummy','SDL_AUDIODRIVER':'dummy'}):
            profile=w.ProfileSaveManager(Path(tmp)/'profile.json')
            profile.data['settings']['res_idx']=0
            with patch.object(w,'ProfileSaveManager',return_value=profile):
                game=w.WireGPGame()
            try:
                game.muted=True; game.ai_count=2
                for circuit in range(len(w.CIRCUIT_CATALOG)):
                    game.circuit_idx=circuit; game.session_mode_idx=2; game.start_session()
                    game.render_setup_menu(); game.race_started=True
                    game._simulate_step(1/120,1.,0.,0.,False,False,False,False,False,'GRAND PRIX RACE',3)
                    for detail in (True,False):
                        game.scenery_detail=detail
                        for mode in range(2):
                            game.render_mode_idx=mode
                            for camera in range(len(w.WireGPGame.CAMERA_NAMES)):
                                game.camera_mode=camera
                                game.render_world(); game.render_hud(); game.render_start_lights_hud()
                                w.pygame.display.flip()
                game.weekend_mode="WET"; game.compound="WET"; game.start_session(); game.race_started=True
                for mode in range(2):
                    for camera in range(len(w.WireGPGame.CAMERA_NAMES)):
                        game.render_mode_idx=mode; game.camera_mode=camera; game.render_world(); game.render_hud()
                game.final_standings=game.compute_live_standings(); game.render_session_finish_overlay()
                game.render_help_overlay(); game.render_freeze_pause_banner()
            finally:
                w.pygame.quit()
