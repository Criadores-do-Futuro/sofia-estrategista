#!/usr/bin/env python3
"""
acabamento.py — tratamento de voz e de imagem que o Remotion nao faz.

voz: rumor, chiado, barro em 240 Hz, presenca em 3,2 kHz, de-esser,
compressor, limitador, -14 LUFS. O Remotion so multiplica volume; corrigir
timbre e trabalho de filtro.

imagem: contraste no meio-tom (gamma), dessaturacao e nitidez. Nitidez nao
existe em CSS e `contrast()` levanta o preto junto — entao entra no arquivo.

cama: a musica nao tem volume "certo" em abstrato; ela fica N dB abaixo da
voz, medida em LUFS. Chutar esse numero foi o erro que fez a musica parecer
alta quando a voz e que estava baixa. Volume so nao basta: voz e musica disputam
1-5 kHz, onde mora a consoante. Enquanto ha fala, a cama abaixa (ducking) e
abre um buraco so em volta de 2,6 kHz; nas pausas ela volta inteira. O low
pass fixo de 3 kHz de antes deixava a musica "debaixo d'agua" o video todo.

mix: o master inteiro (voz + musica + efeitos) passa por loudness em duas
passadas (`normalizar_mix`), e o `teste_de_celular` ouve o resultado como um
alto-falante de celular e em mono antes da entrega.
"""
import json
import math
import os
import shutil
import subprocess
from pathlib import Path

import cor as _cor

VOZ = ",".join([
    "highpass=f=85",                    # rumor de mesa e ar-condicionado
    # estalo de boca e clique de saliva: acha o impulso e reconstroi o trecho.
    # t=3 e mais conservador que o padrao (2): em excesso ele come consoante
    "adeclick=w=55:o=75:t=3",
    "afftdn=nf=-26:tn=1",               # chiado de sala, leve
    "equalizer=f=240:t=q:w=1.0:g=-2.5",  # o barro que abafa a consoante
    "equalizer=f=3200:t=q:w=1.2:g=3.0",  # presenca: o que faz entender a palavra
    "highshelf=f=5400:g=2",              # brilho acima de 5,4 kHz; o de-esser segura o "s"
    "deesser=i=0.4",
    "acompressor=threshold=-21dB:ratio=3:attack=8:release=180:makeup=2",
    # latency=1: o limitador olha 5 ms a frente e, sem isso, atrasa a voz 5 ms
    "alimiter=limit=0.95:latency=1",
    "loudnorm=I=-14:TP=-1.5:LRA=11",
])
# Contraste e nitidez do A-roll. Os numeros subiram uma vez, a pedido do dono do
# canal: rosto de celular em 4K aguenta mais micro-contraste do que a curva
# timida original, e a grade de `compor.py` levanta o preto para 12/255 depois —
# o que se ganha aqui em separacao nao vira preto esmagado la. Se um dia parecer
# duro demais, mexa em `contrast`, nao em `unsharp`: halo em volta do rosto e
# irreversivel e aparece justamente no plano em que o rosto sustenta sozinho.
# `saturation` e `gamma_b` ficam em 1.0 de proposito: a cor gravada e a cor que
# sai. Dessaturar de leve e empurrar o azul parecia inofensivo e nao era — junto
# com a grade antiga, deixava a pele rosada. Aqui so se mexe em luminancia.
#
# Esses numeros agora sao o PADRAO DE FABRICA de `cor.py`, nao uma constante: o
# editor ajusta a grade no painel de revisao e a escolha vira preferencia do
# canal (`~/.beditor/cor.json`) ou deste video (`guia.cor`). `IMAGEM` continua
# existindo porque ha chamada antiga apontando para ela — e a grade de fabrica.
IMAGEM = _cor.filtro(_cor.COR_PADRAO)
SEPARACAO_DB = 18.0

