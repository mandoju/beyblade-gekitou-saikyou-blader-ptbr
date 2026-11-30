-- Mostra o uso do heap do jogo (mGBA: Tools > Scripting > Load script).
-- Grava em traducao/screens/heap_log.txt a cada mudança de pico.
local LOG = (debug.getinfo(1, "S").source:match("^@?(.*/)") or "./") .. "../screens/heap_log.txt"
local f = io.open(LOG, "w")
local function log(s) if f then f:write(s .. "\n"); f:flush() end console:log(s) end

local base = emu:read32(0x03000B24)
local tam = emu:read32(0x03000A08)
log(string.format("heap base=%08x tamanho=%d (0x%x)", base, tam, tam))

local pico_ant, frame = -1, 0
callbacks:add("frame", function()
  frame = frame + 1
  local uso = emu:read32(0x030005F0)
  local pico = emu:read32(0x030005E4)
  if pico ~= pico_ant or frame % 300 == 0 then
    pico_ant = pico
    log(string.format("q%d uso=%d pico=%d de %d (base=%08x tam=%x)", frame, uso, pico, tam,
        emu:read32(0x03000B24), emu:read32(0x03000A08)))
  end
end)
