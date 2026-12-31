"""2D oriented rectangle SAT contact; normal points from B to A."""
import math

def obb_contact(ax,az,ah,bx,bz,bh,half_width=.96,half_length=2.68):
    def axes(h):
        return ((math.cos(h),-math.sin(h)),(math.sin(h),math.cos(h)))
    aa,bb=axes(ah),axes(bh)
    dx,dz=ax-bx,az-bz
    best=None
    for nx,nz in aa+bb:
        a=half_width*abs(nx*aa[0][0]+nz*aa[0][1])+half_length*abs(nx*aa[1][0]+nz*aa[1][1])
        b=half_width*abs(nx*bb[0][0]+nz*bb[0][1])+half_length*abs(nx*bb[1][0]+nz*bb[1][1])
        d=dx*nx+dz*nz
        pen=a+b-abs(d)
        if pen<=0: return None
        if best is None or pen<best[2]:
            sign=1 if d>=0 else -1
            best=(nx*sign,nz*sign,pen)
    return best
