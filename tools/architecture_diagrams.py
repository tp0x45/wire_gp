"""Generate original editable SVG technical illustrations, independent of SDL."""
from pathlib import Path
from html import escape
import json,math
ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'images'/'architecture';OUT.mkdir(exist_ok=True)
BG='#f5f8fa'; INK='#183244'; BLUE='#237d9d'; ORANGE='#c77926'; GREEN='#21866b'; GRAY='#658093'; RED='#b94b52'
class Diagram:
    def __init__(self,title,sub,h=410):
        self.h=h;self.s=[f'<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="{h}" viewBox="0 0 1000 {h}" font-family="DejaVu Sans,Arial,sans-serif">',f'<rect width="1000" height="{h}" rx="12" fill="{BG}"/>','<defs><marker id="arr" markerWidth="8" markerHeight="8" refX="7" refY="3" orient="auto"><path d="M0 0 L7 3 L0 6" fill="#658093"/></marker></defs>']; self.txt(28,34,title,23,bold=True);self.txt(28,58,sub,13,GRAY)
    def txt(self,x,y,t,size=15,color=INK,anchor='start',bold=False):self.s.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" text-anchor="{anchor}" font-weight="{"bold" if bold else "normal"}">{escape(str(t))}</text>')
    def rect(self,x,y,w,h,fill='#ffffff',stroke=GRAY,r=8):self.s.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>')
    def line(self,x,y,X,Y,color=GRAY,arrow=False,dash=False,width=2):self.s.append(f'<path d="M{x} {y} L{X} {Y}" fill="none" stroke="{color}" stroke-width="{width}"'+(' marker-end="url(#arr)"' if arrow else '')+(' stroke-dasharray="7 5"' if dash else '')+'/>')
    def circle(self,x,y,r,fill='none',stroke=BLUE,dash=False):self.s.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="2"'+(' stroke-dasharray="6 5"' if dash else '')+'/>')
    def poly(self,pts,fill,stroke=GRAY):self.s.append(f'<polygon points="{" ".join(f"{x},{y}" for x,y in pts)}" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>')
    def box(self,x,y,w,h,title,lines=(),stroke=BLUE):
        self.rect(x,y,w,h,'#ffffff',stroke);self.txt(x+w/2,y+26,title,16,stroke,'middle',True)
        for i,l in enumerate(lines):self.txt(x+w/2,y+47+i*17,l,12,INK,'middle')
    def footer(self,t):self.txt(28,self.h-14,t,11,GRAY)
    def save(self,name): (OUT/name).write_text('\n'.join(self.s+['</svg>'])+'\n')

