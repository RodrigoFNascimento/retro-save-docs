-- Control script for PCSX-Redux. Load it at startup with -dofile.
--
-- It adds fixed endpoints to PCSX-Redux's web server, and runs no code it
-- receives:
--   GET /api/v1/lua/frames
--       the number of frames since the script loaded
--   GET /api/v1/lua/press?button=CROSS&frames=10
--       hold a pad 1 button for that many frames, 1 to 600
--   GET /api/v1/lua/read?address=0x80071B00&size=8
--       the bytes at a RAM address, in hex, 1 to 4096 of them
--   GET /api/v1/lua/walk?xaddr=0x80071B00&zaddr=0x80071B08&x=-1100&z=150
--       start walking a character to a target; see start_walk for the options
--   GET /api/v1/lua/walkstatus
--       the walk's state, position, and frames: "walking", "reached",
--       "blocked", "overshot", "timeout", "changed", or "stopped", as in
--       "reached -1095 150 42"
--   GET /api/v1/lua/stopwalk
--       stop the walk and release its buttons
--   GET /api/v1/lua/keepstate?slot=1
--       keep a save state in the emulator's memory
--   GET /api/v1/lua/bringstate?slot=1
--       go back to a state that keepstate kept
--   GET /api/v1/lua/gather?address=0x8006AED7&size=295
--       from now on, note every bit of these bytes that is on in any frame
--   GET /api/v1/lua/gathered
--       the bits noted since gather, in hex, as bytes
--   GET /api/v1/lua/registers
--       the processor's registers, as "pc 80012345 r0 00000000 ...", which
--       show where a game that stopped has stopped. badvaddr, cause, and epc
--       come last, and tell of the last exception
--
-- keepstate and bringstate also work without a window, where the web server's
-- own /state/save and /state/load return error 500.
--
-- The web server listens on every network interface, so never add an endpoint
-- here that runs code from a request.

-- PCSX-Redux makes LuaJIT's ffi library a global.

frames = 0
local releases = {}
local walk = nil
local walkResult = "stopped 0 0 0"
local gathering = nil

local function pad() return PCSX.SIO0.slots[1].pads[1] end

local function press(name, count)
  local button = PCSX.CONSTS.PAD.BUTTON[name]
  if not button then return "ERR unknown button " .. tostring(name) end
  count = math.floor(math.max(1, math.min(tonumber(count) or 10, 600)))
  pad().setOverride(button)
  releases[button] = frames + count
  return "pressed " .. name .. " until frame " .. releases[button]
end

local function ramOffset(address)
  return bit.band(address, 0x1FFFFF)
end

