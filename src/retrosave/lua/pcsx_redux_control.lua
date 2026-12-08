-- Control script for PCSX-Redux. Load it at startup with -dofile.
--
-- It adds two fixed endpoints to PCSX-Redux's web server, and runs no code it
-- receives:
--   GET /api/v1/lua/frames
--       the number of frames since the script loaded
--   GET /api/v1/lua/press?button=CROSS&frames=10
--       hold a pad 1 button for that many frames, 1 to 600
--
-- The web server listens on every network interface, so never add an endpoint
-- here that runs code from a request.

frames = 0
local releases = {}

local function press(name, count)
  local button = PCSX.CONSTS.PAD.BUTTON[name]
  if not button then return "ERR unknown button " .. tostring(name) end
  count = math.floor(math.max(1, math.min(tonumber(count) or 10, 600)))
  PCSX.SIO0.slots[1].pads[1].setOverride(button)
  releases[button] = frames + count
  return "pressed " .. name .. " until frame " .. releases[button]
end

-- Keep the listener in a global: it stops if it's garbage collected.
retrosaveVsyncListener = PCSX.Events.createEventListener("GPU::Vsync", function()
  frames = frames + 1
  for button, at in pairs(releases) do
    if frames >= at then
      PCSX.SIO0.slots[1].pads[1].clearOverride(button)
      releases[button] = nil
    end
  end
end)

local function query(request)
  local values = {}
  local text = (request.urlData and request.urlData.query) or ""
  for key, value in string.gmatch(text, "([%w_]+)=([%w_]+)") do values[key] = value end
  return values
end

PCSX.WebServer.Handlers["frames"] = function(request)
  return tostring(frames)
end

PCSX.WebServer.Handlers["press"] = function(request)
  local q = query(request)
  return press(q.button, q.frames)
end

print("retrosave: PCSX-Redux control script loaded")
