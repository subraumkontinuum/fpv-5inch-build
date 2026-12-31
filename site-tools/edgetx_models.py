"""Write EdgeTX model files for the RadioMaster Pocket (EdgeTX 2.10/2.11 YAML).

Usage: python site-tools/edgetx_models.py   (run from the repo root)
Output: config/edgetx/MODELS/model10.yml (Velox 5in), model11.yml (Argus 5in), model12.yml (Sim), model13.yml (Meteor75, 1S)

Layout (docs/15-radio.md): AETR, SA arm (CH5), SB angle (CH6), SC turtle/beeper (CH7), SD GPS Rescue (CH8),
taming dial S1 (pot P1): throttle scale GV1 and stick travel GV2, live in flight, callout every 5 %.
Hold button SE (Argus only; the Velox does not hold): press = Position Hold (+ Altitude Hold) on CH9/AUX5,
the dial then sets height (middle = hold, right = climb, left = sink); press again or disarm = off.
Locked until GV3 "Hld" = 1 (set on the radio after the firmware update), and only switches on with the dial in the middle.
Scripted manoeuvres (all models): SCRIPTS/TELEMETRY/mnvr.lua writes GV4-6 (roll/pitch/yaw %) and GV7 (active);
L15 = SB down AND GV7 > 0 AND sticks centred (L11-L14); then GV4-6 are added to CH1/CH2/CH4. Throttle is never touched.
Telemetry: sensors from config/edgetx/telemetry-sensors.yml (as discovered on this Pocket with ELRS + Betaflight);
alarms: RxBt < 21.0 V for 2 s (sensor 10) and RQly < 70 (sensor 2), spoken.
Flight mode callouts (standard English voice files): "angle mode" / "acro mode" whenever SB moves, when the model is loaded, again
right after "armed", and when turtle or rescue goes off again. L22 = 0.4 s after arming, L23 = turtle or rescue on, L24-L26 = SB up /
middle / down, L30 and L31 = SC middle / down (0.2 s delay, so flipping through the middle stays silent). SB down adds "auto": manoeuvres and the AI may steer there.
Telemetry check: L27 = link up, battery voltage plausible (over 15 V for 6S, 2.5 V for 1S), disarmed, for 1 s: "telemetry okay" and the voltage. So it is
heard when the battery goes in and after every landing. L29 = link up but no voltage from the quad for 8 s: "no telemetry", then the battery alarm cannot work.
Every switch that is used speaks in both directions: turtle on / off, beeper on / off, rescue on / off, hold on / off. A weak link says "signal low" and the link quality.
Spoken files of our own come from site-tools/sounds.py (telok.wav, telnok.wav, ..., in the package, never in the repo); without them the voltage alone is spoken, which says the same.
What the quad itself reports (sensor FM) is compared in mnvr.lua. The Sim model says no mode: the game decides that.
"""
from pathlib import Path

# Play functions use 'param,repeat' (1x = once, !1x = once but not at start-up, N = every N s):
# EdgeTX 2.10.0 on the Pocket reads a 3-part 'param,1,repeat' as repeat = 1 s (callout every second).
# Hold mix (Argus): dial middle = hover throttle, offset = (ap_hover_throttle - 1500) / 5;
# -26 = 1370 us, the Velox hover point, until the Argus has its own. Weight keeps dial left above min_check.
HOLD_W, HOLD_O = 60, -26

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


