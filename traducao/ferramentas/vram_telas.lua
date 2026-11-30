-- Aperte L+R em cada tela: salva VRAM, paleta, OAM e um screenshot numerados em
-- traducao/screens/tela_NN_*.  (mGBA: Tools > Scripting > File > Load script)
local PASTA = (debug.getinfo(1, "S").source:match("^@?(.*/)") or "./") .. "../screens/"
local n, solto = 0, true

local function salvar(nome, base, tam)
  local f = io.open(PASTA .. nome, "wb")
  if not f then console:log("não consegui abrir " .. nome); return end
  local partes = {}
  for a = 0, tam - 1, 4 do
    local v = emu:read32(base + a)
    partes[#partes + 1] = string.char(v & 255, (v >> 8) & 255, (v >> 16) & 255, (v >> 24) & 255)
  end
  f:write(table.concat(partes))
  f:close()
end

callbacks:add("frame", function()
  local k = emu:getKeys()
  local lr = (k & (1 << C.GBA_KEY.L)) ~= 0 and (k & (1 << C.GBA_KEY.R)) ~= 0
  if lr and solto then
    solto = false
    n = n + 1
    local p = string.format("tela_%02d_", n)
    salvar(p .. "vram.bin", 0x06000000, 0x18000)
    salvar(p .. "pal.bin", 0x05000000, 0x400)
    salvar(p .. "oam.bin", 0x07000000, 0x400)
    emu:screenshot(PASTA .. p .. "print.png")
    console:log("tela " .. n .. " salva")
  elseif not lr then
    solto = true
  end
end)
console:log("vram_telas carregado: aperte L+R em cada tela (teclas A/S no teclado do mGBA)")
