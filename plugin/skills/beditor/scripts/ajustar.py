"""ajustar.py — o pedido de ajuste em UMA chamada: muda os itens, refaz só o que mudou, mede.

    python3 ajustar.py <projeto/> listar [--tipo insert|efeito|capitulo|musica|hook] [--json]
    python3 ajustar.py <projeto/> --set M03_1.ate=14.2 [--set ganho=0.02] [--remover M04_0]
                                  [--adicionar M05 '{"tipo":"frase","de":50,"ate":52,"linhas":["..."]}']
                                  [--ops ajuste.json] [--simular] [--entrega N] [--revisao]
    python3 ajustar.py <projeto/> --desfazer

É o único script de ajuste, para qualquer projeto do formato `analise`. Nada de script
novo por vídeo (`referencias/eficiencia.md`, desperdício nº 2).

Por que isto existe. Cada pedido de ajuste custava um ciclo de turnos: ler o `plano.json`
inteiro, achar o item, editar, rodar o render, vigiar, pedir a folha do vídeo todo. O
motor já refazia só o que mudou (`render_analise.py`, cache por conteúdo), mas o caminho
até ele não era endereçável. Aqui o plano é um dado com ENDEREÇOS:

  M03_1        um insert (cartão) de um momento — o `id` fica gravado no plano na primeira
               chamada, e não muda mais: pôr um cartão antes de outro não renomeia ninguém
  hook         a abertura                        cap2          o capítulo de número 2
  musica.vi    uma faixa da cama                 fx1           um efeito sonoro
  ganho, vozGanho, cruzada, trilha, grafia.PALAVRA   (a mistura e a grafia da legenda)

e cada ajuste é uma lista de operações sobre esses endereços. O script:

  1. compara o pedido com o plano que gerou o último vídeo (`oficina/plano-renderizado.json`)
     e diz o que mudou, em IMAGEM ou em ÁUDIO — ajuste de áudio (volume, música, efeito)
     nunca recompõe um quadro;
  2. com `--simular`, só conta quantos trechos e quadros o ajuste pede, sem compor nada;
  3. refaz os trechos afetados (chave de conteúdo: hash da receita de cada trecho) e junta o
     master por concatenação, sem recodificar o resto; `--entrega N` põe a capa na frente
     sem recodificar o corpo;
  4. MEDE: as seis linhas do QA, os quadros recompostos e uma folha pequena (quatro quadros)
     só do trecho que mudou — não do vídeo inteiro.

`--desfazer` volta ao plano do ajuste anterior; o master dele ainda está na cache, então
voltar custa zero quadros.

Ordem de segurança: o pedido é conferido INTEIRO antes de qualquer gravação (endereço, campo,
número, tempo e se cada arquivo citado existe). O `plano.json` só muda para renderizar e, se o
render falhar, volta byte a byte ao que era; o histórico (`ajustes.jsonl`) só avança depois de
o render terminar. `--simular` não grava nada, nem com `--desfazer`.

O que o ajuste NÃO cobre: mudar o corte (isso é `decupar.py`/`silencio.py`) e vídeos de
outros formatos, que não passam por `render_analise.py`.
"""
import argparse
import copy
import difflib
import json
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import oficina  # noqa: E402
# `render_analise` e `qa_analise` (numpy, Pillow, o desenho todo) só entram quando há render:
# `listar` e a conferência do pedido respondem em milissegundos sem eles.

# o que cada tipo de endereço aceita como campo (campo fora da lista é erro de digitação,
# e o render ignoraria em silêncio: ajuste que não faz nada com cara de ajuste feito)
CAMPOS = {
    "insert": {"de", "ate", "porque", "tipo", "fonte", "src", "dur", "modo", "linhas", "destaque",
               "altura", "paineis"},
    "efeito": {"arq", "em", "ganho", "src", "dur", "porque"},
    "hook": {"ateMs", "linhas", "destaque", "fonte", "src", "alto", "suavizar"},
    "capitulo": {"nome", "de", "ate"},
    "musica": {"arq", "src", "url", "titulo", "autor", "tipo", "porque"},
}
AUDIO = {"musicas", "trilha", "ganho", "vozGanho", "cruzada", "efeitos"}
NEUTRO = {"semCartao"}               # só vai para o provas.json: não muda pixel nem som
LIMITES = {"ganho": (0, 2), "vozGanho": (0, 4), "cruzada": (0, 10)}
HISTORICO = "ajustes.jsonl"


class ErroDeAjuste(SystemExit):
    """Pedido que não dá para aplicar: a mensagem diz o que corrigir."""

    def __init__(self, msg):
        super().__init__(f"!! {msg}")


