"""Mede o ajuste: quanto custa mudar uma coisa num vídeo já montado, contra refazer tudo.

    python3 prova_ajuste.py <pasta de trabalho> [--segundos 12] [--json]
    python3 prova_ajuste.py <pasta> --antes <scripts de uma versão antiga>   # só o motor, sem o ajustar.py

Usa o projeto sintético de `projeto_demo.py` (sem mídia de terceiros). Cada cenário é um ajuste
de um pedido de aluno; a medição é a mesma para todos:

- tempo de parede do comando inteiro;
- quadros recompostos: os quadros dos trechos que NÃO estavam na cache e foram gravados na rodada
  (conta os arquivos novos em `oficina/seg/` e lê o número de quadros de cada um com o ffprobe,
  então não depende do que o motor diz de si mesmo);
- se o corpo do vídeo foi recodificado (o hash dos trechos que já existiam não mudou).

O resultado vai para `referencias/eficiencia.md` (seção "Prova do ajuste").
"""
import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

AQUI = Path(__file__).resolve().parent
ESCRITOS = AQUI.parent / "scripts"
sys.path.insert(0, str(AQUI))
import projeto_demo  # noqa: E402


def _quadros(mp4):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets",
                        "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", str(mp4)],
                       capture_output=True, text=True)
    try:
        return int(r.stdout.strip().split(",")[0])
    except ValueError:
        return 0


def _segs(P):
    pasta = P / "edicao" / "oficina" / "seg"
    return {f.name: f.stat().st_mtime_ns for f in pasta.glob("*.mp4")} if pasta.exists() else {}


def _rodar(P, scripts, args, antes_ajustar=None):
    """Roda um comando e devolve o que ele custou."""
    antes = _segs(P)
    t0 = time.time()
    r = subprocess.run([sys.executable, str(scripts / args[0]), str(P), *args[1:]],
                       capture_output=True, text=True)
    seg = time.time() - t0
    depois = _segs(P)
    novos = [n for n in depois if n not in antes]
    reescritos = [n for n in antes if n in depois and depois[n] != antes[n]]
    pasta = P / "edicao" / "oficina" / "seg"
    quadros = sum(_quadros(pasta / n) for n in novos + reescritos)
    mestre = P / "edicao" / "master.mp4"
    return {"ok": r.returncode == 0, "s": round(seg, 1), "trechosNovos": len(novos), "trechosReescritos": len(reescritos),
            "quadrosRecompostos": quadros, "totalDeTrechos": len(depois),
            "master": _quadros(mestre) if mestre.exists() else 0,
            "saida": (r.stdout + r.stderr).strip().splitlines()[-3:] if r.returncode else []}


def _editar(P, fn):
    """Edita o plano.json direto (o que um motor sem ajustar.py obrigaria a fazer)."""
    f = P / "edicao" / "plano.json"
    plano = json.loads(f.read_text(encoding="utf-8"))
    fn(plano)
    f.write_text(json.dumps(plano, ensure_ascii=False, indent=1), encoding="utf-8")


def cenarios_ajustar():
    return [
        ("insert local: M02, cartão do modo 3 para o 2", ["ajustar.py", "--set", "M02_0.modo=2"]),
        ("insert local: M02, o cartão entra 0,3 s depois", ["ajustar.py", "--set", "M02_0.de=5.3", "--set", "M02_0.ate=6.8"]),
        ("volume da música: ganho 0,034 para 0,02", ["ajustar.py", "--set", "ganho=0.02"]),
        ("efeito sonoro: volume do clique 0,5 para 0,3", ["ajustar.py", "--set", "fx1.ganho=0.3"]),
        ("insert novo em M03 (antes de outro)", ["ajustar.py", "--adicionar", "M03",
                                                 json.dumps({"tipo": "frase", "de": 8.1, "ate": 8.8,
                                                             "linhas": ["mais um", "cartão"], "destaque": 1,
                                                             "porque": "prova"}, ensure_ascii=False)]),
        ("desfazer o ajuste anterior", ["ajustar.py", "--desfazer"]),
        ("entrega com capa no quadro 30", ["ajustar.py", "--set", "ganho=0.02", "--entrega", "30"]),
    ]


def medir(base, segundos, scripts_antigos=None):
    base = Path(base).resolve()
    base.mkdir(parents=True, exist_ok=True)
    stamp = time.strftime("%H%M%S")
    resultado = []

    def novo(nome):
        P = base / f"{nome}-{stamp}"
        projeto_demo.criar(P, segundos)
        return P

    if scripts_antigos:
        sc = Path(scripts_antigos).resolve()
        P = novo("antes")
        resultado.append(("primeira rodada (tudo é novo)", _rodar(P, sc, ["render_analise.py"])))
        passos = [
            ("insert local: M02, cartão do modo 3 para o 2",
             lambda p: p["plano"]["M02"][0].update(modo=2)),
            ("volume da música: ganho 0,034 para 0,02", lambda p: p.update(ganho=0.02)),
        ]
        for nome, fn in passos:
            _editar(P, fn)
            resultado.append((nome, _rodar(P, sc, ["render_analise.py"])))
        resultado.append(("refazer tudo (`--limpar`)", _rodar(P, sc, ["render_analise.py", "--limpar"])))
        return resultado

    P = novo("depois")
    resultado.append(("primeira rodada (tudo é novo)", _rodar(P, ESCRITOS, ["render_analise.py"])))
    for nome, args in cenarios_ajustar():
        resultado.append((nome, _rodar(P, ESCRITOS, args + ["--sem-folha"])))
    resultado.append(("refazer tudo (`--limpar`)", _rodar(P, ESCRITOS, ["render_analise.py", "--limpar"])))
    return resultado


def tabela(resultado):
    linhas = ["| cenário | tempo | trechos recompostos | quadros recompostos | % do vídeo |",
              "|---|---|---|---|---|"]
    total = max((r["master"] for _, r in resultado if r["master"]), default=1)
    for nome, r in resultado:
        n = r["trechosNovos"] + r["trechosReescritos"]
        linhas.append(f"| {nome} | {r['s']} s | {n} de {r['totalDeTrechos']} | {r['quadrosRecompostos']} | "
                      f"{100 * r['quadrosRecompostos'] / total:.0f}% |")
    return "\n".join(linhas)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("pasta")
    ap.add_argument("--segundos", type=int, default=12)
    ap.add_argument("--antes", metavar="SCRIPTS", help="pasta `scripts/` de uma versão antiga (mede só o motor)")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    res = medir(a.pasta, a.segundos, a.antes)
    print(json.dumps(res, ensure_ascii=False, indent=1) if a.json else tabela(res))
