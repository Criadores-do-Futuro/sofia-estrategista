#!/usr/bin/env python3
"""
limpar_voz.py — a voz limpa ANTES da cadeia do acabamento.

    python3 limpar_voz.py take.mp4 --saida voz-limpa.wav [--relatorio limpeza.json]
        [--isolar auto|sim|nao] [--eco auto|sim|nao] [--ruido auto|sim|nao]

A cadeia do `acabamento.py` (EQ, de-esser, compressor, loudness) acerta o
timbre. Ela nao tira musica de fundo, eco de sala nem ruido forte, e o afftdn
dela e leve de proposito. Aqui entra o que vem antes, cada passo so quando a
medida do proprio take pede, e cada um com um plano B barato:

| passo | quando | ferramenta (licenca) | sem ela |
|---|---|---|---|
| isolar a voz | musica, TV ou gente atras | audio-separator com BS/Mel-RoFormer (MIT); Demucs | pula, com aviso |
| tirar eco | sala com reverberacao longa | nara_wpe (MIT) | pula, com aviso |
| tirar ruido | piso de ruido alto | DPDFNet `--attn-limit-db 12` (Apache-2.0); DeepFilterNet 3 | o afftdn da cadeia |
| respiracao | sempre | Silero VAD (MIT) acha os respiros | energia e espectro |
| room tone | sempre que a limpeza deixa buraco | o "ar" do proprio take, em loop | — |
| nota da fala | antes e depois | DNSMOS (speechmos) | relacao sinal/ruido e agudos |

O estalo de boca sai no `adeclick` da cadeia (sempre). A respiracao abaixa
10 dB, nao some: respiro cortado a zero soa editado. A IA de ruido devolve 15%
do sinal original por baixo, para a voz nao ficar de robo, e o atraso que ela
cria e medido e descontado. Se a nota da voz (DNSMOS) cair depois da limpeza,
o resultado da IA e recusado e o take segue so com o que nao piorou.

Nenhum passo muda a duracao: a voz continua amostra a amostra com a imagem.
`BEDITOR_SEM_LIMPEZA=1` faz o `montar.py` pular este script.
"""
import argparse
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fala  # noqa: E402

SR = fala.SR
VERSAO = 1
LIMITE_RUIDO_DB = 12          # o quanto a IA pode tirar: mais que isso come a voz
SECO = 0.15                   # parte do sinal original que volta por baixo da IA
RESPIRO_DB = -10.0            # quanto a respiracao abaixa
EMENDA_MS = 6                 # fade em cada emenda de corte
MODELO_SEPARACAO = os.environ.get("BEDITOR_MODELO_SEPARACAO",
                                  "model_bs_roformer_ep_317_sdr_12.9755.ckpt")

# o que a medida do take decide
PISO_RUIDO_DB = -60.0         # piso acima disso pede a IA de ruido
SNR_MIN_DB = 30.0             # fala menos que isso acima do piso tambem
ECO_RT60_S = 0.5              # reverberacao mais longa que isso pede o nara_wpe
FUNDO_MUSICA_DB = -50.0       # pausa mais alta que isso e tonal = musica atras


def _pip():
    return fala._pip()


def _tem_modulo(nome):
    try:
        return importlib.util.find_spec(nome) is not None
    except (ImportError, ValueError):
        return False


def _cli_deepfilter():
    return shutil.which("deep-filter") or shutil.which("deepFilter")


def disponiveis():
    """o que esta maquina tem para cada passo."""
    return {
        "audio-separator": bool(shutil.which("audio-separator")),
        "demucs": _tem_modulo("demucs"),
        "nara_wpe": _tem_modulo("nara_wpe"),
        "dpdfnet": bool(shutil.which("dpdfnet")),
        "deepfilternet": bool(_cli_deepfilter()),
        "silero_vad": _tem_modulo("silero_vad"),
        "dnsmos": _tem_modulo("speechmos"),
    }


def assinatura():
    """muda quando a limpeza muda (versao ou ferramenta instalada): o
    `montar.py` guarda isto junto da cadeia e refaz a voz se mudou."""
    tem = sorted(k for k, v in disponiveis().items() if v)
    return f"limpeza v{VERSAO}: " + (",".join(tem) or "so ffmpeg")