# ---------------------------------------------------------------------------
# endereços
# ---------------------------------------------------------------------------
def atribuir_ids(plano):
    """Dá um `id` a cada insert e efeito que não tem. Devolve quantos ids novos.

    A posição só dá o PRIMEIRO nome (`M03_1`, o que o render já mostrava nos logs); depois de
    gravado ele é do item, e não da posição.
    """
    usados = {c["id"] for cs in plano.get("plano", {}).values() for c in cs if c.get("id")}
    usados |= {e["id"] for e in plano.get("efeitos", []) if e.get("id")}
    novos = 0
    for mid, cs in plano.get("plano", {}).items():
        for j, c in enumerate(cs):
            if c.get("id"):
                continue
            nome, k = f"{mid}_{j}", j
            while nome in usados:
                k += 1
                nome = f"{mid}_{k}"
            c["id"] = nome
            usados.add(nome)
            novos += 1
    for j, e in enumerate(plano.get("efeitos", [])):
        if e.get("id"):
            continue
        nome, k = f"fx{j + 1}", j + 1
        while nome in usados:
            k += 1
            nome = f"fx{k}"
        e["id"] = nome
        usados.add(nome)
        novos += 1
    return novos


def indice(plano):
    """id → (tipo, objeto, momento). Os ids dos inserts e dos efeitos vêm do plano."""
    idx = {}
    for mid, cs in plano.get("plano", {}).items():
        for c in cs:
            if c.get("id"):
                idx[c["id"]] = ("insert", c, mid)
    for e in plano.get("efeitos", []):
        if e.get("id"):
            idx[e["id"]] = ("efeito", e, None)
    for m in plano.get("marcadores", []):
        idx[f"cap{m['n']}"] = ("capitulo", m, None)
    if isinstance(plano.get("hook"), dict):
        idx["hook"] = ("hook", plano["hook"], None)
    for k, m in plano.get("musicas", {}).items():
        idx[f"musica.{k}"] = ("musica", m, None)
    return idx


def _valor(texto):
    """O lado direito de um `--set`: JSON quando for JSON (número, lista, true), senão o texto."""
    try:
        return json.loads(texto)
    except json.JSONDecodeError:
        return texto


def _parecidos(nome, opcoes):
    p = difflib.get_close_matches(nome, list(opcoes), n=4, cutoff=0.5)
    return f" Parecidos: {', '.join(p)}." if p else ""


def ler_ops(a):
    """Junta as operações do pedido, na ordem: --ops, --set, --remover, --adicionar.

    Forma normal de uma operação: {"op": "set"|"remover"|"adicionar", ...}.
    """
    ops = []
    if a.ops:
        texto = a.ops.strip()
        if texto.startswith(("[", "{")):
            bruto = texto
        else:
            try:
                bruto = Path(a.ops).read_text(encoding="utf-8")
            except OSError:
                raise ErroDeAjuste(f"--ops: não achei o arquivo «{a.ops}». Passe o JSON direto ou o caminho "
                                   f"de um arquivo com a lista de operações.")
        try:
            lista = json.loads(bruto)
        except json.JSONDecodeError as e:
            raise ErroDeAjuste(f"--ops não é JSON válido ({e}). Forma: "
                               f"[{{\"set\":\"ganho\",\"valor\":0.02}}, {{\"remover\":\"fx1\"}}]")
        for o in lista if isinstance(lista, list) else [lista]:
            if not isinstance(o, dict):
                raise ErroDeAjuste(f"--ops: cada operação é um objeto JSON; veio {json.dumps(o)[:80]}")
            if "set" in o:
                if "valor" not in o:
                    raise ErroDeAjuste(f"--ops: a operação set «{o['set']}» não tem `valor`: "
                                       f"{{\"set\":\"{o['set']}\",\"valor\":...}}")
                ops.append({"op": "set", "alvo": o["set"], "valor": o["valor"]})
            elif "remover" in o:
                ops.append({"op": "remover", "alvo": o["remover"]})
            elif "adicionar" in o:
                if not isinstance(o.get("item"), dict):
                    raise ErroDeAjuste(f"--ops: a operação adicionar «{o['adicionar']}» precisa de `item` "
                                       f"(um objeto com `de` e `ate`)")
                ops.append({"op": "adicionar", "momento": o["adicionar"], "item": o["item"]})
            else:
                raise ErroDeAjuste(f"operação sem set, remover nem adicionar: {json.dumps(o)[:120]}")
    for s in a.set or []:
        if "=" not in s:
            raise ErroDeAjuste(f"--set quer ALVO.CAMPO=VALOR (ex.: M03_1.ate=14.2); veio «{s}»")
        alvo, _, v = s.partition("=")
        ops.append({"op": "set", "alvo": alvo.strip(), "valor": _valor(v)})
    for r in a.remover or []:
        ops.append({"op": "remover", "alvo": r})
    for mid, js in a.adicionar or []:
        try:
            item = json.loads(js)
        except json.JSONDecodeError as e:
            raise ErroDeAjuste(f"--adicionar {mid}: o item não é JSON válido ({e})")
        if not isinstance(item, dict):
            raise ErroDeAjuste(f"--adicionar {mid}: o item é um objeto JSON com `de` e `ate`; veio {js[:60]}")
        ops.append({"op": "adicionar", "momento": mid, "item": item})
    return ops


