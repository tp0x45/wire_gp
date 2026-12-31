"""Generate source-backed RC8 SVGs; no graphics libraries required."""
import sys,json,math
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
import wire_gp as w
from wgpcore import circuit_design as cd
from html import escape
OUT=ROOT/'images/architecture'
BG='#101c28'; FG='#dce9ef'; CY='#53c9d4'; MUTED='#99adba'; GOLD='#e3ba6a'; GREEN='#70ceac'
def text(x,y,s,size=16,color=FG,anchor='start'):
    return f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" text-anchor="{anchor}">{escape(str(s))}</text>'
def line(x1,y1,x2,y2,c=MUTED,width=1):return f'<path d="M{x1:.2f} {y1:.2f} L{x2:.2f} {y2:.2f}" stroke="{c}" stroke-width="{width}" fill="none"/>'
def save(name,W,H,body):
    (OUT/name).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><rect width="100%" height="100%" rx="12" fill="{BG}"/><g font-family="DejaVu Sans, sans-serif">'+''.join(body)+'</g></svg>\n')
def main():
    tracks=[w.Track(c) for c in w.CIRCUIT_CATALOG]; body=[text(24,33,'RC8 | Seven circuit safety plans',24),text(24,57,'Actual centerlines and generated physical barrier chords; street clamp walls shown schematically.',14,MUTED)]
    for j,t in enumerate(tracks):
        x=20+(j%3)*386;y=82+(j//3)*240; W=360;H=195
        p=t.points; mn=p.min(axis=0)-32; mx=p.max(axis=0)+32; scale=min(W/(mx[0]-mn[0]),H/(mx[1]-mn[1]));
        def xy(a,b):return (x+W/2+(a-(mx[0]+mn[0])/2)*scale,y+H/2-(b-(mx[1]+mn[1])/2)*scale)
        pts=[xy(a,b) for a,b in p];body.append(f'<polyline points="'+ ' '.join(f'{a:.1f},{b:.1f}' for a,b in pts+[pts[0]])+f'" stroke="#8ea1ab" stroke-width="{max(2,16.5*scale):.1f}" fill="none" stroke-linejoin="round"/>')
        if t.has_street_fences:
            for side in (-1,1):
                q=p+t.normals*side*9.8;coords=[xy(a,b) for a,b in q];body.append('<polyline points="'+' '.join(f'{a:.1f},{b:.1f}' for a,b in coords+[coords[0]])+'" stroke="#e3ba6a" stroke-width="1" fill="none"/>')
        else:
            for a,b in t.safety.low_walls.values():body.append(line(*xy(a[0],a[2]),*xy(b[0],b[2]),GOLD,1.3))
        body.extend([text(x+5,y+H+23,t.circuit_def['id']+(' | street' if t.has_street_fences else f' | {len(t.safety.obstacles)} barrier segments'),15),text(x+5,y+H+41,f'{t.total_length:.1f} m main centerline',12,MUTED)])
    save('17_circuit_plans.svg',1180,820,body)
    t=tracks[-1];i=next(i for i in range(len(t.points)) if t.safety.asphalt[i,0]>14 and t.safety.gravel[i,0]>22 and t.safety.asphalt[i,1]>14 and t.safety.gravel[i,1]>22); center=590; sc=15; b=[text(24,34,'RC8 | Adriatic: actual safety cross-section',24),text(24,58,f'Sampled at s = {t.cum_dist[i]:.1f} m; widths shrink where local geometry requires.',14,MUTED)]
    def rect(lo,hi,y,h,c):return f'<rect x="{center+lo*sc:.1f}" y="{y}" width="{(hi-lo)*sc:.1f}" height="{h}" fill="{c}"/>'
    b.append(rect(-34,34,110,170,'#4b6749'));b.append(rect(-8.25,8.25,110,170,'#5c646d'))
    for j,sign in enumerate((-1,1)):
        a=float(t.safety.asphalt[i,j]);g=float(t.safety.gravel[i,j]);end=(t.safety.walls.get((i,j)) or t.safety.walls.get(((i-1)%len(t.points),j)))
        for lo,hi,c in [(8.25,9.35,'#bc6462'),(9.35,a,'#848d93'),(a,g,'#bba582')]:b.append(rect(min(sign*lo,sign*hi),max(sign*lo,sign*hi),110,170,c))
        barrier=math.hypot(end[0][0]-t.points[i,0],end[0][2]-t.points[i,1]) if end else g+.5
        b.append(rect(sign*barrier-.12,sign*barrier+.12,96,198,'#d6e0e5'))
        for x,lab in [(sign*(a+9.35)/2,'asphalt'),(sign*(a+g)/2,'gravel'),(sign*barrier,'wall')]:b.append(text(center+x*sc,310 if lab!='wall' else 338,lab,13,FG,'middle'))
    b.extend([text(center,194,'16.5 m MAIN TRACK',18,FG,'middle'),text(24,378,'Off-track grip coefficients: asphalt runoff 1.32, gravel 0.52, grass/runoff 0.70; timed lap invalidated.',15,MUTED)])
    save('18_runoff_section.svg',1180,405,b)
    b=[text(24,33,'RC8 | Adriatic AI pace calibration',24),text(24,57,'Target profiles from the actual code; not measured laps or a safe-speed guarantee.',14,MUTED)]
    W=1080;H=280;left=65;top=85
    def xy(s,v):return left+s/t.total_length*W, top+H-v*3.6/360*H
    for v in range(0,361,60):
        xx,yy=xy(0,v/3.6);b.extend([line(xx,yy,left+W,yy,'#344654'),text(xx-10,yy+4,v,12,MUTED,'end')])
    for skill,col in [(.70,'#8aafcc'),(.88,CY),(1.,GREEN),(1.1,GOLD)]:
        coords=[xy(s,v) for s,v in zip(t.cum_dist,cd.ai_profile(t,skill))];b.append('<polyline points="'+' '.join(f'{x:.1f},{y:.1f}' for x,y in coords)+'" stroke="'+col+'" stroke-width="2" fill="none"/>')
    for j,(skill,col) in enumerate([(.70,'#8aafcc'),(.88,CY),(1.,GREEN),(1.1,GOLD)]):b.extend([line(80+j*170,398,110+j*170,398,col,3),text(120+j*170,403,f'{skill*100:.0f}%',15)])
    b.extend([text(590,382,'Distance along circuit (m)',14,MUTED,'middle'),text(26,78,'km/h',12,MUTED)])
    save('19_ai_pace.svg',1180,426,b)
if __name__=='__main__':main()
