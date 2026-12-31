"""Explicit calibrated input mapping. Pure normalization; SDL adapter is injectable."""
import math
from copy import deepcopy

AXES = ('steering', 'throttle', 'brake')
BUTTONS = ('aero', 'boost', 'gear_up', 'gear_down', 'camera')
DEFAULT = {'enabled': False, 'axes': {}, 'buttons': {}, 'steer_deadzone': .03,
           'pedal_deadzone': .02, 'steer_exponent': 1.0}
NEUTRAL = (0., 0., 0., False, False, False, False, False)


def number(value, lo, hi, default):
    return float(value) if type(value) in (float, int) and lo <= value <= hi and math.isfinite(value) else default


def binding(value, axis=False, steering=False):
    if not isinstance(value, dict): return None
    dev, idx = value.get('device'), value.get('index')
    if not isinstance(dev, str) or not dev or len(dev)>512 or type(idx) is not int or not 0<=idx<256: return None
    out = {'device':dev, 'index':idx}
    if axis:
        rest, full = number(value.get('rest'),-1.,1.,None), number(value.get('full'),-1.,1.,None)
        if rest is None or full is None or abs(full-rest)<.25: return None
        out.update(rest=rest,full=full)
        if steering:
            left=number(value.get('left'),-1.,1.,None)
            if left is None or abs(left-rest)<.25 or (left-rest)*(full-rest)>=0: return None
            out['left']=left
    return out


def sanitize(raw):
    cfg=deepcopy(DEFAULT)
    if not isinstance(raw,dict): return cfg
    cfg['enabled']=raw.get('enabled') is True
    for key,lo,hi in [('steer_deadzone',0,.25),('pedal_deadzone',0,.25),('steer_exponent',.5,3.)]:
        cfg[key]=number(raw.get(key),lo,hi,cfg[key])
    for group,actions in [('axes',AXES),('buttons',BUTTONS)]:
        src=raw.get(group)
        if isinstance(src,dict):
            for name in actions:
                b=binding(src.get(name),group=='axes',name=='steering')
                if b: cfg[group][name]=b
    return cfg


def mapping_conflict(cfg):
    axes=cfg['axes']; steer=axes.get('steering'); gas=axes.get('throttle'); brake=axes.get('brake')
    def same(a,b): return a and b and (a['device'],a['index'])==(b['device'],b['index'])
    if same(steer,gas) or same(steer,brake) or (same(gas,brake) and (abs(gas['rest']-brake['rest'])>.10 or (gas['full']-gas['rest'])*(brake['full']-brake['rest'])>=0)):
        return 'Axis conflict. Shared pedals must move in opposite directions.'
    keys=[(b['device'],b['index']) for b in cfg['buttons'].values()]
    if len(keys)!=len(set(keys)): return 'Button conflict. Map each action to a different button.'
    return None


def pedal(raw, rest, full, deadzone):
    value=max(0.,min(1.,(raw-rest)/(full-rest)))
    return max(0.,(value-deadzone)/(1.-deadzone))


def steering(raw, left, rest, right, deadzone, exponent):
    fraction=(raw-rest)/(right-rest)
    if fraction>=0: sign=1.; amount=fraction
    else: sign=-1.; amount=(raw-rest)/(left-rest)
    return sign * max(0.,(min(1.,amount)-deadzone)/(1.-deadzone))**exponent


def capture_axis(before, after):
    """Capture largest motion; reject ambiguous or insufficient displacement."""
    if len(before)!=len(after): raise ValueError('Device changed; restart calibration')
    ranked=sorted(((abs(b-a),i) for i,(a,b) in enumerate(zip(before,after))),reverse=True)
    if not ranked or ranked[0][0]<.25: raise ValueError('Move the requested control further')
    if len(ranked)>1 and ranked[1][0]>.8*ranked[0][0]: raise ValueError('Move only one axis at a time')
    return ranked[0][1]


class ControllerManager:
    """Enumerate SDL joystick devices; sample configured controls only, no heuristics."""
    def __init__(self, backend, config=None):
        self.backend=backend; self.config=sanitize(config); self.devices={}; self.names={}
        self.active_analog=False; self.armed=False; self.device_name='KEYBOARD'; self.status='Keyboard selected'
        self.rescan()

    def rescan(self):
        self.devices={}; self.names={}; self.armed=False; self.active_analog=False; self.device_name='KEYBOARD'
        try:
            self.backend.init(); seen={}
            for i in range(self.backend.get_count()):
                try:
                    joy=self.backend.Joystick(i); joy.init(); name=joy.get_name().strip() or 'USB controller'
                    guid=str(joy.get_guid()); base=guid+':'+name[:180]; slot=seen.get(base,0); seen[base]=slot+1
                    key=base+':'+str(slot); self.devices[key]=joy; self.names[key]=name[:60]
                except Exception: continue  # SDL errors during hotplug
        except Exception: pass
        self.status='Release all controls to arm' if self.config['enabled'] else 'Keyboard selected'

    def apply(self, config):
        self.config=sanitize(config); self.armed=False; self.active_analog=False; self.device_name='KEYBOARD'

    def axes_snapshot(self, key):
        joy=self.devices[key]; vals=tuple(float(joy.get_axis(i)) for i in range(min(256,joy.get_numaxes())))
        if not all(math.isfinite(v) and -1.01<=v<=1.01 for v in vals): raise ValueError('Invalid axis reading')
        return tuple(max(-1.,min(1.,v)) for v in vals)

    def button_snapshot(self,key):
        joy=self.devices[key]; return tuple(i for i in range(min(256,joy.get_numbuttons())) if joy.get_button(i))

    def sample(self,cfg):
        """Preview or drive; require all three axes and connected devices."""
        if not cfg['enabled']: return NEUTRAL, 'Keyboard selected'
        conflict=mapping_conflict(cfg)
        if conflict: return NEUTRAL, conflict
        try:
            values=[]
            for action in AXES:
                b=cfg['axes'][action]; joy=self.devices[b['device']]
                if b['index']>=joy.get_numaxes(): raise ValueError('Axis missing')
                raw=float(joy.get_axis(b['index']))
                if not math.isfinite(raw) or not -1.01<=raw<=1.01: raise ValueError('Invalid axis')
                if action=='steering': values.append(steering(raw,b['left'],b['rest'],b['full'],cfg['steer_deadzone'],cfg['steer_exponent']))
                else: values.append(pedal(raw,b['rest'],b['full'],cfg['pedal_deadzone']))
            for action in BUTTONS:
                b=cfg['buttons'].get(action)
                if b is None: values.append(False); continue
                joy=self.devices[b['device']]
                if b['index']>=joy.get_numbuttons(): raise ValueError('Button missing')
                values.append(bool(joy.get_button(b['index'])))
            return tuple(values), 'Ready'
        except Exception: return NEUTRAL, 'Mapping incomplete or device unavailable'

    def read_controls(self):
        values,status=self.sample(self.config)
        if status!='Ready': self.armed=False
        elif not self.armed:
            self.armed=abs(values[0])<=.12 and max(values[1:3])<=.05 and not any(values[3:])
            if not self.armed: status='Center wheel and release pedals/buttons'
        self.active_analog=self.armed and status=='Ready'
        self.status=status
        self.device_name=self.names.get(self.config['axes'].get('steering',{}).get('device'),'ANALOG')[:20] if self.active_analog else 'KEYBOARD'
        return values if self.active_analog else NEUTRAL