def _resolver(alvo, plano, idx):
    """Devolve ("item", id, campo) | ("grafia", palavra, None) | ("raiz", chave, None)."""
    if alvo.startswith("grafia."):
        return ("grafia", alvo[len("grafia."):], None)
    # o maior id que abre o alvo: `musica.vi.src` → id `musica.vi`, campo `src`
    for i in sorted(idx, key=len, reverse=True):
        if alvo == i:
            return ("item", i, None)
        if alvo.startswith(i + "."):
            campo = alvo[len(i) + 1:]
            return ("item", i, campo)
    if "." in alvo:
        raise ErroDeAjuste(f"não achei o endereço «{alvo.split('.')[0]}».{_parecidos(alvo.split('.')[0], idx)} "
                           f"`ajustar.py <projeto> listar` mostra todos.")
    return ("raiz", alvo, None)


def aplicar(plano, ops, P=None):
    """Aplica as operações a uma CÓPIA do plano e devolve (plano novo, [o que cada uma fez]).

    Com `P` (a pasta do projeto), `validar` também confere que cada arquivo citado existe."""
    novo = copy.deepcopy(plano)
    atribuir_ids(novo)
    feitos = []
    for o in ops:
        idx = indice(novo)
        if o["op"] == "adicionar":
            mid, item = o["momento"], dict(o["item"])
            if mid not in novo.get("plano", {}):
                raise ErroDeAjuste(f"momento «{mid}» não existe no plano.{_parecidos(mid, novo.get('plano', {}))}")
            if not {"de", "ate"} <= set(item):
                raise ErroDeAjuste(f"o item novo precisa de `de` e `ate` (segundos da linha virtual): {json.dumps(item)[:120]}")
            if item.get("id") and item["id"] in idx:
                raise ErroDeAjuste(f"o id «{item['id']}» já existe no plano ({idx[item['id']][0]}): "
                                   f"o id é o endereço do item e não se repete. Tire o `id` do item novo "
                                   f"(ele sai sozinho) ou use outro.")
            novo["plano"][mid].append(item)
            atribuir_ids(novo)
            feitos.append({"alvo": item["id"], "acao": "adicionou", "tipo": "imagem"})
        elif o["op"] == "remover":
            tipo_i = idx.get(o["alvo"])
            if not tipo_i or tipo_i[0] not in ("insert", "efeito"):
                raise ErroDeAjuste(f"só dá para remover insert ou efeito; «{o['alvo']}» "
                                   f"{'não existe' if not tipo_i else 'é ' + tipo_i[0]}.{_parecidos(o['alvo'], idx)}")
            tipo, obj, mid = tipo_i
            if tipo == "insert":
                novo["plano"][mid].remove(obj)
            else:
                novo["efeitos"].remove(obj)
            feitos.append({"alvo": o["alvo"], "acao": "removeu", "tipo": "imagem" if tipo == "insert" else "áudio"})
        else:
            tipo_r, ref, campo = _resolver(o["alvo"], novo, idx)
            valor = o["valor"]
            if tipo_r == "grafia":
                novo.setdefault("grafias", {})[ref] = valor
                feitos.append({"alvo": f"grafia.{ref}", "acao": f"=«{valor}»", "tipo": "imagem"})
            elif tipo_r == "raiz":
                if ref in ("plano", "efeitos", "marcadores", "musicas", "fontes", "hook"):
                    raise ErroDeAjuste(f"«{ref}» é uma coleção; endereçe o item (ex.: {ref}.CAMPO ou um id). "
                                       f"`listar` mostra os ids.")
                if ref in LIMITES and not (isinstance(valor, (int, float)) and LIMITES[ref][0] <= valor <= LIMITES[ref][1]):
                    lo, hi = LIMITES[ref]
                    raise ErroDeAjuste(f"{ref} aceita número entre {lo} e {hi}; veio {valor!r}")
                novo[ref] = valor
                feitos.append({"alvo": ref, "acao": f"={json.dumps(valor, ensure_ascii=False)[:40]}",
                               "tipo": "áudio" if ref in AUDIO else ("nota" if ref in NEUTRO else "imagem")})
            else:
                tipo, obj, _ = idx[ref]
                if campo is None:
                    raise ErroDeAjuste(f"«{ref}» é um item: diga o campo (ex.: {ref}.{sorted(CAMPOS[tipo])[0]}=…). "
                                       f"Campos de {tipo}: {', '.join(sorted(CAMPOS[tipo]))}.")
                if campo == "id":
                    raise ErroDeAjuste("o id não muda: ele é o endereço do item")
                if campo not in obj and campo not in CAMPOS[tipo]:
                    raise ErroDeAjuste(f"«{campo}» não é campo de {tipo} ({ref}).{_parecidos(campo, CAMPOS[tipo] | set(obj))} "
                                       f"Campos: {', '.join(sorted(CAMPOS[tipo]))}.")
                obj[campo] = valor
                feitos.append({"alvo": f"{ref}.{campo}", "acao": f"={json.dumps(valor, ensure_ascii=False)[:40]}",
                               "tipo": "áudio" if tipo in ("efeito", "musica") else "imagem"})
    validar(novo, P)
    return novo, feitos


