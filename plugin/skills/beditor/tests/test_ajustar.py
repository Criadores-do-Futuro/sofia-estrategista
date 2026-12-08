"""Ajustar sem refazer o vídeo inteiro.

O que se tranca:
- o plano é dado endereçável: cada insert e efeito tem um `id` que NÃO muda quando se põe
  outro item antes dele;
- um ajuste muda só os itens afetados e o `impacto` diz de que tipo é (imagem, áudio, nota);
- de ponta a ponta, num projeto sintético (sem mídia de terceiros):
  * volume da música e efeito sonoro não recompõem nenhum quadro, e o vídeo do master
    sai byte a byte igual (o corpo nunca é recodificado);
  * um insert local recompõe só o trecho dele;
  * `--desfazer` volta ao vídeo anterior sem compor nada;
  * `--simular` conta o custo e não grava;
  * a capa de `--entrega` entra como um trecho a mais e o corpo não é recodificado;
  * endereço errado não grava nada e diz os parecidos.

Os testes de ponta a ponta precisam de ffmpeg e Pillow; sem eles, são pulados.
"""
import argparse
import contextlib
import copy
import io
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

AQUI = Path(__file__).resolve().parent
ESCRITOS = AQUI.parent / "scripts"
sys.path.insert(0, str(ESCRITOS))
sys.path.insert(0, str(AQUI))

import ajustar  # noqa: E402

PLANO = {
    "fontes": {"prova": {"arq": "acervo/prova.png", "tipo": "prova"}},
    "plano": {
        "M01": [{"tipo": "frase", "de": 1.0, "ate": 2.0, "linhas": ["a", "b"], "porque": "abre"},
                {"fonte": "prova", "src": 0, "dur": 1.0, "de": 3.0, "ate": 4.0, "modo": 2}],
        "M02": [{"fonte": "prova", "src": 0, "dur": 1.0, "de": 5.0, "ate": 6.0, "modo": 3}],
    },
    "marcadores": [{"n": 1, "nome": "Parte um", "de": 4.1, "ate": 4.9}],
    "musicas": {"cama": {"arq": "musica/cama.m4a", "src": 0.0}},
    "trilha": [["M01", "cama"]], "cruzada": 1.4, "ganho": 0.034,
    "efeitos": [{"arq": "sfx/clique.wav", "em": 2.9, "ganho": 0.5}],
}


def _ops(**kw):
    return [{"op": "set", "alvo": k.replace("__", "."), "valor": v} for k, v in kw.items()]


class TestEnderecos(unittest.TestCase):
    def test_todo_item_ganha_id_e_o_id_nao_anda(self):
        p = copy.deepcopy(PLANO)
        self.assertEqual(ajustar.atribuir_ids(p), 4)
        antes = {c["id"]: c for cs in p["plano"].values() for c in cs}
        self.assertEqual(sorted(antes), ["M01_0", "M01_1", "M02_0"])
        self.assertEqual(p["efeitos"][0]["id"], "fx1")
        # item novo no começo do momento: os outros mantêm o nome
        p["plano"]["M01"].insert(0, {"tipo": "frase", "de": 0.2, "ate": 0.9, "linhas": ["x"]})
        ajustar.atribuir_ids(p)
        depois = {c["id"]: c for cs in p["plano"].values() for c in cs}
        for i, c in antes.items():
            self.assertIs(depois[i], c, f"{i} mudou de dono")
        self.assertEqual(len(depois), 4)

    def test_ids_ja_gravados_nao_sao_refeitos(self):
        p = copy.deepcopy(PLANO)
        ajustar.atribuir_ids(p)
        self.assertEqual(ajustar.atribuir_ids(p), 0)

    def test_adicionar_nao_renomeia_os_vizinhos(self):
        novo, feitos = ajustar.aplicar(PLANO, [{"op": "adicionar", "momento": "M01",
                                                 "item": {"tipo": "frase", "de": 0.2, "ate": 0.9, "linhas": ["x"]}}])
        ids = [c["id"] for c in novo["plano"]["M01"]]
        self.assertEqual(ids[:2], ["M01_0", "M01_1"])
        self.assertEqual(len(set(ids)), 3)
        self.assertEqual(feitos[0]["acao"], "adicionou")


