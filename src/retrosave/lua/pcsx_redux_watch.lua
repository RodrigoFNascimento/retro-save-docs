-- Watch script for PCSX-Redux: logs the code that reads and writes chosen RAM.
-- Load it at startup with -dofile, in place of the control script, which it
-- loads itself. Breakpoints need -interpreter and -debugger too.
--
-- It adds fixed endpoints to PCSX-Redux's web server, and runs no code it
-- receives:
--   GET /api/v1/lua/watchadd?address=0x801B8014&size=8
--       log each instruction that reads or writes these bytes from now on;
--       bytes that are watched already stay as they are
--   GET /api/v1/lua/watchlog
--       one line for each access: "R" or "W", the instruction's address, the
--       address accessed, its width, how many times, and the caller's address
--       and the frame of the first time; then "dropped N" for the
--       instructions past the limit
--   GET /api/v1/lua/watchclear
--       stop watching everything, and forget what was logged

local here = debug.getinfo(1, "S").source:gsub("^@", ""):gsub("[^/\\]*$", "")
dofile(here .. "pcsx_redux_control.lua")

local MAX_RANGES, MAX_ENTRIES = 512, 4096
local marked, ranges, rangeCount = {}, {}, 0
local entries, order, dropped = {}, {}, 0
-- Keep the breakpoints in a global: they stop if they're garbage collected.
retrosaveWatchpoints = {}

local function onAccess(kind)
  return function(address, width, cause)
    local first = bit.band(address, 0x1FFFFF)
    -- lwl, lwr, swl, and swr reach a part of the word around their address.
    if width == 4 then first = first - first % 4 end
    local wanted = false
    for i = first, first + width - 1 do wanted = wanted or marked[i] end
    if not wanted then return true end
    local registers = PCSX.getRegisters()
    local pc = tonumber(registers.pc)
    local key = string.format("%s %08x %08x %d", kind, pc, first + 0x80000000, width)
    local entry = entries[key]
    if entry then
      entry.count = entry.count + 1
    elseif #order >= MAX_ENTRIES then
      dropped = dropped + 1
    else
      entries[key] = { count = 1, ra = tonumber(registers.GPR.n.ra), frame = frames }
      order[#order + 1] = key
    end
    return true
  end
end

local onRead, onWrite = onAccess("R"), onAccess("W")

local function query(request)
  local values = {}
  local text = (request.urlData and request.urlData.query) or ""
  for key, value in string.gmatch(text, "([%w_]+)=([%w_]+)") do values[key] = value end
  return values
end

PCSX.WebServer.Handlers["watchadd"] = function(request)
  local q = query(request)
  local address, size = tonumber(q.address), tonumber(q.size)
  if not address or not size then return "ERR watchadd needs an address and a size" end
  local first = bit.band(address, 0x1FFFFF)
  if size < 1 or size % 1 ~= 0 or first + size > 0x200000 then return "ERR the bytes must be in RAM" end
  local name = first .. ":" .. size
  if ranges[name] then return "watching already" end
  if rangeCount >= MAX_RANGES then return "ERR too many ranges: watchclear first" end
  ranges[name] = true
  rangeCount = rangeCount + 1
  for i = first, first + size - 1 do marked[i] = true end
  -- Cover whole words, so that an access that starts before the bytes counts.
  local low = first - first % 4
  local width = math.ceil((first + size) / 4) * 4 - low
  for kind, callback in pairs({ Read = onRead, Write = onWrite }) do
    retrosaveWatchpoints[#retrosaveWatchpoints + 1] =
      PCSX.addBreakpoint(low + 0x80000000, kind, width, "retrosave", callback)
  end
  return "watching"
end

PCSX.WebServer.Handlers["watchlog"] = function(request)
  local out = {}
  for _, key in ipairs(order) do
    local entry = entries[key]
    out[#out + 1] = string.format("%s %d %08x %d", key, entry.count, entry.ra, entry.frame)
  end
  out[#out + 1] = "dropped " .. dropped
  return table.concat(out, "\n")
end

PCSX.WebServer.Handlers["watchclear"] = function(request)
  for _, breakpoint in ipairs(retrosaveWatchpoints) do breakpoint:remove() end
  retrosaveWatchpoints = {}
  marked, ranges, rangeCount = {}, {}, 0
  entries, order, dropped = {}, {}, 0
  return "cleared"
end

print("retrosave: PCSX-Redux watch script loaded")