def _arquivo_existe(P, arq):
    """Mesma resolução de `render_analise.carregar`: `midia:` na midiateca, relativo à pasta do projeto."""
    if str(arq).startswith("midia:"):
        pasta = oficina.pasta("midia", obrigatoria=False)
        return pasta is not None and (pasta / str(arq)[len("midia:"):]).exists()
    p = Path(str(arq))
    return (p if p.is_absolute() else Path(P) / p).exists()


def _conferir_arquivos(plano, P):
    """Todo arquivo que o render abre tem de existir ANTES de gravar qualquer coisa."""
    itens = [(f"fonte «{k}»", f) for k, f in plano.get("fontes", {}).items()]
    itens += [(f"musica.{k}", m) for k, m in plano.get("musicas", {}).items()]
    itens += [(e.get("id", "efeito"), e) for e in plano.get("efeitos", [])]
    for nome, o in itens:
        if not isinstance(o, dict) or not o.get("arq"):
            raise ErroDeAjuste(f"{nome}: falta o `arq` (o arquivo de mídia)")
        if not _arquivo_existe(P, o["arq"]):
            raise ErroDeAjuste(f"{nome}: o arquivo «{o['arq']}» não existe (caminho relativo à pasta do "
                               f"projeto, absoluto, ou `midia:...` da midiateca). Nada foi gravado.")


def _conferir_fonte(plano, fonte, quem):
    # cada nome de `popups` também é fonte: o render o acrescenta a `fontes` antes de montar os pedidos
    validas = set(plano.get("fontes") or {}) | set(plano.get("popups") or {})
    if not isinstance(fonte, str) or fonte not in validas:
        raise ErroDeAjuste(f"{quem}: a fonte tem de ser o nome de uma entrada de `fontes` ou de `popups`; "
                           f"veio {fonte!r}.{_parecidos(fonte, validas) if isinstance(fonte, str) else ''}")


def validar(plano, P=None):
    """Confere o que o render só descobriria depois de compor: tempos, números e arquivos."""
    for mid, cs in plano.get("plano", {}).items():
        for c in cs:
            de, ate = c.get("de"), c.get("ate")
            if not all(isinstance(x, (int, float)) for x in (de, ate)) or ate <= de:
                raise ErroDeAjuste(f"{c.get('id')}: `de` e `ate` têm de ser números com ate > de "
                                   f"(segundos da linha virtual); veio de={de!r} ate={ate!r}")
            tipo = c.get("tipo", "clipe")
            if tipo == "clipe":
                for k in ("fonte", "src", "dur"):
                    if k not in c:
                        raise ErroDeAjuste(f"{c.get('id')}: clipe sem `{k}`")
            fontes_citadas = []
            if tipo in ("clipe", "logo"):
                fontes_citadas = [c.get("fonte")]
            elif tipo == "triptico":
                paineis = c.get("paineis")
                if not isinstance(paineis, list) or not all(isinstance(p, (list, tuple)) and len(p) == 3
                                                            for p in paineis):
                    raise ErroDeAjuste(f"{c.get('id')}: `paineis` é uma lista de [fonte, src, dur]; "
                                       f"veio {paineis!r}")
                fontes_citadas = [p[0] for p in paineis]
            for f in fontes_citadas:
                _conferir_fonte(plano, f, c.get("id"))
    if isinstance(plano.get("hook"), dict) and plano["hook"].get("fonte") is not None:
        _conferir_fonte(plano, plano["hook"]["fonte"], "hook")
    for e in plano.get("efeitos", []):
        if not isinstance(e.get("em"), (int, float)) or e["em"] < 0:
            raise ErroDeAjuste(f"{e.get('id')}: `em` tem de ser número ≥ 0 (segundos da linha virtual)")
    for k, (lo, hi) in LIMITES.items():
        if k in plano and not (isinstance(plano[k], (int, float)) and lo <= plano[k] <= hi):
            raise ErroDeAjuste(f"{k} aceita número entre {lo} e {hi}; veio {plano[k]!r}")
    if P is not None:
        _conferir_arquivos(plano, P)