def main():
    d=Diagram('01 / Runtime architecture','Authoritative simulation, presentation and persistence have separate responsibilities.',430)
    d.box(30,94,205,84,'Input & session',['Keyboard / wheel','Weekend / mode']);d.box(280,94,425,84,'120 Hz fixed simulation',['Vehicle physics • AI • contacts • race timing','Track geometry • strategy • environment'],GREEN);d.box(750,94,220,84,'Profile',['Atomic JSON','Records / settings'],ORANGE);d.line(235,136,280,136,arrow=True);d.line(705,136,750,136,arrow=True)
    d.box(30,245,205,100,'Recorder',['10 Hz pose samples','Rolling + session archives']);d.box(280,245,205,100,'CPU 3D renderer',['Wireframe / GP1 Solid','Camera, LOD, projection']);d.box(530,245,205,100,'Procedural audio',['Engine + up to 3 rivals','90 ms stereo chunks']);d.box(780,245,190,100,'SDL / display',['Surface + HUD','Mixer output']);d.line(385,178,132,245,arrow=True);d.line(480,178,382,245,arrow=True);d.line(605,178,632,245,arrow=True);d.line(235,300,280,300,arrow=True);d.s.append('<path d="M382 345 V370 H875 V345" fill="none" stroke="#658093" stroke-width="2" marker-end="url(#arr)"/>');d.line(735,325,780,325,arrow=True);d.footer('Replay supplies temporary interpolated poses; rendering and playback never award race results.');d.save('01_runtime.svg')
    d=Diagram('02 / Tyre force budget','Combined longitudinal and lateral acceleration is scaled to the same available grip.',410)
    for x,ax,ay,title in ((240,0,-94,'Straight acceleration'),(650,72,-62,'Corner exit')):
        cy=226;d.circle(x,cy,100,'#e7f3ef',GREEN,True);d.line(x-125,cy,x+125,cy);d.line(x,cy-118,x,cy+118);d.line(x,cy,x+ax,cy+ay,ORANGE,True,width=4);d.circle(x,cy,4,INK,INK);d.txt(x,104,'Longitudinal',12,GRAY,'middle');d.txt(x+125,cy-9,'Lateral',12,GRAY,'end');d.txt(x,360,title,16,INK,'middle',True)
    d.txt(815,135,'Demand: hypot(ax, ay)',12,BLUE);d.txt(815,158,'Scale: min(1, limit/demand)',11,BLUE);d.txt(815,181,'Slip rises near the limit.',12,BLUE);d.footer('Schematic acceleration-space circle; actual radius depends on speed, banking, surface, damage and tyre factor.');d.save('02_force_budget.svg')
    d=Diagram('03 / Active Aero and energy','X reduces drag on eligible straights; Z preserves downforce. ERS is a finite energy store.',400)
    for x,mode,ang,col in ((45,'Z / high downforce',24,ORANGE),(375,'X / low drag',3,BLUE)):
        d.txt(x+140,104,mode,17,col,'middle',True);d.line(x,230,x+280,230);d.poly([(x+15,210),(x+42,190),(x+105,186),(x+139,148),(x+178,186),(x+250,194),(x+270,210)],'#72a9b9');d.circle(x+55,213,21,'#354a56',INK);d.circle(x+220,213,24,'#354a56',INK)
        for xx,yy in ((x+35,172),(x+230,135)):
            d.line(xx,yy+5,xx,190,GRAY);d.s.append(f'<rect x="{xx-25}" y="{yy}" width="50" height="8" rx="2" fill="{col}" transform="rotate({ang} {xx} {yy})"/>')
        d.txt(x+140,265,('Drag coefficient 1.24' if ang==24 else 'Drag coefficient 0.86'),15,col,'middle',True);d.txt(x+140,288,('Downforce factor 1.00' if ang==24 else 'Downforce factor 0.74'),13,GRAY,'middle')
    d.box(705,112,260,195,'ERS / 4 MJ',['Boost ≤350 kW; force ≤5500 N','Energy decreases with F × v × dt','Braking recovers energy','X mode ≠ ERS boost','Brake assist can cancel X'],GREEN);d.footer('Flap angles are illustrative, not mesh dimensions; exact local vertices are in CAR_DESIGN and REFERENCE_DATA.');d.save('03_aero_ers.svg')
    d=Diagram('04 / Track geometry & environmental contact','XZ-plane broad phase and OBB contact; decorative water and canopies are not solid.',450)
    d.rect(30,85,575,305,'#e8f1e6',GREEN,0);d.rect(220,85,190,305,'#7e8c95',GRAY,0)
    for y in range(90,390,24):d.line(315,y,315,y+12,'#ffffff',width=2)
    for x in (125,205,285,365,445,525):d.line(x,85,x,390,GRAY,dash=True,width=1)
    for y in (150,230,310):d.line(30,y,605,y,GRAY,dash=True,width=1)
    d.rect(450,115,110,72,'#ddd2bc',ORANGE,0);d.txt(505,144,'Building',13,INK,'middle');d.txt(505,162,'OBB',12,INK,'middle');d.circle(495,294,28,'#a2c29c',GREEN);d.rect(489,288,12,12,'#7a634d',ORANGE,0);d.txt(495,334,'Trunk only',12,INK,'middle')
    d.s.append('<g transform="translate(429 160) rotate(-45)"><rect x="-12" y="-32" width="24" height="64" fill="#4595ad" stroke="#183244" stroke-width="2"/><path d="M-16 -25 H16 M-16 25 H16" stroke="#183244" stroke-width="5"/></g>');d.line(452,160,413,160,RED,True,width=3);d.txt(36,105,'24 m cells (schematic)',12,INK);d.txt(315,377,'16.5 m road',12,'#ffffff','middle')
    d.box(640,92,330,75,'Candidate lookup',['Expand static footprint by car radius']);d.line(805,167,805,192,arrow=True);d.box(640,192,330,75,'SAT overlap',['4 axes; minimum translation normal']);d.line(805,267,805,292,arrow=True);d.box(640,292,330,75,'Contact response',['Separate + normal impulse + optional damage'],GREEN);d.footer('Collision geometry is independent of graphics quality. AI stays spline-constrained; no continuous collision detection.');d.save('04_environment.svg')
    d=Diagram('05 / Rendering cost control','Distance-based LOD, whole-car culling and optional reduced 3D surface.',430)
    for i,(title,details) in enumerate((('LOD 0','Full detail'),('LOD 1','Base body + 6 tire segments'),('LOD 2','Simplified body + cockpit'),('LOD 3','Distant silhouette'))):
        x=30+i*235;d.box(x,90,225,125,title,[details]);cx=x+112;sc=1-i*.15
        d.s.append(f'<g transform="translate({cx} 170) scale({sc})"><path d="M-5 -29 H5 L13 -3 L19 18 L8 28 H-8 L-19 18 L-13 -3 Z" fill="#3197ae"/><path d="M-25 -29 H25 V-23 H-25 Z M-20 23 H20 V29 H-20 Z" fill="#c56552"/><path d="M-23 -22 V-8 M23 -22 V-8 M-23 10 V24 M23 10 V24" stroke="#344955" stroke-width="9"/>'+('<circle cx="0" cy="0" r="5" fill="#d8ad45"/>' if i<3 else '')+'</g>')
    d.box(30,265,220,84,'3D scene',['600 × 450 at LOW/AUTO']);d.line(250,307,320,307,arrow=True);d.box(320,265,300,84,'Nearest-neighbor scale',['800 × 600 display']);d.line(620,307,690,307,arrow=True);d.box(690,265,280,84,'Native HUD',['Text, cockpit instruments']);d.footer('Adaptive quality changes only the effective profile under the selected ceiling; physics stays at 120 Hz.');d.save('05_lod_scaling.svg')
    d=Diagram('06 / Trackside TV audio','Three nearest sources within 85 m; listener is the actual camera.',430)
    d.rect(30,110,610,130,'#8996a0',GRAY,0);d.line(30,175,640,175,'#e2e8ea',dash=True)
    for x,y,col,lab in ((105,145,ORANGE,'Approach'),(333,205,GREEN,'Pass-by'),(560,145,BLUE,'Depart')):
        d.rect(x-28,y-11,56,22,col,INK,4);d.rect(x-30,y-17,12,34,'#314653',INK,2);d.rect(x+20,y-17,12,34,'#314653',INK,2);d.line(x+35,y,x+62,y,col,True);d.line(x,y,333,310,col,dash=True);d.txt(x,96,lab,14,col,'middle',True)
    d.rect(314,298,38,26,'#ffffff',BLUE,4);d.poly([(352,304),(368,298),(368,324),(352,318)],BLUE);d.txt(333,347,'Camera / microphone',14,INK,'middle',True)
    d.box(680,100,290,200,'Per-source synthesis',['d = 3D distance','Doppler = 343 / (343 − closing)','Gain = (1 − d/85)^1.7','Stereo square-root pan','Rich V6 pulse + harmonics','Sum ≤3 sources; no onboard mix'],GREEN);d.footer('90 ms blocks; replay reconstructs sound from poses, not a recorded waveform. No acoustic occlusion or tunnel reverb.');d.save('06_spatial_audio.svg')
    d=Diagram('07 / Fixed-step time and replay','Live simulation advances in 1/120 s steps; recording samples poses at 10 Hz.',400)
    for i in range(25):
        x=40+i*36;d.line(x,120,x,150,BLUE if i%12 else GREEN,width=3 if i%12==0 else 1)
    d.line(40,135,904,135,GRAY);d.txt(40,104,'0 s',13);d.txt(472,104,'0.1 s',13,INK,'middle');d.txt(904,104,'0.2 s',13,INK,'end')
    for x in (40,472,904):d.circle(x,135,6,GREEN,GREEN);d.line(x,152,x,194,GREEN,True)
    d.box(30,195,200,77,'Pose A',['Position, RPM, gear']);d.box(375,195,200,77,'Pose B',['Next sampled state']);d.box(770,195,200,77,'Pose C',['Next sampled state']);d.line(230,233,375,233,arrow=True);d.line(575,233,770,233,arrow=True)
    d.box(300,303,400,55,'Interpolated temporary replay pose',[],ORANGE);d.line(475,272,475,303,arrow=True);d.footer('Playback is read-only with respect to live race state. Render FPS can vary; recording is simulation-time based.');d.save('07_fixed_step_replay.svg')
    data=json.loads((ROOT/'validation/rc3-physics-calibration.json').read_text());d=Diagram('08 / Controlled acceleration calibration','Actual FormulaCar.update, flat infinite road, keyboard full throttle, 120 Hz; no opponents.',460)
    x0,y0=66,390;ww,hh=680,300
    for k in range(0,361,60):y=y0-hh*k/360;d.line(x0,y,x0+ww,y,GRAY,width=.7);d.txt(x0-9,y+4,k,11,GRAY,'end')
    for k in range(0,46,5):x=x0+ww*k/45;d.txt(x,410,k,11,GRAY,'middle')
    d.txt(26,83,'km/h',12,GRAY);d.txt(755,410,'s',12,GRAY)
    for i,(c,col,lab) in enumerate(zip(data['cases'],(ORANGE,BLUE,GREEN,RED),('Z / no ERS','X / no ERS','X / ERS held','X / assist target 260'))):
        pts=[(x0,y0)]+[(x0+ww*t/45,y0-hh*v/360) for t,v,*_ in c['samples']];d.s.append(f'<polyline points="{" ".join(f"{x:.2f},{y:.2f}" for x,y in pts)}" fill="none" stroke="{col}" stroke-width="3"/>');d.line(770,110+i*57,797,110+i*57,col,width=3);d.txt(805,114+i*57,lab,12,INK);d.txt(805,132+i*57,f'Peak {c["peak_kmh"]:.1f} km/h',11,GRAY)
    d.footer('Synthetic test, not a real track lap or real-world F1 validation. ERS boost exhausts finite battery energy.');d.save('08_acceleration.svg')
    d=Diagram('09 / Unified input pipeline','Explicit per-action device bindings; calibrated values are independent of hardware polarity.',420)
    for x,title,lines in ((30,'Keyboard',['Always available']),(275,'Wheel / joystick',['SDL raw axis -1..1']),(520,'Gamepad',['Analog stick / triggers']),(765,'Separate pedals',['Independent USB device'])):
        d.box(x,90,205,80,title,lines);d.line(x+102,170,x+102,208,arrow=True)
    d.box(30,210,205,90,'Digital commands',['Arrows / WASD','Keyboard priority'],ORANGE)
    d.box(275,210,695,90,'ControllerManager',['GUID + name + enumeration slot → binding → normalize → dead zone / response','Validate all mappings; neutral-arm; disconnect → zero analog output'],GREEN)
    d.line(132,300,375,332,arrow=True);d.line(622,300,622,332,arrow=True);d.box(275,332,450,55,'Existing fixed-step simulation / 120 Hz',[],BLUE)
    d.footer('Calibration is explicit; no manufacturer-specific axis assumptions or force feedback.');d.save('09_input_pipeline.svg')
    d=Diagram('10 / Calibrated response curves','Normalized steering and pedals; default dead zones 3% and 2%.',440)
    from wgpcore.input_devices import steering,pedal
    for x0,title,kind in ((75,'Steering response','steer'),(570,'Pedal polarity','pedal')):
        y0=345;ww=360;hh=230;d.txt(x0+ww/2,92,title,17,INK,'middle',True)
        for i in range(5):
            x=x0+i*ww/4;d.line(x,y0-hh,x,y0,GRAY,width=.6);d.txt(x,y0+18,f'{-1+i*.5:g}',11,GRAY,'middle')
            y=y0-i*hh/4;d.line(x0,y,x0+ww,y,GRAY,width=.6);d.txt(x0-10,y+3,f'{(-1+i*.5 if kind=="steer" else i*.25):g}',11,GRAY,'end')
        curves=[(BLUE,1.),(ORANGE,2.)] if kind=='steer' else [(BLUE,1.),(ORANGE,-1.)]
        for col,k in curves:
            pts=[]
            for i in range(201):
                raw=-1+i/100;v=steering(raw,-1,0,1,.03,k) if kind=='steer' else pedal(raw,-k,k,.02);pts.append((x0+ww*i/200,y0-hh*((v+1)/2 if kind=='steer' else v)))
            d.s.append(f'<polyline points="{" ".join(f"{x:.2f},{y:.2f}" for x,y in pts)}" fill="none" stroke="{col}" stroke-width="3"/>')
        d.txt(x0+ww/2,386,'Raw axis value',12,GRAY,'middle')
        d.txt(x0,408,'Blue: linear; orange: exponent 2' if kind=='steer' else 'Blue: rest -1; orange: rest +1',12,INK)
    d.footer('Curves generated using the actual input normalization functions. Calibrated asymmetric endpoints are supported.');d.save('10_input_response.svg')
    d=Diagram('11 / Low-speed recovery and pit service','Two bounded driver-assistance paths; neither changes ordinary force coefficients or AI.',440)
    d.box(25,90,300,75,'Power Turn gate',['Both pedals ≥ 70%; |steer| ≥ 50%','Speed ≤ 5 km/h; race active'],ORANGE)
    d.line(175,165,175,190,arrow=True)
    d.box(25,190,300,88,'Recovery arc',['Creep target 0.65 m/s','Yaw target 1.85 × steer rad/s','Release any input → normal driving'],ORANGE)
    d.box(350,90,625,75,'Pit request + forward approach',['Cyan shared strip: 25–235 m after start line; lateral 4.7–8 m','Optional assist limits throttle and adds braking; driver steers'],BLUE)
    d.line(660,165,660,190,arrow=True)
    d.box(350,190,300,88,'Amber service box',['190 m ± 4 m; speed < 0.8 m/s','Hold 2.5 s + repair time','Fit selected tyres exactly once'],GREEN)
    d.box(675,190,300,88,'Exit',['New compound; wear = 0','Stop count +1; repair cleared','Driver merges back'],GREEN)
    d.line(650,235,675,235,arrow=True)
    d.line(175,278,175,315,arrow=True);d.line(500,278,500,315,arrow=True);d.line(825,278,825,315,arrow=True)
    d.box(25,315,950,78,'Existing 120 Hz simulation',['Collision detection • lap invalidation • race timing • replay recording','No teleport, no automatic steering, no separate pit lane'],BLUE)
    d.footer('Power Turn is a recovery approximation. Pit assistance is optional; driver remains responsible for entry and exit.');d.save('11_recovery_pit.svg')
if __name__=='__main__':
    import sys
    sys.path.insert(0,str(ROOT))
    main()
