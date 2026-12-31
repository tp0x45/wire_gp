"""Editable, source-parameter-based RC6 design drawings. No SDL dependency."""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from architecture_diagrams import Diagram,BLUE,ORANGE,GREEN,GRAY,INK
from wgpcore import pitlane as p

def main():
    d=Diagram('12 / Separate pit geometry','Plan view in shared signed track metres; lateral dimension exaggerated for clarity.',465)
    lane=p.PitLane(3000);X=lambda s:70+(s-p.ENTRY)*1.85;Y=lambda l:150-l*8
    d.rect(X(p.ENTRY),Y(8.25),X(p.EXIT)-X(p.ENTRY),132,'#687780','#687780',0)
    d.line(X(p.ENTRY),Y(0),X(p.EXIT),Y(0),'#ffffff',arrow=True,dash=True)
    ss=list(range(int(p.ENTRY),int(p.EXIT),5))+[p.EXIT]
    d.poly([(X(s),Y(lane.center(s)+p.HALF)) for s in ss]+[(X(s),Y(lane.center(s)-p.HALF)) for s in reversed(ss)],'#8397a0',BLUE)
    d.s.append(f'<path d="M'+ ' L'.join(f'{X(s):.1f} {Y(lane.fast_lat(s)):.1f}' for s in ss)+'" stroke="#d8f5ff" stroke-width="2" fill="none" stroke-dasharray="7 4"/>')
    d.line(X(p.SPLIT),Y(p.WALL),X(p.MERGE),Y(p.WALL),INK,width=7)
    for i,s in enumerate(p.BOXES):
        d.rect(X(s-4),Y(p.SERVICE+1.3),8*1.85,2.6*8,'#e7d7b1',ORANGE,1)
        d.rect(X(s-10.5),Y(-21),21*1.85,80,'#d8e0e5',GRAY,2)
        d.txt(X(s),Y(-26)+4,str(i+1),12,INK,'middle',True)
    d.line(X(0),Y(8.25),X(0),Y(-19),GREEN,dash=True,width=3)
    d.txt(X(0),78,'TIMING LINE s = 0',12,GREEN,'middle',True)
    d.txt(86,128,'MAIN TRACK',14,'#ffffff',bold=True)
    d.txt(X(12),Y(p.WALL)-10,'275 m separation wall',12,'#ffffff','middle')
    d.txt(X(p.ENTRY),Y(-9)-5,'ENTRY',12,BLUE,'middle',True);d.txt(X(p.EXIT),Y(-9)-5,'EXIT',12,BLUE,'middle',True)
    d.txt(X(15),Y(p.FAST)-7,'FAST LANE',10,'#ffffff','middle',True)
    d.txt(X(120),Y(-21)-6,'PLAYER BOX 10',12,ORANGE,'middle',True)
    d.line(X(p.ENTRY),419,X(p.EXIT),419,GRAY,arrow=True)
    for s in (p.ENTRY,p.SPLIT,0,p.MERGE,p.EXIT):
        d.line(X(s),413,X(s),425,GRAY);d.txt(X(s),440,f'{s:+.0f} m',12,INK,'middle')
    d.footer('465 m timing-axis extent • 8 m lane • lateral centre −15 m • service −17.2 m • fast −13.2 m • 80 km/h target')
    d.save('12_pit_layout.svg')
    d=Diagram('13 / Pit state, timing and service ownership','Player steers manually; AI uses deterministic lane targets and a shared-box reservation.',455)
    boxes=[(25,85,'REQUEST',['B / AI tyre decision','T selects next compound']),(270,85,'ENTRY',['Approach before s = −220','Target speed → 80 km/h']),(515,85,'FAST LANE',['Separate asphalt','Box reservation / queue']),(760,85,'SERVICE',['Stop in assigned box','Hold 2.5 s + repair'])]
    for x,y,title,lines in boxes:d.box(x,y,215,86,title,lines,GREEN if title=='SERVICE' else BLUE)
    for x in (240,485,730):d.line(x,128,x+30,128,arrow=True)
    d.box(760,207,215,86,'RELEASE',['Fit tyres once','Wear 0 / stops +1'],GREEN);d.line(867,171,867,207,arrow=True)
    d.box(515,207,215,86,'MERGE',['Check fast-lane gap','Yield before main lane']);d.line(760,250,730,250,arrow=True)
    d.box(270,207,215,86,'RACING',['End of branch s = +245','Release reservation']);d.line(515,250,485,250,arrow=True)
    d.box(25,207,215,86,'TIMING',['Same signed progress','Pit laps not best laps'],ORANGE);d.line(270,250,240,250,arrow=True)
    d.box(25,330,950,83,'Authoritative 120 Hz step',['Player world pose / AI spline target → SAT contacts → route-aware timing → replay at 10 Hz','Mesh, signage, crew and camera are read-only presentation; archive pit_revision selects the geometry.'],BLUE)
    d.line(500,293,500,330,arrow=True);d.footer('No new road loop or physics coefficients. Queue and merge checks are heuristic, not a full sporting-rule simulation.');d.save('13_pit_state.svg')
if __name__=='__main__':main()