class TestAplicar(unittest.TestCase):
    def test_muda_so_o_campo_pedido_e_nao_mexe_no_original(self):
        novo, _ = ajustar.aplicar(PLANO, _ops(M02_0__modo=2))
        self.assertEqual(novo["plano"]["M02"][0]["modo"], 2)
        self.assertEqual(PLANO["plano"]["M02"][0]["modo"], 3)
        iguais = {k: novo[k] == PLANO[k] for k in ("fontes", "marcadores", "musicas", "trilha", "ganho")}
        self.assertTrue(all(iguais.values()), iguais)

    def test_remover_insert_e_efeito(self):
        novo, _ = ajustar.aplicar(PLANO, [{"op": "remover", "alvo": "M01_1"}, {"op": "remover", "alvo": "fx1"}])
        self.assertEqual([c["id"] for c in novo["plano"]["M01"]], ["M01_0"])
        self.assertEqual(novo["efeitos"], [])

    def test_endereco_errado_diz_os_parecidos(self):
        with self.assertRaises(ajustar.ErroDeAjuste) as e:
            ajustar.aplicar(PLANO, _ops(M02_9__modo=2))
        self.assertIn("M02_9", str(e.exception))
        self.assertIn("M02_0", str(e.exception))

    def test_campo_inventado_nao_passa_em_silencio(self):
        with self.assertRaises(ajustar.ErroDeAjuste) as e:
            ajustar.aplicar(PLANO, _ops(M02_0__mdo=2))
        self.assertIn("Campos", str(e.exception))

    def test_numeros_e_tempos_sao_conferidos_antes_de_compor(self):
        for ops in (_ops(ganho=9), _ops(M01_1__ate=2.0), _ops(M01_1__fonte="nao-existe"), _ops(fx1__em=-1)):
            with self.assertRaises(ajustar.ErroDeAjuste, msg=ops):
                ajustar.aplicar(PLANO, ops)

    def test_fonte_de_hook_triptico_e_logo_tambem_e_conferida_antes_de_compor(self):
        base = copy.deepcopy(PLANO)
        base["hook"] = {"ateMs": 1500, "linhas": ["a", "b"], "destaque": 0, "fonte": "prova", "src": 0}
        base["plano"]["M01"][1].update(tipo="triptico", paineis=[["prova", 0, 1.0]] * 3)
        base["plano"]["M01"][1].pop("fonte"), base["plano"]["M01"][1].pop("src"), base["plano"]["M01"][1].pop("dur")
        base["plano"]["M02"][0].update(tipo="logo")
        ajustar.aplicar(base, _ops(ganho=0.02))                       # tudo certo: passa
        ruins = [(_ops(hook__fonte="nao-existe"), "hook"),
                 (_ops(M01_1__paineis=[["prova", 0, 1.0], ["nao-existe", 0, 1.0], ["prova", 0, 1.0]]), "M01_1"),
                 (_ops(M01_1__paineis="prova"), "paineis"),
                 (_ops(M02_0__fonte="nao-existe"), "M02_0")]
        for ops, quem in ruins:
            with self.assertRaises(ajustar.ErroDeAjuste, msg=ops) as e:
                ajustar.aplicar(base, ops)
            self.assertIn(quem, str(e.exception))

    @staticmethod
    def _plano_com_popup():
        """Cada nome de `popups` também é fonte: o render o acrescenta a `fontes` antes de montar os pedidos."""
        p = copy.deepcopy(PLANO)
        p["popups"] = {"manchetes_popup": {"itens": ["a"], "dur": 1.0, "cada": 0.5}}
        p["hook"] = {"ateMs": 1500, "linhas": ["a", "b"], "destaque": 0, "fonte": "manchetes_popup", "src": 0}
        p["plano"]["M01"][1]["fonte"] = "manchetes_popup"                                       # clipe
        p["plano"]["M02"][0].update(tipo="triptico", paineis=[["manchetes_popup", 0, 1.0]] * 3)  # tríptico
        p["plano"]["M02"][0].pop("fonte"), p["plano"]["M02"][0].pop("src"), p["plano"]["M02"][0].pop("dur")
        p["plano"]["M02"].append({"tipo": "logo", "fonte": "manchetes_popup", "de": 7.0, "ate": 8.0})  # logo
        return p

    def test_fonte_que_e_popup_do_plano_e_aceita_no_ajuste(self):
        base = self._plano_com_popup()
        ajustar.validar(base)
        ajustar.aplicar(base, _ops(ganho=0.02))
        ajustar.aplicar(base, _ops(M01_1__fonte="manchetes_popup"))
        with self.assertRaises(ajustar.ErroDeAjuste) as e:                  # sem popup com esse nome: segue recusando
            ajustar.aplicar(base, _ops(hook__fonte="manchetes_popup_2"))
        self.assertIn("popups", str(e.exception))

    def test_fonte_que_e_popup_do_plano_e_aceita_no_desfazer(self):
        import render_analise
        from unittest import mock

        class Chegou(Exception):
            pass

        with tempfile.TemporaryDirectory() as t:
            P = Path(t)
            for f in ("acervo/prova.png", "musica/cama.m4a", "sfx/clique.wav"):
                (P / f).parent.mkdir(parents=True, exist_ok=True)
                (P / f).write_bytes(b"x")
            of = P / "edicao" / "oficina"
            (of / "planos").mkdir(parents=True)
            (P / "edicao" / "dados.json").write_text("{}", encoding="utf-8")
            (P / "edicao" / "plano.json").write_text(json.dumps(PLANO), encoding="utf-8")
            anterior = self._plano_com_popup()
            k = ajustar.oficina.chave(anterior)
            (of / "planos" / f"{k}.json").write_text(json.dumps(anterior), encoding="utf-8")
            (of / "ajustes.jsonl").write_text(
                json.dumps({"quando": "2026-01-01 10:00:00", "plano": k, "feitos": []}) + "\n"
                + json.dumps({"quando": "2026-01-01 11:00:00", "plano": "outro", "feitos": []}) + "\n",
                encoding="utf-8")
            a = argparse.Namespace(projeto=str(P), comando=None, tipo=None, json=False, set=None, remover=None,
                                   adicionar=None, ops=None, desfazer=True, simular=True, entrega=None,
                                   revisao=False, paralelo=2, quadros=4, sem_folha=True)
            # passou na conferência = chegou ao `carregar` do render (trocado por um aviso)
            with mock.patch.object(render_analise, "carregar", side_effect=Chegou):
                with contextlib.redirect_stdout(io.StringIO()):
                    with self.assertRaises(Chegou):
                        ajustar.executar(a)

    def test_fonte_que_nao_e_texto_vira_mensagem_e_nao_traceback(self):
        base = copy.deepcopy(PLANO)
        base["hook"] = {"ateMs": 1500, "linhas": ["a"], "destaque": 0, "fonte": "prova", "src": 0}
        for ops in (_ops(hook__fonte=["a"]), _ops(M01_1__fonte=["a"]), _ops(M01_1__fonte={"a": 1})):
            with self.assertRaises(ajustar.ErroDeAjuste, msg=ops) as e:
                ajustar.aplicar(base, ops)
            self.assertTrue(str(e.exception).startswith("!!"), str(e.exception))

    def test_adicionar_recusa_id_repetido_e_aceita_o_que_sai_sozinho(self):
        item = {"tipo": "frase", "de": 8.0, "ate": 8.5, "linhas": ["x"]}
        with self.assertRaises(ajustar.ErroDeAjuste) as e:
            ajustar.aplicar(PLANO, [{"op": "adicionar", "momento": "M01", "item": {**item, "id": "M01_0"}}])
        self.assertIn("já existe", str(e.exception))
        novo, feitos = ajustar.aplicar(PLANO, [{"op": "adicionar", "momento": "M01", "item": item}])
        ids = [c["id"] for c in novo["plano"]["M01"]]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(feitos[0]["alvo"], ids[-1])

    def test_arquivo_citado_tem_de_existir_antes_de_gravar(self):
        with tempfile.TemporaryDirectory() as t:
            P = Path(t)
            for f in ("acervo/prova.png", "musica/cama.m4a", "sfx/clique.wav"):
                (P / f).parent.mkdir(parents=True, exist_ok=True)
                (P / f).write_bytes(b"x")
            ajustar.aplicar(PLANO, _ops(ganho=0.02), P)             # tudo existe: passa
            for ops in (_ops(fx1__arq="sfx/nao-existe.wav"), _ops(musica__cama__arq="musica/nao-existe.m4a")):
                # `musica.cama.arq` (o ponto vira `__` no helper e volta a `.`)
                with self.assertRaises(ajustar.ErroDeAjuste, msg=ops) as e:
                    ajustar.aplicar(PLANO, ops, P)
                self.assertIn("não existe", str(e.exception))
                self.assertTrue(str(e.exception).startswith("!!"))

    def test_entrada_ruim_vira_mensagem_e_nao_traceback(self):
        ns = lambda **kw: argparse.Namespace(**{"ops": None, "set": None, "remover": None, "adicionar": None, **kw})
        ruins = [ns(ops='[{"set":"ganho"}]'),                            # set sem valor
                 ns(ops="nao-existe-este-arquivo.json"),                 # arquivo de --ops que não existe
                 ns(ops="[{\"set\": ]"),                                 # JSON quebrado
                 ns(ops='[42]'),                                         # operação que não é objeto
                 ns(ops='[{"adicionar":"M01"}]'),                        # adicionar sem item
                 ns(adicionar=[["M01", "[1, 2]"]])]                      # item que não é objeto
        for a in ruins:
            with self.assertRaises(ajustar.ErroDeAjuste, msg=vars(a)):
                ajustar.ler_ops(a)
        with tempfile.TemporaryDirectory() as t:
            quebrado = Path(t) / "plano.json"
            quebrado.write_text("{ nao e json", encoding="utf-8")
            with self.assertRaises(ajustar.ErroDeAjuste) as e:
                ajustar._ler(quebrado)
            self.assertIn("Nada foi alterado", str(e.exception))


