#!/usr/bin/env python3
"""Ouve o som de uma referência: voz, música e efeitos, com tempo.

    python3 ouvir_referencia.py VIDEO --saida OUVIDO.json [--notas OUVIDO.md]
        [--observacoes OBS.json --referencia ref-1] [--transcricao TRANSCRICAO.json]

O que sai, tudo com o tempo de cada coisa:

- **separação**: a voz e o resto (música + efeitos) em faixas próprias, pelo
  audio-separator (modelos BS/Mel-RoFormer) ou pelo Demucs. Sem nenhum dos
  dois, a voz é estimada pela transcrição ou pela energia, e a música é medida
  nas pausas da fala.
- **loudness de cada faixa** (LUFS) e quantos dB a música fica abaixo da voz.
- **batida**: BPM e o tempo de cada batida pelo beat_this (MIT); sem ele, pelo
  librosa (ISC); sem os dois, pela autocorrelação do fluxo espectral.
- **drop**: o maior salto de energia grave da música (onde ela "cai").
- **efeitos**: cada ataque fora da batida da música, com um palpite do tipo
  (whoosh, impacto, riser, pop ou clique, sino) pelo formato do som. Com o
  `panns_inference` instalado, o palpite usa as 527 classes do AudioSet (as
  mesmas do EfficientAT); com o `laion_clap`, a comparação com texto.

As medidas são `medido`; o tipo de cada efeito e o papel de cada faixa são
`inferido`, com a evidência. O áudio separado é só para estudo: nunca vai para
um vídeo. Com `--observacoes`, a saída já vem no formato do manual de estilo,
pronta para o `enriquecer_manual_estilo.py`.
"""
import argparse
import importlib.util
import json
import math
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

SR = 44100
PASSO = 512                    # ~11,6 ms por quadro de análise
N_FFT = 2048
VERSAO = 1


class OuvidoErro(ValueError):
    pass


def _pip():
    return "py -m pip" if sys.platform.startswith("win") else "pip3"


def _tem_modulo(nome):
    try:
        return importlib.util.find_spec(nome) is not None
    except (ImportError, ValueError):
        return False


def _aviso(texto, avisos):
    avisos.append(texto)
    print("  · aviso: " + texto, file=sys.stderr, flush=True)


# ---------- áudio ------------------------------------------------------------

def ler(arquivo, sr=SR, canais=1):
    try:
        out = subprocess.run(["ffmpeg", "-v", "error", "-i", str(arquivo), "-vn", "-ac", str(canais),
                              "-ar", str(sr), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    except FileNotFoundError as exc:
        raise OuvidoErro("FFmpeg precisa estar instalado") from exc
    except subprocess.CalledProcessError as exc:
        raise OuvidoErro("Não foi possível ler o áudio da referência") from exc
    x = np.frombuffer(out, np.float32)
    return x.reshape(-1, canais).copy() if canais > 1 else x.copy()


def gravar(arquivo, x, sr=SR):
    x = np.asarray(x, np.float32)
    canais = 1 if x.ndim == 1 else x.shape[1]
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(sr), "-ac", str(canais),
                    "-i", "-", "-c:a", "pcm_s16le", str(arquivo)],
                   input=np.ascontiguousarray(x).tobytes(), check=True)


def lufs(x, sr=SR):
    x = np.asarray(x, np.float32)
    if not len(x) or not np.any(x):
        return None
    canais = 1 if x.ndim == 1 else x.shape[1]
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-f", "f32le", "-ar", str(sr), "-ac", str(canais),
                        "-i", "-", "-af", "ebur128", "-f", "null", "-"],
                       input=np.ascontiguousarray(x).tobytes(), capture_output=True)
    for linha in r.stderr.decode("utf-8", "replace").splitlines():
        if linha.strip().startswith("I:"):
            v = float(linha.split()[1])
            return round(v, 1) if math.isfinite(v) and v > -70 else None
    return None


def mono(x):
    x = np.asarray(x, np.float32)
    return x if x.ndim == 1 else x.mean(axis=1)