# ---------------------------------------------------------------------------
# o que mudou, desde o último vídeo
# ---------------------------------------------------------------------------
def impacto(antes, depois):
    """Compara o plano que gerou o último vídeo com o novo: {"imagem": [...], "áudio": [...]}.

    Cada linha: {"alvo", "acao", "de", "ate"} (os tempos, quando o item os tem, para dizer
    onde olhar). Campo que não é pixel nem som (`porque`, `semCartao`) fica em "nota".
    """
    if antes is None:
        return {"imagem": [], "áudio": [], "nota": [], "primeira": True}
    antes = copy.deepcopy(antes)
    atribuir_ids(antes)
    ia, id_ = indice(antes), indice(depois)
    saida = {"imagem": [], "áudio": [], "nota": []}

    def tempos(*objs):
        de = [o.get("de") for o in objs if o and isinstance(o.get("de"), (int, float))]
        ate = [o.get("ate") for o in objs if o and isinstance(o.get("ate"), (int, float))]
        return (min(de), max(ate)) if de and ate else (None, None)

    def ruido(a, b, tipo):
        """O quanto muda do que é pixel/som: tira `porque` (só vai para o provas.json) e, na faixa
        de música, a ficha de crédito (`url`, `titulo`, `autor`), que o render não lê."""
        fora = {"porque"} | ({"url", "titulo", "autor"} if tipo == "musica" else set())
        x = {k: v for k, v in a.items() if k not in fora}
        y = {k: v for k, v in b.items() if k not in fora}
        return x != y

    for i in sorted(set(ia) | set(id_)):
        tipo = (id_.get(i) or ia.get(i))[0]
        grupo = "áudio" if tipo in ("efeito", "musica") else "imagem"
        if i not in ia:
            de, ate = tempos(id_[i][1])
            saida[grupo].append({"alvo": i, "acao": "novo", "de": de, "ate": ate})
        elif i not in id_:
            de, ate = tempos(ia[i][1])
            saida[grupo].append({"alvo": i, "acao": "removido", "de": de, "ate": ate})
        elif ia[i][1] != id_[i][1]:
            de, ate = tempos(ia[i][1], id_[i][1])
            if ruido(ia[i][1], id_[i][1], tipo):
                saida[grupo].append({"alvo": i, "acao": "mudou", "de": de, "ate": ate})
            else:
                saida["nota"].append({"alvo": i, "acao": "só `porque` ou crédito"})
    # o resto da raiz: tudo o que não é coleção endereçada acima
    for k in sorted(set(antes) | set(depois)):
        if k in ("plano", "efeitos", "marcadores", "hook", "musicas"):
            continue
        if antes.get(k) != depois.get(k):
            grupo = "áudio" if k in AUDIO else ("nota" if k in NEUTRO else "imagem")
            linha = {"alvo": k, "acao": "mudou", "de": None, "ate": None}
            if k == "grafias":
                antes_g, depois_g = antes.get(k, {}), depois.get(k, {})
                for p in sorted({p for p in set(antes_g) | set(depois_g) if antes_g.get(p) != depois_g.get(p)}):
                    saida["imagem"].append({"alvo": f"grafia.{p}", "acao": "mudou", "de": None, "ate": None})
                continue
            saida[grupo].append(linha)
    return saida


