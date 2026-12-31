"""Release candidate regressions; use temporary paths, not the user's data."""
import gzip,json,tempfile,unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch, Mock
import wire_gp as w
from wgpcore.archive import load_archive
from wgpcore.persistence import read_json
from test_core import headless_game

class ReleaseCandidate(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name)
    def test_profile_nonfinite_recovers_backup(self):
        path=self.root/'profile.json';p=w.ProfileSaveManager(path);p.data['records']['VELOCE']={'qual':45.,'race':None};self.assertTrue(p.save());self.assertTrue(p.save())
        for bad in ('NaN','Infinity','1e999'):
            path.write_text('{"stats":{"extra":'+bad+'}}')
            with self.assertRaises(ValueError):read_json(path)
            recovered=w.ProfileSaveManager(path);self.assertEqual(recovered.get_record('VELOCE'),(45.,None));self.assertTrue(recovered.save())
    def test_profile_huge_integer_recovers(self):
        path=self.root/'profile.json';p=w.ProfileSaveManager(path);p.data['stats']['wins']=4;p.save();p.save();path.write_text('{"stats":{"wins":'+('9'*400)+'}}')
        self.assertEqual(w.ProfileSaveManager(path).data['stats']['wins'],4)
    def test_bad_archive_discrete_fields(self):
        path=self.root/'replay-test.json.gz'
        for key,value in [('gear',1.5),('track_idx',-1),('x',10**400),('x',float('nan'))]:
            pose={'x':0.,'y':0.,'z':0.,'heading':0.,'speed':0.,key:value}
            data={'format':'wire-gp-replay-1','circuit':'VELOCE','tags':['YOU'],'frames':[{'time':t,'wet':0.,'started':True,'lights':0,'cars':[[pose,None]]} for t in (0.,.1)]}
            with gzip.open(path,'wt') as f:json.dump(data,f)
            with self.assertRaises(ValueError):load_archive(path,{'VELOCE'})
    def test_failed_display_rolls_back(self):
        g=headless_game(self.root/'profile.json');g.width,g.height=w.RESOLUTIONS[0];g.res_idx=5;g.fullscreen=True
        class DisplayError(Exception): pass
        restored=SimpleNamespace(get_size=lambda:w.RESOLUTIONS[0]);mode=Mock(side_effect=[DisplayError(),DisplayError(),restored])
        with patch.object(w,'pygame',SimpleNamespace(FULLSCREEN=1,SCALED=2,error=DisplayError,display=SimpleNamespace(set_mode=mode))):g._apply_display()
        self.assertEqual(g.res_idx,0);self.assertFalse(g.fullscreen);self.assertIs(g.screen,restored)
    def test_failed_profile_save_notifies(self):
        g=headless_game(self.root/'profile.json')
        with patch.object(g.profile,'save',return_value=False):g._save_user_settings()
        self.assertIn('save failed',g.presentation_msg);self.assertEqual(g.presentation_timer,4.)
    def test_smoke_failure_reports_without_sdl(self):
        with patch.object(w,'pygame',None), patch.object(w.sys,'stderr',None):self.assertEqual(w.executable_smoke_test(self.root/'captures'),1)
        self.assertEqual(json.loads((self.root/'captures/smoke-report.json').read_text())['status'],'FAIL')