def espectrograma(x, n_fft=N_FFT, passo=PASSO):
    x = mono(x).astype(np.float64)
    if len(x) < n_fft:
        x = np.pad(x, (0, n_fft - len(x)))
    jan = np.hanning(n_fft)
    quadros = 1 + (len(x) - n_fft) // passo
    idx = np.arange(n_fft)[None, :] + passo * np.arange(quadros)[:, None]
    return np.abs(np.fft.rfft(x[idx] * jan, axis=1))


def _db(v):
    return 20 * np.log10(np.maximum(np.asarray(v, np.float64), 1e-9))


# ---------- separação ------------------------------------------------------

def separar(arquivo, pasta, avisos):
    """(voz, resto, motor) em mono SR, ou (None, None, None)."""
    if shutil.which("audio-separator"):
        r = subprocess.run(["audio-separator", str(arquivo), "--output_format", "WAV",
                            "--output_dir", str(pasta)], capture_output=True, text=True)
        wavs = list(Path(pasta).glob("*.wav"))
        voz = [p for p in wavs if "vocals" in p.name.lower()]
        resto = [p for p in wavs if "instrumental" in p.name.lower()]
        if r.returncode == 0 and voz and resto:
            return ler(voz[0]), ler(resto[0]), "audio-separator"
    if _tem_modulo("demucs"):
        r = subprocess.run([sys.executable, "-m", "demucs", "--two-stems=vocals", "-o", str(pasta), str(arquivo)],
                           capture_output=True, text=True)
        voz, resto = sorted(Path(pasta).rglob("vocals.wav")), sorted(Path(pasta).rglob("no_vocals.wav"))
        if r.returncode == 0 and voz and resto:
            return ler(voz[0]), ler(resto[0]), "demucs"
    _aviso(f"sem separar a voz da trilha: {_pip()} install \"audio-separator[cpu]\" ou {_pip()} install demucs",
           avisos)
    return None, None, None


def trechos_de_fala(x, transcricao=None, sr=SR):
    """os trechos com fala: da transcrição (palavras com tempo) ou da energia."""
    if transcricao:
        dados = json.loads(Path(transcricao).read_text(encoding="utf-8"))
        pal = []

        def coletar(no):
            if isinstance(no, dict):
                a = no.get("start", no.get("inicio_segundos"))
                b = no.get("end", no.get("fim_segundos"))
                tem_palavras = any(isinstance(no.get(k), list) and no.get(k) for k in ("words", "palavras"))
                if not tem_palavras and isinstance(a, (int, float)) and isinstance(b, (int, float)) and \
                        any(k in no for k in ("word", "texto", "text")):
                    pal.append((float(a), float(b)))
                    return
                for v in no.values():
                    coletar(v)
            elif isinstance(no, list):
                for v in no:
                    coletar(v)

        coletar(dados)
        return _juntar(pal, 0.3)
    e = _db(_rms_quadros(x))
    if not len(e):
        return []
    piso, alto = np.percentile(e, 10), np.percentile(e, 95)
    ativo = e > max(piso + 12, alto - 25)
    return _juntar(_corridas(ativo, PASSO / sr), 0.3)


def _rms_quadros(x, passo=PASSO, n=N_FFT):
    x = mono(x).astype(np.float64)
    if len(x) < n:
        return np.array([math.sqrt(float(np.mean(x ** 2))) if len(x) else 0.0])
    quad = np.concatenate([[0.0], np.cumsum(x ** 2)])
    ini = np.arange(0, len(x) - n + 1, passo)
    return np.sqrt((quad[ini + n] - quad[ini]) / n)


def _corridas(ativo, passo_s):
    out, ini = [], None
    for i, v in enumerate(np.append(ativo, False)):
        if v and ini is None:
            ini = i
        elif not v and ini is not None:
            out.append((ini * passo_s, i * passo_s))
            ini = None
    return out


def _juntar(trechos, folga):
    out = []
    for a, b in sorted(trechos):
        if out and a - out[-1][1] < folga:
            out[-1][1] = max(out[-1][1], b)
        else:
            out.append([a, b])
    return [(round(a, 2), round(b, 2)) for a, b in out]


