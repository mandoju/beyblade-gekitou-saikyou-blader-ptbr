-- Teste automático da tradução (mGBA 0.10+, Tools > Scripting > File > Load script)
-- Aperta A/Start sozinho para passar pela abertura e, sempre que o jogo
-- começa a desenhar uma fala nova, tira um screenshot em traducao/screens/.

local PASTA = (debug.getinfo(1, "S").source:match("^@?(.*/)") or "./") .. "../screens/"
local MAX_SHOTS = 12
local DLG = 0x02006410        -- struct do diálogo; +0 = ponteiro para o texto


local frame, shots, ultimo, espera = 0, 0, 0, -1
local botoes = { C.GBA_KEY.A, C.GBA_KEY.START, C.GBA_KEY.A, C.GBA_KEY.A }

local function no_script(p)
  return p >= 0x08320000 and p < 0x0833A000
end

local id
id = callbacks:add("frame", function()
  frame = frame + 1

  -- Aperta um botão por 4 quadros a cada 40 quadros.
  local fase = frame % 40
  local b = botoes[(frame // 40) % #botoes + 1]
  if fase == 0 then emu:addKey(b) elseif fase == 4 then emu:clearKey(b) end

  -- Detecta fala nova.
  local p = emu:read32(DLG)
  if no_script(p) and (p - ultimo > 0x40 or p < ultimo) then
    ultimo = p
    espera = 45                -- deixa a fala terminar de aparecer
  end
  if espera > 0 then
    espera = espera - 1
  elseif espera == 0 then
    espera = -1
    shots = shots + 1
    local nome = string.format("%sfala_%02d_%08x.png", PASTA, shots, ultimo)
    emu:screenshot(nome)
    console:log("screenshot: " .. nome)
    if shots >= MAX_SHOTS then
      console:log("Pronto, " .. shots .. " screenshots.")
      callbacks:remove(id)
    end
  end

  if frame % 600 == 0 then
    console:log(string.format("quadro %d, ponteiro de texto %08x", frame, p))
  end
end)

console:log("Teste de diálogo carregado. Salvando em " .. PASTA)