def descrever(imp):
    """As linhas de texto do que o ajuste toca (curtas: é o que a Sofia lê)."""
    if imp.get("primeira"):
        return ["sem vídeo anterior: o plano inteiro conta como novo"]
    out = []
    for g in ("imagem", "áudio"):
        for it in imp[g]:
            t = f" ({it['de']:g}–{it['ate']:g}s)" if it.get("de") is not None else ""
            out.append(f"{g}: {it['alvo']} {it['acao']}{t}")
    for it in imp["nota"]:
        out.append(f"nota: {it['alvo']} {it['acao']} (não muda imagem nem som)")
    if not out:
        out.append("nada mudou em relação ao último vídeo")
    return out


# ---------------------------------------------------------------------------
# listar
# ---------------------------------------------------------------------------
def _resumo(tipo, o):
    if tipo == "insert":
        t = o.get("tipo", "clipe")
        if t == "frase":
            r = " / ".join(o.get("linhas", []))[:48]
        elif t == "triptico":
            r = f"{len(o.get('paineis', []))} painéis"
        elif t == "logo":
            r = f"logo {o.get('fonte')}"
        else:
            r = f"{o.get('fonte')} src={o.get('src')} dur={o.get('dur')} modo={o.get('modo')}"
        return t, r
    if tipo == "efeito":
        return "efeito", f"{Path(o['arq']).name} ganho={o.get('ganho', 1.0)}"
    if tipo == "hook":
        return "hook", " / ".join(o.get("linhas", []))[:48] + f" até {o.get('ateMs')}ms"
    if tipo == "capitulo":
        return "capitulo", o.get("nome", "")
    return "musica", f"{Path(o['arq']).name} src={o.get('src')}"


def listar(plano, tipo=None, como_json=False):
    linhas = []
    idx = indice(plano)
    for i, (t, o, mid) in idx.items():
        if tipo and t != tipo:
            continue
        sub, resumo = _resumo(t, o)
        if t == "hook":
            tempo = f"0–{o.get('ateMs', 0) / 1000:g}"
        elif t == "efeito":
            tempo = f"em {o['em']:g}"
        elif "de" in o and "ate" in o:
            tempo = f"{o['de']:g}–{o['ate']:g}"
        else:
            tempo = "-"
        linhas.append({"id": i, "tipo": sub, "momento": mid, "tempo": tempo, "resumo": resumo})
    raiz = {k: plano[k] for k in ("ganho", "vozGanho", "cruzada", "trilha") if k in plano}
    if como_json:
        print(json.dumps({"itens": linhas, "raiz": raiz, "grafias": plano.get("grafias", {})},
                         ensure_ascii=False, indent=1))
        return linhas
    larg = max([len(l["id"]) for l in linhas] + [4])
    for l in linhas:
        print(f"{l['id']:<{larg}}  {l['tipo']:<9} {l['tempo']:<12} {l['resumo']}")
    if not tipo:
        if raiz:
            print("mistura: " + " · ".join(f"{k}={json.dumps(v, ensure_ascii=False)}" for k, v in raiz.items()))
        if plano.get("grafias"):
            print("grafias: " + " · ".join(f"{k}→{v}" for k, v in plano["grafias"].items()))
    return linhas


