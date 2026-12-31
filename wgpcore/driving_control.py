"""RC5 keyboard mapping and low-speed recovery; pure functions, SI units."""
import math
from .circuit_design import keyboard_gain

TURN_ENTRY = 5/3.6
TURN_YAW = 1.85
TURN_CREEP = .65


def keyboard_controls(keys, pg, wasd=False):
    """Classic arrows + A/Z; legacy WASD keeps A steering and Q/Z shifting."""
    throttle = float(keys[pg.K_UP] or keys[pg.K_w])
    brake = float(keys[pg.K_DOWN] or keys[pg.K_s])
    steer = float(bool(keys[pg.K_RIGHT] or (wasd and keys[pg.K_d]))) - float(bool(keys[pg.K_LEFT] or (wasd and keys[pg.K_a])))
    return throttle, brake, steer, bool(keys[pg.K_q] or (not wasd and keys[pg.K_a])), bool(keys[pg.K_z])


def power_turn_allowed(speed, throttle, brake, steer, lateral_speed=0.):
    return abs(speed)<=TURN_ENTRY and abs(lateral_speed)<1.5 and throttle>=.7 and brake>=.7 and abs(steer)>=.5


def power_turn_step(speed, yaw_rate, heading, steer, dt):
    """Explicit low-speed manoeuvre, not a tyre model; short moving arc, no teleport."""
    speed += (TURN_CREEP-speed)*min(1.,8*dt)
    yaw_rate += (TURN_YAW*steer-yaw_rate)*min(1.,9*dt)
    heading += yaw_rate*dt
    return speed,yaw_rate,heading,math.sin(heading)*speed*dt,math.cos(heading)*speed*dt


def digital_pedals(throttle, brake, throttle_in, brake_in, dt):
    """Keyboard only: opposing *released* pedals must not fight a new command.

    Explicit simultaneous input retains brake priority; the separate low-speed
    power-turn manoeuvre still sees both raw keys. Analog axes are untouched.
    """
    if brake_in > .5:
        throttle = 0.
        throttle_in = 0.
    elif throttle_in > .5:
        brake = 0.
    throttle += (throttle_in-throttle)*min(1., (8. if throttle_in > .5 else 12.)*dt)
    brake += (brake_in-brake)*min(1., (6. if brake_in > .5 else 16.)*dt)
    return throttle, brake


def digital_steering(speed, position, steer_in, dt):
    """Faster low-speed turn-in/centering; exact RC9 response above 200 km/h."""
    # Full low-speed improvement through 126 km/h; smooth fade to zero at 200.
    blend = max(0., min(1., (200/3.6-abs(speed))/(200/3.6-35.)))
    blend = blend*blend*(3.-2.*blend)
    if abs(steer_in) > .01:
        gain = keyboard_gain(speed, position)*(1.+.65*blend)
        position = max(-1., min(1., position+steer_in*gain*dt))
    else:
        position *= max(0., 1.-(5.2+4.8*blend)*dt)
        if abs(position) < .015:
            position = 0.
    linear = .45+.20*blend
    curved = position*(linear+(1.-linear)*abs(position))
    return position, curved