def _mascara(trechos, n, sr=SR):
    m = np.zeros(n, bool)
    for a, b in trechos:
        m[int(a * sr):int(b * sr)] = True
    return m


# ---------- batida e drop --------------------------------------------------

def fluxo_espectral(S):
    d = np.diff(np.log1p(S), axis=0)
    f = np.maximum(d, 0).sum(axis=1)
    return np.concatenate([[0.0], f])


def batida_numpy(x, sr=SR):
    """BPM pela autocorrelacao do trem de ataques (60-180 BPM) e a fase pela
    soma em pente. Cada ataque vale o mesmo: um whoosh longo e alto conta
    uma vez, a batida que se repete conta em cada tempo. Devolve (bpm, batidas)."""
    picos, _ = ataques(x, sr, sensibilidade=3.0, distancia_s=0.1)
    fps = sr / PASSO
    n = len(espectrograma(x))
    if len(picos) < 4 or n < 50:
        return None, []
    trem = np.zeros(n)
    trem[picos] = 1.0
    trem = np.convolve(trem, [0.25, 0.5, 1.0, 0.5, 0.25], mode="same")
    ac = np.correlate(trem, trem, "full")[n - 1:]
    lags = np.arange(len(ac))
    validos = (lags >= fps * 60 / 180) & (lags <= fps * 60 / 60)
    if not validos.any():
        return None, []
    # preferencia por andamentos perto de 120 BPM (log-normal, uma oitava de
    # desvio), como o estimador do librosa: evita escolher o dobro ou a metade
    bpms = 60 * fps / np.maximum(lags[validos], 1)
    cand = ac[validos] * np.exp(-0.5 * np.log2(bpms / 120.0) ** 2)
    lag = int(lags[validos][np.argmax(cand)])
    # o lag inteiro mais o vizinho mais forte: o BPM sai com fracao
    viz = [l for l in (lag - 1, lag + 1) if 0 < l < len(ac)]
    l2 = max(viz, key=lambda l: ac[l]) if viz else lag
    lag_f = (lag * ac[lag] + l2 * ac[l2]) / max(ac[lag] + ac[l2], 1e-9)
    bpm = 60 * fps / lag_f
    fases = [trem[o::lag].sum() for o in range(lag)]
    o = int(np.argmax(fases))
    passo_s = 60 / bpm
    # cada tempo nasce do anterior mais um periodo e encosta no ataque mais
    # perto (ate 70 ms): a grade reta escorrega ao longo da musica, a batida
    # tocada nao
    tempos_ataque = np.array(picos) / fps
    batidas, t, fim = [], o / fps, n / fps
    while t <= fim:
        k = int(np.argmin(np.abs(tempos_ataque - t)))
        if abs(tempos_ataque[k] - t) <= 0.07:
            t = float(tempos_ataque[k])
        batidas.append(round(t, 3))
        t += passo_s
    return round(bpm, 1), batidas


def batida(arquivo_musica, x, sr=SR, avisos=None):
    """(bpm, batidas, tempos_fortes, motor)."""
    avisos = avisos if avisos is not None else []
    if _tem_modulo("beat_this"):
        try:
            from beat_this.inference import File2Beats
            f2b = File2Beats(checkpoint_path="final0", device="cpu", dbn=False)
            beats, downbeats = f2b(str(arquivo_musica))
            beats = [round(float(b), 3) for b in beats]
            bpm = round(60 / float(np.median(np.diff(beats))), 1) if len(beats) > 2 else None
            return bpm, beats, [round(float(b), 3) for b in downbeats], "beat_this"
        except Exception as erro:  # modelo não baixou, sem rede
            _aviso(f"beat_this falhou ({str(erro)[:80]}); usando o plano B", avisos)
    if _tem_modulo("librosa"):
        try:
            import librosa
            tempo, quadros = librosa.beat.beat_track(y=mono(x), sr=sr, hop_length=PASSO)
            beats = [round(float(t), 3) for t in librosa.frames_to_time(quadros, sr=sr, hop_length=PASSO)]
            bpm = float(np.atleast_1d(tempo)[0])
            return round(bpm, 1), beats, beats[::4], "librosa"
        except Exception as erro:
            _aviso(f"librosa falhou ({str(erro)[:80]}); usando o plano B", avisos)
    _aviso(f"batida pela autocorrelação; para a grade de compassos de verdade: {_pip()} install beat_this", avisos)
    bpm, beats = batida_numpy(x, sr)
    return bpm, beats, beats[::4], "autocorrelacao"


