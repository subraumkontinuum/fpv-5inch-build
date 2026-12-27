-- mnvr.lua: scripted manoeuvres for the RadioMaster Pocket (EdgeTX 2.10, telemetry screen script)
-- Docs: docs/31-scripted-manoeuvres.md
--
-- The script never touches throttle and never arms. It writes stick commands into global variables
-- GV4 (roll), GV5 (pitch), GV6 (yaw) in percent and GV7 = 1 while a manoeuvre runs. The model's mixes
-- replace CH1/CH2/CH4 with these values only while logical switch L15 is on:
--   SB down AND GV7 > 0 AND roll, pitch and yaw sticks centred (radio side), for at most 25 s.
-- So the pilot always wins: SB up or any stick movement ends it at once, also if this script hangs.
--
-- Screen: Pocket TELE page. Scroll = change value, ENTER = next field. Changes only while idle.
-- Start: centre the sticks, flip SB down. Stop: SB up or move a stick. MACRO: SB middle records, SB down replays.
--
-- PC link (optional, radio SYS -> Hardware -> USB-VCP = LUA, tools/live_telemetry.py):
--   radio -> PC, 5 per second:  T,<telemetry fields>  and  M,<state>,<sel>,<size>,<elapsed>,<total>,<sb>,<msg>
--   PC -> radio:  H (heartbeat, every 0.2 s)  S,<n>,<size> (start)  R (record macro)  X (stop)
--   While the PC is connected, SB down only means "ready"; the start comes from the PC page.
--   A run started from the PC stops when its heartbeat is missing for 0.5 s. SB and stick abort stay as above.

local GV_ROL, GV_PIT, GV_YAW, GV_ACT = 3, 4, 5, 6  -- GV4..GV7 (0-based index)
local TRIG = 'sb'                                    -- start switch
local CENTRE = 102                                   -- 10 % of 1024: stick counts as centred below this
local MAXCMD = 60                                    -- hard limit for any command, percent

local NAMES = { 'STEP', 'SQUARE', 'SPIN', 'CIRCLE', 'EIGHT', 'MACRO' }
local HELP = {
  'roll/pitch steps, tuning',
  '4 legs, brake each leg',
  'slow yaw turn on the spot',
  'forward + yaw, one circle',
  'circle right, then left',
  'SB mid = record, down = play',
}

local sel, size, field = 1, 20, 1   -- manoeuvre, size in % stick, selected field (1 = manoeuvre, 2 = size)
local state = 'idle'                -- idle | run | rec
local msg = ''
local seq, ends, total, t0 = nil, nil, 0, 0
local rec, recLast = {}, 0
local lastSB = nil
local cmd = { 0, 0, 0 }
local pcSeen, fromPC, recPC = -1000, false, false
local lastTx, ids, idsT = 0, {}, -1000
local SENS = { 'RxBt', 'Curr', 'Capa', 'Bat%', 'RQly', '1RSS', '2RSS', 'RSNR', 'TPWR', 'TQly',
               'GPS', 'Sats', 'GSpd', 'Hdg', 'Alt', 'VSpd', 'Ptch', 'Roll', 'Yaw', 'FM' }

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
local function telemetryLine()
  local now = getTime()
  if now - idsT > 200 then
    idsT = now
    for _, n in ipairs(SENS) do local f = getFieldInfo(n); ids[n] = f and f.id or nil end
  end
  local f = {}
  for _, n in ipairs(SENS) do
    local v = ids[n] and getValue(ids[n]) or nil
    if n == 'GPS' then
      if type(v) == 'table' and v.lat then f[#f + 1] = string.format('%.7f', v.lat); f[#f + 1] = string.format('%.7f', v.lon)
      else f[#f + 1] = ''; f[#f + 1] = '' end
    elseif v == nil or type(v) == 'table' then f[#f + 1] = ''
    elseif type(v) == 'string' then f[#f + 1] = (string.gsub(v, ',', ' '))
    elseif n == 'Ptch' or n == 'Roll' or n == 'Yaw' then f[#f + 1] = string.format('%.1f', math.deg(v))
    else f[#f + 1] = tostring(v) end
  end
  return 'T,' .. table.concat(f, ',') .. '\n'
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
    elseif c == 'X' then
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
end

local function step()
  local sb, now = getValue(TRIG), getTime()
  local down, mid = sb > 512, sb > -512 and sb <= 512
  local wasDown = lastSB ~= nil and lastSB > 512
  local wasUp = lastSB ~= nil and lastSB <= -512
  pcIO(now, sb)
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
  elseif state == 'rec' then
    if mid or recPC then
      if now - recLast >= 5 then
        recLast = now
        rec[#rec + 1] = { getValue('ail') * 100 / 1024, getValue('ele') * 100 / 1024, getValue('rud') * 100 / 1024 }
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
  out(0, 0, 0, 0)
end

local function background()
  step()
end

local function run(event)
  step()
  if state == 'idle' then
    if event == EVT_VIRTUAL_ENTER then field = (field == 1) and 2 or 1
    elseif event == EVT_VIRTUAL_NEXT then
      if field == 1 then sel = sel % #NAMES + 1 else size = math.min(40, size + 5) end
    elseif event == EVT_VIRTUAL_PREV then
      if field == 1 then sel = (sel - 2) % #NAMES + 1 else size = math.max(10, size - 5) end
    end
  end
  lcd.clear()
  lcd.drawText(1, 0, 'Manoeuvres', INVERS)
  lcd.drawText(LCD_W - 1, 0, (getTime() - pcSeen < 100 and 'PC ' or '') .. string.upper(state), RIGHT)
  lcd.drawText(1, 12, 'Mnvr')
  lcd.drawText(32, 12, NAMES[sel], field == 1 and INVERS or 0)
  lcd.drawText(1, 22, 'Size')
  lcd.drawText(32, 22, size .. ' %', field == 2 and INVERS or 0)
  lcd.drawText(1, 32, HELP[sel], SMLSIZE)
  if state == 'run' then
    lcd.drawText(1, 42, string.format('%.1f / %.1f s', (getTime() - t0) / 100, total / 100))
    lcd.drawText(1, 52, string.format('R%d P%d Y%d', clamp(cmd[1]), clamp(cmd[2]), clamp(cmd[3])), SMLSIZE)
  elseif state == 'rec' then
    lcd.drawText(1, 42, string.format('REC %.1f s', #rec * 0.05), BLINK)
  else
    lcd.drawText(1, 42, msg)
    lcd.drawText(1, 54, 'SB down = start, SB up = stop', SMLSIZE)
  end
  return 0
end

return { init = init, background = background, run = run }
