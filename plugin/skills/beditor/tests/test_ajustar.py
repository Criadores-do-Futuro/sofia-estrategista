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
import copy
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

    def test_simular_conta_o_custo_e_nao_grava(self):
        antes = (self.P / "edicao" / "plano.json").read_bytes()
        mt = self._master().stat().st_mtime_ns
        out = self._ajustar("--simular", "--set", "M02_0.modo=2")
        self.assertIn("nada foi gravado", out)
        self.assertEqual((self.P / "edicao" / "plano.json").read_bytes(), antes)
        self.assertEqual(self._master().stat().st_mtime_ns, mt)

    def test_entrega_com_capa_acrescenta_um_trecho_e_nao_recodifica_o_corpo(self):
        self._ajustar("--set", "ganho=0.02", "--entrega", "30")
        m = self._manifesto()
        self.assertEqual(m["etapas"]["segmentos"]["refeitos"], 0, "o corpo foi recomposto por causa da capa")
        final = self.P / "edicao" / "entrega" / "master-final.mp4"
        self.assertTrue(final.exists())
        self.assertGreater(final.stat().st_size, 0)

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