def drop(x, sr=SR, janela_s=0.5):
    """o maior salto de energia grave (até 150 Hz) entre duas janelas
    vizinhas de `janela_s`. Devolve (tempo, salto em dB) ou (None, None)."""
    S = espectrograma(x)
    freqs = np.fft.rfftfreq(N_FFT, 1 / sr)
    grave = (S[:, freqs <= 150] ** 2).sum(axis=1)
    n = max(1, int(janela_s * sr / PASSO))
    if len(grave) < 3 * n:
        return None, None
    media = np.convolve(grave, np.ones(n) / n, mode="valid")
    piso = max(float(media.max()) * 1e-6, 1e-12)     # 60 dB abaixo do maximo
    media = np.maximum(media, piso)
    salto = _db(np.sqrt(media[n:])) - _db(np.sqrt(media[:-n]))
    i = int(np.argmax(salto))
    if salto[i] < 6:
        return None, round(float(salto[i]), 1)
    return round((i + n) * PASSO / sr, 2), round(float(salto[i]), 1)


# ---------- efeitos --------------------------------------------------------

def ataques(x, sr=SR, sensibilidade=6.0, distancia_s=0.15):
    """os ataques fortes: picos do fluxo espectral acima de mediana +
    `sensibilidade` x desvio absoluto, a pelo menos `distancia_s` um do outro."""
    S = espectrograma(x)
    f = fluxo_espectral(S)
    if len(f) < 5:
        return [], S
    med = np.median(f)
    mad = np.median(np.abs(f - med)) + 1e-9
    limiar = med + sensibilidade * mad
    dist = max(1, int(distancia_s * sr / PASSO))
    picos = []
    for i in range(1, len(f) - 1):
        if f[i] > limiar and f[i] >= f[i - 1] and f[i] >= f[i + 1]:
            if picos and i - picos[-1] < dist:
                if f[i] > f[picos[-1]]:
                    picos[-1] = i
                continue
            picos.append(i)
    return picos, S


def classificar(x, i, S, sr=SR):
    """palpite do tipo do efeito pelo formato do que ELE soma ao fundo: o
    espectro do evento menos o dos 200 ms antes (a musica que ja tocava),
    a duracao ate voltar perto do fundo, o centro do espectro, o peso do
    grave, a planura e a subida antes do pico."""
    P = _rms_quadros(x) ** 2
    freqs = np.fft.rfftfreq(N_FFT, 1 / sr)
    fps = sr / PASSO
    ult = len(P) - 1
    antes = max(0, i - int(0.3 * fps))
    fundo = float(np.median(P[antes:max(antes + 1, i - 1)])) if i > antes else 0.0
    # o que o evento SOMA ao fundo, em dB: a musica que ja tocava nao estica o efeito
    e = _db(np.sqrt(np.maximum(P - fundo, 1e-18)))
    pico = int(i + np.argmax(e[i:i + int(0.1 * fps) + 1])) if i < len(e) else ult
    pico = min(pico, ult)
    nivel = e[pico]
    piso = nivel - 20
    fim = pico
    while fim < ult and e[fim] > piso and fim - pico < 3 * fps:
        fim += 1
    ini = pico
    while ini > 0 and e[ini - 1] < e[ini] and e[ini - 1] > piso and pico - ini < 4 * fps:
        ini -= 1
    subida = (pico - ini) / fps
    duracao = (fim - pico) / fps
    base = np.median(S[antes:max(antes + 1, i - 1)] ** 2, axis=0) if i > antes else 0.0
    q = (S[pico:max(pico + 1, min(fim, len(S)))] ** 2).mean(axis=0)
    pot = np.maximum(q - base, 0) + 1e-12
    centro = float((freqs * pot).sum() / pot.sum())
    grave = float(pot[freqs <= 150].sum() / pot.sum())
    banda = (freqs >= 200) & (freqs <= 10000)
    planura = float(np.exp(np.mean(np.log(pot[banda]))) / np.mean(pot[banda]))
    if subida >= 1.0:
        tipo = "riser"
    elif grave > 0.35 and duracao >= 0.25:
        tipo = "impacto"
    elif duracao < 0.12 and centro > 1500:
        tipo = "pop ou clique"
    elif planura < 0.05 and duracao >= 0.3 and centro > 800:
        tipo = "sino"
    elif planura >= 0.12 and 0.15 <= duracao + subida <= 1.5:
        tipo = "whoosh"
    else:
        tipo = "efeito"
    return {"tipo": tipo, "inicio_s": round(ini / fps, 3), "pico_s": round(pico / fps, 3),
            "duracao_s": round(duracao + subida, 3), "centro_hz": round(centro),
            "grave": round(grave, 2), "planura": round(planura, 3)}


