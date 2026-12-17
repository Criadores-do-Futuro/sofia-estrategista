#!/usr/bin/env python3
"""
fala.py — onde tem fala num audio, e as ferramentas de PCM que a limpeza da
voz (`limpar_voz.py`), o ducking (`ducking.py`) e o ouvido das referencias
dividem.

O mapa da fala vem do Silero VAD quando ele esta instalado (`pip3 install
silero-vad`, licenca MIT, roda em CPU): ele separa fala de respiro e de
musica melhor que qualquer limiar. Sem ele, um detector de energia faz o
mesmo trabalho de forma mais grosseira, e o aviso diz como instalar. A
transcricao com tempo por palavra, quando existe, e a fonte mais exata de
todas: e a fala que de fato foi dita.
"""
import json
import subprocess
from pathlib import Path

import numpy as np

SR = 48000
JANELA_S = 0.02
PASSO_S = 0.01


# ---------- PCM ---------------------------------------------------------

def ler(arquivo, sr=SR, canais=1, af=None, inicio=None, dur=None):
    """o audio do arquivo em float32, decodificado pelo ffmpeg. Mono devolve
    um vetor; estereo, uma matriz (amostras, 2)."""
    cmd = ["ffmpeg", "-v", "error"]
    if inicio is not None:
        cmd += ["-ss", f"{inicio:.3f}"]
    if dur is not None:
        cmd += ["-t", f"{dur:.3f}"]
    cmd += ["-i", str(arquivo), "-vn", "-ac", str(canais), "-ar", str(sr)]
    if af:
        cmd += ["-af", af]
    cmd += ["-f", "f32le", "-"]
    x = np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32)
    return x.reshape(-1, canais).copy() if canais > 1 else x.copy()


def gravar(arquivo, x, sr=SR, codec="pcm_s16le"):
    """grava `x` (vetor mono ou matriz estereo) num WAV pelo ffmpeg."""
    x = np.asarray(x, np.float32)
    canais = 1 if x.ndim == 1 else x.shape[1]
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(sr), "-ac", str(canais),
                    "-i", "-", "-c:a", codec, str(arquivo)],
                   input=np.ascontiguousarray(x).tobytes(), check=True)


def mono(x):
    x = np.asarray(x, np.float32)
    return x if x.ndim == 1 else x.mean(axis=1)


def db(v):
    return 20 * np.log10(np.maximum(np.asarray(v, np.float64), 1e-9))


def energia_db(x, sr=SR, janela_s=JANELA_S, passo_s=PASSO_S):
    """RMS em dBFS por janela curta. Devolve (dB por janela, passo em s)."""
    x = mono(x)
    n, p = max(1, int(janela_s * sr)), max(1, int(passo_s * sr))
    if len(x) < n:
        return np.array([float(db(np.sqrt(np.mean(x ** 2)) if len(x) else 0))]), passo_s
    quad = np.concatenate([[0.0], np.cumsum(x.astype(np.float64) ** 2)])
    ini = np.arange(0, len(x) - n + 1, p)
    rms = np.sqrt((quad[ini + n] - quad[ini]) / n)
    return db(rms), p / sr


def suavizar(v, n):
    """media movel de `n` amostras, mesmo tamanho na saida."""
    if n <= 1:
        return np.asarray(v, np.float64)
    k = np.ones(n) / n
    return np.convolve(np.asarray(v, np.float64), k, mode="same")


# ---------- trechos de fala -------------------------------------------------

def _limpar_trechos(trechos, gap_min_s, dur_min_s):
    out = []
    for a, b in sorted(trechos):
        if out and a - out[-1][1] < gap_min_s:
            out[-1][1] = max(out[-1][1], b)
        else:
            out.append([a, b])
    return [(round(a, 3), round(b, 3)) for a, b in out if b - a >= dur_min_s]


