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
lcd = { clear = function() end, drawText = function() end }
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
