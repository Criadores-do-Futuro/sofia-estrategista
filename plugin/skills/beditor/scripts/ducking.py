#!/usr/bin/env python3
"""
ducking.py — a musica abaixa quando a voz fala, em qualquer editor.

    python3 ducking.py --voz voz.wav --musica musica.mp3 \\
        --saida musica-abaixada.wav --keyframes ducking.json \\
        [--separacao 12] [--abaixa 8] [--velocidade medio] [--transcricao falas.json]

Duas saidas, para os dois jeitos de editar:

- `--saida`: a musica JA abaixada, num WAV do tamanho da musica. E o caminho
  do DaVinci (a API de scripts nao mexe em volume nem em keyframe) e o padrao
  do CapCut Web (o builder so aceita um volume fixo por clipe): importe com
  volume 1,0 numa pista propria.
- `--keyframes`: a lista de pontos de volume da pista da musica (tempo e dB),
  para quando o editor aceita keyframe de volume (CapCut Desktop a mao, ou uma
  integracao que tenha a operacao). Com ela o ducking fica editavel.

O que muda em relacao ao low pass fixo de 3 kHz de antes: a musica fica cheia
o tempo todo. So durante a fala ela (1) abaixa `--abaixa` dB e (2) abre um
buraco de -8 dB em volta de 2,6 kHz (Q 0,8, mais ou menos de 1,4 a 4,7 kHz),
onde mora a consoante. Nas pausas a faixa volta inteira, igual a original:
o buraco e feito por subtracao (musica - k x passa-banda), e com k = 0 a soma
devolve a musica amostra por amostra.

Os numeros vem do motor do som da plataforma (`som/mixagem`): musica 12 dB
abaixo da voz, mais 8 dB de ducking na fala; a rampa leva 3 constantes de
tempo (medio: desce em 90 ms, volta em 360 ms); cada trecho de fala vai de
0,08 s antes a 0,05 s depois, e trechos mais perto que desce + volta viram um.
O `jeito` do video (no conector, `som_buscar` com `o_que: "jeito"`) diz a
quantos dB a cama fica abaixo da fala: passe esse numero em `--cama-db`, e a
separacao das pausas vira cama - abaixa.
"""
import argparse
import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fala  # noqa: E402

SR = fala.SR
VELOCIDADE = {"rapido": (0.012, 0.05), "medio": (0.03, 0.12), "lento": (0.07, 0.3)}
RAMPA = 3                 # a rampa leva 3 constantes de tempo
SEPARACAO_DB = 12.0       # musica abaixo da voz, nas pausas
ABAIXA_DB = 8.0           # quanto mais ela desce enquanto a voz fala
RECORTE_HZ, RECORTE_Q, RECORTE_DB = 2600, 0.8, -8.0
ANTES_S, DEPOIS_S = 0.08, 0.05


def tempos_da_rampa(velocidade="medio"):
    a, r = VELOCIDADE.get(velocidade, VELOCIDADE["medio"])
    return RAMPA * a, RAMPA * r


def keyframes(trechos, duracao, abaixa_db=ABAIXA_DB, velocidade="medio", base_db=0.0):
    """os pontos de volume da pista da musica: [(t, dB)], com `base_db` nas
    pausas e `base_db - abaixa_db` durante a fala. Os trechos ja chegam
    juntados (`fala.juntar`)."""
    desce, volta = tempos_da_rampa(velocidade)
    alto, baixo = base_db, base_db - abaixa_db
    pts = [(0.0, alto)]
    for s, e in trechos:
        s, e = max(0.0, s), min(duracao, e)
        if e <= s:
            continue
        ini_rampa = max(pts[-1][0], s - desce)
        pts.append((round(ini_rampa, 3), alto))
        pts.append((round(min(e, ini_rampa + desce), 3), baixo))
        pts.append((round(e, 3), baixo))
        pts.append((round(min(duracao, e + volta), 3), alto))
    if pts[-1][0] < duracao:
        pts.append((round(duracao, 3), alto))
    # tira pontos repetidos no mesmo instante, mantendo o ultimo
    limpos = []
    for t, v in pts:
        if limpos and abs(limpos[-1][0] - t) < 1e-6:
            limpos[-1] = (t, v)
        else:
            limpos.append((t, v))
    return limpos


def curva(pts, n, sr=SR):
    """os keyframes amostra a amostra (interpolacao linear em dB)."""
    t = np.arange(n) / sr
    ts = np.array([p[0] for p in pts])
    vs = np.array([p[1] for p in pts])
    return np.interp(t, ts, vs)