def mix(ch, src, weight=100, offset=0, mltpx='ADD', name='', sw='NONE'):
    return f'''  - destCh: {ch}
    srcRaw: {src}
    weight: {weight}
    swtch: {sw}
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


def model(name, dial_w, dial_o, rf=True, hold=True, warn=216, land=210, middle='angmod', sd='rscmon'):
    # middle: flight mode in the middle of SB; sd: what SD switches on (rscmon = GPS Rescue, buzact = beeper); None = the Sim, no modes
    # warn / land: RxBt in 0.1 V (6S: 21.6 / 21.0 V, 1S: 3.6 / 3.5 V)
    dial_cond = '"!L3"' if hold else 'ON'
    expos = (expo('Ail', 0, 'GV2', name='Ail') + expo('Ele', 1, 'GV2', name='Ele') + expo('Thr', 2, name='Thr')
             + expo('Rud', 3, name='Rud') + expo('P1', 4, dial_w, dial_o, 'Dial') + expo('P1', 5, 20, 80, 'DialS'))
    # Scripted manoeuvres (SCRIPTS/TELEMETRY/mnvr.lua): GV4-6 replace roll/pitch/yaw while L15 is on
    # Manoeuvre lines ADD to the stick (never replace it), and only while L15 is on. L15 has no
    # duration: in EdgeTX a duration keeps the switch ON for at least that time, which locked the sticks.
    mixes = (mix(0, 'I0', name='Ail') + mix(0, 'MAX', 'GV4', 0, 'ADD', 'Mnvr', 'L15')
             + mix(1, 'I1', name='Ele') + mix(1, 'MAX', 'GV5', 0, 'ADD', 'Mnvr', 'L15')
             + mix(2, 'I2', 100, 100, 'ADD', 'Thr') + mix(2, 'MAX', 'GV1', 0, 'MUL', 'Scale') + mix(2, 'MAX', -100, 0, 'ADD', 'Low')
             + (mix(2, 'P1', HOLD_W, HOLD_O, 'REPL', 'Hold', 'L3') if hold else '')
             + mix(3, 'I3', name='Rud') + mix(3, 'MAX', 'GV6', 0, 'ADD', 'Mnvr', 'L15') + mix(4, 'SA', name='Arm') + mix(5, 'SB', name='Angle')
             + mix(6, 'SC', name='Turtle') + mix(7, 'SD', name='Rescue'))
    if hold:
        mixes += mix(8, 'MAX', -100, 0, 'ADD', 'HoldOff') + mix(8, 'MAX', 100, 0, 'REPL', 'Hold', 'L3')
    lsw_hold = '''  2:
    func: FUNC_STICKY
    def: L4,L5
    delay: 0
    duration: 0
    andsw: NONE
  3:
    func: FUNC_AND
    def: SE2,SA2
    delay: 0
    duration: 0
    andsw: L7
  4:
    func: FUNC_OR
    def: SE2,SA0
    delay: 0
    duration: 0
    andsw: NONE
  6:
    func: FUNC_ANEG
    def: P1,15
    delay: 0
    duration: 0
    andsw: L9
  8:
    func: FUNC_VPOS
    def: gv(2),0
    delay: 0
    duration: 0
    andsw: NONE
''' if hold else ''
    cfn_hold = '''  6:
    swtch: L3
    func: PLAY_TRACK
    def: poshon,1x
  7:
    swtch: "!L3"
    func: PLAY_TRACK
    def: "poshof,!1x"
  8:
    swtch: L3
    func: HAPTIC
    def: 1,1x
''' if hold else ''
    lsw_mode = '' if middle is None else f'''  21:
    func: FUNC_AND
    def: SA2,NONE
    delay: 0
    duration: 4
    andsw: NONE
  22:
    func: {'FUNC_OR' if sd == 'rscmon' else 'FUNC_AND'}
    def: L30,{'SD2' if sd == 'rscmon' else 'NONE'}
    delay: 0
    duration: 0
    andsw: NONE
''' + ''.join(f'''  {k}:
    func: FUNC_AND
    def: {sb},!L23
    delay: 2
    duration: 0
    andsw: "!L22"
''' for k, sb in ((23, 'SB0'), (24, 'SB1'), (25, 'SB2')))
    calls = [('SA2', 'PLAY_VALUE', 'gv(0),1x'), ('SA0', 'PLAY_TRACK', '"disarm,!1x"')]
    if middle:
        calls += [('L24', 'PLAY_TRACK', 'angmod,1x'), ('L25', 'PLAY_TRACK', middle + ',1x'), ('L26', 'PLAY_TRACK', 'angmod,1x'), ('L26', 'PLAY_TRACK', 'auto,1x'),
                  ('L30', 'PLAY_TRACK', '"turton,!1x"'), ('"!L30"', 'PLAY_TRACK', '"turtof,!1x"'), ('L31', 'PLAY_TRACK', '"buzact,!1x"'), ('"!L31"', 'PLAY_TRACK', '"buzoff,!1x"'),
                  ('SD2', 'PLAY_TRACK', f'"{sd},!1x"'), ('"!SD2"', 'PLAY_TRACK', f'"{dict(rscmon="rscmof", buzact="buzoff")[sd]},!1x"')]
        if middle == 'acrmod':
            calls += [('L25', 'HAPTIC', '3,1x')]              # Acro is also felt
    if rf:
        calls += [('L2', 'PLAY_VALUE', 'tele(2),5')]
        calls += [('L27', 'PLAY_TRACK', 'telok,1x'), ('L27', 'PLAY_VALUE', 'tele(10),1x'), ('L29', 'PLAY_TRACK', 'telnok,10'), ('L29', 'HAPTIC', '2,10')]
    lsw_tele = f'''  26:
    func: FUNC_AND
    def: L17,L28
    delay: 10
    duration: 0
    andsw: SA0
  27:
    func: FUNC_VPOS
    def: tele(10),{150 if warn > 100 else 25}
    delay: 0
    duration: 0
    andsw: NONE
  28:
    func: FUNC_AND
    def: L17,!L16
    delay: 80
    duration: 0
    andsw: NONE