# A cama gravada so perde o rumor abaixo de 35 Hz. O espaco da voz em
# frequencia nao e mais um low pass fixo de 3 kHz (24 dB/oitava, que abafava a
# musica o video inteiro): ele e aberto so enquanto ha fala, em volta de 2,6 kHz,
# na mistura (`mistura_voz_cama`) e no `ducking.py` dos editores.
CAMA = "highpass=f=35:poles=2"
# Ducking: a voz tratada (-14 LUFS) comanda o compressor da cama. Limiar abaixo
# do nivel da fala e acima do chiado; ~4-6 dB de reducao durante a frase,
# release longo para a musica nao "respirar" entre palavras.
DUCKING = "threshold=0.04:ratio=3:attack=20:release=400"
# Quanto esse compressor tira da cama durante a fala, para contas de "dB
# abaixo da fala": medido com a voz em -17 dBFS RMS constante, 8 dB; na fala de
# verdade, que sobe e desce, 4 a 8. A conta usa o meio.
DUCKING_DB = 6.0
# O buraco da voz: um passa-banda de ganho 0 dB em 2,6 kHz (Q 0,8, mais ou menos
# 1,4-4,7 kHz) subtraido da cama na medida em que a voz fala. Cama - banda +
# banda x g: com g = 1 (sem voz) a soma devolve a cama amostra por amostra; com
# a voz no nivel da fala, `mix=0.6` limita o buraco a uns -8 dB no centro.
RECORTE = "f=2600:width_type=q:w=0.8"
RECORTE_SIDECHAIN = "threshold=0.01:ratio=20:attack=30:release=120:mix=0.6"


def mistura_voz_cama(voz, cama, saida="[a]", extras=()):
    """fragmento de filter_complex: enquanto `voz` fala, `cama` (rotulo, ja com
    volume) abre o buraco de 2,6 kHz e abaixa inteira; soma voz, cama e
    `extras` (swoosh) em `saida`."""
    return (f"{voz}asplit=3[_vm][_vs][_vr];{cama}asplit=3[_c1][_c2][_c3];"
            f"[_c2]bandpass={RECORTE},volume=-1[_cn];[_c3]bandpass={RECORTE}[_cb];"
            f"[_cb][_vr]sidechaincompress={RECORTE_SIDECHAIN}[_cbd];"
            f"[_c1][_cn][_cbd]amix=inputs=3:duration=first:normalize=0[_cr];"
            f"[_cr][_vs]sidechaincompress={DUCKING}[_cd];"
            f"[_vm][_cd]{''.join(extras)}amix=inputs={2 + len(extras)}:duration=first:normalize=0{saida}")


def encoder(crf, preset="medium", altura=1920):
    """os argumentos de video do ffmpeg.

    `BEDITOR_RAPIDO=1` troca o libx264 pelo encoder de hardware do Mac. Serve
    para a passada de REVISAO, em que o editor julga corte, sincronia e hook —
    e nenhuma dessas coisas muda com o encoder. O master fica no libx264, que
    e onde a qualidade e o produto. Nao inverta os dois."""
    import os
    if os.environ.get("BEDITOR_RAPIDO"):
        taxa = {1920: "12M", 3840: "40M"}.get(altura, "12M")
        return ["-c:v", "h264_videotoolbox", "-b:v", taxa, "-pix_fmt", "yuv420p"]
    return ["-c:v", "libx264", "-crf", str(crf), "-preset", preset, "-pix_fmt", "yuv420p"]


def cadeia_voz(cortes=None, sem_afftdn=False):
    """`VOZ` com os cortes desta voz (`voz.py`) logo depois da limpeza e antes
    da presenca: tirar o fanhoso primeiro, realcar depois — realce em cima de
    ressonancia so a deixa mais alta. `sem_afftdn`: a voz ja passou pelo
    redutor de ruido por IA (`limpar_voz.py`), e o afftdn por cima so a
    deixaria metalica."""
    passos = VOZ.split(",")
    if sem_afftdn:
        passos = [p for p in passos if not p.startswith("afftdn")]
    if not cortes:
        return ",".join(passos)
    extra = [f"equalizer=f={c['f']}:t=q:w={c.get('q', 4)}:g={c['g']}" for c in cortes]
    i = next(i for i, p in enumerate(passos) if p.startswith("equalizer=f=3200"))
    return ",".join(passos[:i] + extra + passos[i:])