def passa_banda(musica, sr=SR, hz=RECORTE_HZ, q=RECORTE_Q):
    """a musica pelo passa-banda de ganho 0 dB no centro (RBJ, o `bandpass`
    do ffmpeg). Musica menos k vezes isto = um buraco de profundidade k."""
    x = np.asarray(musica, np.float32)
    canais = 1 if x.ndim == 1 else x.shape[1]
    out = subprocess.run(
        ["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(sr), "-ac", str(canais), "-i", "-",
         "-af", f"bandpass=f={hz}:width_type=q:w={q}", "-f", "f32le", "-"],
        input=np.ascontiguousarray(x).tobytes(), capture_output=True, check=True).stdout
    y = np.frombuffer(out, np.float32)
    y = y.reshape(-1, canais) if canais > 1 else y
    if len(y) < len(x):
        pad = np.zeros((len(x) - len(y),) + x.shape[1:], np.float32)
        y = np.concatenate([y, pad])
    return y[:len(x)]


def abaixar(musica, trechos, sr=SR, ganho_base=1.0, abaixa_db=ABAIXA_DB,
            velocidade="medio", recorte_db=RECORTE_DB):
    """a musica com o ducking gravado: ganho_base x volume(t) x (musica -
    k(t) x passa-banda). Devolve (audio, keyframes em dB relativos)."""
    x = np.asarray(musica, np.float32)
    n = len(x)
    dur = n / sr
    pts = keyframes(trechos, dur, abaixa_db, velocidade)
    vol_db = curva(pts, n, sr)
    # o quanto se esta "dentro da fala", de 0 a 1, com a mesma rampa
    dentro = np.clip(-vol_db / abaixa_db, 0, 1) if abaixa_db > 0 else \
        curva(keyframes(trechos, dur, 1.0, velocidade), n, sr) * -1
    k = 1 - 10 ** (recorte_db * dentro / 20)
    ganho = ganho_base * 10 ** (vol_db / 20)
    if x.ndim > 1:
        k, ganho = k[:, None], ganho[:, None]
    y = x - k * passa_banda(x, sr) if recorte_db else x.copy()
    return (y * ganho).astype(np.float32), pts


def ganho_pela_loudness(voz_lufs, musica_lufs, separacao_db=SEPARACAO_DB):
    """o volume fixo da musica para ela ficar `separacao_db` abaixo da voz."""
    return min(1.0, 10 ** ((voz_lufs - separacao_db - musica_lufs) / 20))


def lufs_de(x, sr=SR):
    """loudness integrado de um vetor/matriz, pelo ebur128 do ffmpeg."""
    x = np.asarray(x, np.float32)
    canais = 1 if x.ndim == 1 else x.shape[1]
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-f", "f32le", "-ar", str(sr),
                        "-ac", str(canais), "-i", "-", "-af", "ebur128", "-f", "null", "-"],
                       input=np.ascontiguousarray(x).tobytes(), capture_output=True)
    for linha in r.stderr.decode("utf-8", "replace").splitlines():
        if linha.strip().startswith("I:"):
            return float(linha.split()[1])
    return float("-inf")


def separacao_medida(voz, musica_final, trechos, sr=SR):
    """quantos dB a musica final ficou abaixo da voz, dentro da fala e nas
    pausas (RMS por trecho, nao LUFS: as pausas sao curtas demais). Nas
    pausas a referencia e o nivel da fala: e o quanto a musica volta perto
    da voz quando ela para."""
    v, m = fala.mono(voz), fala.mono(musica_final)
    n = min(len(v), len(m))
    mascara = np.zeros(n, bool)
    for a, b in trechos:
        mascara[int(a * sr):int(b * sr)] = True

    def rms(x):
        return float(fala.db(np.sqrt(np.mean(x ** 2)))) if len(x) else float("-inf")

    voz_db = rms(v[:n][mascara]) if mascara.any() else None
    na_fala = voz_db - rms(m[:n][mascara]) if voz_db is not None else None
    pausa = ~mascara
    nas_pausas = voz_db - rms(m[:n][pausa]) if pausa.any() and voz_db is not None else None
    return na_fala, nas_pausas


