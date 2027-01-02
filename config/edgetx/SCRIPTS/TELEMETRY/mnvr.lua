-- mnvr.lua: scripted manoeuvres for the RadioMaster Pocket (EdgeTX 2.10, telemetry screen script)
-- Docs: docs/31-scripted-manoeuvres.md
--
-- The script never touches throttle and never arms. It writes stick commands into global variables
-- GV4 (roll), GV5 (pitch), GV6 (yaw) in percent and GV7 = 1 while a manoeuvre runs. The model's mixes
-- ADD these values to CH1/CH2/CH4 (never replace the sticks) only while logical switch L15 is on:
--   SB down AND GV7 > 0 AND roll, pitch and yaw sticks centred (radio side). L15 has no hold time.
-- So the pilot always wins: SB up or any stick movement ends it at once, also if this script hangs.
-- Runs are at most 24 s (checked in start()).
--
-- Screen: Pocket TELE page. Scroll = change value, ENTER = next field. Changes only while idle.
-- Start: centre the sticks, flip SB down. Stop: SB up or move a stick. MACRO: SB middle records, SB down replays.
--
-- PC link (optional, radio SYS -> Hardware -> USB-VCP = LUA, tools/live_telemetry.py):
--   radio -> PC, 5 per second:  T,<telemetry fields>  M,<state>,<sel>,<size>,<elapsed>,<total>,<sb>,<msg>
--               20 per second:  K,<ail>,<ele>,<thr>,<rud>,<dial>,<sa>,<sb>,<sc>,<sd>,<ch1>,<ch2>,<ch3>,<ch4>
--                               (sticks %, dial GV1 %, switches -1/0/1, then what the radio sends: CH1 to CH4 in %, with dial, manoeuvre and AI)
--   PC -> radio:  H (heartbeat, every 0.2 s)  S,<n>,<size> (start)  R (record macro)  X (stop)
--                 A,<ail>,<ele>,<rud> (AI copilot, % stick, at most AIMAX; only while SB is down and no manoeuvre
--                 runs; zero when no A line came for 0.3 s; added through the same L15 gate, so any stick ends it)
--   While the PC is connected, SB down only means "ready"; the start comes from the PC page.
--   A run started from the PC stops when its heartbeat is missing for 0.5 s. SB and stick abort stay as above.

local GV_ROL, GV_PIT, GV_YAW, GV_ACT = 3, 4, 5, 6  -- GV4..GV7 (0-based index)
local TRIG = 'sb'                                    -- start switch
local CENTRE = 102                                   -- 10 % of 1024: stick counts as centred below this
local MAXCMD = 60                                    -- hard limit for any command, percent
local AIMAX = 30                                     -- AI copilot: at most this much stick, percent

local NAMES = { 'STEP', 'SQUARE', 'SPIN', 'CIRCLE', 'EIGHT', 'MACRO',
                'TRI', 'PENTA', 'STAR', 'NOSESQ', 'SLALOM', 'ZIGZAG', 'PENDUL',
                'SWEEP', 'BRAKE', 'YAWSTEP', 'DRIFT', 'WAVE', 'YES', 'NO', 'MACRO-R',
                'DOUBLET', '3-2-1-1', 'PRBS', 'MULTSTP', 'RAMP', 'SNAP', 'FFTEST', 'CROSS', 'YAWSWP', 'WINDROS' }
