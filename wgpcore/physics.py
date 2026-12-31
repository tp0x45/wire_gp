"""Shared reduced-order dry-track vehicle force model; SI units."""
import math
MASS=768.; G=9.81; WHEELBASE=3.35
REVISION=5
RATIOS=(0.,4.65,3.48,2.82,2.35,2.04,1.82,1.70,1.56)
FINAL_DRIVE=3.15; WHEEL_RADIUS=.335; IDLE_RPM=4200.; SHIFT_UP=12500.; SHIFT_DOWN=8800.; REDLINE=14000.
PEAK_TORQUE=465.; WHEEL_POWER=540_000.; EFFICIENCY=.94; DRAG_Z=.85; DRAG_X=.67
ERS_CAPACITY=4_000_000.; ERS_POWER=350_000.; REGEN_POWER=200_000.
def clamp(v,lo,hi): return max(lo,min(hi,v))
def grip(v,bank=0.,aero=False,damage=0.,surface='asphalt'):
    mu={'asphalt':1.65,'kerb':1.32,'runoff':.70,'asphalt_runoff':1.32,'gravel':.52}[surface]
    return mu*(G*math.cos(bank)+.003*v*v*(.74 if aero else 1.)*(1.-.30*damage))
def drag(v,aero=False,damage=0.,surface='asphalt'):
    v=abs(v); return (DRAG_X if aero else DRAG_Z)*(1.+.28*damage)*v*v+220.+8.5*v+({'runoff':32.,'gravel':72.,'asphalt_runoff':5.}.get(surface,0.)*v)
def raw_rpm(v,gear):
    return abs(v)/WHEEL_RADIUS*RATIOS[gear]*FINAL_DRIVE*60/(2*math.pi)
def rpm_at(v,gear): return clamp(raw_rpm(v,gear),IDLE_RPM,REDLINE)
def automatic_gear(v):
    return next((g for g in range(1,8) if raw_rpm(v,g)<SHIFT_UP),8)
def shift_gear(v,gear,throttle):
    # Predict RPM after a downshift to avoid hunting or over-rev.
    rpm=raw_rpm(v,gear)
    if gear<8 and rpm>=SHIFT_UP and throttle>.2: return gear+1
    if gear>1 and raw_rpm(v,gear-1)<SHIFT_UP-500:
        if rpm<SHIFT_DOWN: return gear-1
        if throttle>.8 and rpm<10400. and drive_force(gear-1,rpm_at(v,gear-1))>1.05*drive_force(gear,rpm_at(v,gear)): return gear-1
    return gear
def engine_torque(rpm):
    return PEAK_TORQUE*max(.65,1.-.22*((rpm-10800.)/6500.)**2)
def drive_force(gear,rpm):
    # Effective crank torque and finite wheel power, including at the clutch-slip launch.
    if not 1<=gear<=8: return 0.
    force=min(engine_torque(rpm)*RATIOS[gear]*FINAL_DRIVE*EFFICIENCY/WHEEL_RADIUS,
              WHEEL_POWER*RATIOS[gear]*FINAL_DRIVE*60/(2*math.pi*max(IDLE_RPM,rpm)*WHEEL_RADIUS))
    return force*clamp((REDLINE-rpm)/500.,0.,1.)
def launch_limit(v):
    # Reduced-order clutch/launch traction cap, fades out above 130 km/h.
    return 8500.+max(0.,abs(v)-25.)*1400.
def rev_factor(rpm): return clamp((REDLINE-rpm)/500.,0.,1.)
def pace_acceleration(v,aero,slope,curvature,bank):
    gear=automatic_gear(v)
    available=min(drive_force(gear,rpm_at(v,gear)),launch_limit(v))/MASS
    lateral=abs(-curvature*v*v+G*math.sin(bank))
    budget=grip(v,bank,aero)*.90
    return min(available,math.sqrt(max(0.,budget*budget-lateral*lateral)))-drag(v,aero)/MASS-G*math.sin(slope)
def combined_forces(longitudinal,lateral,limit):
    demand=math.hypot(longitudinal,lateral); scale=min(1.,limit/max(1e-9,demand))
    return longitudinal*scale,lateral*scale,clamp(demand/max(limit,1e-9),0.,3.)
# Digital braking: moderate longitudinal priority, still inside the same force circle.
KEYBOARD_BRAKE_PRIORITY=.35

def keyboard_braking_forces(longitudinal,lateral,limit,brake):
    ax,ay,load=combined_forces(longitudinal,lateral,limit)
    if longitudinal>=0. or load<=1. or brake<=0. or limit<=0.:
        return ax,ay,load
    target=max(longitudinal,-limit)
    ax+=KEYBOARD_BRAKE_PRIORITY*clamp(brake,0.,1.)*(target-ax)
    # Keep as much lateral force as the remaining physical budget permits.
    ay=math.copysign(min(abs(ay),math.sqrt(max(0.,limit*limit-ax*ax))),ay)
    return ax,ay,load

def ers_request(energy,v,dt):
    return min(5500.,ERS_POWER/v,max(0.,energy)/(dt*v)) if v>5 and dt>0 else 0.
def ers_step(energy,v,boost,brake,dt):
    v=max(0.,v); return clamp(energy-boost*v*dt+min(REGEN_POWER,max(0.,brake)*v)*.75*dt,0.,ERS_CAPACITY)
def corner_speed(curvature,bank):
    k=abs(curvature)
    if k<.0001: return 88.
    help=-math.copysign(1.,curvature)*G*math.sin(bank)
    num=max(2.,.84*1.65*G*math.cos(bank)+help); den=k-.84*1.65*.003
    return 88. if den<=0 else min(88.,math.sqrt(num/den))