local function readBytes(address, size)
  local mem = PCSX.getMemPtr()
  local out = {}
  for i = 0, size - 1 do
    out[#out + 1] = string.format("%02x", mem[ramOffset(address + i)])
  end
  return table.concat(out)
end

local function readI32(address)
  local mem = PCSX.getMemPtr()
  local offset = ramOffset(address)
  return ffi.cast("int32_t*", mem + offset)[0]
end

-- Walking. Each frame, the walk holds the button for the axis with the larger
-- gap. When that axis hasn't moved for `patience` frames, it tries the other
-- axis, and stops as blocked when neither moves. On a long gap it also holds
-- `runButton`, and lets go of it `runMargin` units before the target.
-- It stops as overshot when it has crossed the target four times, and as
-- changed when the 32-bit value at its watch address changes, such as when the
-- character walks through a door into another area.

local function releaseWalk()
  if not walk then return end
  for _, button in pairs(walk.held) do pad().clearOverride(button) end
  walk.held = {}
end

local function finishWalk(state, x, z)
  releaseWalk()
  walkResult = string.format("%s %d %d %d", state, x, z, walk and walk.elapsed or 0)
  walk = nil
end

local function hold(buttons)
  local wanted = {}
  for _, button in ipairs(buttons) do wanted[button] = true end
  for _, button in pairs(walk.held) do
    if not wanted[button] then pad().clearOverride(button) end
  end
  walk.held = {}
  for _, button in ipairs(buttons) do
    pad().setOverride(button)
    walk.held[#walk.held + 1] = button
  end
end

local function walkOptions(x, z)
  local gaps = { { axis = "x", gap = walk.x - x }, { axis = "z", gap = walk.z - z } }
  if math.abs(gaps[2].gap) > math.abs(gaps[1].gap) then gaps[1], gaps[2] = gaps[2], gaps[1] end
  local options = {}
  for _, g in ipairs(gaps) do
    if math.abs(g.gap) > walk.tolerance then
      local button
      if g.axis == "x" then
        button = g.gap > 0 and walk.xplus or walk.xminus
      else
        button = g.gap > 0 and walk.zplus or walk.zminus
      end
      options[#options + 1] = { axis = g.axis, button = button, gap = math.abs(g.gap) }
    end
  end
  return options
end

local function stepWalk()
  local x, z = readI32(walk.xaddr), readI32(walk.zaddr)
  walk.elapsed = walk.elapsed + 1
  if walk.watch and readI32(walk.watch) ~= walk.watchValue then
    return finishWalk("changed", x, z)
  end
  local options = walkOptions(x, z)
  if #options == 0 then return finishWalk("reached", x, z) end
  if walk.elapsed > walk.maxFrames then return finishWalk("timeout", x, z) end
  -- A character that moves in steps can cross the target again and again.
  for _, axis in ipairs({ "x", "z" }) do
    local gap = (axis == "x") and (walk.x - x) or (walk.z - z)
    local sign = (gap > 0) and 1 or -1
    if walk.sign[axis] and walk.sign[axis] ~= sign then walk.crossings = walk.crossings + 1 end
    walk.sign[axis] = sign
  end
  if walk.crossings >= walk.maxCrossings then return finishWalk("overshot", x, z) end

  local moved = (x ~= walk.lastX) or (z ~= walk.lastZ)
  walk.lastX, walk.lastZ = x, z
  if moved then
    walk.still = 0
  else
    walk.still = walk.still + 1
  end

  -- On a new best axis, start again from the first choice.
  if walk.firstAxis ~= options[1].axis then
    walk.firstAxis = options[1].axis
    walk.choice = 1
    walk.still = 0
  end
  if walk.still >= walk.patience then
    walk.choice = walk.choice + 1
    walk.still = 0
    walk.triedOther = walk.elapsed
  end
  if walk.choice > #options then return finishWalk("blocked", x, z) end
  -- After a detour on the other axis, go back to the best one.
  if walk.choice > 1 and moved and walk.elapsed - walk.triedOther >= walk.detour then
    walk.choice = 1
  end

  if walk.braking > 0 then
    walk.braking = walk.braking - 1
    walk.still = 0
    return hold({})
  end
  local option = options[walk.choice]
  local buttons = { option.button }
  local running = walk.run and option.gap > walk.runMargin
  if running then buttons[2] = walk.runButton end
  -- Letting go of the run button alone doesn't stop a run: let go of everything.
  if walk.running and not running then
    walk.running = false
    walk.braking = walk.brake
    walk.still = 0
    return hold({})
  end
  walk.running = running
  hold(buttons)
end

local function number(text, default)
  if text == nil then return default end
  local negative = text:sub(1, 1) == "-"
  if negative then text = text:sub(2) end
  local value = tonumber(text)
  if value == nil then return nil end
  return negative and -value or value
end

-- nil stays nil, so that a bad option can be reported.
local function atLeast(low, value)
  if value == nil then return nil end
  return math.max(low, value)
end

local function button(name, default)
  name = name or default
  return PCSX.CONSTS.PAD.BUTTON[name], name
end

-- Options: xaddr and zaddr, the RAM addresses of signed 32-bit coordinates;
-- x and z, the target; tolerance (12); xplus, xminus, zplus, zminus, the
-- buttons that raise and lower each coordinate (RIGHT, LEFT, UP, DOWN);
-- run=1 to hold runbutton (CIRCLE) more than runmargin (300) units away,
-- then let go of every button for brake (6) frames;
-- patience (8), the frames without movement before trying the other axis;
-- detour (20), the frames on the other axis before trying the best one again;
-- frames (1800), the most frames to walk;
-- watch, a RAM address whose 32-bit value ends the walk when it changes.
local function startWalk(q)
  local xaddr, zaddr, x, z = number(q.xaddr), number(q.zaddr), number(q.x), number(q.z)
  if not (xaddr and zaddr and x and z) then return "ERR walk needs xaddr, zaddr, x, and z" end
  local w = {
    xaddr = xaddr, zaddr = zaddr, x = x, z = z,
    tolerance = number(q.tolerance, 12),
    run = q.run == "1",
    runMargin = number(q.runmargin, 300),
    patience = atLeast(2, number(q.patience, 8)),
    detour = atLeast(1, number(q.detour, 20)),
    maxFrames = atLeast(1, number(q.frames, 1800)),
    brake = atLeast(1, number(q.brake, 6)),
    crossings = 0, maxCrossings = 4, sign = {},
    held = {}, elapsed = 0, still = 0, choice = 1, triedOther = 0, braking = 0, running = false,
  }
  for _, field in ipairs({ "xplus", "xminus", "zplus", "zminus", "runbutton" }) do
    local defaults = { xplus = "RIGHT", xminus = "LEFT", zplus = "UP", zminus = "DOWN", runbutton = "CIRCLE" }
    local value, name = button(q[field], defaults[field])
    if not value then return "ERR unknown button " .. tostring(name) end
    w[field == "runbutton" and "runButton" or field] = value
  end
  if not (w.tolerance and w.runMargin and w.brake and w.patience and w.detour and w.maxFrames) then
    return "ERR walk options must be numbers"
  end
  if q.watch then
    w.watch = number(q.watch)
    if not w.watch then return "ERR watch must be an address" end
    w.watchValue = readI32(w.watch)
  end
  w.maxFrames = math.min(w.maxFrames, 36000)
  if walk then releaseWalk() end
  walk = w
  walk.lastX, walk.lastZ = readI32(xaddr), readI32(zaddr)
  walkResult = string.format("walking %d %d 0", walk.lastX, walk.lastZ)
  return walkResult
end

-- Keep the listener in a global: it stops if it's garbage collected.
retrosaveVsyncListener = PCSX.Events.createEventListener("GPU::Vsync", function()
  frames = frames + 1
  for b, at in pairs(releases) do
    if frames >= at then
      pad().clearOverride(b)
      releases[b] = nil
    end
  end
  if gathering then
    local mem = PCSX.getMemPtr()
    for i = 0, gathering.size - 1 do
      gathering.bits[i] = bit.bor(gathering.bits[i], mem[gathering.offset + i])
    end
  end
  if walk then
    stepWalk()
    if walk then
      walkResult = string.format("walking %d %d %d", walk.lastX, walk.lastZ, walk.elapsed)
    end
  end
end)

local function query(request)
  local values = {}
  local text = (request.urlData and request.urlData.query) or ""
  for key, value in string.gmatch(text, "([%w_]+)=([%w_%-]+)") do values[key] = value end
  return values
end

PCSX.WebServer.Handlers["frames"] = function(request)
  return tostring(frames)
end

PCSX.WebServer.Handlers["press"] = function(request)
  local q = query(request)
  return press(q.button, q.frames)
end

PCSX.WebServer.Handlers["read"] = function(request)
  local q = query(request)
  local address, size = number(q.address), number(q.size, 4)
  if not address or not size then return "ERR read needs an address and a size" end
  if size < 1 or size > 4096 then return "ERR size must be 1 to 4096" end
  return readBytes(address, math.floor(size))
end

PCSX.WebServer.Handlers["walk"] = function(request)
  return startWalk(query(request))
end

PCSX.WebServer.Handlers["walkstatus"] = function(request)
  return walkResult
end

PCSX.WebServer.Handlers["stopwalk"] = function(request)
  if walk then
    finishWalk("stopped", readI32(walk.xaddr), readI32(walk.zaddr))
  end
  return walkResult
end

PCSX.WebServer.Handlers["gather"] = function(request)
  local q = query(request)
  local address, size = number(q.address), number(q.size)
  if not address or not size then return "ERR gather needs an address and a size" end
  if size < 1 or size > 4096 then return "ERR size must be 1 to 4096" end
  local bits = {}
  for i = 0, size - 1 do bits[i] = 0 end
  gathering = { offset = ramOffset(address), size = size, bits = bits }
  return "gathering"
end

PCSX.WebServer.Handlers["gathered"] = function(request)
  if not gathering then return "ERR gather nothing yet" end
  local out = {}
  for i = 0, gathering.size - 1 do out[#out + 1] = string.format("%02x", gathering.bits[i]) end
  return table.concat(out)
end

PCSX.WebServer.Handlers["registers"] = function(request)
  local r = PCSX.getRegisters()
  local out = { string.format("pc %08x", tonumber(r.pc) % 4294967296) }
  for i = 0, 31 do
    out[#out + 1] = string.format("r%d %08x", i, tonumber(r.GPR.r[i]) % 4294967296)
  end
  -- What the last exception was, and the command that caused it.
  for name, i in pairs({ badvaddr = 8, cause = 13, epc = 14 }) do
    local ok, value = pcall(function() return tonumber(r.CP0.r[i]) % 4294967296 end)
    if ok then out[#out + 1] = string.format("%s %08x", name, value) end
  end
  return table.concat(out, " ")
end

local states = {}

PCSX.WebServer.Handlers["keepstate"] = function(request)
  local slot = number(query(request).slot)
  if not slot then return "ERR keepstate needs a slot" end
  states[slot] = PCSX.createSaveState()
  return "kept " .. slot
end

PCSX.WebServer.Handlers["bringstate"] = function(request)
  local slot = number(query(request).slot)
  if not slot or not states[slot] then return "ERR no state in slot " .. tostring(slot) end
  PCSX.loadSaveState(states[slot])
  return "brought " .. slot
end

print("retrosave: PCSX-Redux control script loaded")