def preparar(voz, musica, saida=None, keyframes_arq=None, separacao_db=SEPARACAO_DB,
             abaixa_db=ABAIXA_DB, velocidade="medio", transcricao=None, motor="auto",
             volume_db=None, log=print):
    """o fluxo do comando, como funcao: devolve o relatorio (o mesmo do JSON)."""
    v = fala.ler(voz)
    m = fala.ler(musica, canais=2)
    if transcricao:
        brutos, motor_usado = fala.trechos_da_transcricao(transcricao), "transcricao"
    else:
        brutos, motor_usado = fala.trechos(v, SR, motor, log)
    desce, volta = tempos_da_rampa(velocidade)
    trechos = fala.juntar(brutos, ANTES_S, DEPOIS_S, desce + volta)
    voz_lufs, mus_lufs = lufs_de(v), lufs_de(m)
    if volume_db is not None:
        g0 = 10 ** (volume_db / 20)
    elif math.isfinite(voz_lufs) and math.isfinite(mus_lufs):
        g0 = ganho_pela_loudness(voz_lufs, mus_lufs, separacao_db)
    else:
        g0 = 10 ** (-separacao_db / 20)
    y, pts = abaixar(m, trechos, SR, g0, abaixa_db, velocidade)
    pico = float(np.abs(y).max()) if len(y) else 0.0
    if pico > 0.999:
        y *= 0.999 / pico
        g0 *= 0.999 / pico
    if saida:
        fala.gravar(saida, y)
    base_db = 20 * math.log10(max(g0, 1e-9))
    na_fala, nas_pausas = separacao_medida(v, y, trechos)
    rel = {
        "versao": 1,
        "motor_fala": motor_usado,
        "velocidade": velocidade,
        "separacao_db": separacao_db,
        "abaixa_db": abaixa_db,
        "recorte": {"hz": RECORTE_HZ, "q": RECORTE_Q, "db": RECORTE_DB},
        "ganho_base": round(g0, 4),
        "fala": [list(t) for t in trechos],
        # keyframes absolutos: o volume da pista da musica, em dB e linear
        "keyframes": [{"t": t, "db": round(base_db + d, 2), "ganho": round(10 ** ((base_db + d) / 20), 4)}
                      for t, d in pts],
        # o mesmo, no relogio do CapCut (microssegundos) e no volume dele (multiplicador)
        "capcut": [{"tempo_us": int(round(t * 1e6)), "volume": round(10 ** ((base_db + d) / 20), 4)}
                   for t, d in pts],
        "medicao": {"voz_lufs": round(voz_lufs, 1) if math.isfinite(voz_lufs) else None,
                    "musica_lufs": round(mus_lufs, 1) if math.isfinite(mus_lufs) else None,
                    "separacao_na_fala_db": round(na_fala, 1) if na_fala is not None else None,
                    "separacao_nas_pausas_db": round(nas_pausas, 1) if nas_pausas is not None else None},
    }
    if keyframes_arq:
        Path(keyframes_arq).write_text(json.dumps(rel, ensure_ascii=False, indent=2), encoding="utf-8")
    return rel


def main():
    ap = argparse.ArgumentParser(description="ducking da musica pela voz, para CapCut e DaVinci")
    ap.add_argument("--voz", required=True, help="a voz (ou o video) no relogio da timeline")
    ap.add_argument("--musica", required=True)
    ap.add_argument("--saida", help="WAV da musica ja abaixada (DaVinci, CapCut Web)")
    ap.add_argument("--keyframes", help="JSON com os pontos de volume (CapCut com keyframe)")
    ap.add_argument("--separacao", type=float, default=SEPARACAO_DB,
                    help="dB da musica abaixo da voz nas pausas (padrao 12)")
    ap.add_argument("--abaixa", type=float, default=ABAIXA_DB,
                    help="dB que a musica desce durante a fala (padrao 8)")
    ap.add_argument("--cama-db", type=float,
                    help="dB da musica abaixo da voz DURANTE a fala (o do jeito do video); "
                         "a separacao das pausas vira cama-db - abaixa")
    ap.add_argument("--velocidade", choices=sorted(VELOCIDADE), default="medio")
    ap.add_argument("--transcricao", help="falas.json ou transcricao com tempo por palavra")
    ap.add_argument("--motor", choices=["auto", "silero", "energia"], default="auto")
    ap.add_argument("--volume-db", type=float,
                    help="volume fixo da musica em dB, no lugar do medido pela loudness")
    a = ap.parse_args()
    if not a.saida and not a.keyframes:
        ap.error("peça --saida, --keyframes ou os dois")
    if a.cama_db is not None:
        if a.cama_db <= a.abaixa:
            ap.error("--cama-db tem de ser maior que --abaixa")
        a.separacao = a.cama_db - a.abaixa
    rel = preparar(a.voz, a.musica, a.saida, a.keyframes, a.separacao, a.abaixa, a.velocidade,
                   a.transcricao, a.motor, a.volume_db)
    med = rel["medicao"]
    print(f"ducking: {len(rel['fala'])} trecho(s) de fala ({rel['motor_fala']}), "
          f"musica {med['separacao_nas_pausas_db']} dB abaixo da voz nas pausas e "
          f"{med['separacao_na_fala_db']} dB na fala")
    if a.saida:
        print(f"musica abaixada: {a.saida}")
    if a.keyframes:
        print(f"keyframes: {a.keyframes} ({len(rel['keyframes'])} pontos)")


if __name__ == "__main__":
    import plataforma  # noqa: F401 — console em UTF-8 no Windows
    main()