def trechos_por_energia(x, sr=SR, gap_min_s=0.25, dur_min_s=0.12):
    """fala = janelas bem acima do piso da gravacao. O limiar e medido no
    proprio audio: o maior entre piso + 12 dB e o pico da fala - 30 dB."""
    e, passo = energia_db(x, sr)
    if not len(e):
        return []
    piso = float(np.percentile(e, 10))
    alto = float(np.percentile(e, 95))
    if alto - piso < 10:                       # nao ha contraste: tudo ou nada
        return [(0.0, round(len(mono(x)) / sr, 3))] if alto > -50 else []
    limiar = max(piso + 12, alto - 30)
    ativo = e > limiar
    trechos, ini = [], None
    for i, v in enumerate(ativo):
        if v and ini is None:
            ini = i
        elif not v and ini is not None:
            trechos.append((ini * passo, i * passo + JANELA_S))
            ini = None
    if ini is not None:
        trechos.append((ini * passo, len(ativo) * passo + JANELA_S))
    return _limpar_trechos(trechos, gap_min_s, dur_min_s)


def trechos_silero(x, sr=SR):
    """o mapa do Silero VAD em segundos, ou None se ele nao esta instalado."""
    try:
        import torch
        from silero_vad import get_speech_timestamps, load_silero_vad
    except ImportError:
        return None
    x16 = _reamostrar(mono(x), sr, 16000)
    try:
        modelo = load_silero_vad()
        ts = get_speech_timestamps(torch.from_numpy(x16), modelo, sampling_rate=16000,
                                   return_seconds=True)
    except Exception:                  # noqa: BLE001 — modelo que nao carrega volta para a energia
        return None
    return [(round(float(t["start"]), 3), round(float(t["end"]), 3)) for t in ts]


def _reamostrar(x, de, para):
    if de == para or not len(x):
        return np.asarray(x, np.float32)
    n = int(round(len(x) * para / de))
    t = np.linspace(0, len(x) - 1, n)
    return np.interp(t, np.arange(len(x)), x).astype(np.float32)


AVISO_SILERO = ("  · aviso: o mapa da fala saiu pela energia do audio. Para separar fala de "
                "respiro e de musica com mais acerto: {pip} install silero-vad")


def trechos(x, sr=SR, motor="auto", log=print):
    """(trechos, motor usado). `motor`: auto (Silero, senao energia), silero ou energia."""
    if motor in ("auto", "silero"):
        s = trechos_silero(x, sr)
        if s is not None:
            return s, "silero"
        if log:
            log(AVISO_SILERO.format(pip=_pip()))
    return trechos_por_energia(x, sr), "energia"


def trechos_da_transcricao(dados):
    """os trechos de fala de uma transcricao com tempo por palavra. Aceita o
    `falas.json` do bEditor (`words` com `start`/`end`) e a transcricao das
    referencias (`palavras` com `inicio_segundos`/`fim_segundos`)."""
    if isinstance(dados, (str, Path)):
        dados = json.loads(Path(dados).read_text(encoding="utf-8"))
    palavras = []

    def coletar(no):
        if isinstance(no, dict):
            # um segmento com palavras dentro vale pelas palavras, nao pelo todo
            tem_palavras = any(isinstance(no.get(k), list) and no.get(k) for k in ("words", "palavras"))
            if not tem_palavras and (("start" in no and "end" in no)
                                     or ("inicio_segundos" in no and "fim_segundos" in no)):
                if "word" in no or "texto" in no or "text" in no:
                    palavras.append(no)
                    return
            for chave in ("words", "palavras", "segments", "segmentos", "transcricao"):
                if chave in no:
                    coletar(no[chave])
        elif isinstance(no, list):
            for item in no:
                coletar(item)

    coletar(dados)
    out = []
    for p in palavras:
        a = p.get("start", p.get("inicio_segundos"))
        b = p.get("end", p.get("fim_segundos"))
        if isinstance(a, (int, float)) and isinstance(b, (int, float)) and b > a:
            out.append((float(a), float(b)))
    return _limpar_trechos(out, 0.25, 0.05)


def juntar(trechos, antes=0.08, depois=0.05, folga=0.45):
    """alarga cada trecho (`antes`, `depois`) e funde os que ficam a menos de
    `folga` segundos: a musica nao sobe e desce entre duas palavras."""
    largos = sorted((max(0.0, a - antes), b + depois) for a, b in trechos)
    out = []
    for a, b in largos:
        if out and a - out[-1][1] < folga:
            out[-1][1] = max(out[-1][1], b)
        else:
            out.append([a, b])
    return [(round(a, 3), round(b, 3)) for a, b in out]


def _pip():
    try:
        import plataforma
        return plataforma.pip()
    except Exception:
        return "pip3"
