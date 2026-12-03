"""Sintetizador de trilha e efeitos dos desenhos animados da Sofia (Criadores do Futuro).

Só precisa de numpy (já vem no requirements-motion.txt do plugin). Tudo é gerado por
fórmula e com semente fixa: o mesmo roteiro sempre dá o mesmo som.

Uso típico, num som.py do projeto:

    import sys, os
    sys.path.insert(0, os.environ['SOFIA_SOM'])     # pasta deste arquivo
    from sintetizador import *
    m = Mesa(8.0)
    m.acordes([(0, 4, 'D', 'add9'), (4, 4, 'G', 'maj7')], volume=0.3)
    m.musica(1.0, kalimba(nota('F#5')), 0.2)
    m.cama(0, 8, vento, 0.35)
    m.gravar(sys.argv[1])
"""
import wave

import numpy as np

SR = 48000
_rng = np.random.default_rng


# ------------------------------------------------------------------ básicos
def tempo(dur):
    return np.arange(int(dur * SR)) / SR


def nota(n):
    """'A4' -> 440.0; também aceita número MIDI."""
    if isinstance(n, (int, float)):
        return 440.0 * 2 ** ((n - 69) / 12)
    nomes = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
    base, resto = nomes[n[0].upper()], n[1:]
    if resto and resto[0] in '#b':
        base += 1 if resto[0] == '#' else -1
        resto = resto[1:]
    return nota(12 * (int(resto) + 1) + base)


def envelope(n, ataque=0.01, queda=0.3, sustento=0.0, fim=None):
    """Envelope por amostras: sobe em `ataque` s e decai exponencial com meia-vida `queda` s até `sustento`."""
    t = np.arange(n) / SR
    env = np.minimum(1.0, t / max(ataque, 1e-4))
    dec = sustento + (1 - sustento) * 0.5 ** (np.maximum(0, t - ataque) / max(queda, 1e-4))
    env = env * dec
    if fim:
        env *= np.clip((t[-1] - t) / fim, 0, 1)
    return env


def ruido(n, semente=0, cor='branco'):
    x = _rng(semente).standard_normal(n)
    if cor == 'rosa':
        return passa_faixa(x, 20, 18000, inclinacao=-0.5)
    if cor == 'marrom':
        return passa_faixa(x, 20, 18000, inclinacao=-1.0)
    return x


def passa_faixa(x, baixo=20.0, alto=20000.0, inclinacao=0.0, suave=0.15):
    """Filtro no domínio da frequência: corta abaixo de `baixo` e acima de `alto` com bordas suaves
    (em oitavas, `suave`) e aplica uma inclinação em dB/oitava * 6 (−1 ≈ ruído marrom)."""
    n = len(x)
    if n == 0:
        return x
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(n, 1 / SR)
    f[0] = 1.0
    oit = np.log2(f)
    g = 1 / (1 + np.exp(-(oit - np.log2(max(baixo, 1))) / suave)) * (1 / (1 + np.exp((oit - np.log2(alto)) / suave)))
    if inclinacao:
        g *= (f / 1000.0) ** inclinacao
    g[0] = 0
    return np.fft.irfft(X * g, n)


def normal(x, pico=1.0):
    m = np.max(np.abs(x)) or 1.0
    return x / m * pico


def convolver(x, ir):
    n = len(x) + len(ir) - 1
    N = 1 << (n - 1).bit_length()
    return np.fft.irfft(np.fft.rfft(x, N) * np.fft.rfft(ir, N), N)[:n]


