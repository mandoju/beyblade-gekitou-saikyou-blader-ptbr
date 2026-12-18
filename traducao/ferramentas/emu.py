#!/usr/bin/env python3
"""Mini front-end libretro (ctypes) para rodar a ROM sem janela.

Uso como módulo:
    e = Emu(core_path, rom_path)
    e.rodar(60)                 # quadros
    e.apertar('A', segura=4, depois=30)
    e.tela()                    # lista de pixels RGB (240x160)
    e.salvar_png('x.png')

BIOS de verdade (opcional): com a variável de ambiente GBA_BIOS apontando para um gba_bios.bin
(ou o argumento bios=), o núcleo roda a BIOS do GBA em vez da BIOS HLE dele (as SWI passam a
executar o código da BIOS). GBA_BIOS_PULAR=0 mostra a abertura da BIOS no boot (padrão: pula,
como sem BIOS). Sem GBA_BIOS nada muda.
"""
import ctypes as C
import os

BOTOES = {'B': 0, 'Y': 1, 'SELECT': 2, 'START': 3, 'UP': 4, 'DOWN': 5, 'LEFT': 6,
          'RIGHT': 7, 'A': 8, 'X': 9, 'L': 10, 'R': 11}

ENV_CB = C.CFUNCTYPE(C.c_bool, C.c_uint, C.c_void_p)
VIDEO_CB = C.CFUNCTYPE(None, C.c_void_p, C.c_uint, C.c_uint, C.c_size_t)
AUDIO_CB = C.CFUNCTYPE(None, C.c_int16, C.c_int16)
AUDIOB_CB = C.CFUNCTYPE(C.c_size_t, C.c_void_p, C.c_size_t)
POLL_CB = C.CFUNCTYPE(None)
STATE_CB = C.CFUNCTYPE(C.c_int16, C.c_uint, C.c_uint, C.c_uint, C.c_uint)


class GameInfo(C.Structure):
    _fields_ = [('path', C.c_char_p), ('data', C.c_void_p), ('size', C.c_size_t), ('meta', C.c_char_p)]


class MemDesc(C.Structure):
    _fields_ = [('flags', C.c_uint64), ('ptr', C.c_void_p), ('offset', C.c_size_t),
                ('start', C.c_size_t), ('select', C.c_size_t), ('disconnect', C.c_size_t),
                ('len', C.c_size_t), ('addrspace', C.c_char_p)]


class MemMap(C.Structure):
    _fields_ = [('descriptors', C.POINTER(MemDesc)), ('num', C.c_uint)]


class Var(C.Structure):
    _fields_ = [('key', C.c_char_p), ('value', C.c_char_p)]