# ---------------------------------------------------------------------------
# execução
# ---------------------------------------------------------------------------
def _ler(p):
    try:
        return json.loads(Path(p).read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        raise ErroDeAjuste(f"{p} não é JSON válido ({e}). Nada foi alterado: corrija o arquivo "
                           f"(ou volte a versão anterior dele) e rode de novo.")


def _gravar_bytes(destino, bruto):
    """Grava por arquivo `.parcial` e `replace`: o destino nunca fica pela metade."""
    tmp = destino.with_suffix(destino.suffix + ".parcial")
    tmp.write_bytes(bruto)
    tmp.replace(destino)


def _gravar_plano(ed, plano):
    _gravar_bytes(ed / "plano.json", json.dumps(plano, ensure_ascii=False, indent=1).encode("utf-8"))


def _com_ids(plano):
    """Uma cópia do plano com os ids atribuídos: é a forma em que o plano entra no histórico."""
    p = copy.deepcopy(plano)
    atribuir_ids(p)
    return p


def _quadros_da_folha(trechos, n=4):
    """Segundos do master para a folha pequena: `n` pontos repartidos só pelos trechos refeitos."""
    total = sum(t["ateS"] - t["deS"] for t in trechos)
    if not trechos or total <= 0:
        return []
    out = []
    for i in range(n):
        alvo = total * (i + 0.5) / n
        for t in trechos:
            d = t["ateS"] - t["deS"]
            if alvo <= d:
                out.append(round(t["deS"] + alvo, 3))
                break
            alvo -= d
    return sorted(set(out))


def _args_render(a):
    return argparse.Namespace(paralelo=a.paralelo or oficina.nucleos(), revisao=a.revisao, entrega=a.entrega,
                        recodificar=False, limpar=False, contar=False, sem_aviso=True)


def _historico(of):
    arq = of / HISTORICO
    if not arq.exists():
        return []
    return [json.loads(l) for l in arq.read_text(encoding="utf-8").splitlines() if l.strip()]


def _registrar(of, plano, ops, feitos):
    (of / "planos").mkdir(parents=True, exist_ok=True)
    k = oficina.chave(plano)
    (of / "planos" / f"{k}.json").write_text(json.dumps(plano, ensure_ascii=False), encoding="utf-8")
    h = _historico(of)
    if h and h[-1]["plano"] == k:
        return k
    with open(of / HISTORICO, "a", encoding="utf-8") as fh:
        fh.write(json.dumps({"quando": time.strftime("%Y-%m-%d %H:%M:%S"), "plano": k,
                             "feitos": [f"{f['alvo']} {f['acao']}" for f in feitos]},
                            ensure_ascii=False) + "\n")
    return k


def executar(a):
    P = Path(a.projeto).resolve()
    ed, of = P / "edicao", P / "edicao" / "oficina"
    if not (ed / "plano.json").exists() or not (ed / "dados.json").exists():
        raise ErroDeAjuste(f"{ed} não tem plano.json e dados.json: este script ajusta um projeto do formato "
                           f"`analise` que já foi montado (`/sofia-estrategista:editar-analise`).")
    if not 1 <= a.quadros <= 8:
        raise ErroDeAjuste(f"--quadros vai de 1 a 8 (a folha do trecho é pequena de propósito); veio {a.quadros}")
    plano_bruto = (ed / "plano.json").read_bytes()
    plano = _ler(ed / "plano.json")

    if a.comando == "listar":
        novos = atribuir_ids(plano)
        if novos:
            _gravar_plano(ed, plano)
            print(f"({novos} id(s) novo(s) gravado(s) no plano.json: o endereço de cada item não muda mais)")
        listar(plano, a.tipo, a.json)
        return 0

    if a.desfazer:
        h = _historico(of)
        if len(h) < 2:
            raise ErroDeAjuste("não há ajuste anterior para desfazer (o histórico guarda um plano por vídeo gerado)")
        alvo = of / "planos" / f"{h[-2]['plano']}.json"
        if not alvo.exists():
            raise ErroDeAjuste(f"o plano anterior ({alvo.name}) sumiu da oficina")
        novo = _ler(alvo)
        validar(novo, P)
        feitos = [{"alvo": "plano", "acao": f"voltou ao de {h[-2]['quando']}", "tipo": "imagem"}]
        # o histórico só encolhe DEPOIS de o render terminar (e nunca em --simular)
        historico_depois = h[:-1]
        ops = []
    else:
        historico_depois = None
        ops = ler_ops(a)
        if not ops:
            raise ErroDeAjuste("nada a ajustar: passe --set, --remover, --adicionar ou --ops "
                               "(`listar` mostra os endereços)")
        novo, feitos = aplicar(plano, ops, P)

    antes = _ler(of / "plano-renderizado.json") if (of / "plano-renderizado.json").exists() else None
    imp = impacto(antes, novo)
    print("ajuste: " + " · ".join(f"{f['alvo']} {f['acao']}" for f in feitos))
    for linha in descrever(imp):
        print("  " + linha)

    import qa_analise
    import render_analise
    if a.simular:
        cfg = render_analise.carregar(P, plano=copy.deepcopy(novo))
        ra = _args_render(a)
        ra.contar = True
        d = render_analise._renderizar(ra, cfg)
        print(f"simulação: {d['quadrosRecompostos']} de {d['quadros']} quadros a compor em {d['aCompor']} de "
              f"{d['segmentos']} trechos · áudio: {'só a mistura, se mudou' if imp.get('áudio') else 'da cache'} "
              f"· nada foi gravado")
        return 0

    # o pedido já passou na conferência inteira; só agora o plano.json muda, e volta ao que era se o
    # render falhar (o render lê o plano.json do disco: por isso ele precisa estar gravado)
    _gravar_plano(ed, novo)
    t0 = time.time()
    try:
        cfg = render_analise.carregar(P)
        with oficina.Cronometro(of, "ajustar", args={"ops": [f"{f['alvo']} {f['acao']}" for f in feitos],
                                                     "entrega": a.entrega}) as cron:
            d = render_analise._renderizar(_args_render(a), cfg)
            cron.extra.update(quadrosRecompostos=d["quadrosRecompostos"], segmentos=d["segmentos"],
                              total_s=d["total_s"])
    except BaseException as e:
        _gravar_bytes(ed / "plano.json", plano_bruto)
        if isinstance(e, (SystemExit, KeyboardInterrupt)):
            raise
        raise ErroDeAjuste(f"o render falhou e o plano.json voltou ao que era antes do ajuste "
                           f"({type(e).__name__}: {str(e)[:300]}). O projeto segue ajustável.")
    # só com o vídeo pronto o histórico avança. A base (o vídeo de antes) entra se o último ponto do
    # histórico não for ele: cobre o histórico vazio e um render feito fora do ajustar.py
    base = _com_ids(antes if antes is not None else plano)
    if historico_depois is not None:
        (of / HISTORICO).write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in historico_depois),
                                    encoding="utf-8")
    else:
        h = _historico(of)
        if not h or h[-1]["plano"] != oficina.chave(base):
            _registrar(of, base, [], [{"alvo": "vídeo anterior", "acao": "base"}])
    _registrar(of, novo, ops, feitos)

    et = d["etapas"]
    seg = et.get("segmentos", {})
    aud = et.get("audio", {})
    pct = 100 * d["quadrosRecompostos"] / max(1, d["quadros"])
    print(f"refeito: {seg.get('refeitos', 0)} de {d['segmentos']} trechos · {d['quadrosRecompostos']} de "
          f"{d['quadros']} quadros ({pct:.0f}%) · áudio refeito: {aud.get('refeitos', 0)} de 2 peças "
          f"(voz, mistura) · {time.time() - t0:.1f}s no total")
    master = ed / "master.mp4"
    qa_analise._medir(argparse.Namespace(folha=False, trecho=None, quadros=4, comparar=None), ed, of, master)
    if d["trechos"] and not a.sem_folha:
        secs = _quadros_da_folha(d["trechos"], a.quadros)
        if secs:
            saida = qa_analise.folha_de_segundos(master, secs, of / "ajuste" / "folha.jpg")
            span = ", ".join(f"{t['deS']:g}–{t['ateS']:g}s" for t in d["trechos"][:4])
            print(f"folha do trecho que mudou ({len(secs)} quadros, {span}): {saida}")
    elif not d["trechos"]:
        print("imagem: nenhum quadro foi recomposto" + (" (só o áudio mudou)" if imp.get("áudio") else ""))
    return 0


