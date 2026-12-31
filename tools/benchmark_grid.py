"""Reproducible full-field headless race. Does not measure graphical FPS."""
import argparse
import random
import sys
import tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'tests')]
from test_core import headless_game
import wire_gp as w

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--circuit',type=int,choices=range(1,len(w.CIRCUIT_CATALOG)+1),default=1)
    parser.add_argument('--ai',type=int,choices=range(1,20),default=19)
    parser.add_argument('--weather',choices=w.wk.MODES,default='CLASSIC')
    parser.add_argument('--spectator',action='store_true',help='20 AI only; no player classification')
    args=parser.parse_args()
    random.seed(17)
    with tempfile.TemporaryDirectory() as tmp:
        g=headless_game(Path(tmp)/'profile.json',mode=4 if args.spectator else 2,ai=args.ai,circuit=args.circuit-1)
        g.weekend_mode=args.weather; g.compound=w.wk.recommended(w.wk.wetness(args.weather,0.)); g.start_session(); g.race_started=True
        if not args.spectator: g.car.crashed_out=True
        for step in range(120*int((3+3)*g.track.total_length/12+120)):
            g._simulate_step(1/120,0.,0.,0.,False,False,False,False,False,'SPECTATOR GP' if args.spectator else 'GRAND PRIX RACE',3)
            if g.session_finished: break
        print(f'{w.CIRCUIT_CATALOG[args.circuit-1]["id"]}: {g.total_session_time:.3f} s simulation')
        for i,e in enumerate(g.final_standings,1):
            status='DNF' if e['dnf'] else f'{e["finish_time"]:.3f}s'
            print(f'P{i:02d} {e["tag"]:12s} L{e["laps_completed"]} {status}')
        if not g.session_finished or any(a.lap_tracker.dnf or not a.finished for a in g.ai_cars):
            raise SystemExit('FAIL: some AI did not finish')
        print(f'PASS: {len(g.ai_cars)}/{len(g.ai_cars)} AI classified as finishers; '+('no human player' if args.spectator else 'player DNF'))
        if args.weather!='CLASSIC': print('AI pit stops:',sum(a.strategy.stops for a in g.ai_cars))
if __name__=='__main__': main()
