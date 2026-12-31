-- Test harness for config/edgetx/SCRIPTS/TELEMETRY/mnvr.lua with a stubbed EdgeTX API.
-- Usage: lua site-tools/mnvr_test.lua   (Lua 5.2+, run from the repo root)
local T = 0
local vals = { sb = -1024, ail = 0, ele = 0, rud = 0 }
local GV = {}
local log = {}
function getTime() return T end
function getValue(k) return vals[k] end
model = { setGlobalVariable = function(i, fm, v) GV[i] = v end }
function playFile(f) log[#log+1] = T .. ' play ' .. f end
function playTone() log[#log+1] = T .. ' tone' end
PLAY_NOW, INVERS, RIGHT, SMLSIZE, BLINK, LCD_W = 0, 0, 0, 0, 0, 128
EVT_VIRTUAL_ENTER, EVT_VIRTUAL_NEXT, EVT_VIRTUAL_PREV = 1, 2, 3
MIDSIZE, CENTER, SOLID = 0, 0, 0
drawn = {}
lcd = { clear = function() drawn = {} end, drawText = function(x, y, t) drawn[#drawn + 1] = t end,
        drawFilledRectangle = function() end }
lsv = {}
function getLogicalSwitchValue(i) return lsv[i] == true end
local tremove = table.remove
local inq, outq = {}, {}
function serialRead() return tremove(inq, 1) or '' end
function serialWrite(x) outq[#outq + 1] = x end
local fields = { RxBt = { id = 1, v = 23.4 }, RQly = { id = 2, v = 99 }, Ptch = { id = 3, v = 0.1 }, FM = { id = 4, v = 'ANGL' },
                 GPS = { id = 5, v = { lat = 51.6, lon = 7.2 } } }
function getFieldInfo(n) return fields[n] and { id = fields[n].id } or nil end
local byid = {} for _, f in pairs(fields) do byid[f.id] = f.v end
local _gv = getValue
function getValue(k) if type(k) == 'number' then return byid[k] end return _gv(k) end
BLINK = 0
-- the Pocket (black-and-white EdgeTX) has no table library: hide it from the script
table = nil
local s = dofile(arg[1] or "config/edgetx/SCRIPTS/TELEMETRY/mnvr.lua")
s.init()
local function tick(n, ev) for _ = 1, n do T = T + 3; s.run(ev) end end  -- 30 ms cycle
local function show(lbl) print(string.format('%-28s t=%5.2fs ROL=%s PIT=%s YAW=%s ACT=%s', lbl, T/100, GV[3], GV[4], GV[5], GV[6])) end
-- 1: STEP, start
tick(5); vals.sb = 1024; tick(1); show('step start')
tick(40); show('step +1.2s (roll step)')
tick(600); show('step +19s (finished?)')
for _, l in ipairs(log) do print(l) end; log = {}
-- 2: SQUARE, abort by stick
vals.sb = -1024; tick(2); s.run(EVT_VIRTUAL_NEXT); vals.sb = 1024; tick(1); tick(120); show('square 3.6s')
vals.ail = 300; tick(1); show('square stick abort'); vals.ail = 0; tick(10); show('after abort, stick centred')
-- 3: MACRO record then replay
vals.sb = -1024; tick(2); for _ = 1, 4 do s.run(EVT_VIRTUAL_NEXT) end
vals.sb = 0; vals.ele = 512; tick(30); vals.ele = 0; vals.ail = -400; tick(30); vals.ail = 0; vals.sb = -1024; tick(2)
vals.sb = 1024; tick(1); tick(40); show('macro replay ~1.2s')
tick(25); show('macro replay ~2s')
tick(200); show('macro end')
for _, l in ipairs(log) do print(l) end
-- 4: start with stick off-centre
vals.sb = -1024; tick(2); vals.rud = 500; vals.sb = 1024; tick(2); show('start with stick held')

-- 5: PC link: telemetry lines, start from PC, heartbeat loss
print('--- PC link')
local function last(pfx) for k = #outq, 1, -1 do if outq[k]:sub(1, 2) == pfx .. ',' then return (outq[k]:gsub('\n', '')) end end return 'none' end
vals.sb, vals.rud = -1024, 0; tick(30)
print(last('T')); print(last('M')); print(last('K'))
inq[#inq + 1] = 'H\n'; tick(1); vals.sb = 1024; tick(2)
print(last('M'))           -- ready, start on PC (no auto start)
inq[#inq + 1] = 'S,2,25\n'; tick(1); show('PC start square size 25')
for _ = 1, 10 do inq[#inq + 1] = 'H\n'; tick(5) end; show('PC run with heartbeat 1.5s')
tick(30); show('heartbeat missing 0.9s')
inq[#inq + 1] = 'H\n'; vals.sb = 0; tick(2); inq[#inq + 1] = 'S,1,20\n'; tick(1); show('PC start with SB mid (refused)')
inq[#inq + 1] = 'R\n'; vals.ele = 300; tick(20); inq[#inq + 1] = 'X\n'; vals.ele = 0; tick(1)
print(last('M'))

-- 6: every manoeuvre builds and fits the 24 s limit
for _, SZ in ipairs({ 10, 40 }) do
print('--- all manoeuvres (size ' .. SZ .. ')')
vals.sb, vals.ele = -1024, 0; tick(2)
inq[#inq + 1] = 'X\n'; tick(1)
for n = 1, 31 do
  vals.sb = -1024; tick(2)
  inq[#inq + 1] = 'H\n'; vals.sb = 1024; tick(1)
  inq[#inq + 1] = 'S,' .. n .. ',' .. SZ .. '\n'; tick(1)
  local mx, seen = 0, false
  for _ = 1, 900 do
    inq[#inq + 1] = 'H\n'; tick(1)
    if GV[6] == 1 then seen = true end
    for i = 3, 5 do mx = math.max(mx, math.abs(GV[i] or 0)) end
    if seen and GV[6] == 0 then break end
  end
  local last = outq[#outq] or ''
  print(string.format('%2d ran=%s max=%d %s', n, tostring(seen), mx, (last:gsub('\n', ''))))
end
end

-- 7: menu: groups and manoeuvres on the radio screen
print('--- menu')
vals.sb = -1024; tick(2)
local function sel() local l = outq[#outq] or ''; return l end
s.run(EVT_VIRTUAL_ENTER); s.run(EVT_VIRTUAL_ENTER); s.run(EVT_VIRTUAL_ENTER)   -- back to field 2 (manoeuvre)
s.run(EVT_VIRTUAL_ENTER); s.run(EVT_VIRTUAL_ENTER)                              -- field 1 (group)
s.run(EVT_VIRTUAL_NEXT); tick(25); print('group +1 ->', (sel():gsub('\n', '')))
s.run(EVT_VIRTUAL_ENTER); s.run(EVT_VIRTUAL_NEXT); tick(25); print('mnvr +1  ->', (sel():gsub('\n', '')))
s.run(EVT_VIRTUAL_ENTER); s.run(EVT_VIRTUAL_PREV); tick(25); print('size -5  ->', (sel():gsub('\n', '')))

-- 8: battery banners from L01 (land) and L20 (low)
local function banner() s.run(0); for _, t in ipairs(drawn) do if t == 'PLEASE LAND' or t == 'BATTERY LOW' then return t end end return 'none' end
lsv = {}; local b0 = banner(); lsv[19] = true; local b1 = banner(); lsv[0] = true; local b2 = banner()
print('banner ->', b0, b1, b2)
assert(b0 == 'none' and b1 == 'BATTERY LOW' and b2 == 'PLEASE LAND')

-- 9: K line (sticks, dial, switches) for the PC page
outq = {}; vals.ail, vals.ele, vals.thr, vals.rud, vals.sa = 512, -1024, -700, 0, 1024
tick(25)
local kline
for _, l in ipairs(outq) do if l:sub(1, 2) == 'K,' then kline = l end end
print('K line ->', kline and kline:gsub('\n', '') or 'none')
assert(kline and kline:match('^K,50,%-100,%-68,0,%-?%d+,1,%-?%d,%-?%d,%-?%d'))
vals.ail, vals.ele, vals.thr, vals.sa = 0, 0, nil, nil

-- 10: AI copilot lines (A,<ail>,<ele>,<rud>): only with SB down, capped, zero after 0.3 s silence or SB up
print('--- AI copilot')
vals.sb, vals.ail, vals.ele, vals.rud = -1024, 0, 0, 0; tick(5); inq[#inq + 1] = 'X\n'; tick(1)
inq[#inq + 1] = 'A,10,20,-80\n'; tick(1); print('SB up  ->', GV[3], GV[4], GV[5], GV[6])
assert(GV[6] == 0, 'AI must not act with SB up')
vals.sb = 1024; tick(1); inq[#inq + 1] = 'A,10,20,-80\n'; tick(1); print('SB down ->', GV[3], GV[4], GV[5], GV[6])
assert(GV[3] == 10 and GV[4] == 20 and GV[5] == -30 and GV[6] == 1, 'AI added and capped at 30 %')
tick(5); assert(GV[6] == 1, 'still on within 0.3 s')
tick(10); print('silent 0.45 s ->', GV[3], GV[4], GV[5], GV[6])
assert(GV[6] == 0 and GV[5] == 0, 'AI zero after 0.3 s without lines')
inq[#inq + 1] = 'A,0,15,15\n'; tick(1); vals.sb = -1024; tick(1); print('SB up again ->', GV[4], GV[5], GV[6])
assert(GV[6] == 0 and GV[4] == 0, 'SB up ends AI at once')
vals.sb = 1024; tick(1); inq[#inq + 1] = 'H\n'; inq[#inq + 1] = 'S,1,20\n'; tick(1); inq[#inq + 1] = 'A,0,30,30\n'; tick(1)
print('during manoeuvre ->', GV[4], GV[5])
assert(not (GV[4] == 30 and GV[5] == 30), 'a running manoeuvre has priority over AI lines')
print('AI copilot ok')


-- 11: MACRO records what the quad really got: roll/pitch through the stick travel GV2 (taming dial), yaw unscaled
print('--- macro and stick travel')
model.getGlobalVariable = function(i, fm) if i == 1 then return 60 end return 0 end
vals.sb, vals.ail, vals.ele, vals.rud = -1024, 0, 0, 0; inq[#inq + 1] = 'X\n'; tick(5)
inq[#inq + 1] = 'R\n'; inq[#inq + 1] = 'H\n'; tick(2)
vals.ail, vals.rud = 512, 512; for _ = 1, 20 do inq[#inq + 1] = 'H\n'; tick(3) end
vals.ail, vals.rud = 0, 0; inq[#inq + 1] = 'X\n'; tick(3)
vals.sb = 1024; inq[#inq + 1] = 'H\n'; inq[#inq + 1] = 'S,6,20\n'; tick(1)
local mx3, mx5 = 0, 0
for _ = 1, 40 do inq[#inq + 1] = 'H\n'; tick(3); mx3 = math.max(mx3, GV[3] or 0); mx5 = math.max(mx5, GV[5] or 0) end
print('replay: most roll', mx3, 'most yaw', mx5)
assert(math.abs(mx3 - 30) <= 1, 'roll 50 % stick at 60 % travel replays as 30 %')
assert(math.abs(mx5 - 50) <= 1, 'yaw replays unscaled')
print('macro travel ok')

-- flight mode: the model says what SB should give, the script speaks up when the quad reports something else
print('--- flight mode check')
local function modes(name, sb, fm, secs)
  model.getInfo = function() return { name = name } end
  vals.sb, vals.FM = -1024, nil; s.init(); tick(5); log = {}
  vals.sb, vals.FM = sb, fm; tick(math.floor(secs * 100 / 3)); local n = 0
  local said = ''
  for i, l in ipairs(log) do if l:find('swalert') then n = n + 1; said = log[i + 1] or '' end end
  return n, said
end
local function want(ok, what) if not ok then print('FAIL ' .. what); os.exit(1) end print('ok   ' .. what) end
want(modes('Meteor75', 0, 'AIR*', 8) == 0 and modes('Meteor75', -1024, 'ANGL', 8) == 0 and modes('Velox 5in', 0, 'ANGL', 8) == 0, 'same mode: silent')
local n, l = modes('Velox 5in', 0, 'ACRO', 4); want(n == 1 and l:find('acrmod'), 'Velox model on a quad in Acro: warns and says acro mode')
want(modes('Velox 5in', 0, 'AIR', 14) == 3, 'again every 5 s'); want(modes('Meteor75', 0, 'ANGL', 2) == 0, 'no warning in the first 3 s')
want(modes('Velox 5in', -1024, 'RTH', 8) == 0 and modes('Velox 5in', -1024, '!FS!', 8) == 0 and modes('Velox 5in', -1024, nil, 8) == 0, 'rescue, failsafe, no telemetry: silent')

-- the start page says whether telemetry arrives
print('--- telemetry line')
local function shows(v, q) vals.FM, vals.sb = nil, -1024; s.init(); vals.RxBt, vals.RQly = v, q; tick(200); local all = ''; for _, t in ipairs(drawn) do all = all .. '|' .. tostring(t) end return all end
want(shows(4.3, 100):find('TELE OK 4.3V 100%%', 1) ~= nil, 'battery and link there: TELE OK 4.3V 100%')
want(shows(0, 100):find('NO TELEMETRY') ~= nil and shows(nil, nil):find('NO TELEMETRY') ~= nil, 'link without a voltage, or nothing at all: NO TELEMETRY')

-- crash alarm, not armed, failsafe: from what the quad reports while SA is on
print('--- crash alarm')
model.getInfo = function() return { name = 'Meteor75' } end
local function run(fm, secs, sa, sc, roll)
  vals.sa, vals.sc, vals.sb, vals.FM, vals.RQly, vals.Roll = sa or 1024, sc or -1024, -1024, fm, 100, roll or 0; log = {}; tick(math.floor(secs * 100 / 3))
  local n = { crash = 0, notarm = 0, fsact = 0 }
  for _, l in ipairs(log) do for k in pairs(n) do if l:find(k .. '.wav', 1, true) then n[k] = n[k] + 1 end end end
  return n
end
local function none(n) return n.crash + n.notarm + n.fsact == 0 end
s.init(); want(none(run('ANGL*', 5, -1024)) and none(run('ANGL*', 2)) and none(run('ANGL', 20)), 'armed within 3 s and flying: silent')
local c = run('ANGL!', 9); want(c.crash == 3 and c.notarm == 0, 'the quad switches itself off in flight: crash alarm, again every 4 s')
want(none(run('ANGL!', 5, -1024)), 'SA off: silent')
c = run('ANGL!', 8); want(c.notarm == 2 and c.crash == 0, 'SA on but the quad does not arm: not armed')
run('ANGL*', 1, -1024); run('ACRO', 3); want(none(run('ACRO', 1.5, nil, nil, 3.0)), 'a flip: silent')
run('ACRO', 1); want(run('ACRO', 5, nil, nil, -2.6).crash == 1, 'upside down for more than 2 s: crash alarm')
want(none(run('ACRO', 5, nil, 0, -2.6)), 'turtle mode: silent'); want(run('!FS!', 5).fsact >= 1, 'failsafe: failsafe active')
run('ANGL*', 1, -1024); vals.RQly = 0; want(none((function() vals.sa, vals.FM, vals.RQly = 1024, 'ANGL*', 0; log = {}; tick(400); local n = { crash = 0, notarm = 0, fsact = 0 }; for _, l in ipairs(log) do for k in pairs(n) do if l:find(k .. '.wav', 1, true) then n[k] = n[k] + 1 end end end return n end)()), 'no link: silent, EdgeTX says telemetry lost')
