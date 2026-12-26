"""Write EdgeTX model files for the RadioMaster Pocket (EdgeTX 2.10/2.11 YAML).

Usage: python site-tools/edgetx_models.py   (run from the repo root)
Output: config/edgetx/MODELS/model10.yml (Velox 5in), model11.yml (Argus 5in), model12.yml (Sim)

Layout (docs/15-radio.md): AETR, SA arm (CH5), SB angle (CH6), SC turtle/beeper (CH7), SD GPS Rescue (CH8),
taming dial S1 (pot P1): throttle scale GV1 and stick travel GV2, live in flight, callout every 5 %.
Telemetry: sensors from config/edgetx/telemetry-sensors.yml (as discovered on this Pocket with ELRS + Betaflight);
alarms: RxBt < 21.0 V for 2 s (sensor 10) and RQly < 70 (sensor 2), spoken.
"""
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / 'config' / 'edgetx' / 'MODELS'
SENSORS = ''.join(l + '\n' for l in (OUT.parent / 'telemetry-sensors.yml').read_text(encoding='utf-8').splitlines() if not l.startswith('#'))


def expo(src, chn, weight=100, offset=0, name=''):
    return f'''  - srcRaw: {src}
    scale: 0
    mode: 3
    chn: {chn}
    swtch: NONE
    flightModes: 000000000
    weight: {weight}
    offset: {offset}
    curve:
      type: 0
      value: 0
    trimSource: 0
    name: "{name}"
'''


def mix(ch, src, weight=100, offset=0, mltpx='ADD', name=''):
    return f'''  - destCh: {ch}
    srcRaw: {src}
    weight: {weight}
    swtch: NONE
    curve:
      type: 0
      value: 0
    delayUp: 0
    delayDown: 0
    speedPrec: 0
    speedUp: 0
    speedDown: 0
    carryTrim: 0
    mltpx: {mltpx}
    mixWarn: 0
    flightModes: 000000000
    offset: {offset}
    name: "{name}"
'''


def model(name, dial_w, dial_o, rf=True, dial_cond='ON'):
    expos = (expo('Ail', 0, 'GV2', name='Ail') + expo('Ele', 1, 'GV2', name='Ele') + expo('Thr', 2, name='Thr')
             + expo('Rud', 3, name='Rud') + expo('P1', 4, dial_w, dial_o, 'Dial') + expo('P1', 5, 20, 80, 'DialS'))
    mixes = (mix(0, 'I0', name='Ail') + mix(1, 'I1', name='Ele')
             + mix(2, 'I2', 100, 100, 'ADD', 'Thr') + mix(2, 'MAX', 'GV1', 0, 'MUL', 'Scale') + mix(2, 'MAX', -100, 0, 'ADD', 'Low')
             + mix(3, 'I3', name='Rud') + mix(4, 'SA', name='Arm') + mix(5, 'SB', name='Angle')
             + mix(6, 'SC', name='Turtle') + mix(7, 'SD', name='Rescue'))
    module = '''moduleData:
  0:
    type: TYPE_CROSSFIRE
    channelsStart: 0
    channelsCount: 16
    failsafeMode: NOT_SET
''' if rf else ''
    return f'''semver: 2.10.0
header:
  name: "{name}"
  bitmap: ""
  labels: ""
timers:
  0:
    start: 0
    swtch: "SA2"
    value: 0
    mode: ON
    countdownBeep: 0
    minuteBeep: 1
    persistent: 0
    countdownStart: 0
    showElapsed: 0
    extraHaptic: 0
    name: "Fly"
noGlobalFunctions: 0
thrTrim: 0
trimInc: 0
displayTrims: 0
disableThrottleWarning: 0
extendedLimits: 0
extendedTrims: 0
throttleReversed: 0
potsWarnMode: WARN_OFF
flightModeData:
  0:
    name: "Dial"
    swtch: NONE
    fadeIn: 0
    fadeOut: 0
    gvars:
      0:
        val: 50
      1:
        val: 60
gvars:
  0:
    name: "Thr"
    min: 0
    max: 0
    popup: 0
    prec: 0
    unit: 1
  1:
    name: "Stk"
    min: 0
    max: 0
    popup: 0
    prec: 0
    unit: 1
expoData:
{expos}mixData:
{mixes}logicalSw:
  0:
    func: FUNC_VNEG
    def: tele(10),210
    delay: 20
    duration: 0
    andsw: NONE
  1:
    func: FUNC_VNEG
    def: tele(2),70
    delay: 0
    duration: 0
    andsw: NONE
  9:
    func: FUNC_AND
    def: SA0,NONE
    delay: 0
    duration: 0
    andsw: NONE
  17:
    func: FUNC_ADIFFEGREATER
    def: gv(0),5
    delay: 0
    duration: 0
    andsw: NONE
customFn:
  0:
    swtch: {dial_cond}
    func: ADJUST_GVAR
    def: 0,Src,I4,1
  1:
    swtch: {dial_cond}
    func: ADJUST_GVAR
    def: 1,Src,I5,1
  2:
    swtch: L18
    func: PLAY_VALUE
    def: gv(0),1,1x
  3:
    swtch: SA2
    func: PLAY_VALUE
    def: gv(0),1,1x
  4:
    swtch: L1
    func: PLAY_VALUE
    def: tele(10),1,10
  5:
    swtch: L2
    func: PLAY_VALUE
    def: tele(2),1,5
{module}{SENSORS}'''


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    for fn, args in {'model10.yml': ('Velox 5in', 25, 75), 'model11.yml': ('Argus 5in', 23, 77),
                     'model12.yml': ('Sim', 25, 75, False)}.items():
        (OUT / fn).write_text(model(*args), encoding='utf-8')
        print('wrote', fn)