local HELP = {
  'roll/pitch steps, tuning',
  '4 legs, brake each leg',
  'slow yaw turn on the spot',
  'forward + yaw, one circle',
  'circle right, then left',
  'SB mid = record, down = play',
  'triangle, 3 legs',
  'pentagon, 5 legs',
  'five-point star',
  'square, nose first',
  'forward, smooth left/right',
  'forward, sharp left/right',
  'swing left/right in place',
  'roll+pitch 0.5-5 Hz, tuning',
  'forward, then hard brake',
  'yaw steps, tuning',
  '10 s hands off, wind drift',
  'wave: 3x quick roll',
  'nod: 3x pitch',
  'shake head: 3x yaw',
  'macro backwards (rough)',
  'quick +/- pulse, overshoot',
  '3-2-1-1 pulses, system ID',
  'pseudo-random roll/pitch',
  'steps at 3 sizes',
  'slow tilt ramps, I-term',
  'direct +/- flip, bounce',
  'fast vs slow stick, FF',
  'roll/pitch/yaw, coupling',
  'yaw 0.3-3 Hz sweep',
  '4 x turn 90 + 4 s still',
}
local GROUPS = {
  { 'TUNING', { 1, 22, 23, 24, 25, 26, 27, 28, 29, 14, 30, 15, 16, 17, 31 } },
  { 'FIGURES', { 2, 7, 8, 9, 10, 3, 4, 5 } },
  { 'TRAINING', { 11, 12, 13 } },
  { 'FUN', { 18, 19, 20 } },
  { 'MACRO', { 6, 21 } },
}
local function where(n)            -- group index and position of manoeuvre n
  for g, gr in ipairs(GROUPS) do
    for i, m in ipairs(gr[2]) do if m == n then return g, i end end
  end
  return 1, 1
end
local YAW90 = 150   -- ticks of yaw at 30 % stick for about 90 deg (NOSESQ); tune to your yaw rate

local sel, size, field = 1, 20, 2   -- manoeuvre, size in % stick, selected field (1 = group, 2 = manoeuvre, 3 = size)
local state = 'idle'                -- idle | run | rec | ai
local aiT = -1000                   -- time of the last A line
local msg = ''
local seq, ends, total, t0 = nil, nil, 0, 0
local rec, recLast = {}, 0
local lastSB = nil
local cmd = { 0, 0, 0 }
local pcSeen, fromPC, recPC = -1000, false, false
local lastTx, lastK, ids, idsT = 0, 0, {}, -1000
local SENS = { 'RxBt', 'Curr', 'Capa', 'Bat%', 'RQly', '1RSS', '2RSS', 'RSNR', 'TPWR', 'TQly',
               'GPS', 'Sats', 'GSpd', 'Hdg', 'Alt', 'VSpd', 'Ptch', 'Roll', 'Yaw', 'FM' }

-- stick travel of roll and pitch, GV2 in % (set by the taming dial); 1 when the model has none
local function travel()
  local g = model.getGlobalVariable and model.getGlobalVariable(1, 0)
  if g == nil or g <= 0 or g > 100 then return 1 end
  return g / 100
end

local function clamp(v)
  if v > MAXCMD then return MAXCMD elseif v < -MAXCMD then return -MAXCMD end
  return math.floor(v + 0.5)
end

local function out(r, p, y, a)
  cmd[1], cmd[2], cmd[3] = r, p, y
  model.setGlobalVariable(GV_ROL, 0, clamp(r))
  model.setGlobalVariable(GV_PIT, 0, clamp(p))
  model.setGlobalVariable(GV_YAW, 0, clamp(y))
  model.setGlobalVariable(GV_ACT, 0, a)
end

local function centred()
  return math.abs(getValue('ail')) < CENTRE and math.abs(getValue('ele')) < CENTRE
     and math.abs(getValue('rud')) < CENTRE
end