class Emu:
    def __init__(self, core, rom, pasta_sistema=None, bios=None):
        self.lib = C.CDLL(core)
        self.apertados = set()
        self.quadro = None
        self.fmt = 0          # 0=0RGB1555, 1=XRGB8888, 2=RGB565
        self._dir = C.create_string_buffer((pasta_sistema or os.path.dirname(rom)).encode())
        self._dir_sistema = self._dir
        self._vars = {}
        bios = bios if bios is not None else os.environ.get('GBA_BIOS')
        self.bios = None
        if bios:
            # pasta de sistema só com o gba_bios.bin (os saves continuam na pasta de antes)
            import tempfile
            self.bios = os.path.abspath(os.path.expanduser(bios))
            if not os.path.isfile(self.bios):
                raise FileNotFoundError('GBA_BIOS: %s' % self.bios)
            d = tempfile.mkdtemp(prefix='emu_bios_')
            os.symlink(self.bios, os.path.join(d, 'gba_bios.bin'))
            self._dir_sistema = C.create_string_buffer(d.encode())
            pular = os.environ.get('GBA_BIOS_PULAR', '1') not in ('0', 'OFF', 'off')
            self._vars = {b'mgba_use_bios': C.create_string_buffer(b'ON'),
                          b'mgba_skip_bios': C.create_string_buffer(b'ON' if pular else b'OFF')}

        self.regioes = []     # (inicio, tamanho, ponteiro) da memória do GBA

        def env(cmd, data):
            if cmd & 0xFFFF == 36:          # SET_MEMORY_MAPS (flag experimental)
                mm = C.cast(data, C.POINTER(MemMap))[0]
                for k in range(mm.num):
                    d = mm.descriptors[k]
                    if d.ptr and d.len:
                        self.regioes.append((d.start, d.len, d.ptr + d.offset))
                return True
            if cmd == 10:                    # SET_PIXEL_FORMAT
                self.fmt = C.cast(data, C.POINTER(C.c_int))[0]
                return True
            if cmd in (9, 31):               # GET_SYSTEM_DIRECTORY / GET_SAVE_DIRECTORY
                d = self._dir_sistema if cmd == 9 else self._dir
                C.cast(data, C.POINTER(C.c_void_p))[0] = C.addressof(d)
                return True
            if cmd == 15:                    # GET_VARIABLE
                v = C.cast(data, C.POINTER(Var))[0]
                if v.key in self._vars:
                    C.cast(data, C.POINTER(C.c_void_p))[1] = C.addressof(self._vars[v.key])
                    return True
                return False
            if cmd == 27:                    # GET_LOG_INTERFACE
                return False
            return False

        def video(data, w, h, pitch):
            if data:
                self.quadro = (C.string_at(data, pitch * h), w, h, pitch)

        def state(port, dev, idx, bid):
            return 1 if port == 0 and dev == 1 and bid in self.apertados else 0

        self._cbs = [ENV_CB(env), VIDEO_CB(video), AUDIO_CB(lambda l, r: None),
                     AUDIOB_CB(lambda d, n: n), POLL_CB(lambda: None), STATE_CB(state)]
        L = self.lib
        L.retro_set_environment(self._cbs[0])
        L.retro_init()
        L.retro_set_video_refresh(self._cbs[1])
        L.retro_set_audio_sample(self._cbs[2])
        L.retro_set_audio_sample_batch(self._cbs[3])
        L.retro_set_input_poll(self._cbs[4])
        L.retro_set_input_state(self._cbs[5])
        self._rom = open(rom, 'rb').read()
        self._buf = C.create_string_buffer(self._rom, len(self._rom))
        gi = GameInfo(rom.encode(), C.cast(self._buf, C.c_void_p), len(self._rom), None)
        L.retro_load_game.restype = C.c_bool
        if not L.retro_load_game(C.byref(gi)):
            raise RuntimeError('core não carregou a ROM')
        L.retro_get_memory_data.restype = C.c_void_p
        L.retro_get_memory_size.restype = C.c_size_t

    def fechar(self):
        self.lib.retro_unload_game()
        self.lib.retro_deinit()

    def rodar(self, n=1):
        for _ in range(n):
            self.lib.retro_run()

    def apertar(self, botao, segura=4, depois=20):
        self.apertados = {BOTOES[botao]}
        self.rodar(segura)
        self.apertados = set()
        self.rodar(depois)

    def sram(self):
        p = self.lib.retro_get_memory_data(0)
        n = self.lib.retro_get_memory_size(0)
        return C.string_at(p, n) if p and n else b''

    def carregar_sram(self, dados):
        p = self.lib.retro_get_memory_data(0)
        n = self.lib.retro_get_memory_size(0)
        if p and n:
            C.memmove(p, dados, min(n, len(dados)))

    def salvar_estado(self):
        L = self.lib
        L.retro_serialize_size.restype = C.c_size_t
        n = L.retro_serialize_size()
        buf = C.create_string_buffer(n)
        L.retro_serialize.restype = C.c_bool
        if not L.retro_serialize(buf, C.c_size_t(n)):
            raise RuntimeError('serialize falhou')
        return buf.raw

    def carregar_estado(self, dados):
        L = self.lib
        L.retro_unserialize.restype = C.c_bool
        buf = C.create_string_buffer(dados, len(dados))
        if not L.retro_unserialize(buf, C.c_size_t(len(dados))):
            raise RuntimeError('unserialize falhou')

    def ler(self, end, n):
        """Lê n bytes da memória do GBA (IWRAM/EWRAM/VRAM...) no endereço end."""
        for ini, tam, p in self.regioes:
            if ini <= end and end + n <= ini + tam:
                return C.string_at(p + (end - ini), n)
        raise KeyError('endereço fora do mapa: %x' % end)

    def ler32(self, end):
        return int.from_bytes(self.ler(end, 4), 'little')

    def escrever(self, end, dados):
        for ini, tam, p in self.regioes:
            if ini <= end and end + len(dados) <= ini + tam:
                C.memmove(p + (end - ini), dados, len(dados))
                return
        raise KeyError('endereço fora do mapa: %x' % end)

    def tela(self):
        raw, w, h, pitch = self.quadro
        px = []
        for y in range(h):
            for x in range(w):
                if self.fmt == 1:
                    o = y * pitch + x * 4
                    b, g, r = raw[o], raw[o + 1], raw[o + 2]
                else:
                    o = y * pitch + x * 2
                    v = raw[o] | raw[o + 1] << 8
                    if self.fmt == 2:
                        r, g, b = (v >> 11) * 255 // 31, (v >> 5 & 63) * 255 // 63, (v & 31) * 255 // 31
                    else:
                        r, g, b = (v >> 10 & 31) * 255 // 31, (v >> 5 & 31) * 255 // 31, (v & 31) * 255 // 31
                px.append((r, g, b))
        return px, w, h

    def fracao_branca(self):
        px, w, h = self.tela()
        return sum(1 for p in px if min(p) > 225) / len(px)

    def salvar_png(self, caminho):
        from PIL import Image
        px, w, h = self.tela()
        im = Image.new('RGB', (w, h))
        im.putdata(px)
        im.save(caminho)