AVISOS_INSTALAR = {
    "isolar": ("isolar a voz da musica de fundo: {pip} install \"audio-separator[cpu]\" "
               "(BS/Mel-RoFormer; confira a licenca do modelo) ou {pip} install demucs"),
    "eco": "tirar o eco da sala: {pip} install nara_wpe",
    "ruido": ("tirar o ruido com IA: {pip} install dpdfnet (Python 3.11+) ou o binario "
              "deep-filter do DeepFilterNet; por ora, o afftdn leve da cadeia"),
    "nota": "nota da fala antes e depois (DNSMOS): {pip} install speechmos",
}


def _aviso(chave, log):
    if log:
        log("  · aviso: " + AVISOS_INSTALAR[chave].format(pip=_pip()))


# ---------- medidas -----------------------------------------------------

def _espectro(x, sr, n=2048):
    """espectro de potencia medio e a planura (0 tonal, 1 ruido) de `x`."""
    x = np.asarray(x, np.float64)
    if len(x) < n:
        x = np.pad(x, (0, n - len(x)))
    passos = range(0, len(x) - n + 1, n // 2)
    jan = np.hanning(n)
    pot = np.array([np.abs(np.fft.rfft(x[i:i + n] * jan)) ** 2 for i in passos]) + 1e-12
    planura = np.exp(np.mean(np.log(pot), axis=1)) / np.mean(pot, axis=1)
    return pot.mean(axis=0), float(np.median(planura))


def _mascara(trechos, n_quadros, passo):
    m = np.zeros(n_quadros, bool)
    for a, b in trechos:
        m[int(a / passo):int(b / passo) + 1] = True
    return m


def estimar_eco(x, sr, trechos):
    """RT60 aproximado: quanto a energia demora para cair depois que cada
    frase termina, extrapolado para 60 dB."""
    e, passo = fala.energia_db(x, sr)
    if not len(e):
        return 0.0
    piso = float(np.percentile(e, 10))
    tempos = []
    for ini, fim in trechos:
        # o fim da frase e o ultimo quadro ainda perto do pico dela: o mapa da
        # fala por energia estica o trecho ate o fim da cauda do eco
        a, b = int(ini / passo), min(len(e), int(fim / passo) + 1)
        if b - a < 3:
            continue
        pico = float(e[a:b].max())
        perto = np.nonzero(e[a:b] >= pico - 6)[0]
        i0 = a + int(perto[-1])
        if i0 <= 2 or i0 >= len(e) - 5:
            continue
        nivel = float(e[i0])
        queda = min(20.0, nivel - piso - 3)
        if queda < 10:
            continue
        cauda = e[i0:i0 + int(0.8 / passo)]
        abaixo = np.nonzero(cauda <= nivel - queda)[0]
        if len(abaixo):
            tempos.append(abaixo[0] * passo * 60 / queda)
    return round(float(np.median(tempos)), 2) if tempos else 0.0


def diagnosticar(x, sr=SR, trechos=None):
    """o retrato do take e o que ele pede. Tudo medido nele mesmo."""
    x = fala.mono(x)
    if trechos is None:
        trechos = fala.trechos_por_energia(x, sr)
    e, passo = fala.energia_db(x, sr)
    piso = float(np.percentile(e, 10)) if len(e) else -120.0
    fala_db = float(np.percentile(e, 95)) if len(e) else -120.0
    fala_mask = _mascara(trechos, len(e), passo)
    pausa = ~fala_mask
    fundo_db, planura = piso, 1.0
    if pausa.sum() > 20:
        fundo_db = float(np.median(e[pausa]))
        amostras = np.concatenate([x[int(i * passo * sr):int(i * passo * sr) + int(passo * sr)]
                                   for i in np.nonzero(pausa)[0]])
        _, planura = _espectro(amostras, sr)
    tonal = planura < 0.2
    musica_atras = bool(fundo_db > FUNDO_MUSICA_DB and tonal)
    eco = estimar_eco(x, sr, trechos)
    return {
        "piso_db": round(piso, 1),
        "fala_db": round(fala_db, 1),
        "snr_db": round(fala_db - piso, 1),
        "fundo_db": round(fundo_db, 1),
        "fundo": "musica" if musica_atras else ("ruido" if fundo_db > PISO_RUIDO_DB else "silencio"),
        "planura_fundo": round(planura, 3),
        "eco_rt60_s": eco,
        "decide": {
            "isolar": musica_atras,
            "eco": eco > ECO_RT60_S,
            "ruido": piso > PISO_RUIDO_DB or (fala_db - piso) < SNR_MIN_DB,
        },
    }


# ---------- alinhar e misturar ------------------------------------------

def atraso_amostras(ref, proc, sr=SR, max_ms=150):
    """quantas amostras `proc` esta atrasado em relacao a `ref` (correlacao
    na janela de 2 s mais falada)."""
    ref, proc = fala.mono(ref), fala.mono(proc)
    jan, m = min(len(ref), 2 * sr), int(max_ms * sr / 1000)
    if len(ref) < jan + 2 * m or len(proc) < jan + 2 * m:
        return 0
    passos = range(m, len(ref) - jan - m, max(1, sr // 4))
    s0 = max(passos, key=lambda s: float((ref[s:s + jan] ** 2).mean()))
    seg = ref[s0:s0 + jan]
    b = proc[s0 - m:s0 + jan + m]
    cc = np.correlate(b, seg, "valid")
    return int(np.argmax(np.abs(cc))) - m


def encaixar(ref, proc, sr=SR):
    """`proc` com o atraso descontado e o mesmo tamanho de `ref`."""
    d = atraso_amostras(ref, proc, sr)
    proc = fala.mono(proc)
    if d > 0:
        proc = np.concatenate([proc[d:], np.zeros(d, np.float32)])
    elif d < 0:
        proc = np.concatenate([np.zeros(-d, np.float32), proc[:d]])
    n = len(ref)
    if len(proc) < n:
        proc = np.concatenate([proc, np.zeros(n - len(proc), np.float32)])
    return proc[:n].astype(np.float32), d


# ---------- os passos ----------------------------------------------------

def _rodar(cmd, timeout=3600):
    try:
        return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace",
                              timeout=timeout)
    except (OSError, subprocess.TimeoutExpired):
        return None


def isolar(x, sr=SR, log=print):
    """(voz isolada, motor) ou (None, None)."""
    with tempfile.TemporaryDirectory() as t:
        ent = Path(t) / "entrada.wav"
        fala.gravar(ent, x, sr)
        if shutil.which("audio-separator"):
            for modelo in (["-m", MODELO_SEPARACAO], []):
                r = _rodar(["audio-separator", str(ent), *modelo, "--output_format", "WAV",
                            "--output_dir", t, "--single_stem", "Vocals"])
                vozes = sorted(p for p in Path(t).glob("*.wav") if "vocals" in p.name.lower())
                if r is not None and r.returncode == 0 and vozes:
                    return fala.ler(vozes[0], sr), "audio-separator"
        if _tem_modulo("demucs"):
            r = _rodar([sys.executable, "-m", "demucs", "--two-stems=vocals", "-o", t, str(ent)])
            vozes = sorted(Path(t).rglob("vocals.wav"))
            if r is not None and r.returncode == 0 and vozes:
                return fala.ler(vozes[0], sr), "demucs"
    _aviso("isolar", log)
    return None, None


def tirar_eco(x, sr=SR, log=print):
    """(voz sem eco, motor) ou (None, None). nara_wpe: predicao linear, sem rede."""
    try:
        from nara_wpe.utils import istft, stft
        from nara_wpe.wpe import wpe
    except ImportError:
        _aviso("eco", log)
        return None, None
    y = fala.mono(x)[None, :]
    try:
        Y = stft(y, size=512, shift=128).transpose(2, 0, 1)
        Z = wpe(Y, taps=10, delay=3, iterations=3, statistics_mode="full").transpose(1, 2, 0)
        z = np.asarray(istft(Z, size=512, shift=128))[0].astype(np.float32)
    except Exception as erro:          # noqa: BLE001 — memoria, take curto: segue com o eco
        if log:
            log(f"  · aviso: tirar o eco falhou ({str(erro)[:80]}); a voz segue com o eco")
        return None, None
    n = len(x)
    z = np.concatenate([z, np.zeros(max(0, n - len(z)), np.float32)])[:n]
    return z, "nara_wpe"


def tirar_ruido(x, sr=SR, limite_db=LIMITE_RUIDO_DB, seco=SECO, log=print):
    """(voz sem ruido, motor) ou (None, None) — sem IA, o afftdn da cadeia
    continua fazendo o trabalho leve. A saida volta alinhada e com `seco`
    do original por baixo."""
    with tempfile.TemporaryDirectory() as t:
        ent, sai = Path(t) / "entrada.wav", Path(t) / "saida.wav"
        fala.gravar(ent, x, sr)        # 48 kHz: o que DPDFNet e DeepFilterNet pedem
        tentativas = []
        if shutil.which("dpdfnet"):
            tentativas.append(("dpdfnet", ["dpdfnet", "enhance", str(ent), str(sai),
                                           "--attn-limit-db", str(limite_db)], sai))
        cli = _cli_deepfilter()
        if cli:
            pasta = Path(t) / "df"
            pasta.mkdir()
            if Path(cli).name.startswith("deepFilter"):
                args = [cli, "--atten-lim", str(limite_db), "-o", str(pasta), str(ent)]
            else:
                args = [cli, "--atten-lim-db", str(limite_db), "-o", str(pasta), str(ent)]
            tentativas.append(("deepfilternet", args, pasta))
        for motor, cmd, destino in tentativas:
            r = _rodar(cmd)
            if r is None or r.returncode != 0:
                continue
            arq = destino if destino.suffix == ".wav" else next(iter(sorted(destino.glob("*.wav"))), None)
            if arq is None or not Path(arq).exists():
                continue
            limpo, _ = encaixar(x, fala.ler(arq, sr), sr)
            return ((1 - seco) * limpo + seco * fala.mono(x)).astype(np.float32), motor
    _aviso("ruido", log)
    return None, None


def respiracoes(x, sr=SR, trechos_fala=None):
    """os respiros: trechos sem tom (planura alta), bem abaixo da fala, entre
    120 e 900 ms, com o centro do espectro na faixa do ar (0,4-4,5 kHz; o "s"
    mora acima). Com o mapa do Silero, so nos intervalos entre as falas."""
    x = fala.mono(x)
    e, passo = fala.energia_db(x, sr)
    if len(e) < 10:
        return []
    piso = float(np.percentile(e, 10))
    falando = e > piso + 15
    ref = float(np.percentile(e[falando], 90)) if falando.any() else float(e.max())
    n, h = int(0.02 * sr), int(passo * sr)
    jan = np.hanning(n)
    freqs = np.fft.rfftfreq(n, 1 / sr)
    faixa = (freqs >= 200) & (freqs <= 8000)   # a planura so onde ar e voz moram
    cand = np.zeros(len(e), bool)
    for i in range(len(e)):
        if not (piso + 6 < e[i] < ref - 15):
            continue
        quadro = x[i * h:i * h + n]
        if len(quadro) < n:
            continue
        pot = np.abs(np.fft.rfft(quadro * jan))[faixa] ** 2 + 1e-12
        planura = float(np.exp(np.mean(np.log(pot))) / np.mean(pot))
        centro = float((freqs[faixa] * pot).sum() / pot.sum())
        cand[i] = planura > 0.12 and 400 < centro < 4500
    if trechos_fala:
        cand &= ~_mascara(trechos_fala, len(e), passo)
    out, ini = [], None
    for i, v in enumerate(np.append(cand, False)):
        if v and ini is None:
            ini = i
        elif not v and ini is not None:
            a, b = ini * passo, i * passo + 0.02
            if 0.12 <= b - a <= 0.9:
                out.append((round(a, 3), round(b, 3)))
            ini = None
    return out


def abaixar_trechos(x, trechos, sr=SR, ganho_db=RESPIRO_DB, rampa_ms=10):
    """`x` com cada trecho `ganho_db` mais baixo e rampas de `rampa_ms`."""
    y = np.asarray(x, np.float32).copy()
    if not trechos:
        return y
    g = np.ones(len(y), np.float32)
    alvo = 10 ** (ganho_db / 20)
    r = max(1, int(rampa_ms * sr / 1000))
    for a, b in trechos:
        i0, i1 = int(a * sr), min(len(y), int(b * sr))
        if i1 - i0 <= 2 * r:
            continue
        g[i0:i1] = alvo
        g[i0:i0 + r] = np.linspace(1, alvo, r)
        g[i1 - r:i1] = np.linspace(alvo, 1, r)
    return y * (g if y.ndim == 1 else g[:, None])


def tom_de_sala(x, sr=SR, dur_s=0.8, min_s=0.15):
    """o "ar" da sala: o trecho continuo mais longo (ate `dur_s`) em que o take
    fica no piso dele (ate 4 dB acima), sem ser silencio digital. None se o
    take nao tem nem `min_s` de ar limpo."""
    x = fala.mono(x)
    e, passo = fala.energia_db(x, sr)
    vivo = e > -100                          # silencio digital nao e ar de sala
    if not vivo.any():
        return None
    piso = float(np.percentile(e[vivo], 10))
    quieto = vivo & (e < piso + 4)
    melhor, ini = (0, 0), None
    for i, v in enumerate(np.append(quieto, False)):
        if v and ini is None:
            ini = i
        elif not v and ini is not None:
            if i - ini > melhor[1] - melhor[0]:
                melhor = (ini, i)
            ini = None
    a, b = melhor
    if (b - a) * passo < min_s:
        return None
    i0 = int(a * passo * sr)
    i1 = min(len(x), i0 + int(dur_s * sr), int((b * passo + fala.JANELA_S) * sr))
    return x[i0:i1].copy()



def colocar_tom(x, tom, sr=SR, cruzada_ms=50):
    """o room tone em loop por baixo da voz, so onde ela fica mais quieta que
    o proprio ar da sala (buraco de silencio que a limpeza ou o corte deixou).
    No buraco inteiro o peso e 1 e o que se ouve e o ar da sala."""
    x = fala.mono(x)
    tom = np.asarray(tom, np.float32)
    c = min(int(cruzada_ms * sr / 1000), len(tom) // 4)
    if c < 1:
        return x.copy()
    passo = len(tom) - c
    loop = np.zeros(len(x) + len(tom), np.float32)
    sobe = np.linspace(0, 1, c, dtype=np.float32)
    peca = tom.copy()
    peca[:c] *= sobe
    peca[-c:] *= sobe[::-1]
    for i in range(0, len(x), passo):
        loop[i:i + len(peca)] += peca[:len(loop) - i]
    loop = loop[:len(x)]
    tom_rms = float(np.sqrt(np.mean(tom ** 2)))
    if tom_rms <= 0:
        return x.copy()
    janela = int(0.02 * sr)
    nivel = np.sqrt(np.maximum(fala.suavizar(x.astype(np.float64) ** 2, janela), 0))
    # so enche onde o nivel cai abaixo de 60% do ar (-4,4 dB): buraco de
    # verdade, nao a flutuacao normal do ruido da pausa
    peso = np.sqrt(np.clip(1 - (nivel / (0.6 * tom_rms)) ** 2, 0, 1))
    peso = fala.suavizar(peso, int(0.03 * sr)).astype(np.float32)
    return (x + peso * loop).astype(np.float32)


def suavizar_emendas(fatias, sr=SR, ms=EMENDA_MS):
    """um fade curto (meio cosseno) de cada lado de cada emenda de corte:
    acaba com o estalo do jump cut sem mexer em duracao nenhuma. Aceita
    vetores ou matrizes (amostras, canais) de qualquer tipo numerico."""
    n = max(1, int(ms * sr / 1000))
    rampa = (0.5 - 0.5 * np.cos(np.linspace(0, np.pi, n))).astype(np.float64)
    out = []
    for i, f in enumerate(fatias):
        f = np.asarray(f)
        g = f.astype(np.float64)
        k = min(n, len(g) // 2)
        r = rampa[:k] if k == n else (0.5 - 0.5 * np.cos(np.linspace(0, np.pi, k)))
        forma = (slice(None),) + (None,) * (g.ndim - 1)
        if i > 0 and k:
            g[:k] *= r[forma]
        if i < len(fatias) - 1 and k:
            g[len(g) - k:] *= r[::-1][forma]
        if np.issubdtype(f.dtype, np.integer):
            info = np.iinfo(f.dtype)
            g = np.clip(np.round(g), info.min, info.max)
        out.append(g.astype(f.dtype))
    return out


# ---------- a nota da fala ------------------------------------------------

def nota(x, sr=SR, trechos=None):
    """DNSMOS (voz, fundo, geral, de 1 a 5) quando o speechmos esta
    instalado; senao a nota aproximada (relacao fala/piso e agudos)."""
    x = fala.mono(x)
    try:
        from speechmos import dnsmos
        r = dnsmos.run(fala._reamostrar(x, sr, 16000), sr=16000)
        return {"motor": "dnsmos", "voz": round(float(r["sig_mos"]), 2),
                "fundo": round(float(r["bak_mos"]), 2), "geral": round(float(r["ovrl_mos"]), 2)}
    except ImportError:
        pass
    except Exception as erro:           # modelo nao baixou, entrada curta demais
        return {"motor": "dnsmos", "erro": str(erro)[:200], **nota_aproximada(x, sr, trechos)}
    return nota_aproximada(x, sr, trechos)


def nota_aproximada(x, sr=SR, trechos=None):
    x = fala.mono(x)
    e, passo = fala.energia_db(x, sr)
    if not len(e):
        return {"motor": "aproximada", "snr_db": 0.0, "agudos_db": -120.0}
    snr = float(np.percentile(e, 95) - np.percentile(e, 10))
    trechos = trechos if trechos is not None else fala.trechos_por_energia(x, sr)
    pedacos = [x[int(a * sr):int(b * sr)] for a, b in trechos] or [x]
    pot, _ = _espectro(np.concatenate(pedacos), sr)
    freqs = np.fft.rfftfreq(2048, 1 / sr)
    medio = pot[(freqs >= 300) & (freqs < 4000)].sum()
    agudo = pot[(freqs >= 4000) & (freqs < 8000)].sum()
    return {"motor": "aproximada", "snr_db": round(snr, 1),
            "agudos_db": round(float(fala.db(np.sqrt(agudo / max(medio, 1e-12)))), 1)}


def comparar(antes, depois):
    """(piorou, avisos). Com DNSMOS, piorou = a nota da voz caiu mais de 0,1."""
    avisos = []
    if antes.get("motor") == "dnsmos" and depois.get("motor") == "dnsmos" \
            and "voz" in antes and "voz" in depois:
        if depois["voz"] < antes["voz"] - 0.1:
            avisos.append(f"a limpeza piorou a voz (nota DNSMOS {antes['voz']} -> {depois['voz']})")
            return True, avisos
        return False, avisos
    if "agudos_db" in antes and "agudos_db" in depois and depois["agudos_db"] < antes["agudos_db"] - 6:
        avisos.append(f"a limpeza abafou a voz: os agudos cairam "
                      f"{antes['agudos_db'] - depois['agudos_db']:.1f} dB — confira ouvindo")
    if "snr_db" in antes and "snr_db" in depois and depois["snr_db"] < antes["snr_db"] - 3:
        avisos.append(f"a fala ficou mais perto do ruido ({antes['snr_db']} -> {depois['snr_db']} dB)")
    return False, avisos


# ---------- o fluxo -------------------------------------------------------

def _decidir(pedido, medido):
    return medido if pedido == "auto" else pedido == "sim"


def tratar(entrada, saida, relatorio=None, isolar_voz="auto", eco="auto", ruido="auto", log=print):
    """limpa `entrada` (video ou audio) e grava `saida` (WAV mono 48 kHz, a
    mesma duracao). Devolve o relatorio: o retrato do take, os passos que
    rodaram, as notas antes e depois e os avisos. `ruido_ia` diz ao
    `acabamento.tratar_voz` que o afftdn ja nao deve rodar."""
    x = fala.ler(entrada)
    mapa, motor_fala = fala.trechos(x, SR, log=log)
    diag = diagnosticar(x, SR, mapa)
    nota_antes = nota(x, SR, mapa)
    if nota_antes.get("motor") != "dnsmos":
        _aviso("nota", log)
    passos, avisos = [], []
    atual, ruido_ia = x, False
    sem_ia = x                       # o take so com o que nao e IA, para recusar se piorar
    if _decidir(isolar_voz, diag["decide"]["isolar"]):
        y, motor = isolar(atual, SR, log)
        if y is not None:
            atual, _ = encaixar(x, y, SR)
            passos.append(f"isolar ({motor})")
    if _decidir(eco, diag["decide"]["eco"]):
        y, motor = tirar_eco(atual, SR, log)
        if y is not None:
            atual = y
            passos.append(f"eco ({motor})")
    if _decidir(ruido, diag["decide"]["ruido"]):
        y, motor = tirar_ruido(atual, SR, log=log)
        if y is not None:
            atual, ruido_ia = y, True
            passos.append(f"ruido ({motor}, limite {LIMITE_RUIDO_DB} dB, {int(SECO * 100)}% seco)")

    def acabar(sinal):
        resp = respiracoes(sinal, SR, mapa if motor_fala == "silero" else None)
        sinal = abaixar_trechos(sinal, resp, SR, RESPIRO_DB)
        tom = tom_de_sala(sinal, SR)
        if tom is not None:
            sinal = colocar_tom(sinal, tom, SR)
        return sinal, resp, tom is not None

    final, resp, com_tom = acabar(atual)
    nota_depois = nota(final, SR, mapa)
    piorou, avs = comparar(nota_antes, nota_depois)
    avisos += avs
    if piorou and passos:
        avisos.append("resultado da IA recusado: o take segue so com respiracao e room tone")
        final, resp, com_tom = acabar(sem_ia)
        passos, ruido_ia = [], False
        nota_depois = nota(final, SR, mapa)
    passos.append(f"respiracao -{abs(RESPIRO_DB):.0f} dB ({len(resp)} trecho(s))")
    if com_tom:
        passos.append("room tone nos buracos")
    fala.gravar(saida, final, SR)
    rel = {"versao": VERSAO, "entrada": str(entrada), "saida": str(saida),
           "motor_fala": motor_fala, "diagnostico": diag, "passos": passos,
           "ruido_ia": ruido_ia, "nota_antes": nota_antes, "nota_depois": nota_depois,
           "respiracoes": resp, "avisos": avisos, "assinatura": assinatura()}
    if relatorio:
        Path(relatorio).write_text(json.dumps(rel, ensure_ascii=False, indent=2), encoding="utf-8")
    if log:
        log(f"limpeza: {diag['fundo']} atras, piso {diag['piso_db']} dB, eco {diag['eco_rt60_s']} s"
            f" — {'; '.join(passos)}")
        for a in avisos:
            log(f"  · aviso: {a}")
    return rel


def main():
    ap = argparse.ArgumentParser(description="limpa a voz antes da cadeia do acabamento")
    ap.add_argument("entrada")
    ap.add_argument("--saida", required=True, help="WAV mono 48 kHz, mesma duracao")
    ap.add_argument("--relatorio", help="JSON com o diagnostico, os passos e as notas")
    for passo in ("isolar", "eco", "ruido"):
        ap.add_argument(f"--{passo}", choices=["auto", "sim", "nao"], default="auto")
    a = ap.parse_args()
    tratar(a.entrada, a.saida, a.relatorio, a.isolar, a.eco, a.ruido)


if __name__ == "__main__":
    import plataforma  # noqa: F401 — console em UTF-8 no Windows
    main()