ROTULOS_AUDIOSET = {"whoosh": ("Whoosh, swoosh, swish",), "impacto": ("Thump, thud", "Boom", "Bang", "Slam"),
                    "pop ou clique": ("Pop", "Click", "Tick", "Clicking"), "sino": ("Bell", "Ding", "Chime"),
                    "caixa registradora": ("Cash register",), "obturador": ("Camera",),
                    "digitação": ("Typing", "Computer keyboard"), "notificação": ("Beep, bleep",),
                    "risada": ("Laughter",), "aplauso": ("Applause",)}


def rotular_audioset(efeitos, resto, sr=SR, avisos=None):
    """refina o tipo com as classes do AudioSet (panns_inference), se instalado."""
    if not efeitos or not _tem_modulo("panns_inference"):
        return "formato"
    try:
        from panns_inference import SoundEventDetection, labels
        x32 = np.interp(np.linspace(0, len(resto) - 1, int(len(resto) * 32000 / sr)),
                        np.arange(len(resto)), mono(resto)).astype(np.float32)
        quadros = SoundEventDetection(checkpoint_path=None, device="cpu").inference(x32[None, :])[0]
    except Exception as erro:
        if avisos is not None:
            _aviso(f"AudioSet falhou ({str(erro)[:80]}); tipo pelo formato do som", avisos)
        return "formato"
    nome_idx = {n: k for k, n in enumerate(labels)}
    for ef in efeitos:
        a = int(ef["inicio_s"] * 100)
        b = max(a + 1, int((ef["inicio_s"] + max(ef["duracao_s"], 0.1)) * 100))
        janela = quadros[a:b].max(axis=0) if a < len(quadros) else None
        if janela is None:
            continue
        melhor, nota = None, 0.0
        for tipo, nomes in ROTULOS_AUDIOSET.items():
            for n in nomes:
                if n in nome_idx and float(janela[nome_idx[n]]) > nota:
                    melhor, nota = tipo, float(janela[nome_idx[n]])
        if melhor and nota >= 0.2:
            ef["tipo"], ef["confianca"] = melhor, round(min(0.9, 0.4 + nota / 2), 2)
            ef["rotulo_por"] = "audioset"
    return "audioset (panns_inference)"


TEXTOS_CLAP = {"whoosh": "a fast whoosh swoosh transition sound effect",
               "impacto": "a deep cinematic impact boom hit",
               "riser": "a rising tension riser building up",
               "pop ou clique": "a short pop or click sound",
               "sino": "a bell ding notification chime",
               "caixa registradora": "a cash register cha-ching",
               "obturador": "a camera shutter click"}


