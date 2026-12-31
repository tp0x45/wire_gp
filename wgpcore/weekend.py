"""Optional strategy simulation; deterministic weather and a marked shared pit strip.
SI units. Classic mode leaves the v1.7 driving/record model intact.
"""
from dataclasses import dataclass
import math

MODES=('CLASSIC','DRY','WET','CHANGEABLE')
COMPOUNDS=('SOFT','MEDIUM','HARD','INTER','WET')
COLORS={'SOFT':(235,60,65),'MEDIUM':(240,205,54),'HARD':(230,235,238),'INTER':(50,205,100),'WET':(60,145,255)}
# dry grip, fully wet grip, wear per km
TYRES={'SOFT':(1.05,.49,.065),'MEDIUM':(1.,.54,.043),'HARD':(.96,.58,.028),'INTER':(.86,.82,.045),'WET':(.76,.94,.052)}
PIT_START=25.; PIT_END=235.; PIT_EDGE=4.7; PIT_LANE=6.35; PIT_BOX=190.; PIT_LIMIT=80/3.6

def clamp(x,a,b): return max(a,min(b,x))
def wetness(mode,t):
    if mode=='WET': return .85
    if mode=='CHANGEABLE': return clamp((t-50)/65,0,1)*.9 if t<230 else clamp(.9-(t-230)/100,0,.9)
    return 0.

def recommended(w): return 'WET' if w>=.70 else 'INTER' if w>=.30 else 'MEDIUM'
def in_strip(dist,lat): return PIT_START<=dist<=PIT_END and PIT_EDGE<=lat<=8.0

def speed_factor(tyre,w,wear):
    dry,wet,_=TYRES[tyre]; return (dry+(wet-dry)*clamp(w,0,1))*(1.-.35*clamp(wear,0,1))

@dataclass
class Strategy:
    compound:str='MEDIUM'
    fuel:float=30.
    wear:float=0.
    requested:bool=False
    next_compound:str='MEDIUM'
    service_remaining:float=0.
    stops:int=0
    serviced:bool=False
    box:float=PIT_BOX
    @classmethod
    def start(cls,compound,km,laps):
        return cls(compound=compound,next_compound=compound,fuel=max(20.,km*(laps+2)*2.4+5.))
    def factor(self,w): return speed_factor(self.compound,w,self.wear)
    def consume(self,dt,speed,throttle,load,w):
        km=abs(speed)*dt/1000
        _,_,rate=TYRES[self.compound]
        mismatch=1.+(1.2*w if self.compound in COMPOUNDS[:3] else 1.2*(1-w))
        self.wear=clamp(self.wear+km*rate*mismatch*(.65+.35*clamp(load,0,2)),0,1)
        self.fuel=max(0.,self.fuel-km*(.65+1.25*clamp(throttle,0,1)))
    def request(self):
        if self.service_remaining<=0 and not self.serviced: self.requested=not self.requested
    def tick_pit(self,dt,dist,lat,speed,damage,pit=None):
        """Return True while immobilised; finish service exactly once. No teleport."""
        if not (pit.contains(dist,lat) if pit else in_strip(dist,lat)):
            if self.service_remaining>0: self.service_remaining=0.
            self.serviced=False
            return False
        if self.serviced: return False
        if self.requested and (pit.in_box(dist,lat,self.box) if pit else abs(dist-self.box)<=4.) and abs(speed)<.8:
            if self.service_remaining<=0: self.service_remaining=2.5+max(0.,damage)*.045
            self.service_remaining=max(0.,self.service_remaining-dt)
            if self.service_remaining<=1e-9:
                self.service_remaining=0.; self.compound=self.next_compound; self.wear=0.; self.stops+=1; self.requested=False; self.serviced=True
            return True
        self.service_remaining=0.
        return False

# Player-only optional stopping assistance; AI retains the original pit strategy.
PIT_ASSIST_DECEL=3.5
PIT_STOP_TARGET=PIT_BOX-1.5


def pit_target_speed(dist):
    """Conservative approach cap in m/s; stop inside the existing +/-4 m bay."""
    return min(PIT_LIMIT, math.sqrt(2*PIT_ASSIST_DECEL*max(0.,PIT_STOP_TARGET-dist)))


def pit_guidance(s, dist, lat, speed, length, pit=None):
    """Short, actionable messages; never report an extra lap when already in strip."""
    if s.service_remaining>0: return 'SERVICE', f'{s.next_compound} | {s.service_remaining:.1f}s remaining'
    if s.serviced: return 'TYRES FITTED', f'{s.compound} | follow pit exit' if pit else f'{s.compound} | release brake, drive out'
    if not s.requested: return 'PIT READY', f'B request | T select {s.next_compound}'
    if pit:
        from .pitlane import ENTRY, EXIT, SERVICE
        pos=pit.signed(dist); box=pit.signed(s.box)
        if pit.contains(dist,lat):
            if pos>box+4: return 'BOX MISSED', 'Reverse carefully into your amber box'
            if abs(pos-box)<=4: return 'STOP IN BOX', 'Keep left in amber box; release gas'
            return 'PIT APPROACH', f'Box {max(0.,box-pos):.0f} m | keep left near bay'
        if ENTRY-100<=pos<=ENTRY+85: return 'MOVE LEFT', 'Enter cyan pit route before timing line'
        return 'PIT REQUESTED', f'Entry {(ENTRY-dist)%length:.0f} m | left before start line'
    if PIT_START<=dist<=PIT_END:
        if not in_strip(dist,lat): return 'MOVE RIGHT', 'Enter cyan strip | slow to 80 km/h'
        if dist>s.box+4: return 'BOX MISSED', 'Stop, reverse carefully into amber box'
        if abs(dist-s.box)<=4: return 'STOP IN BOX', 'Release gas; brake to a standstill'
        return 'PIT APPROACH', f'Box {max(0.,s.box-dist):.0f} m | limit 80 km/h'
    return 'PIT REQUESTED', f'Entry {(PIT_START-dist)%length:.0f} m | right after start line'
