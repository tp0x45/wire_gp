"""Presentation-only configuration and geometry; no SDL dependency."""
import math
from .identity import TEAMS

LIVERIES = (
    ('VECTOR', (0,255,255), (255,70,90)),
    ('ADRIATIC', (31,148,174), (244,213,125)),
    ('SCARLET', (227,55,55), (244,228,205)),
    ('MIDNIGHT', (84,105,220), (255,185,45)),
    ('EMERALD', (32,180,109), (235,245,235)),
    ('SILVER', (192,207,220), (39,168,192)),
)
LIVERIES += tuple((name,primary,accent) for tag,name,primary,accent,shape in TEAMS)
RESOLUTIONS = ((800,600),(1024,768),(1280,960),(1280,720),(1600,900),(1920,1080))

def focal_length(height, speed=0., dynamic=False):
    """Preserve vertical framing across aspect ratios; widen up to 8% at speed."""
    return height*.96*(1.-.08*min(1.,abs(speed)/95.) if dynamic else 1.)

def map_points(points, rect):
    x,y,w,h=rect
    lo=points.min(axis=0); hi=points.max(axis=0); center=(lo+hi)/2
    span=hi-lo; scale=min(w/max(1.,span[0]),h/max(1.,span[1]))
    return [(x+w/2+(p[0]-center[0])*scale,y+h/2-(p[1]-center[1])*scale) for p in points]

_DIGITS=('abcdef','bc','abdeg','abcdg','bcfg','acdfg','acdefg','abc','abcdefg','abcdfg')
_SEGMENTS={'a':((0,1),(1,1)),'b':((1,1),(1,.5)),'c':((1,.5),(1,0)),'d':((0,0),(1,0)),'e':((0,0),(0,.5)),'f':((0,.5),(0,1)),'g':((0,.5),(1,.5))}
def rear_number_edges(number):
    """Two digits on the outward rear face, viewed from behind (+screen x reversed)."""
    edges=[]
    for j,ch in enumerate(f'{number%100:02d}'):
        for seg in _DIGITS[int(ch)]:
            def pt(p): return ((j-0.5)*.22+(p[0]-.5)*.15,.59+p[1]*.13,-2.40)
            edges.append(tuple(pt(p) for p in _SEGMENTS[seg]))
    return edges