class TestImpacto(unittest.TestCase):
    def _imp(self, **kw):
        base = copy.deepcopy(PLANO)
        ajustar.atribuir_ids(base)
        novo, _ = ajustar.aplicar(base, _ops(**kw))
        return ajustar.impacto(base, novo)

    def test_volume_e_som_nao_tocam_imagem(self):
        for kw in ({"ganho": 0.02}, {"fx1__ganho": 0.3}, {"fx1__em": 3.5}, {"cruzada": 2}):
            imp = self._imp(**kw)
            self.assertEqual(imp["imagem"], [], kw)
            self.assertTrue(imp["áudio"], kw)

    def test_insert_toca_so_a_imagem_dele(self):
        imp = self._imp(M02_0__modo=2)
        self.assertEqual([i["alvo"] for i in imp["imagem"]], ["M02_0"])
        self.assertEqual(imp["áudio"], [])
        self.assertEqual((imp["imagem"][0]["de"], imp["imagem"][0]["ate"]), (5.0, 6.0))

    def test_porque_e_so_nota(self):
        imp = self._imp(M01_0__porque="outro motivo")
        self.assertEqual((imp["imagem"], imp["áudio"]), ([], []))
        self.assertEqual(len(imp["nota"]), 1)

    def test_sem_video_anterior_tudo_conta_como_novo(self):
        self.assertTrue(ajustar.impacto(None, PLANO)["primeira"])