def rotular_clap(efeitos, resto, sr=SR, avisos=None):
    """refina o tipo comparando cada efeito com frases (laion_clap), se instalado."""
    if not efeitos or not _tem_modulo("laion_clap"):
        return None
    try:
        import laion_clap
        modelo = laion_clap.CLAP_Module(enable_fusion=False)
        modelo.load_ckpt()
        x48 = np.interp(np.linspace(0, len(resto) - 1, int(len(resto) * 48000 / sr)),
                        np.arange(len(resto)), mono(resto)).astype(np.float32)
        # todo trecho com o mesmo tamanho (o mais longo, entre 1 e 10 s, a janela
        # do CLAP): com tamanhos diferentes o np.stack falhava no primeiro riser
        n = min(10 * 48000, max(48000, max(int(ef["duracao_s"] * 48000) for ef in efeitos)))
        trechos = []
        for ef in efeitos:
            a = int(ef["inicio_s"] * 48000)
            pedaco = x48[a:a + min(n, max(48000, int(ef["duracao_s"] * 48000)))]
            trechos.append(np.pad(pedaco, (0, n - len(pedaco))))
        emb_a = modelo.get_audio_embedding_from_data(x=np.stack(trechos), use_tensor=False)
        tipos = list(TEXTOS_CLAP)
        emb_t = modelo.get_text_embedding([TEXTOS_CLAP[t] for t in tipos])
    except Exception as erro:
        if avisos is not None:
            _aviso(f"CLAP falhou ({str(erro)[:80]}); tipo pelo formato do som", avisos)
        return None
    emb_a = emb_a / np.linalg.norm(emb_a, axis=1, keepdims=True)
    emb_t = emb_t / np.linalg.norm(emb_t, axis=1, keepdims=True)
    sim = emb_a @ emb_t.T
    for ef, linha in zip(efeitos, sim):
        k = int(np.argmax(linha))
        if ef.get("rotulo_por") == "audioset":
            continue
        ef["tipo"], ef["confianca"], ef["rotulo_por"] = tipos[k], round(float(min(0.85, 0.45 + linha[k] / 2)), 2), "clap"
    return "clap (laion_clap)"


def efeitos(resto, batidas=(), fala=None, sr=SR, avisos=None):
    """os efeitos sonoros: ataques fortes que não caem na batida da música
    (+-50 ms) e, com a fala confiável (transcrição), fora dela."""
    picos, S = ataques(resto, sr)
    fps = sr / PASSO
    bat = np.array(batidas) if len(batidas) else None
    out = []
    for i in picos:
        t = i / fps
        if bat is not None and np.min(np.abs(bat - t)) < 0.05:
            continue
        if fala and any(a <= t <= b for a, b in fala):
            continue
        # o ataque que cai na cauda do efeito anterior (ate 0,4 s depois) e
        # parte dele, nao um efeito novo
        if out and t < out[-1]["inicio_s"] + max(out[-1]["duracao_s"], 0.1) + 0.4 \
                and out[-1]["tipo"] in ("impacto", "riser"):
            continue
        ef = classificar(resto, i, S, sr)
        ef["confianca"] = 0.5 if ef["tipo"] != "efeito" else 0.3
        ef["rotulo_por"] = "formato"
        out.append(ef)
    return out


# ---------- o relatório ------------------------------------------------------