def sala(dur=2.2, semente=3, brilho=6000):
    """Resposta de uma sala: ruído com queda exponencial, mais escuro no fim."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    ir = ruido(n, semente) * 0.5 ** (t / (dur / 6))
    ir = 0.6 * passa_faixa(ir, 120, brilho) + 0.4 * passa_faixa(ir, 120, brilho / 3)
    ir[:int(0.012 * SR)] *= np.linspace(0, 1, int(0.012 * SR))
    return normal(ir, 0.35)


# ------------------------------------------------------------------ instrumentos (devolvem arrays mono)
def serra_suave(f, dur, harmonicos=10, desafina=0.0):
    t = tempo(dur)
    out = np.zeros_like(t)
    for k in range(1, harmonicos + 1):
        out += np.sin(2 * np.pi * f * k * (1 + desafina) * t) / k ** 1.3
    return out


def tapete(freqs, dur, ataque=1.4, solta=1.8, brilho=1600, semente=0):
    """Acorde longo e quente: três vozes levemente desafinadas por nota, filtradas."""
    t = tempo(dur)
    out = np.zeros_like(t)
    r = _rng(semente)
    for f in freqs:
        for d in (-0.004, 0.0, 0.0045):
            out += serra_suave(f, dur, 12, d + r.uniform(-0.0008, 0.0008)) * (1 + 0.15 * np.sin(2 * np.pi * r.uniform(0.1, 0.3) * t))
    out = passa_faixa(out, 60, brilho)
    env = np.minimum(1, t / ataque) * np.clip((dur - t) / solta, 0, 1)
    return normal(out * env, 0.5)


def corda(f, dur=1.6, brilho=0.5, semente=1):
    """Corda dedilhada por linha de atraso (síntese de corda clássica), com o brilho do ataque ajustável."""
    n = int(dur * SR)
    p = max(2, int(SR / f))
    buf = _rng(semente).uniform(-1, 1, p)
    buf = passa_faixa(np.tile(buf, 4), 40, 2000 + 8000 * brilho)[:p]
    voltas = n // p + 1
    blocos = np.empty((voltas, p))
    perda = 0.996
    for k in range(voltas):  # uma volta da linha de atraso por vez: o laço é curto mesmo em nota grave
        blocos[k] = buf
        buf = perda * 0.5 * (buf + np.roll(buf, -1))
    out = blocos.reshape(-1)[:n]
    return out * envelope(n, 0.002, dur / 3)


def kalimba(f, dur=1.8):
    t = tempo(dur)
    corpo = np.sin(2 * np.pi * f * t) * envelope(len(t), 0.002, 0.45)
    lingueta = 0.35 * np.sin(2 * np.pi * f * 5.4 * t) * envelope(len(t), 0.001, 0.05)
    batida = 0.2 * passa_faixa(ruido(int(0.02 * SR), 9), 2000, 9000)
    corpo[:len(batida)] += batida * np.linspace(1, 0, len(batida))
    return normal(corpo + lingueta, 0.8)


def sino(f, dur=3.5):
    """Sino pequeno: parciais inarmônicos, cada um com sua queda."""
    t = tempo(dur)
    out = np.zeros_like(t)
    for razao, amp, queda in ((1.0, 1.0, 1.1), (2.76, 0.55, 0.5), (5.40, 0.3, 0.25), (8.93, 0.18, 0.12), (0.5, 0.25, 1.6)):
        out += amp * np.sin(2 * np.pi * f * razao * t) * envelope(len(t), 0.001, queda)
    return normal(out, 0.8)


def brilho(dur=1.6, semente=4):
    """Cintilação: notas agudas aleatórias de sino bem baixinhas, mais um ar agudo."""
    n = int(dur * SR)
    out = np.zeros(n)
    r = _rng(semente)
    for _ in range(14):
        ini = int(r.uniform(0, dur * 0.7) * SR)
        s = sino(r.choice([1760, 1975.5, 2349.3, 2637, 2960]) , 0.8) * r.uniform(0.15, 0.4)
        fim = min(n, ini + len(s))
        out[ini:fim] += s[:fim - ini]
    ar = passa_faixa(ruido(n, semente + 1), 6000, 14000) * np.sin(np.pi * np.arange(n) / n) * 0.15
    return normal(out + ar, 0.6)


# ------------------------------------------------------------------ ambiente e efeitos (função de duração -> array)
def vento(dur, semente=11):
    n = int(dur * SR)
    t = np.arange(n) / SR
    base = passa_faixa(ruido(n, semente), 150, 2200, inclinacao=-0.4)
    rajada = 0.6 + 0.4 * np.sin(2 * np.pi * 0.17 * t + 1.3) * np.sin(2 * np.pi * 0.07 * t)
    assobio = passa_faixa(ruido(n, semente + 1), 900, 1400) * (0.3 + 0.3 * np.sin(2 * np.pi * 0.11 * t))
    return normal(base * rajada + assobio * 0.4, 0.7)


def motor(dur, rotacao=46.0, semente=12):
    n = int(dur * SR)
    t = np.arange(n) / SR
    ronco = np.sin(2 * np.pi * rotacao * t + 0.6 * np.sin(2 * np.pi * 2.9 * t)) + 0.4 * np.sin(2 * np.pi * rotacao * 2 * t)
    return normal(0.7 * ronco + passa_faixa(ruido(n, semente), 25, 180, inclinacao=-0.6) * 1.2, 0.7)


def sopro(dur=0.8, subindo=True, semente=13):
    """Passagem de ar (whoosh) para cortes: faixa de ruído que varre a frequência."""
    n = int(dur * SR)
    k = np.linspace(0, 1, n)
    x = ruido(n, semente)
    graves, agudos = passa_faixa(x, 200, 900), passa_faixa(x, 1500, 6000)
    mix = (1 - k) * graves + k * agudos if subindo else k * graves + (1 - k) * agudos
    return normal(mix * np.sin(np.pi * k) ** 1.5, 0.8)


def tecido(dur=0.5, semente=14):
    """Roupa mexendo: rajadinhas de ruído filtrado."""
    n = int(dur * SR)
    r = _rng(semente)
    out = np.zeros(n)
    for _ in range(int(dur * 18)):
        ini, tam = r.integers(0, max(1, n - 2000)), r.integers(600, 2400)
        out[ini:ini + tam] += np.hanning(tam) * r.uniform(0.3, 1)
    return normal(passa_faixa(ruido(n, semente + 1), 1200, 7000) * out, 0.6)


def respiro(dur=0.6, riso=False, semente=15):
    n = int(dur * SR)
    t = np.arange(n) / SR
    env = np.sin(np.pi * t / dur) ** 2
    if riso:
        env *= 0.55 + 0.45 * np.sign(np.sin(2 * np.pi * 7 * t))
    return normal(passa_faixa(ruido(n, semente), 500, 4000) * env, 0.5)


def gaivota(dur=0.35, semente=16):
    t = tempo(dur)
    f = 2400 - 1300 * (t / dur) ** 0.7
    fase = 2 * np.pi * np.cumsum(f) / SR
    voz = np.sin(fase) + 0.4 * np.sin(2 * fase) + 0.2 * np.sin(3 * fase)
    return normal(voz * np.sin(np.pi * t / dur) ** 0.8 * (0.8 + 0.2 * np.sin(2 * np.pi * 30 * t)), 0.5)


# ------------------------------------------------------------------ acordes
ACORDES = {'maj': (0, 4, 7), 'min': (0, 3, 7), 'maj7': (0, 4, 7, 11), 'min7': (0, 3, 7, 10), 'add9': (0, 4, 7, 14),
           'sus2': (0, 2, 7), 'sus4': (0, 5, 7), '6': (0, 4, 7, 9), '7': (0, 4, 7, 10)}


def acorde(raiz, tipo='maj', oitava=3):
    r = nota(f'{raiz}{oitava}')
    return [r * 2 ** (i / 12) for i in ACORDES[tipo]]


# ------------------------------------------------------------------ a mesa de mixagem
class Mesa:
    """Três barramentos (música, efeitos, ambiente) em estéreo; música e efeitos passam pela sala."""

    def __init__(self, duracao):
        self.d = duracao
        self.n = int(duracao * SR) + SR
        self.bus = {k: np.zeros((2, self.n)) for k in ('musica', 'efeitos', 'ambiente')}

    def _somar(self, bus, ini, x, vol, pan=0.0):
        i = int(max(0, ini) * SR)
        fim = min(self.n, i + len(x))
        if fim <= i:
            return
        e, d = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
        self.bus[bus][0, i:fim] += x[:fim - i] * vol * e * 1.414
        self.bus[bus][1, i:fim] += x[:fim - i] * vol * d * 1.414

    def musica(self, ini, x, vol=0.3, pan=0.0):
        self._somar('musica', ini, x, vol, pan)

    def efeito(self, ini, x, vol=0.5, pan=0.0):
        self._somar('efeitos', ini, x, vol, pan)

    def cama(self, ini, fim, fonte, vol=0.3, entra=0.6, sai=0.8, pan=0.0):
        x = fonte(fim - ini)
        k = np.arange(len(x)) / SR
        x = x * np.clip(k / max(entra, 1e-3), 0, 1) * np.clip((k[-1] - k) / max(sai, 1e-3), 0, 1)
        self._somar('ambiente', ini, x, vol, pan)

    def acordes(self, lista, volume=0.3, oitava=3, brilho=1600):
        """lista: [(início, duração, raiz, tipo), ...]: os acordes se sobrepõem um pouco para não ter buraco."""
        for k, (ini, dur, raiz, tipo) in enumerate(lista):
            self.musica(ini, tapete(acorde(raiz, tipo, oitava), dur + 1.2, brilho=brilho, semente=k), volume)

    def arpejo(self, lista, passo=0.25, volume=0.12, oitava=4, ordem=(0, 1, 2, 3, 2, 1)):
        for ini, dur, raiz, tipo in lista:
            notas = acorde(raiz, tipo, oitava)
            t, i = ini, 0
            while t < ini + dur - 0.05:
                self.musica(t, corda(notas[ordem[i % len(ordem)] % len(notas)], 1.2, semente=i), volume, pan=0.3 * np.sin(i))
                t += passo
                i += 1

    def gravar(self, caminho, sai=1.0):
        ir = sala()
        L = np.zeros((2, self.n))
        for nome, b in self.bus.items():
            molhado = 0.28 if nome == 'musica' else 0.12 if nome == 'efeitos' else 0.0
            for c in range(2):
                seco = b[c]
                L[c] += seco + (convolver(seco, ir)[:self.n] * molhado if molhado else 0)
        L = L[:, :int(self.d * SR)]
        k = np.arange(L.shape[1]) / SR
        L *= np.clip((self.d - k) / max(sai, 1e-3), 0, 1)
        L = np.tanh(L * 1.1) / np.tanh(1.1)
        L = normal(L, 0.89)
        pcm = (L.T * 32767).astype('<i2')
        with wave.open(caminho, 'wb') as w:
            w.setnchannels(2)
            w.setsampwidth(2)
            w.setframerate(SR)
            w.writeframes(pcm.tobytes())
        print(f'som gravado: {caminho} ({self.d:.1f} s)')