def atraso_da_cadeia_ms(entrada, cadeia, inicio_s=None, dur_s=20.0):
    """quanto a cadeia atrasa a voz, medido nela mesma: correlacao cruzada de
    um trecho falado antes e depois dos filtros.

    Medido em 2026-09-27: o `afftdn` segura a voz 25 ms (processa em janelas)
    e o `alimiter` sem `latency=1`, 5 ms. Juntos davam 30 ms de voz atrasada
    em relacao a boca — num A-roll que estava em sincronia na amostra. Medir
    em vez de tabelar: trocar um filtro da cadeia muda o numero."""
    import numpy as np
    SR = 48000

    def pcm(ss, af=None):
        cmd = ["ffmpeg", "-v", "error", "-ss", f"{ss:.3f}", "-t", f"{dur_s:.3f}", "-i", str(entrada),
               "-vn", "-ac", "1", "-ar", str(SR), *(["-af", af] if af else []), "-f", "f32le", "-"]
        return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32)

    ss = inicio_s if inicio_s is not None else 30.0
    ref = pcm(ss)
    if len(ref) < SR * 4:                      # video curto: mede do comeco
        ss, ref = 0.0, pcm(0.0)
    fil = pcm(ss, cadeia)
    M, jan = SR // 10, 2 * SR
    # a janela de 2 s mais falada, longe das pontas (o loudnorm e o
    # compressor mudam o ganho, nao o tempo; a correlacao nao liga para ganho)
    passos = range(M, max(M + 1, len(ref) - jan - M), SR // 2)
    s0 = max(passos, key=lambda s: float((ref[s:s + jan] ** 2).mean()))
    seg = ref[s0:s0 + jan]
    b = fil[s0 - M:s0 + jan + M]
    if len(b) < jan + 2 * M:
        return 0.0
    cc = np.correlate(b, seg, "valid")
    return (int(np.argmax(np.abs(cc))) - M) / SR * 1000


def tratar_voz(entrada, saida, cortes=None, sem_afftdn=False):
    """a voz tratada, com o atraso da cadeia DESCONTADO: sem isso a voz sai
    atrasada em relacao a boca (ver `atraso_da_cadeia_ms`). O corte e na
    cabeca e o mesmo tanto volta de silencio no fim, para a duracao nao mudar."""
    cadeia = cadeia_voz(cortes, sem_afftdn)
    atraso = atraso_da_cadeia_ms(entrada, cadeia)
    if atraso > 0.5:
        d = atraso / 1000
        cadeia += f",atrim=start={d:.5f},asetpts=PTS-STARTPTS,apad=pad_dur={d:.5f}"
        print(f"voz: a cadeia atrasa {atraso:.1f} ms — descontado", flush=True)
    elif atraso < -0.5:
        raise RuntimeError(f"a cadeia de voz ADIANTA {atraso:.1f} ms — algo esta errado nela")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(entrada), "-vn", "-af", cadeia,
                    "-c:a", "aac", "-b:a", "192k", "-ar", "48000", str(saida)], check=True)


def tratar_imagem(entrada, saida, fps=30, grade=None):
    """`grade` e a ficha de cor ja resolvida (`cor.da_ficha(guia)`). Sem ela,
    vale a preferencia do canal — e, na falta dela, a grade de fabrica."""
    vf = _cor.filtro(grade) if grade is not None else _cor.filtro(_cor.da_ficha())
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(entrada), "-vf", vf, "-an",
                    *encoder(18, "medium"),
                    "-vsync", "cfr", "-r", str(fps), str(saida)], check=True)