def ouvir(fonte, transcricao=None, separar_faixas=True):
    fonte = Path(fonte).expanduser().resolve(strict=True)
    avisos = []
    x = ler(fonte)
    if not len(x) or not np.any(x):
        raise OuvidoErro("A referência não tem áudio")
    dur = round(len(x) / SR, 3)
    with tempfile.TemporaryDirectory() as t:
        voz, resto, motor_sep = separar(fonte, t, avisos) if separar_faixas else (None, None, None)
        if voz is not None:
            n = min(len(x), len(voz), len(resto))
            voz, resto = voz[:n], resto[:n]
            fala = trechos_de_fala(voz, transcricao)
            musica = resto
            arq_musica = Path(t) / "resto.wav"
        else:
            # sem separar: batida, drop e efeitos saem do mix inteiro (a voz tem
            # pouca energia abaixo de 150 Hz e os ataques dentro da fala ficam
            # de fora); a loudness da voz e da musica so com a transcricao,
            # porque a energia sozinha confunde batida forte com fala
            fala = trechos_de_fala(x, transcricao)
            musica = x
            arq_musica = Path(t) / "mix.wav"
            if transcricao:
                mascara = _mascara(fala, len(x))
                voz = np.where(mascara, x, 0).astype(np.float32)
                pausas = np.where(mascara, 0, x).astype(np.float32)
            else:
                voz = pausas = None
                _aviso("sem transcrição nem separação, a voz e a música não são medidas em separado", avisos)
        gravar(arq_musica, musica)
        bpm, batidas, fortes, motor_bat = batida(arq_musica, musica, SR, avisos)
        t_drop, salto = drop(musica)
        # dentro da fala so se exclui quando a fala e confiavel (transcricao)
        efs = efeitos(musica, batidas if bpm else (), fala if (transcricao and not motor_sep) else None,
                      SR, avisos)
        rotulos = rotular_audioset(efs, musica, SR, avisos)
        rotulos = rotular_clap(efs, musica, SR, avisos) or rotulos
        if rotulos == "formato" and efs:
            _aviso(f"tipo dos efeitos pelo formato do som; para reconhecer com as classes do AudioSet: "
                   f"{_pip()} install panns_inference", avisos)
    if motor_sep:
        l_voz, l_mus = lufs(voz), lufs(musica)
    else:
        l_voz = lufs(voz) if voz is not None else None
        l_mus = lufs(pausas) if voz is not None else None
    l_mix = lufs(x)
    abaixo = round(l_voz - l_mus, 1) if l_voz is not None and l_mus is not None else None
    return {
        "versao": VERSAO, "fonte": str(fonte), "duracao_segundos": dur,
        "separacao": motor_sep or ("nenhuma (música medida nas pausas da fala)" if transcricao
                                   else "nenhuma"),
        "loudness": {"mix_lufs": l_mix, "voz_lufs": l_voz, "musica_lufs": l_mus, "musica_abaixo_da_voz_db": abaixo},
        "fala": [list(p) for p in fala],
        "batida": {"bpm": bpm, "motor": motor_bat, "batidas": batidas[:400], "tempos_fortes": fortes[:120]},
        "drop": {"tempo_s": t_drop, "salto_db": salto},
        "efeitos": efs, "rotulos": rotulos, "avisos": avisos,
    }


def _fmt(t):
    return f"{int(t // 60)}:{t % 60:04.1f}"


def notas(rel):
    """as notas do som em palavras simples, para o manual e para a pessoa."""
    L = rel["loudness"]
    linhas = ["# O som da referência", ""]
    linhas.append(f"- Separação: {rel['separacao']}.")
    if L["musica_abaixo_da_voz_db"] is not None:
        linhas.append(f"- A música fica {L['musica_abaixo_da_voz_db']} dB abaixo da voz "
                      f"(voz {L['voz_lufs']} LUFS, música {L['musica_lufs']} LUFS, mix {L['mix_lufs']} LUFS).")
    b = rel["batida"]
    if b["bpm"]:
        linhas.append(f"- Batida: uns {b['bpm']:.0f} BPM ({b['motor']}).")
    if rel["drop"]["tempo_s"] is not None:
        linhas.append(f"- Drop: aos {_fmt(rel['drop']['tempo_s'])} o grave sobe {rel['drop']['salto_db']} dB.")
    if rel["efeitos"]:
        linhas.append(f"- Efeitos ({len(rel['efeitos'])}, tipo é palpite):")
        for ef in rel["efeitos"][:60]:
            linhas.append(f"  - {_fmt(ef['pico_s'])} {ef['tipo']} ({ef['duracao_s']:.2f} s)")
    else:
        linhas.append("- Nenhum efeito forte fora da batida.")
    for a in rel["avisos"]:
        linhas.append(f"- Aviso: {a}")
    return "\n".join(linhas) + "\n"