def main():
    ap = argparse.ArgumentParser(description="ajuste de um vídeo do formato analise, em uma chamada")
    ap.add_argument("projeto")
    ap.add_argument("comando", nargs="?", choices=["listar"], help="`listar` mostra os endereços do plano")
    ap.add_argument("--tipo", choices=["insert", "efeito", "capitulo", "musica", "hook"],
                    help="com listar: só este tipo")
    ap.add_argument("--json", action="store_true", help="com listar: saída em JSON")
    ap.add_argument("--set", action="append", metavar="ALVO.CAMPO=VALOR",
                    help="muda um campo (ex.: M03_1.ate=14.2, ganho=0.02, grafia.Samadri='San Andreas')")
    ap.add_argument("--remover", action="append", metavar="ID", help="tira um insert ou efeito")
    ap.add_argument("--adicionar", action="append", nargs=2, metavar=("MOMENTO", "ITEM_JSON"),
                    help="põe um insert novo no momento (o id sai sozinho)")
    ap.add_argument("--ops", metavar="JSON|ARQUIVO", help="lista de operações: [{\"set\":\"ganho\",\"valor\":0.02}, …]")
    ap.add_argument("--desfazer", action="store_true", help="volta ao plano do ajuste anterior")
    ap.add_argument("--simular", action="store_true", help="só conta o custo; não grava nem compõe")
    ap.add_argument("--entrega", type=int, default=None, metavar="QUADRO",
                    help="gera também edicao/entrega/master-final.mp4 com a capa (sem recodificar o corpo)")
    ap.add_argument("--revisao", action="store_true", help="também escreve edicao/revisao.mp4")
    ap.add_argument("--paralelo", type=int, default=None)
    ap.add_argument("--quadros", type=int, default=4, help="quadros da folha do trecho (1 a 8)")
    ap.add_argument("--sem-folha", action="store_true", help="não gera a folha do trecho")
    a = ap.parse_args()
    sys.exit(executar(a))


if __name__ == "__main__":
    import plataforma  # noqa: F401 — console em UTF-8 no Windows
    main()