def lufs(arquivo):
    """loudness integrado (ebur128) — a unica medida que corresponde ao que o
    ouvido chama de alto. Pico nao serve: a cama tem pico alto e volume baixo,
    a voz o contrario."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(arquivo), "-vn",
                        "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace")
    for linha in r.stderr.splitlines():
        if linha.strip().startswith("I:"):
            return float(linha.split()[1])
    raise RuntimeError(f"nao consegui medir {arquivo}")


def volume_da_cama_por_lufs(voz_lufs, cama_lufs, separacao_db=SEPARACAO_DB):
    alvo = voz_lufs - separacao_db
    return round(min(1.0, 10 ** ((alvo - cama_lufs) / 20)), 3)


def volume_da_cama(voz, cama, separacao_db=SEPARACAO_DB):
    return volume_da_cama_por_lufs(lufs(voz), lufs(cama), separacao_db)


# ---------- o mix inteiro: loudness em duas passadas -----------------------

MIX_LUFS, MIX_TP, MIX_LRA = -14.0, -1.5, 11.0


def medir_loudnorm(entrada, alvo=MIX_LUFS, tp=MIX_TP, lra=MIX_LRA, args_entrada=None):
    """primeira passada do loudnorm: as medidas do arquivo (ou da entrada
    crua em `args_entrada`, por exemplo PCM s16le) em JSON."""
    entrada_cmd = list(args_entrada) if args_entrada else ["-i", str(entrada)]
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", *entrada_cmd, "-vn", "-af",
                        f"loudnorm=I={alvo}:TP={tp}:LRA={lra}:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    texto = r.stderr
    ini, fim = texto.rfind("{"), texto.rfind("}")
    if ini < 0 or fim < ini:
        raise RuntimeError(f"loudnorm nao mediu {entrada}")
    return json.loads(texto[ini:fim + 1])


def filtro_loudnorm_2passes(medidas, alvo=MIX_LUFS, tp=MIX_TP, lra=MIX_LRA):
    """a segunda passada, com o que a primeira mediu e `linear=true`: um ganho
    so no arquivo inteiro, sem bombear. O LRA alvo acompanha o medido para o
    loudnorm nao cair no modo dinamico em video com fala e silencio."""
    lra_alvo = min(50.0, max(lra, float(medidas.get("input_lra", lra)) + 1))
    return (f"loudnorm=I={alvo}:TP={tp}:LRA={lra_alvo:.1f}"
            f":measured_I={medidas['input_i']}:measured_TP={medidas['input_tp']}"
            f":measured_LRA={medidas['input_lra']}:measured_thresh={medidas['input_thresh']}"
            f":offset={medidas['target_offset']}:linear=true")


def filtro_ganho_e_teto(medidas, alvo=MIX_LUFS, tp=MIX_TP):
    """o mesmo ganho unico do loudnorm linear, com um limitador 1 dB abaixo
    do teto. Quando o ganho levaria o pico acima do teto, o loudnorm desiste do
    linear e cai no modo dinamico (bombeia e sobe a amostragem para 192 kHz);
    aqui o limitador segura so os picos e o resto do mix nao muda."""
    medido = float(medidas["input_i"])
    ganho = alvo - medido if math.isfinite(medido) and medido > -70 else 0.0   # mix mudo fica como esta
    teto = 10 ** ((tp - 1.0) / 20)   # 1 dB de folga: o AAC passa um pouco do pico
    return (f"volume={ganho:.2f}dB,"
            f"alimiter=limit={teto:.4f}:attack=5:release=50:level=false:latency=true")


def normalizar_mix(video, saida=None, alvo=MIX_LUFS, tp=MIX_TP, motor="auto"):
    """o mix final (voz + musica + efeitos) em `alvo` LUFS e `tp` dBTP, em duas
    passadas, sem recomprimir o video (`-c:v copy`). Antes so a voz era
    normalizada: a musica e os efeitos somavam por cima e o master saia com o
    pico acima do teto. Usa o `ffmpeg-normalize` (MIT) quando ele esta
    instalado e o loudnorm em duas passadas quando nao. `saida` None troca o
    arquivo no lugar. Devolve {antes, depois, pico, motor}."""
    video = Path(video)
    destino = Path(saida) if saida else video.with_name(video.stem + ".norm" + video.suffix)
    antes = lufs(video)
    usado = "loudnorm-2-passadas"
    if motor in ("auto", "ffmpeg-normalize") and shutil.which("ffmpeg-normalize"):
        r = subprocess.run(["ffmpeg-normalize", str(video), "-o", str(destino), "-f", "-nt", "ebu",
                            "-t", str(alvo), "-tp", str(tp), "--keep-loudness-range-target",
                            "-c:a", "aac", "-b:a", "192k", "-ar", "48000"],
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        if r.returncode == 0:
            usado = "ffmpeg-normalize"
    if usado != "ffmpeg-normalize":
        filtro = filtro_loudnorm_2passes(medir_loudnorm(video, alvo, tp))
        tem_video = bool(subprocess.run(
            ["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=index",
             "-of", "csv=p=0", str(video)], capture_output=True, text=True, encoding="utf-8",
            errors="replace").stdout.strip())
        cmd = ["ffmpeg", "-y", "-v", "error", "-i", str(video)]
        cmd += ["-map", "0:v", "-c:v", "copy"] if tem_video else []
        cmd += ["-map", "0:a", "-af", filtro, "-c:a", "aac", "-b:a", "192k", "-ar", "48000"]
        cmd += ["-movflags", "+faststart"] if destino.suffix.lower() in (".mp4", ".m4a", ".mov") else []
        subprocess.run(cmd + [str(destino)], check=True)
    if not saida:
        os.replace(destino, video)
        destino = video
    return {"antes": antes, "depois": lufs(destino), "pico": pico_real(destino), "motor": usado}


def pico_real(arquivo):
    """true peak (dBTP) pelo ebur128."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(arquivo), "-vn",
                        "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    pico, no_resumo = None, False
    for linha in r.stderr.splitlines():
        if "Summary:" in linha:
            no_resumo = True
        if no_resumo and linha.strip().startswith("Peak:"):
            pico = float(linha.split()[1])
    return pico


# ---------- o teste do celular e do mono -----------------------------------

# Alto-falante de celular: quase nada abaixo de 300 Hz, quase nada acima de
# 7 kHz, um monte de 2-3 kHz. E onde metade das pessoas vai ouvir o video.
_CELULAR_FILTRO = ("highpass=f=300:poles=2,highpass=f=300:poles=2,"
                   "lowpass=f=7000:poles=2,equalizer=f=2500:t=q:w=1:g=3")
