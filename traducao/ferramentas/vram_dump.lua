-- Salva a memória de vídeo a cada 3 segundos (mGBA: Tools > Scripting > Load script).
-- Arquivos: traducao/screens/vram.bin (96 KB) e pal.bin (1 KB), sempre sobrescritos.
local PASTA = (debug.getinfo(1, "S").source:match("^@?(.*/)") or "./") .. "../screens/"
local frame = 0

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
  frame = frame + 1
  if frame % 180 == 0 then
    salvar("vram.bin", 0x06000000, 0x18000)
    salvar("pal.bin", 0x05000000, 0x400)
    console:log(string.format("VRAM salva (quadro %d)", frame))
  end
end)
console:log("vram_dump carregado: salva a cada 3 s em " .. PASTA)
