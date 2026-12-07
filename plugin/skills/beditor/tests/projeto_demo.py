"""Um projeto `analise` pequeno e SINTÉTICO, para testar e medir o ajuste sem mídia de terceiros.

Tudo sai do ffmpeg (`lavfi`) e do Pillow: um take de teste com o desenho padrão do ffmpeg e um
tom no lugar da voz, uma faixa de música e um efeito feitos de seno, duas imagens de
acervo desenhadas aqui. Não há rosto: o rastreio vem pronto na cache (o contrato do
`visao.rastrear_rosto`), que é o que o render lê antes de qualquer motor.

    python3 projeto_demo.py <pasta> [--segundos 12]      # cria o projeto e diz o caminho

Usado por `test_ajustar.py` (ajuste de ponta a ponta) e por `prova_ajuste.py` (a medição
que vai para `referencias/eficiencia.md`).
"""
import json
import subprocess
import sys
from pathlib import Path

ESCRITOS = Path(__file__).resolve().parent.parent / "scripts"
sys.path.insert(0, str(ESCRITOS))
import oficina  # noqa: E402
import visao  # noqa: E402

FRASE = ("Este é um vídeo de teste. Ele não tem pessoas, só um desenho do ffmpeg. "
         "O ajuste muda um trecho e deixa o resto onde estava. "
         "A música baixa sem recompor nenhum quadro. "
         "O corpo do vídeo nunca é recodificado. "
         "Medir vale mais do que olhar.")


def _ff(*args):
    subprocess.run(["ffmpeg", "-y", "-nostdin", "-v", "error", *map(str, args)], check=True)


def _png(destino, cor, rotulo):
    from PIL import Image, ImageDraw
    im = Image.new("RGB", (1080, 640), cor)
    d = ImageDraw.Draw(im)
    for i in range(0, 640, 40):
        d.rectangle([0, i, 1080, i + 20], fill=tuple(min(255, c + 25) for c in cor))
    d.text((60, 280), rotulo, fill=(255, 255, 255))
    im.save(destino)


def criar(pasta, segundos=12):
    """Cria `pasta` com takes, acervo, música, efeito, dados.json, plano.json e a cache de rosto."""
    P = Path(pasta).resolve()
    for sub in ("takes", "acervo", "musica", "sfx", "edicao/oficina/rosto"):
        (P / sub).mkdir(parents=True, exist_ok=True)
    take = P / "takes" / "t1.mp4"
    _ff("-f", "lavfi", "-i", f"testsrc2=size=1080x1920:rate=30:duration={segundos}",
        "-f", "lavfi", "-i", f"sine=frequency=220:sample_rate=48000:duration={segundos}",
        "-af", "volume=0.4", "-c:v", "libx264", "-preset", "ultrafast", "-crf", "20", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-shortest", str(take))
    _ff("-f", "lavfi", "-i", f"sine=frequency=330:sample_rate=48000:duration={segundos + 5}",
        "-c:a", "aac", str(P / "musica" / "cama.m4a"))
    _ff("-f", "lavfi", "-i", "sine=frequency=880:sample_rate=48000:duration=0.4", str(P / "sfx" / "clique.wav"))
    _png(P / "acervo" / "prova.png", (30, 60, 120), "PROVA A")
    _png(P / "acervo" / "outra.png", (110, 40, 70), "PROVA B")

    ms = int(segundos * 1000)
    terco = ms // 3
    tabela = [{"take": "t1", "momento": f"M0{i + 1}", "brutoDe": i * terco, "brutoAte": (i + 1) * terco,
               "corteDe": i * terco, "corteAte": (i + 1) * terco, "folgaMs": 0, "folgaLimpa": False,
               "caudaCaladaMs": 0} for i in range(3)]
    palavras, t = [], 200
    for w in FRASE.split():
        if t + 380 > ms - 200:
            break
        palavras.append({"p": w, "de": t, "ate": t + 380})
        t += 430
    dados = {"takes": {"t1": {"arq": "takes/t1.mp4", "offsetMs": 0}}, "tabela": tabela, "palavras": palavras}
    (P / "edicao" / "dados.json").write_text(json.dumps(dados, ensure_ascii=False, indent=1), encoding="utf-8")

    plano = {
        "fontes": {"prova": {"arq": "acervo/prova.png", "tipo": "prova"},
                   "outra": {"arq": "acervo/outra.png", "tipo": "prova"}},
        "plano": {
            "M01": [{"tipo": "frase", "de": 1.0, "ate": 2.6, "linhas": ["teste de", "abertura"], "destaque": 1,
                     "porque": "abre o tema"},
                    {"fonte": "prova", "src": 0, "dur": 1.2, "de": 2.9, "ate": 3.8, "modo": 2, "porque": "prova A"}],
            "M02": [{"fonte": "outra", "src": 0, "dur": 1.5, "de": 5.0, "ate": 6.5, "modo": 3, "porque": "prova B"},
                    {"tipo": "frase", "de": 7.0, "ate": 7.8, "linhas": ["um ajuste", "por vez"], "destaque": 0,
                     "porque": "resume"}],
            "M03": [{"fonte": "prova", "src": 0, "dur": 1.5, "de": 9.0, "ate": 10.4, "modo": 2, "porque": "fecha"}],
        },
        "marcadores": [{"n": 1, "nome": "Primeira parte", "de": 4.1, "ate": 4.9}],
        "musicas": {"cama": {"arq": "musica/cama.m4a", "src": 0.0, "tipo": "trilha"}},
        "trilha": [["M01", "cama"]], "cruzada": 1.4, "ganho": 0.034,
        "efeitos": [{"id": "fx1", "arq": "sfx/clique.wav", "em": 2.9, "ganho": 0.5}],
    }
    (P / "edicao" / "plano.json").write_text(json.dumps(plano, ensure_ascii=False, indent=1), encoding="utf-8")

    # só para `--entrega`: a capa sai do A-roll limpo, o texto dela vem daqui
    (P / "publicacao.json").write_text(json.dumps({
        "video": "takes/t1.mp4", "fonteCapa": "takes/t1.mp4", "palavraChave": "ajuste",
        "redes": {"instagram": {"legenda": "Ajuste de vídeo sem refazer tudo. #teste #video #ajuste"}},
        "capa": {"linhas": ["ajuste", "sem refazer"], "destaque": "ajuste", "t": 1.0},
        "agendamento": {"quando": "2030-01-01T12:00:00", "fuso": "America/Sao_Paulo"},
    }, ensure_ascii=False, indent=1), encoding="utf-8")

    sufixo = "" if visao.motor() == "vision" else f"-{visao.motor()}"
    ident = oficina.identidade(take)
    amostras = [{"time": i * 0.25, "centerX": 0.5, "centerY": 0.36, "top": 0.28, "bottom": 0.44,
                 "width": 0.2, "height": 0.16, "confidence": 0.99} for i in range(int(segundos * 4) + 4)]
    (P / "edicao" / "oficina" / "rosto" / f"t1-{ident}{sufixo}.json").write_text(
        json.dumps(amostras), encoding="utf-8")
    return P


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("pasta")
    ap.add_argument("--segundos", type=int, default=12)
    a = ap.parse_args()
    print(criar(a.pasta, a.segundos))