def observacoes(rel, referencia_id):
    """as medidas no formato de observação do manual de estilo."""
    dur = rel["duracao_segundos"]
    obs = []

    def ev(a, b, nota):
        return {"referencia_id": referencia_id, "inicio_segundos": round(max(0.0, min(a, dur)), 3),
                "fim_segundos": round(max(0.0, min(b, dur)), 3), "modalidade": "audio", "nota": nota}

    L = rel["loudness"]
    if L["musica_abaixo_da_voz_db"] is not None:
        obs.append({"id": f"ouvido-{referencia_id}-mix", "aspecto": "som", "estado": "medido",
                    "descricao": f"A música fica {L['musica_abaixo_da_voz_db']} dB abaixo da voz.",
                    "valor": L, "evidencias": [ev(0, dur, f"LUFS por faixa; separação: {rel['separacao']}")]})
    b = rel["batida"]
    if b["bpm"]:
        obs.append({"id": f"ouvido-{referencia_id}-bpm", "aspecto": "som",
                    "estado": "medido" if b["motor"] != "autocorrelacao" else "inferido",
                    "descricao": f"A trilha anda a uns {b['bpm']:.0f} BPM.", "valor": b["bpm"],
                    "confianca": 0.8 if b["motor"] != "autocorrelacao" else 0.5,
                    "evidencias": [ev(b["batidas"][0] if b["batidas"] else 0, dur, f"batidas por {b['motor']}")]})
    if rel["drop"]["tempo_s"] is not None:
        t = rel["drop"]["tempo_s"]
        obs.append({"id": f"ouvido-{referencia_id}-drop", "aspecto": "som", "estado": "medido",
                    "descricao": f"A música tem um drop aos {_fmt(t)}: o grave sobe {rel['drop']['salto_db']} dB.",
                    "valor": t, "evidencias": [ev(max(0, t - 0.5), min(dur, t + 0.5), "salto de energia abaixo de 150 Hz")]})
    tipos = {}
    for ef in rel["efeitos"]:
        tipos.setdefault(ef["tipo"], []).append(ef)
    for tipo, lista in sorted(tipos.items()):
        slug = "".join(c if c.isalnum() else "-" for c in tipo.lower()).strip("-")
        obs.append({"id": f"ouvido-{referencia_id}-efeito-{slug}", "aspecto": "som", "estado": "inferido",
                    "descricao": f"Efeito do tipo {tipo}, {len(lista)} vez(es).",
                    "confianca": round(max(e["confianca"] for e in lista), 2),
                    "evidencias": [ev(e["inicio_s"], e["inicio_s"] + max(0.01, e["duracao_s"]),
                                      f"palpite por {e['rotulo_por']}; centro {e['centro_hz']} Hz") for e in lista[:20]]})
    return obs


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("fonte")
    p.add_argument("--saida", required=True, type=Path, help="JSON com tudo o que foi ouvido (arquivo novo)")
    p.add_argument("--notas", type=Path, help="as notas em markdown")
    p.add_argument("--observacoes", type=Path, help="observações no formato do manual de estilo")
    p.add_argument("--referencia", default="ref-1", help="id da referência no manual (padrão ref-1)")
    p.add_argument("--transcricao", help="transcrição com tempo por palavra")
    p.add_argument("--sem-separar", action="store_true", help="não tenta separar voz e trilha")
    a = p.parse_args()
    for destino in (a.saida, a.notas, a.observacoes):
        if destino and destino.exists():
            print(f"erro: {destino} já existe", file=sys.stderr)
            return 2
    try:
        rel = ouvir(a.fonte, a.transcricao, not a.sem_separar)
    except (OuvidoErro, FileNotFoundError) as erro:
        print(f"erro: {erro}", file=sys.stderr)
        return 1
    a.saida.write_text(json.dumps(rel, ensure_ascii=False, indent=2, allow_nan=False), encoding="utf-8")
    if a.notas:
        a.notas.write_text(notas(rel), encoding="utf-8")
    if a.observacoes:
        a.observacoes.write_text(json.dumps(observacoes(rel, a.referencia), ensure_ascii=False, indent=2),
                                 encoding="utf-8")
    print(f"ouvido: {len(rel['efeitos'])} efeito(s), batida {rel['batida']['bpm']} BPM, "
          f"drop {rel['drop']['tempo_s']} s — {a.saida}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