''' if rf else ''
    lsw_sc = '' if not middle else ''.join(f'''  {k}:
    func: FUNC_AND
    def: {sw},NONE
    delay: 2
    duration: 0
    andsw: NONE
''' for k, sw in ((29, 'SC1'), (30, 'SC2')))                  # flipping SC through the middle stays silent
    cfn_mode = ''.join(f'''  {k}:
    swtch: {sw}
    func: {fn}
    def: {what}
''' for k, (sw, fn, what) in enumerate(calls, 13))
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
      2:
        val: 0
      3:
        val: 0
      4:
        val: 0
      5:
        val: 0
      6:
        val: 0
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
  2:
    name: "Hld"
    min: 0
    max: 0
    popup: 0
    prec: 0
    unit: 0
  3:
    name: "Rol"
    min: 0
    max: 0
    popup: 0
    prec: 0
    unit: 0
  4:
    name: "Pit"
    min: 0
    max: 0
    popup: 0
    prec: 0
    unit: 0
  5:
    name: "Yaw"
    min: 0
    max: 0
    popup: 0
    prec: 0
    unit: 0
  6:
    name: "Act"
    min: 0
    max: 0
    popup: 0
    prec: 0
    unit: 0
expoData:
{expos}mixData:
{mixes}logicalSw:
  0:
    func: FUNC_VNEG
    def: tele(10),{land}
    delay: 20
    duration: 0
    andsw: L16
  1:
    func: FUNC_VNEG
    def: tele(2),70
    delay: 0
    duration: 0
    andsw: L17
{lsw_hold}  9:
    func: FUNC_AND
    def: SA0,NONE
    delay: 0
    duration: 0
    andsw: NONE
  10:
    func: FUNC_ANEG
    def: Ail,10
    delay: 0
    duration: 0
    andsw: NONE
  11:
    func: FUNC_ANEG
    def: Ele,10
    delay: 0
    duration: 0
    andsw: L11
  12:
    func: FUNC_ANEG
    def: Rud,10
    delay: 0
    duration: 0
    andsw: L12
  13:
    func: FUNC_VPOS
    def: gv(6),0
    delay: 0
    duration: 0
    andsw: L13
  14:
    func: FUNC_AND
    def: SB2,L14
    delay: 0
    duration: 0
    andsw: NONE
  15:
    func: FUNC_VPOS
    def: tele(10),10
    delay: 0
    duration: 0
    andsw: NONE
  16:
    func: FUNC_VPOS
    def: tele(2),0
    delay: 0
    duration: 0
    andsw: NONE
  17:
    func: FUNC_ADIFFEGREATER
    def: gv(0),5
    delay: 0
    duration: 0
    andsw: NONE
  19:
    func: FUNC_VNEG
    def: tele(10),{warn}
    delay: 30
    duration: 0
    andsw: L21
  20:
    func: FUNC_AND
    def: L16,!L1
    delay: 0
    duration: 0
    andsw: NONE
{lsw_mode}{lsw_tele}{lsw_sc}customFn:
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
    def: gv(0),1x
  3:
    swtch: SA2
    func: PLAY_TRACK
    def: armed,1x
  4:
    swtch: L1
    func: PLAY_TRACK
    def: plland,10
  5:
    swtch: L2
    func: PLAY_TRACK
    def: siglow,5
{cfn_hold}  9:
    swtch: L20
    func: PLAY_TRACK
    def: batwrn,15
  10:
    swtch: L20
    func: PLAY_VALUE
    def: tele(10),15
  11:
    swtch: L1
    func: PLAY_VALUE
    def: tele(10),10
  12:
    swtch: L1
    func: HAPTIC
    def: 2,10
{cfn_mode}screens:
  0:
    type: SCRIPT
    u:
      script:
        file: "mnvr"
{module}{SENSORS}'''


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    for fn, args in {'model10.yml': ('Velox 5in', 25, 75, True, False), 'model11.yml': ('Argus 5in', 23, 77),
                     'model12.yml': ('Sim', 25, 75, False, False, 216, 210, None),
                     'model13.yml': ('Meteor75', 25, 75, True, False, 36, 35, 'acrmod', 'buzact')}.items():
        (OUT / fn).write_text(model(*args), encoding='utf-8')
        print('wrote', fn)
