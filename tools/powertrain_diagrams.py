"""Editable SVG figures from the RC7 force model and numerical validation JSON."""
import sys,math,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from architecture_diagrams import Diagram,BLUE,GREEN,ORANGE,RED,GRAY,INK
from wgpcore import physics as p
import wire_gp as w

def chart(d,x,y,W,H,xmax,ymax,xticks,yticks,xlab,ylab,xmin=0):
    X=lambda v:x+W*(v-xmin)/(xmax-xmin);Y=lambda v:y+H-H*v/ymax
    for v in xticks:
        d.line(X(v),y,X(v),y+H,'#dce4e9',width=1);d.txt(X(v),y+H+18,v,11,GRAY,'middle')
    for v in yticks:
        d.line(x,Y(v),x+W,Y(v),'#dce4e9',width=1);d.txt(x-10,Y(v)+4,v,11,GRAY,'end')
    d.line(x,y+H,x+W,y+H,INK);d.line(x,y,x,y+H,INK);d.txt(x+W/2,y+H+38,xlab,13,INK,'middle');d.txt(x,y-12,ylab,13,INK)
    return X,Y

def curve(d,X,Y,points,col,dash=False):
    d.s.append('<polyline points="'+' '.join(f'{X(a):.2f},{Y(b):.2f}' for a,b in points)+'" fill="none" stroke="'+col+'" stroke-width="2.8"'+(' stroke-dasharray="7 5"' if dash else '')+'/>')

def key(d,x,y,t,col,dash=False):d.line(x,y,x+24,y,col,dash=dash,width=3);d.txt(x+33,y+4,t,12,INK)

def main():
    j=json.loads((ROOT/'validation/rc7-physics-calibration.json').read_text())
    d=Diagram('14 / Shared powertrain and shift schedule','Physics revision 2 • effective crank torque, 540 kW wheel-power ceiling, eight usable ratios',470)
    X,Y=chart(d,75,105,460,272,400,18000,range(0,401,100),range(0,18001,3000),'Road speed (km/h)','Wheel force (N)')
    # Show the actual nominal unboosted selectable gear force and aerodynamic resistance.
    speeds=range(0,381,2)
    curve(d,X,Y,[(v,min(p.drive_force(p.automatic_gear(v/3.6),p.rpm_at(v/3.6,p.automatic_gear(v/3.6))),p.launch_limit(v/3.6))) for v in speeds],BLUE)
    for aero,col in ((False,ORANGE),(True,GREEN)):curve(d,X,Y,[(v,p.drag(v/3.6,aero)) for v in speeds],col)
    key(d,82,439,'Available ICE wheel force',BLUE);key(d,280,439,'Z resistance',ORANGE);key(d,420,439,'X resistance',GREEN)
    d.txt(575,100,'Full-throttle automatic shifts',17,INK,bold=True);d.txt(575,121,'Measured on synthetic flat X-mode run',12,GRAY)
    for k,(old,new,v) in enumerate(j['cases'][1]['shifts']):
        y=143+37*k;d.txt(575,y+13,f'{old} → {new}',13,INK,bold=True);d.rect(639,y,270,15,'#e1e8ec','#e1e8ec',2);d.rect(639,y,270*v/320,15,BLUE,BLUE,2);d.txt(958,y+13,f'{v:.1f}',12,INK,'end')
    d.txt(958,413,'km/h',11,GRAY,'end');d.footer('Nominal unboosted force plotted with launch cap; actual force also depends on throttle, braking and combined tyre budget.');d.save('14_powertrain.svg')
    d=Diagram('15 / Controlled acceleration calibration','Actual FormulaCar.update, 120 Hz, flat synthetic road, full keyboard throttle, no damage or opponents',465)
    X,Y=chart(d,75,105,865,275,45,360,range(0,46,5),range(0,361,60),'Time (s)','Speed (km/h)')
    for c,col in zip(j['cases'][:3],(ORANGE,BLUE,GREEN)):curve(d,X,Y,[(0,0)]+[(a[0],a[1]) for a in c['samples']],col)
    key(d,80,436,'Z, no ERS',ORANGE);key(d,290,436,'X, no ERS',BLUE);key(d,515,436,'X, ERS held (finite energy)',GREEN)
    d.footer('Boost peak is transient: the battery depletes and speed converges toward unboosted equilibrium. Not a lap-time test.');d.save('15_acceleration.svg')
    t=w.Track(w.CIRCUIT_CATALOG[6]);r=json.loads((ROOT/'validation/rc7-adriatic-straight.json').read_text())
    d=Diagram('16 / Adriatic main-straight envelope','Nominal reachable pace and separate braking ceiling; actual test traces from −300 m to +300 m',465)
    X,Y=chart(d,75,105,865,275,400,360,range(-400,401,100),range(0,361,60),'Signed distance from timing line (m)','Speed (km/h)',xmin=-400)
    ds=range(-400,401,5)
    def limit(d,field):i,*_=t.sample_at_distance(d);return float(getattr(t,field)[i])*3.6
    curve(d,X,Y,[(s,limit(s,'brake_rec_mps')) for s in ds],GRAY,True);curve(d,X,Y,[(s,limit(s,'ideal_rec_mps')) for s in ds],BLUE)
    for c,col in zip(r['cases'][:2],(ORANGE,GREEN)):
        pts=[(c['start_s']+a[0],a[1]) for a in c['samples']]+[(c['start_s']+c['distance_m'],c['final_kmh'])];curve(d,X,Y,pts,col)
    d.line(X(0),105,X(0),380,GRAY,dash=True);key(d,80,435,'Braking ceiling',GRAY,True);key(d,275,435,'Nominal pace',BLUE);key(d,457,435,'Test: no ERS',ORANGE);key(d,655,435,'Test: ERS held',GREEN)
    d.footer('Test begins at 200 km/h on the centerline, ends before the next turn; traces are not safe braking instructions.');d.save('16_adriatic_pace.svg')
if __name__=='__main__':main()
