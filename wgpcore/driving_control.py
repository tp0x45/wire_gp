"""RC5 keyboard mapping and low-speed recovery; pure functions, SI units."""
import math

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