-- segment = { duration in 10 ms ticks, roll %, pitch %, yaw % }
local function add(t, d, r, p, y) t[#t + 1] = { d, r, p, y } end

local function build(n, s)
  local t = {}
  add(t, 100, 0, 0, 0)                               -- 1 s settle
  if n == 1 then                                     -- STEP: 4 x roll, 4 x pitch
    for axis = 1, 2 do
      for _ = 1, 4 do
        local r, p = (axis == 1) and s or 0, (axis == 2) and s or 0
        add(t, 30, r, p, 0); add(t, 70, 0, 0, 0); add(t, 30, -r, -p, 0); add(t, 70, 0, 0, 0)
      end
    end
  elseif n == 2 then                                 -- SQUARE: forward, right, back, left
    local legs = { { 0, 1 }, { 1, 0 }, { 0, -1 }, { -1, 0 } }
    for _, l in ipairs(legs) do
      add(t, 200, l[1] * s, l[2] * s, 0)             -- 2 s leg
      add(t, 50, -l[1] * s, -l[2] * s, 0)            -- 0.5 s brake
      add(t, 100, 0, 0, 0)                           -- 1 s settle
    end
  elseif n == 3 then                                 -- SPIN: slow yaw, tune the time to your rates
    add(t, 600, 0, 0, s)
  elseif n == 4 then                                 -- CIRCLE: forward + yaw right
    add(t, 800, 0, s, s * 0.6)
    add(t, 60, 0, -s, 0)
  elseif n == 5 then                                 -- EIGHT: circle right, then left
    add(t, 800, 0, s, s * 0.6)
    add(t, 800, 0, s, -s * 0.6)
    add(t, 60, 0, -s, 0)
  elseif n == 6 then                                 -- MACRO: the recording, 50 ms per sample
    if #rec == 0 then return nil end
    for _, v in ipairs(rec) do add(t, 5, v[1], v[2], v[3]) end
  elseif n >= 7 and n <= 9 then                      -- TRI, PENTA, STAR: legs at equal angles
    local sides, turn = 3, 120
    if n == 8 then sides, turn = 5, 72 elseif n == 9 then sides, turn = 5, 144 end
    local leg = (n == 7) and 200 or 150
    for k = 0, sides - 1 do
      local a = math.rad(k * turn)
      local r, p = s * math.sin(a), s * math.cos(a)
      add(t, leg, r, p, 0); add(t, 40, -r, -p, 0); add(t, 80, 0, 0, 0)
    end
  elseif n == 10 then                                -- NOSESQ: forward, brake, turn right 90 deg
    for _ = 1, 4 do
      add(t, 180, 0, s, 0); add(t, 50, 0, -s, 0); add(t, 60, 0, 0, 0)
      add(t, YAW90, 0, 0, 30); add(t, 40, 0, 0, 0)
    end
  elseif n == 11 then                                -- SLALOM: forward, roll as a sine, 3 periods of 2 s
    for k = 0, 59 do add(t, 10, s * math.sin(k * math.pi / 10), s, 0) end
    add(t, 50, 0, -s, 0)
  elseif n == 12 then                                -- ZIGZAG: forward, roll switches hard every 1.2 s
    for k = 0, 4 do add(t, 120, (k % 2 == 0) and s or -s, s, 0) end
    add(t, 50, 0, -s, 0)
  elseif n == 13 then                                -- PENDUL: roll sine in place, 4 periods of 2 s
    for k = 0, 79 do add(t, 10, s * math.sin(k * math.pi / 10), 0, 0) end
  elseif n == 14 then                                -- SWEEP: chirp 0.5 -> 5 Hz, roll then pitch, 9 s each
    for axis = 1, 2 do
      local ph = 0
      for k = 0, 299 do                              -- 300 samples of 30 ms
        local f = 0.5 + 4.5 * k / 299
        ph = ph + 2 * math.pi * f * 0.03
        local v = s * math.sin(ph)
        add(t, 3, axis == 1 and v or 0, axis == 2 and v or 0, 0)
      end
      add(t, 100, 0, 0, 0)
    end
  elseif n == 15 then                                -- BRAKE: 2 s forward, hard brake, watch it settle
    add(t, 200, 0, s, 0); add(t, 60, 0, -math.min(2 * s, MAXCMD), 0); add(t, 200, 0, 0, 0)
  elseif n == 16 then                                -- YAWSTEP: 4 yaw steps each way
    for _ = 1, 4 do add(t, 30, 0, 0, s); add(t, 70, 0, 0, 0); add(t, 30, 0, 0, -s); add(t, 70, 0, 0, 0) end
  elseif n == 17 then                                -- DRIFT: 10 s centred, the log shows the wind
    add(t, 1000, 0, 0, 0)
  elseif n >= 18 and n <= 20 then                    -- WAVE (roll), YES (pitch), NO (yaw): 3 x quick
    for _ = 1, 3 do
      local v = { 0, 0, 0 }
      v[n - 17] = s
      add(t, 25, v[1], v[2], v[3]); add(t, 25, -v[1], -v[2], -v[3])
    end
    add(t, 30, 0, 0, 0)
  elseif n == 21 then                                -- MACRO-R: recording backwards, sticks inverted
    if #rec == 0 then return nil end
    for i = #rec, 1, -1 do local v = rec[i]; add(t, 5, -v[1], -v[2], -v[3]) end
  elseif n >= 22 and n <= 28 then                    -- tuning inputs, first roll then pitch
    for axis = 1, 2 do
      local function ax(d, v) add(t, d, axis == 1 and v or 0, axis == 2 and v or 0, 0) end
      if n == 22 then                                -- DOUBLET: 0.2 s + then 0.2 s -, 3 times
        for _ = 1, 3 do ax(20, s); ax(20, -s); ax(80, 0) end
      elseif n == 23 then                            -- 3-2-1-1: pulses of 0.45, 0.3, 0.15, 0.15 s, twice
        for _ = 1, 2 do ax(45, s); ax(30, -s); ax(15, s); ax(15, -s); ax(100, 0) end
      elseif n == 24 then                            -- PRBS: 7-bit LFSR, 0.1 s per bit, 80 bits
        local lfsr = 0x5A
        for _ = 1, 80 do
          local bit = (math.floor(lfsr / 64) + math.floor(lfsr / 32)) % 2   -- x^7 + x^6 + 1, no bit ops in Lua 5.2
          lfsr = (lfsr * 2 + bit) % 128
          ax(10, (lfsr % 2 == 1) and s or -s)
        end
        ax(60, 0)
      elseif n == 25 then                            -- MULTISTEP: 1/4, 3/4, 3/2 of size
        for _, k in ipairs({ 0.25, 0.75, 1.5 }) do
          local v = math.min(s * k, MAXCMD)
          ax(30, v); ax(70, 0); ax(30, -v); ax(70, 0)
        end
      elseif n == 26 then                            -- RAMP: 0 -> s -> 0 -> -s -> 0, 2 s each, 50 ms steps
        for _, d in ipairs({ { 0, 1 }, { 1, 0 }, { 0, -1 }, { -1, 0 } }) do
          for k = 1, 40 do ax(5, s * (d[1] + (d[2] - d[1]) * k / 40)) end
        end
        ax(50, 0)
      elseif n == 27 then                            -- SNAP: +s / -s directly, 0.5 s each
        ax(50, s); ax(50, -s); ax(50, s); ax(50, -s); ax(100, 0)
      elseif n == 28 then                            -- FFTEST: same tilt, fast (0.1 s) and slow (0.5 s) stick
        for _ = 1, 2 do
          for k = 1, 2 do ax(5, s * k / 2) end; ax(90, s); for k = 1, 2 do ax(5, s * (2 - k) / 2) end; ax(90, 0)
          for k = 1, 10 do ax(5, s * k / 10) end; ax(50, s); for k = 1, 10 do ax(5, s * (10 - k) / 10) end; ax(50, 0)
        end
      end
    end
  elseif n == 29 then                                -- CROSS: 0.6 s steps on one axis at a time
    for axis = 1, 3 do
      local v = { 0, 0, 0 }
      for _ = 1, 2 do
        v[axis] = s; add(t, 60, v[1], v[2], v[3]); add(t, 90, 0, 0, 0)
        v[axis] = -s; add(t, 60, v[1], v[2], v[3]); add(t, 90, 0, 0, 0)
      end
    end
  elseif n == 30 then                                -- YAWSWEEP: chirp 0.3 -> 3 Hz, 12 s
    local ph = 0
    for k = 0, 399 do
      local f = 0.3 + 2.7 * k / 399
      ph = ph + 2 * math.pi * f * 0.03
      add(t, 3, 0, 0, s * math.sin(ph))
    end
  elseif n == 31 then                                -- WINDROSE: turn 90 deg, 4 s still, four times
    for _ = 1, 4 do add(t, YAW90, 0, 0, 30); add(t, 400, 0, 0, 0) end
  end
  add(t, 50, 0, 0, 0)
  return t
end

local function stop(text, tone)
  state, seq, msg, fromPC, recPC = 'idle', nil, text, false, false
  out(0, 0, 0, 0)
  if tone then playTone(400, 300, 0, PLAY_NOW) end
end

local function start()
  seq = build(sel, size)
  if not seq then msg = 'record first (SB mid)'; playTone(300, 200, 0, PLAY_NOW); return end
  ends, total = {}, 0
  for i, sg in ipairs(seq) do total = total + sg[1]; ends[i] = total end
  if total > 2400 then seq = nil; msg = 'too long (max 24 s)'; return end
  t0, state, msg = getTime(), 'run', ''
  playFile('start.wav')
end

-- telemetry line for the PC; empty field = sensor not (yet) discovered
-- K line for the PC page: sticks in % (-100..100), taming dial in % (GV1), switches SA-SD as -1/0/1
local function gv0(k) return getValue(k) or 0 end   -- a source a radio does not have reads as 0
local function pos(k) local v = gv0(k) return v > 512 and 1 or (v < -512 and -1 or 0) end
local function pct(k) return math.floor(gv0(k) * 100 / 1024 + 0.5) end
local function sticksLine()
  local dial = model.getGlobalVariable and model.getGlobalVariable(0, 0) or 0
  return string.format('K,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d\n', pct('ail'), pct('ele'), pct('thr'), pct('rud'), dial or 0,
    pos('sa'), pos('sb'), pos('sc'), pos('sd'), pct('ch1'), pct('ch2'), pct('ch3'), pct('ch4'))
end

local function telemetryLine()
  local now = getTime()
  if now - idsT > 200 then
    idsT = now
    for _, n in ipairs(SENS) do local f = getFieldInfo(n); ids[n] = f and f.id or nil end
  end
  -- no table library on black-and-white radios: build the line as a string
  local line = 'T'
  for _, n in ipairs(SENS) do
    local v = ids[n] and getValue(ids[n]) or nil
    if n == 'GPS' then
      if type(v) == 'table' and v.lat then line = line .. string.format(',%.7f,%.7f', v.lat, v.lon)
      else line = line .. ',,' end
    elseif v == nil or type(v) == 'table' then line = line .. ','
    elseif type(v) == 'string' then line = line .. ',' .. string.gsub(v, ',', ' ')
    elseif n == 'Ptch' or n == 'Roll' or n == 'Yaw' then line = line .. string.format(',%.1f', v * 57.29578)
    else line = line .. ',' .. tostring(v) end
  end
  return line .. '\n'
end

local function pcIO(now, sb)
  for _ = 1, 5 do
    local line = serialRead()
    if not line or #line == 0 then break end
    local c = string.sub(line, 1, 1)
    pcSeen = now
    if c == 'S' and state == 'idle' then
      local n, sz = string.match(line, 'S,(%d+),(%d+)')
      n, sz = tonumber(n), tonumber(sz)
      if n and n >= 1 and n <= #NAMES then sel = n end
      if sz then size = math.max(10, math.min(40, sz)) end
      if sb <= 512 then msg = 'SB down first'; playTone(300, 200, 0, PLAY_NOW)
      elseif not centred() then msg = 'centre the sticks'; playTone(300, 200, 0, PLAY_NOW)
      else start(); fromPC = (state == 'run') end
    elseif c == 'R' and state == 'idle' then
      sel, rec, recLast, state, recPC, msg = 6, {}, 0, 'rec', true, ''
      playTone(800, 100, 0, PLAY_NOW)
    elseif c == 'A' and (state == 'idle' or state == 'ai') then
      local a, e, r = string.match(line, 'A,(%-?%d+),(%-?%d+),(%-?%d+)')
      a, e, r = tonumber(a), tonumber(e), tonumber(r)
      if a and e and r and sb > 512 then
        local function cap(v) return math.max(-AIMAX, math.min(AIMAX, v)) end
        if state ~= 'ai' then msg = 'AI copilot' end
        state, aiT = 'ai', now
        out(cap(a), cap(e), cap(r), 1)
      end
    elseif c == 'X' then
      if state == 'ai' then state, msg = 'idle', 'AI off (PC)'; out(0, 0, 0, 0) end
      if state == 'run' then stop('stopped (PC)', false); playFile('stop.wav')
      elseif state == 'rec' then state, recPC, msg = 'idle', false, string.format('recorded %.1f s', #rec * 0.05) end
    end
  end
  if now - lastTx >= 20 then
    lastTx = now
    local e = (state == 'run') and (now - t0) or 0
    local sbp = sb > 512 and 1 or (sb > -512 and 0 or -1)
    serialWrite(telemetryLine())
    serialWrite(string.format('M,%s,%d,%d,%d,%d,%d,%s\n', state, sel, size, e, total or 0, sbp, (string.gsub(msg, ',', ' '))))
  end
  if now - lastK >= 5 then lastK = now; serialWrite(sticksLine()) end      -- the page follows the quad with these
end

-- The model says the flight mode of the SB position. This compares it with the mode the quad reports (sensor FM) and
-- speaks up, every 5 s, when they differ for 3 s: wrong model chosen, or the modes in Betaflight were changed.
local SAY = { ANGL = 'angmod.wav', ACRO = 'acrmod.wav', AIR = 'acrmod.wav', HOR = 'hznmod.wav' }
local acroMid, fmT, fmOk = false, 0, 0
local function modeCheck(now, sb)
  if now - fmT < 20 then return end
  fmT = now
  local v = getValue('FM')
  local fm = type(v) == 'string' and string.match(v, '^%u+') or ''
  local want = acroMid and sb > -512 and sb <= 512 and 'acrmod.wav' or 'angmod.wav'
  if SAY[fm] == nil or SAY[fm] == want then
    fmOk = now
    if string.sub(msg, 1, 10) == 'QUAD IS IN' then msg = '' end
  elseif now - fmOk > 300 then
    fmOk = now + 200
    playFile('SYSTEM/swalert.wav'); playFile(SAY[fm])   -- "switch warning, acro mode"
    if playHaptic then playHaptic(40, 0) end
    if state == 'idle' then msg = 'QUAD IS IN ' .. fm end
  end
end

-- What the switches cannot know, from the quad's own words (sensor FM; behind the mode stands * = disarmed, ! = will not arm, ? = no GPS fix):
--   "not armed"    SA is on, but after 3 s the quad still has not armed
--   "crash alarm"  it was armed and has switched itself off, or it lies upside down for 2 s (not in turtle mode)
--   "failsafe active"
-- again every 4 s until SA is off, the quad is upright again or the link is back
local ckT, onT, tiltT, sayT, flying = 0, 0, 0, -1000, false
local function alarm(now, file, text)
  if now - sayT < 400 then return end
  sayT = now
  playFile(file)
  if playHaptic then playHaptic(60, 0) end
  if state == 'idle' then msg = text end
end
local function craftCheck(now)
  if now - ckT < 20 then return end
  ckT = now
  if (getValue('sa') or 0) < 512 then
    onT, tiltT, sayT, flying = now, now, -1000, false
    if msg == 'NOT ARMED' or msg == 'CRASH ALARM' or msg == 'FAILSAFE' then msg = '' end
    return
  end
  local fm, q = getValue('FM'), getValue('RQly')
  if type(fm) ~= 'string' or #fm == 0 or type(q) ~= 'number' or q <= 0 then onT, tiltT = now, now return end   -- no telemetry: nothing to judge
  local r = getValue('Roll')
  if type(r) ~= 'number' or math.abs(r) < 1.9 or math.abs(getValue('sc') or 0) < 512 then tiltT = now end       -- 109 degrees; SC middle = turtle
  if string.sub(fm, 1, 4) == '!FS!' then alarm(now, 'fsact.wav', 'FAILSAFE')
  elseif string.find(fm, '[!%*%?]$') or string.sub(fm, 1, 1) == '!' or fm == 'WAIT' then
    if flying then alarm(now, 'crash.wav', 'CRASH ALARM') elseif now - onT > 300 then alarm(now, 'notarm.wav', 'NOT ARMED') end
  else
    flying = true
    if now - tiltT > 200 then alarm(now, 'crash.wav', 'CRASH ALARM') end
  end
end

local function step()
  local sb, now = getValue(TRIG), getTime()
  local down, mid = sb > 512, sb > -512 and sb <= 512
  local wasDown = lastSB ~= nil and lastSB > 512
  local wasUp = lastSB ~= nil and lastSB <= -512
  pcIO(now, sb)
  modeCheck(now, sb)
  craftCheck(now)
  local pc = now - pcSeen < 100

  if state == 'run' then
    if not down then stop('stopped (SB)', false); playFile('stop.wav')
    elseif not centred() then stop('aborted (stick)', true)
    elseif fromPC and now - pcSeen > 50 then stop('PC link lost', true)
    else
      local e = now - t0
      if e >= total then stop('done', false); playFile('stop.wav')
      else
        local i = 1
        while ends[i] <= e do i = i + 1 end
        local sg = seq[i]
        out(sg[2], sg[3], sg[4], 1)
      end
    end
  elseif state == 'ai' then
    if not down then state, msg = 'idle', 'AI off (SB)'; out(0, 0, 0, 0)
    elseif now - aiT > 30 then state, msg = 'idle', 'AI silent'; out(0, 0, 0, 0) end
  elseif state == 'rec' then
    if mid or recPC then
      if now - recLast >= 5 then
        recLast = now
        -- roll and pitch reach the mix through the input weight GV2 (stick travel from the taming dial): record what
        -- the quad really got, so the replay (added after the inputs) flies the same, not 1/GV2 times stronger
        local tr = travel()
        rec[#rec + 1] = { getValue('ail') * tr / 10.24, getValue('ele') * tr / 10.24, getValue('rud') / 10.24 }
        if #rec >= 400 then state, recPC, msg = 'idle', false, 'recorded 20 s (full)'; playTone(800, 200, 0, PLAY_NOW) end
      end
    else
      state, msg = 'idle', string.format('recorded %.1f s', #rec * 0.05)
      playTone(800, 100, 0, PLAY_NOW)
    end
  else
    if down and lastSB ~= nil and not wasDown then
      if pc then msg = 'ready, start on PC'
      elseif centred() then start() else msg = 'centre the sticks'; playTone(300, 200, 0, PLAY_NOW) end
    elseif mid and wasUp and sel == 6 then
      rec, recLast, state, msg = {}, 0, 'rec', ''
      playTone(800, 100, 0, PLAY_NOW)
    end
  end
  lastSB = sb
end

local function init()
  local m = model.getInfo and model.getInfo()
  acroMid = m and m.name == 'Meteor75'                -- the only model with Acro in the middle of SB
  fmOk = getTime()
  out(0, 0, 0, 0)
end

local function background()
  step()
end

local shown, shownT = '', 0
local function run(event)
  step()
  if state == 'idle' then
    local g, i = where(sel)
    local d = (event == EVT_VIRTUAL_NEXT) and 1 or ((event == EVT_VIRTUAL_PREV) and -1 or 0)
    if event == EVT_VIRTUAL_ENTER then field = field % 3 + 1
    elseif d ~= 0 then
      if field == 1 then g = (g - 1 + d) % #GROUPS + 1; sel = GROUPS[g][2][1]
      elseif field == 2 then local it = GROUPS[g][2]; sel = it[(i - 1 + d) % #it + 1]
      else size = math.max(10, math.min(40, size + 5 * d)) end
    end
  end
  lcd.clear()
  lcd.drawText(1, 0, 'Manoeuvres', INVERS)
  lcd.drawText(LCD_W - 1, 0, (getTime() - pcSeen < 100 and 'PC ' or '') .. string.upper(state), RIGHT)
  local g, i = where(sel)
  lcd.drawText(1, 11, GROUPS[g][1], field == 1 and INVERS or 0)
  lcd.drawText(LCD_W - 1, 11, size .. ' %', RIGHT + (field == 3 and INVERS or 0))
  lcd.drawText(1, 21, NAMES[sel], field == 2 and INVERS or 0)
  lcd.drawText(LCD_W - 1, 21, i .. '/' .. #GROUPS[g][2], RIGHT + SMLSIZE)
  lcd.drawText(1, 32, HELP[sel], SMLSIZE)
  if state == 'run' then
    lcd.drawText(1, 42, string.format('%.1f / %.1f s', (getTime() - t0) / 100, total / 100))
    lcd.drawText(1, 52, string.format('R%d P%d Y%d', clamp(cmd[1]), clamp(cmd[2]), clamp(cmd[3])), SMLSIZE)
  elseif state == 'ai' then
    lcd.drawText(1, 42, 'AI COPILOT', BLINK)
    lcd.drawText(1, 52, string.format('R%d P%d Y%d', clamp(cmd[1]), clamp(cmd[2]), clamp(cmd[3])), SMLSIZE)
  elseif state == 'rec' then
    lcd.drawText(1, 42, string.format('REC %.1f s', #rec * 0.05), BLINK)
  else
    local v, q = getValue('RxBt'), getValue('RQly')   -- nothing to report: does telemetry arrive?
    if msg ~= shown then shown, shownT = msg, getTime() elseif msg ~= '' and getTime() - shownT > 500 then msg, shown = '', '' end   -- a message stays for 5 s
    if msg ~= '' then lcd.drawText(1, 42, msg)
    elseif type(v) == 'number' and v > 1 and type(q) == 'number' and q > 0 then lcd.drawText(1, 42, string.format('TELE OK %.1fV %d%%', v, q))
    else lcd.drawText(1, 42, 'NO TELEMETRY', BLINK) end
    lcd.drawText(1, 54, 'SB down=start  up=stop', SMLSIZE)
  end
  -- battery warnings from the model's logical switches: L01 = 21.0 V, L20 = 21.6 V
  local ls = getLogicalSwitchValue
  if ls and ls(0) then
    lcd.drawFilledRectangle(0, 40, LCD_W, 24, SOLID)
    lcd.drawText(LCD_W / 2, 44, 'PLEASE LAND', MIDSIZE + CENTER + INVERS + BLINK)
  elseif ls and ls(19) then
    lcd.drawFilledRectangle(0, 52, LCD_W, 12, SOLID)
    lcd.drawText(LCD_W / 2, 54, 'BATTERY LOW', SMLSIZE + CENTER + INVERS)
  end
  return 0
end

return { init = init, background = background, run = run }