# o aformat sobe o arquivo mono (a voz limpa sai mono) para estereo do mesmo
# jeito que o mix faz; sem ele, o pan pegava metade do unico canal (-6 dB) e a
# voz parecia 3 dB mais baixa no celular do que fica no video.
CELULAR = "aformat=channel_layouts=stereo,pan=mono|c0=0.5*c0+0.5*c1," + _CELULAR_FILTRO
# somar em mono um estereo com os dois lados iguais ja le 3 dB a menos no
# ebur128 (dois canais viram um): essa e a base, a perda conta a partir dela.
MONO_BASE_DB = 10 * math.log10(2)
CELULAR_SEPARACAO_MIN_DB = 12.0
MONO_PERDA_MAX_DB = 3.0


def _lufs_af(arquivo, af):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(arquivo), "-vn",
                        "-af", f"{af},ebur128", "-f", "null", "-"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    for linha in r.stderr.splitlines():
        if linha.strip().startswith("I:"):
            return float(linha.split()[1])
    return float("-inf")


def _canais(arquivo):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries",
                        "stream=channels", "-of", "csv=p=0", str(arquivo)], capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    try:
        return int(r.stdout.strip().splitlines()[0])
    except (ValueError, IndexError):
        return 0


def correlacao_estereo(arquivo):
    """correlacao entre esquerdo e direito (+1 mono, 0 largo, <0 fase invertida)."""
    import numpy as np
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(arquivo), "-vn", "-ac", "2",
                                      "-ar", "16000", "-f", "f32le", "-"],
                                     capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)
    if not len(x):
        return None
    l, r = x[:, 0].astype(np.float64), x[:, 1].astype(np.float64)
    den = math.sqrt(float((l * l).sum()) * float((r * r).sum()))
    return float((l * r).sum() / den) if den > 0 else None


def teste_de_celular(mix, voz=None, cama=None, cama_volume=1.0, previa=None):
    """ouve o video como um celular e em mono, e diz o que quebrou.

    - mono: muita gente ouve com um alto-falante so; se o estereo perde mais
      de 3 dB somado em mono, ou se os canais estao em fase invertida, a
      musica some e a voz fica oca. Os 3 dB que todo estereo perde ao virar
      um canal so nao contam.
    - celular: com a voz e a cama separadas, mede quantos dB a cama fica
      abaixo da voz depois do filtro de celular. Musica com muito medio
      engole a fala ali, mesmo quando o fone mostra tudo certo.
    - `previa`: grava o mix pelo filtro de celular, para ouvir.
    Devolve {medidas, avisos}."""
    medidas, avisos = {}, []
    if _canais(mix) >= 2:
        estereo = lufs(mix)
        somado = _lufs_af(mix, "pan=mono|c0=0.5*c0+0.5*c1")
        perda = max(0.0, estereo - somado - MONO_BASE_DB)
        medidas["mono_perda_db"] = round(perda, 1)
        corr = correlacao_estereo(mix)
        medidas["correlacao"] = round(corr, 2) if corr is not None else None
        if perda > MONO_PERDA_MAX_DB:
            avisos.append(f"mono: o mix perde {perda:.1f} dB somado em mono (limite {MONO_PERDA_MAX_DB})")
        if corr is not None and corr < 0:
            avisos.append(f"mono: esquerdo e direito em fase invertida (correlacao {corr:.2f})")
    if voz and cama and Path(cama).exists() and cama_volume > 0:
        vol_db = 20 * math.log10(max(1e-6, cama_volume))
        cheio = lufs(voz) - (lufs(cama) + vol_db)
        no_celular = _lufs_af(voz, CELULAR) - (_lufs_af(cama, CELULAR) + vol_db)
        medidas["separacao_db"] = round(cheio, 1)
        medidas["separacao_celular_db"] = round(no_celular, 1)
        if no_celular < CELULAR_SEPARACAO_MIN_DB:
            avisos.append(f"celular: a cama fica so {no_celular:.1f} dB abaixo da voz no alto-falante "
                          f"do celular (minimo {CELULAR_SEPARACAO_MIN_DB}; no fone, {cheio:.1f}) — "
                          "abaixe a musica ou troque por uma com menos medio")
    if previa:
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(mix), "-vn", "-af", CELULAR,
                        "-c:a", "aac", "-b:a", "128k", str(previa)], check=True)
        medidas["previa"] = str(previa)
    return {"medidas": medidas, "avisos": avisos}
