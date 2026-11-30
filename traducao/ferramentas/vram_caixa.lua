-- Diagnóstico da caixa de diálogo com retrato (mGBA: Tools > Scripting > Load script).
-- Registra quais tiles têm conteúdo nas 4 faixas da caixa (a partir de 0x06004000)
-- e o estado da struct 0x02002820. Saída: traducao/screens/vram_log.txt

local LOG = (debug.getinfo(1, "S").source:match("^@?(.*/)") or "./") .. "../screens/vram_log.txt"
local ST = 0x02002820
local BASE = 0x06004000
local f = io.open(LOG, "w")
local function log(s)
  if f then f:write(s .. "\n"); f:flush() end
  console:log(s)
end

local frame, ultimo = 0, ""

local function faixa(base)
  local s = {}
  for t = 0, 39 do
    local nz = false
    for b = 0, 31, 4 do
      if emu:read32(base + t * 32 + b) ~= 0 then nz = true; break end
    end
    s[#s + 1] = nz and "#" or "."
  end
  return table.concat(s)
end

local function quadro()
  frame = frame + 1
  local flags = emu:read16(ST + 0xC)
  local txt = emu:read32(ST)
  local base = emu:read32(ST + 4)
  if frame % 120 == 0 then
    log(string.format("[pulso] q%d flags=%04x txt=%08x base=%08x", frame, flags, txt, base))
  end
  local linhas = { faixa(BASE), faixa(BASE + 0x400), faixa(BASE + 0x800), faixa(BASE + 0xC00) }
  local estado = table.concat(linhas, "|")
  if estado ~= ultimo then
    ultimo = estado
    log(string.format("q%d flags=%04x txt=%08x base=%08x", frame, flags, txt, base))
    for i, l in ipairs(linhas) do log(string.format("  faixa%d %s", i, l)) end
  end
end

callbacks:add("frame", function()
  local ok, err = pcall(quadro)
  if not ok then log("ERRO: " .. tostring(err)) end
end)

log("vram_caixa v2 carregado; io=" .. tostring(f ~= nil))