# ---------------------------------------------------------------------------
# de ponta a ponta
# ---------------------------------------------------------------------------
def _tem(cmd):
    return shutil.which(cmd) is not None


def _md5_do_video(mp4):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(mp4), "-map", "0:v:0", "-c", "copy", "-f", "md5", "-"],
                       capture_output=True, text=True)
    return r.stdout.strip()


def _tamanhos_dos_pacotes(mp4):
    """O tamanho de cada pacote de vídeo: igual em dois arquivos = o mesmo vídeo copiado, não recodificado."""
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "packet=size",
                        "-of", "csv=p=0", str(mp4)], capture_output=True, text=True)
    return [int(x) for x in r.stdout.split()]


def _md5_do_audio(mp4):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(mp4), "-map", "0:a:0", "-c", "copy", "-f", "md5", "-"],
                       capture_output=True, text=True)
    return r.stdout.strip()


@unittest.skipUnless(_tem("ffmpeg") and _tem("ffprobe"), "precisa de ffmpeg")
class TestDePontaAPonta(unittest.TestCase):
    """Um projeto sintético montado uma vez. Cada teste parte do mesmo plano e do mesmo master
    (`setUp` volta ao plano original, o que é só cache), para não pagar a primeira rodada em
    cada teste. A cópia do projeto para outra pasta tem teste próprio (`test_projeto_copiado...`)."""

    @classmethod
    def setUpClass(cls):
        try:
            import PIL  # noqa: F401
            import numpy  # noqa: F401
        except ImportError:
            raise unittest.SkipTest("precisa de Pillow e numpy")
        import projeto_demo
        cls.raiz = tempfile.TemporaryDirectory()
        cls.base = Path(cls.raiz.name) / "base"
        projeto_demo.criar(cls.base, 12)
        r = subprocess.run([sys.executable, str(ESCRITOS / "render_analise.py"), str(cls.base)],
                           capture_output=True, text=True)
        if r.returncode:
            raise AssertionError("o render do projeto sintético falhou:\n" + (r.stdout + r.stderr)[-1500:])
        cls.md5_v = _md5_do_video(cls.base / "edicao" / "master.mp4")
        cls.md5_a = _md5_do_audio(cls.base / "edicao" / "master.mp4")
        subprocess.run([sys.executable, str(ESCRITOS / "ajustar.py"), str(cls.base), "listar"],
                       capture_output=True, text=True, check=True)       # grava os ids no plano
        cls.plano_original = (cls.base / "edicao" / "plano.json").read_bytes()

    @classmethod
    def tearDownClass(cls):
        cls.raiz.cleanup()

    def setUp(self):
        self.P = self.base
        oficina = self.P / "edicao" / "oficina"
        (self.P / "edicao" / "plano.json").write_bytes(self.plano_original)
        (oficina / "ajustes.jsonl").unlink(missing_ok=True)
        shutil.rmtree(oficina / "planos", ignore_errors=True)
        # volta o master e o `plano-renderizado.json` ao ponto de partida: tudo vem da cache
        r = subprocess.run([sys.executable, str(ESCRITOS / "render_analise.py"), str(self.P)],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, (r.stdout + r.stderr)[-800:])
        self.assertEqual(_md5_do_video(self._master()), self.md5_v, "o ponto de partida do teste não voltou")

    def _ajustar(self, *args, esperar=0):
        r = subprocess.run([sys.executable, str(ESCRITOS / "ajustar.py"), str(self.P), *args, "--sem-folha"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, esperar, r.stdout[-800:] + r.stderr[-800:])
        return r.stdout + r.stderr

    def _manifesto(self):
        return json.loads((self.P / "edicao" / "oficina" / "manifesto.json").read_text(encoding="utf-8"))

    def _master(self):
        return self.P / "edicao" / "master.mp4"

    def test_volume_da_musica_nao_recompoe_imagem_nem_recodifica_o_corpo(self):
        self._ajustar("--set", "ganho=0.02")
        m = self._manifesto()
        self.assertEqual(m["quadrosRecompostos"], 0)
        self.assertEqual(m["etapas"]["segmentos"]["refeitos"], 0)
        self.assertEqual(_md5_do_video(self._master()), self.md5_v, "o vídeo do master mudou com um ajuste de som")
        self.assertNotEqual(_md5_do_audio(self._master()), self.md5_a, "o ajuste de volume não chegou ao áudio")

    def test_efeito_sonoro_so_mexe_no_audio(self):
        self._ajustar("--set", "fx1.ganho=0.2")
        m = self._manifesto()
        self.assertEqual(m["quadrosRecompostos"], 0)
        self.assertEqual(_md5_do_video(self._master()), self.md5_v)
        self.assertNotEqual(_md5_do_audio(self._master()), self.md5_a)

    def test_insert_local_recompoe_so_o_trecho_dele_e_desfazer_volta_de_graca(self):
        self._ajustar("--set", "M02_0.modo=2")
        m = self._manifesto()
        self.assertEqual(m["etapas"]["segmentos"]["refeitos"], 1, m["etapas"])
        self.assertTrue(0 < m["quadrosRecompostos"] <= 60, m["quadrosRecompostos"])
        self.assertLess(m["quadrosRecompostos"], m["quadros"] / 4)
        t = m["trechos"][0]
        self.assertTrue(t["deS"] <= 5.0 and t["ateS"] >= 6.0, t)
        self.assertNotEqual(_md5_do_video(self._master()), self.md5_v)
        out = self._ajustar("--desfazer")
        m = self._manifesto()
        self.assertEqual(m["quadrosRecompostos"], 0, out)
        self.assertEqual(_md5_do_video(self._master()), self.md5_v, "desfazer não devolveu o vídeo anterior")
        plano = json.loads((self.P / "edicao" / "plano.json").read_text(encoding="utf-8"))
        self.assertEqual(plano["plano"]["M02"][0]["modo"], 3)

    def _foto(self):
        """Tudo o que um ajuste poderia gravar: plano, histórico e cada arquivo da oficina."""
        ed = self.P / "edicao"
        arqs = {}
        for p in [ed / "plano.json", ed / "master.mp4", *sorted((ed / "oficina").rglob("*"))]:
            if p.is_file():
                st = p.stat()
                arqs[str(p.relative_to(ed))] = (st.st_size, st.st_mtime_ns)
        return arqs

    def test_simular_conta_o_custo_e_nao_grava(self):
        antes = self._foto()
        out = self._ajustar("--simular", "--set", "M02_0.modo=2")
        self.assertIn("nada foi gravado", out)
        self.assertEqual(self._foto(), antes, "o --simular gravou alguma coisa")

    def test_simular_com_desfazer_nao_mexe_no_historico(self):
        self._ajustar("--set", "ganho=0.02")
        self._ajustar("--set", "ganho=0.03")
        hist = self.P / "edicao" / "oficina" / "ajustes.jsonl"
        linhas = hist.read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(linhas), 3, "esperava [base, aj1, aj2]")
        antes = self._foto()
        out = self._ajustar("--simular", "--desfazer")
        self.assertIn("nada foi gravado", out)
        self.assertEqual(self._foto(), antes, "o --simular --desfazer gravou alguma coisa")
        self.assertEqual(hist.read_text(encoding="utf-8").splitlines(), linhas)
        # e o desfazer de verdade continua passo a passo: aj2 -> aj1 -> base
        self._ajustar("--desfazer")
        self.assertEqual(json.loads((self.P / "edicao" / "plano.json").read_text(encoding="utf-8"))["ganho"], 0.02)
        self._ajustar("--desfazer")
        self.assertEqual(json.loads((self.P / "edicao" / "plano.json").read_text(encoding="utf-8"))["ganho"], 0.034)

    def test_arquivo_inexistente_e_barrado_antes_de_gravar_e_o_projeto_segue_ajustavel(self):
        ed = self.P / "edicao"
        plano, hist = ed / "plano.json", ed / "oficina" / "ajustes.jsonl"
        antes = plano.read_bytes()
        out = self._ajustar("--set", "fx1.arq=sfx/nao-existe.wav", esperar=1)
        self.assertIn("!!", out)
        self.assertIn("não existe", out)
        self.assertNotIn("Traceback", out)
        self.assertEqual(plano.read_bytes(), antes, "o plano.json foi gravado com um arquivo que não existe")
        self.assertFalse(hist.exists(), "o histórico avançou por um ajuste barrado")
        # o primeiro ajuste válido depois do erro funciona, e o --desfazer já funciona depois dele
        self._ajustar("--set", "ganho=0.02")
        self._ajustar("--desfazer")
        self.assertEqual(json.loads(plano.read_text(encoding="utf-8"))["ganho"], 0.034)

    def test_render_que_falha_devolve_o_plano_e_nao_avanca_o_historico(self):
        import render_analise
        from unittest import mock
        ed = self.P / "edicao"
        plano, hist = ed / "plano.json", ed / "oficina" / "ajustes.jsonl"
        antes = plano.read_bytes()
        a = argparse.Namespace(projeto=str(self.P), comando=None, tipo=None, json=False, set=["ganho=0.02"],
                               remover=None, adicionar=None, ops=None, desfazer=False, simular=False,
                               entrega=None, revisao=False, paralelo=2, quadros=4, sem_folha=True)
        with mock.patch.object(render_analise, "_renderizar", side_effect=RuntimeError("falhou de propósito")):
            with contextlib.redirect_stdout(io.StringIO()):
                with self.assertRaises(SystemExit) as e:
                    ajustar.executar(a)
        self.assertIn("voltou ao que era", str(e.exception))
        self.assertEqual(plano.read_bytes(), antes)
        self.assertFalse(hist.exists())
        self._ajustar("--set", "ganho=0.02")                      # segue ajustável

    def test_desfazer_volta_ao_vídeo_de_antes_mesmo_com_render_feito_fora_do_ajustar(self):
        self._ajustar("--set", "ganho=0.02")
        # alguém renderiza direto, com outro plano, e depois pede um ajuste
        plano = self.P / "edicao" / "plano.json"
        p = json.loads(plano.read_text(encoding="utf-8"))
        p["ganho"] = 0.05
        plano.write_text(json.dumps(p, ensure_ascii=False, indent=1), encoding="utf-8")
        r = subprocess.run([sys.executable, str(ESCRITOS / "render_analise.py"), str(self.P)],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, (r.stdout + r.stderr)[-800:])
        self._ajustar("--set", "ganho=0.06")
        self._ajustar("--desfazer")
        self.assertEqual(json.loads(plano.read_text(encoding="utf-8"))["ganho"], 0.05,
                         "o --desfazer pulou o vídeo renderizado fora do ajustar.py")

    def test_entrega_com_capa_acrescenta_um_trecho_e_nao_recodifica_o_corpo(self):
        self._ajustar("--set", "ganho=0.02", "--entrega", "30")
        m = self._manifesto()
        self.assertEqual(m["etapas"]["segmentos"]["refeitos"], 0, "o corpo foi recomposto por causa da capa")
        final = self.P / "edicao" / "entrega" / "master-final.mp4"
        self.assertTrue(final.exists())
        corpo, todo = _tamanhos_dos_pacotes(self._master()), _tamanhos_dos_pacotes(final)
        self.assertGreater(len(todo), len(corpo), "a capa não entrou")
        self.assertEqual(todo[-len(corpo):], corpo, "o corpo da entrega não é o mesmo do master (foi recodificado)")

    def test_cada_campo_do_plano_toca_a_chave_certa(self):
        """Percorre CAMPOS: mudar um campo muda a chave do que ele afeta, e só dela.

        imagem: muda a chave de algum trecho e não a da mistura; áudio: o contrário; nenhum:
        nenhuma das duas (campo que só vai para o provas.json). Campo novo em CAMPOS sem linha
        aqui falha o teste: foi assim que `dur` do efeito passou sem entrar na chave."""
        import render_analise
        base = json.loads(self._plano_original_texto())

        def chaves(plano):
            cfg = render_analise.carregar(self.P, plano=copy.deepcopy(plano))
            ra = ajustar._args_render(argparse.Namespace(paralelo=2, revisao=False, entrega=None))
            ra.contar = True
            with contextlib.redirect_stdout(io.StringIO()):
                d = render_analise._renderizar(ra, cfg)
            return d["chaves"], render_analise.chave_da_mistura(cfg["plano"], "voz")

        def hook(p):
            p["hook"] = {"ateMs": 1500, "linhas": ["teste", "de hook"], "destaque": 0, "fonte": "prova", "src": 0}

        def triptico(p):
            c = p["plano"]["M01"][1]
            c.pop("fonte"), c.pop("src"), c.pop("dur")
            c["tipo"], c["paineis"] = "triptico", [["prova", 0, 1.0], ["outra", 0, 1.0], ["prova", 0, 1.0]]

        def com_clipe(p):
            # uma imagem parada ignora `src` e `dur` (o quadro é o mesmo): para provar que os dois
            # entram na chave, a fonte tem de ser um vídeo que muda com o tempo (o take do demo)
            p["fontes"]["clipe"] = {"arq": "takes/t1.mp4", "tipo": "clipe"}
            p["plano"]["M01"][1].update(fonte="clipe", src=0, dur=1.0)

        def hook_com_clipe(p):
            hook(p)
            com_clipe(p)
            p["hook"].update(fonte="clipe", src=0)

        painel_b = [["outra", 0, 1.0], ["prova", 0, 1.0], ["prova", 0, 1.0]]
        # (tipo, campo): (preparo do plano-base ou None, [(endereço, valor)], o que muda)
        casos = {
            ("insert", "de"): (None, [("M01_1.de", 3.0)], "imagem"),
            ("insert", "ate"): (None, [("M01_1.ate", 3.9)], "imagem"),
            ("insert", "porque"): (None, [("M01_1.porque", "outro")], "nenhum"),
            ("insert", "tipo"): (None, [("M01_1.tipo", "logo")], "imagem"),
            ("insert", "fonte"): (None, [("M01_1.fonte", "outra")], "imagem"),
            ("insert", "src"): (com_clipe, [("M01_1.src", 0.5)], "imagem"),
            ("insert", "dur"): (com_clipe, [("M01_1.dur", 0.5)], "imagem"),
            ("insert", "modo"): (None, [("M01_1.modo", 3)], "imagem"),
            ("insert", "linhas"): (None, [("M01_0.linhas", ["outro", "texto"])], "imagem"),
            ("insert", "destaque"): (None, [("M01_0.destaque", 0)], "imagem"),
            ("insert", "altura"): (None, [("M01_0.altura", 0.4)], "imagem"),
            ("insert", "paineis"): (triptico, [("M01_1.paineis", painel_b)], "imagem"),
            ("efeito", "arq"): (None, [("fx1.arq", "musica/cama.m4a")], "audio"),
            ("efeito", "em"): (None, [("fx1.em", 3.1)], "audio"),
            ("efeito", "ganho"): (None, [("fx1.ganho", 0.2)], "audio"),
            ("efeito", "src"): (None, [("fx1.src", 0.3)], "audio"),
            ("efeito", "dur"): (None, [("fx1.dur", 0.05)], "audio"),
            ("efeito", "porque"): (None, [("fx1.porque", "outro")], "nenhum"),
            ("hook", "ateMs"): (hook, [("hook.ateMs", 1800)], "imagem"),
            ("hook", "linhas"): (hook, [("hook.linhas", ["outro", "hook"])], "imagem"),
            ("hook", "destaque"): (hook, [("hook.destaque", 1)], "imagem"),
            ("hook", "fonte"): (hook, [("hook.fonte", "outra")], "imagem"),
            ("hook", "src"): (hook_com_clipe, [("hook.src", 0.5)], "imagem"),
            ("hook", "alto"): (hook, [("hook.alto", 0.5)], "imagem"),
            ("hook", "suavizar"): (hook, [("hook.suavizar", 0.5)], "imagem"),
            ("capitulo", "nome"): (None, [("cap1.nome", "Outro nome")], "imagem"),
            ("capitulo", "de"): (None, [("cap1.de", 4.2)], "imagem"),
            ("capitulo", "ate"): (None, [("cap1.ate", 5.0)], "imagem"),
            ("musica", "arq"): (None, [("musica.cama.arq", "sfx/clique.wav")], "audio"),
            ("musica", "src"): (None, [("musica.cama.src", 1.0)], "audio"),
            ("musica", "url"): (None, [("musica.cama.url", "https://exemplo.com/x")], "nenhum"),
            ("musica", "titulo"): (None, [("musica.cama.titulo", "Outra")], "nenhum"),
            ("musica", "autor"): (None, [("musica.cama.autor", "Alguém")], "nenhum"),
            ("musica", "tipo"): (None, [("musica.cama.tipo", "efeito")], "nenhum"),
            ("musica", "porque"): (None, [("musica.cama.porque", "outro")], "nenhum"),
            ("raiz", "ganho"): (None, [("ganho", 0.05)], "audio"),
            ("raiz", "vozGanho"): (None, [("vozGanho", 1.5)], "audio"),
            ("raiz", "cruzada"): (None, [("cruzada", 2.0)], "audio"),
            ("raiz", "trilha"): (None, [("trilha", [["M02", "cama"]])], "audio"),
            ("raiz", "grafia"): (None, [("grafia.Este", "Esse")], "imagem"),
            ("raiz", "semCartao"): (None, [("semCartao", [{"momento": "M01", "fala": "x", "porque": "y"}])],
                                    "nenhum"),
        }
        cobertos = {(t, c) for t, cs in ajustar.CAMPOS.items() for c in cs}
        raiz = {("raiz", c) for c in ("ganho", "vozGanho", "cruzada", "trilha", "semCartao")} | {("raiz", "grafia")}
        self.assertEqual(set(casos), cobertos | raiz,
                         "CAMPOS mudou: dê a cada campo novo uma linha aqui (a chave certa tem de mudar)")
        for (tipo, campo), (preparo, ops, muda) in sorted(casos.items()):
            with self.subTest(tipo=tipo, campo=campo):
                p0 = copy.deepcopy(base)
                if preparo:
                    preparo(p0)
                ajustar.atribuir_ids(p0)
                p1, _ = ajustar.aplicar(p0, [{"op": "set", "alvo": a, "valor": v} for a, v in ops], self.P)
                (seg0, mix0), (seg1, mix1) = chaves(p0), chaves(p1)
                self.assertEqual(seg0 != seg1, muda == "imagem", f"chave do trecho: {tipo}.{campo}")
                self.assertEqual(mix0 != mix1, muda == "audio", f"chave da mistura: {tipo}.{campo}")

    def _plano_original_texto(self):
        return self.plano_original.decode("utf-8")

    def test_endereco_errado_nao_grava_e_diz_os_parecidos(self):
        antes = (self.P / "edicao" / "plano.json").read_bytes()
        out = self._ajustar("--set", "M02_7.modo=2", esperar=1)
        self.assertIn("M02_0", out)
        self.assertEqual((self.P / "edicao" / "plano.json").read_bytes(), antes)

    def test_listar_mostra_os_enderecos_do_plano(self):
        out = self._ajustar("listar")
        for i in ("M01_0", "M02_0", "fx1", "cap1", "musica.cama"):
            self.assertIn(i, out)

    def test_projeto_copiado_para_outra_pasta_nao_recompoe_nada(self):
        # a chave do trecho não pode depender do caminho absoluto dos quadros: copiar ou
        # mover o projeto mantém a cache, e um ajuste de volume depois da cópia custa 0 quadros
        copia = Path(self.raiz.name) / "copia" / "outro-nome"
        shutil.copytree(self.P, copia)
        try:
            r = subprocess.run([sys.executable, str(ESCRITOS / "render_analise.py"), str(copia)],
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, (r.stdout + r.stderr)[-800:])
            m = json.loads((copia / "edicao" / "oficina" / "manifesto.json").read_text(encoding="utf-8"))
            self.assertEqual(m["quadrosRecompostos"], 0, "a cópia do projeto recompôs quadros")
            self.assertEqual(_md5_do_video(copia / "edicao" / "master.mp4"), self.md5_v)
            r = subprocess.run([sys.executable, str(ESCRITOS / "ajustar.py"), str(copia),
                                "--set", "ganho=0.02", "--sem-folha"], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, (r.stdout + r.stderr)[-800:])
            m = json.loads((copia / "edicao" / "oficina" / "manifesto.json").read_text(encoding="utf-8"))
            self.assertEqual(m["quadrosRecompostos"], 0)
            self.assertEqual(m["etapas"]["segmentos"]["refeitos"], 0)
        finally:
            shutil.rmtree(copia.parent, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
