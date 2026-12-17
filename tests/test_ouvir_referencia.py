"""ouvir_referencia.py: batida, drop, efeitos com tempo e tipo, separação e
rótulos opcionais de mentira, e a saída no formato do manual de estilo."""
import importlib.util
import json
import os
import stat
import subprocess
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest import mock

import numpy as np

ROOT = Path(__file__).resolve().parents[1] / "plugin"
SCRIPT = ROOT / "scripts" / "ouvir_referencia.py"
sys.path.insert(0, str(ROOT / "scripts"))
spec = importlib.util.spec_from_file_location("ouvir_referencia", SCRIPT)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
from validar_manual_estilo import validar  # noqa: E402

SR = 44100


def referencia(caminho):
    """9 s: batida em 120 BPM, um acorde de fundo, o baixo entrando em 4 s
    (o drop), um pop em 2,27 s, um whoosh em volta de 3,75 s e um impacto em 7,25 s."""
    d = 9.0
    t = np.arange(int(SR * d)) / SR
    rng = np.random.default_rng(7)
    x = np.zeros_like(t)
    for b in np.arange(0.5, d, 0.5):
        m = t >= b
        tt = t[m] - b
        x[m] += 0.3 * np.sin(2 * np.pi * 55 * tt) * np.exp(-14 * tt)
    x += 0.04 * (np.sin(2 * np.pi * 220 * t) + np.sin(2 * np.pi * 277 * t) + np.sin(2 * np.pi * 330 * t))
    x += 0.25 * np.sin(2 * np.pi * 48 * t) * (t >= 4)
    x += 0.5 * rng.uniform(-1, 1, len(t)) * np.exp(-((t - 3.75) / 0.1) ** 2)
    m = (t >= 2.27) & (t < 2.30)
    x[m] += 0.3 * np.sin(2 * np.pi * 3000 * t[m])
    m = t >= 7.25
    tt = t[m] - 7.25
    ruido = np.cumsum(rng.normal(0, 1, m.sum()))
    ruido -= np.convolve(ruido, np.ones(200) / 200, "same")
    x[m] += np.exp(-5 * tt) * (0.7 * np.sin(2 * np.pi * 65 * tt) + 0.02 * ruido)
    x = (x / np.abs(x).max() * 0.9).astype(np.float32)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-",
                    str(caminho)], input=x.tobytes(), check=True)
    return caminho


class OuvirTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.ref = referencia(Path(cls.tmp.name) / "ref.wav")
        cls.rel = mod.ouvir(cls.ref, separar_faixas=False)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_batida_e_drop(self):
        self.assertTrue(115 <= self.rel["batida"]["bpm"] <= 125, self.rel["batida"]["bpm"])
        self.assertAlmostEqual(self.rel["drop"]["tempo_s"], 4.0, delta=0.15)

    def test_efeitos_com_tempo_e_tipo(self):
        por_tipo = {(e["tipo"], round(e["pico_s"])) for e in self.rel["efeitos"]}
        self.assertIn(("pop ou clique", 2), por_tipo)
        self.assertIn(("whoosh", 4), por_tipo)
        self.assertIn(("impacto", 7), por_tipo)
        # a batida da musica nao vira efeito
        self.assertLessEqual(len(self.rel["efeitos"]), 5)

    def test_sem_separacao_nem_transcricao_nao_inventa_a_loudness_da_voz(self):
        self.assertIsNone(self.rel["loudness"]["voz_lufs"])
        self.assertIsNotNone(self.rel["loudness"]["mix_lufs"])
        self.assertTrue(any("transcrição" in a for a in self.rel["avisos"]))

    def test_observacoes_validam_no_manual(self):
        obs = mod.observacoes(self.rel, "ref-1")
        manual = {"versao": 1, "nome": "Ref", "referencias": [
            {"id": "ref-1", "fonte": str(self.ref), "duracao_segundos": self.rel["duracao_segundos"]}],
            "observacoes": obs}
        self.assertEqual(validar(manual), [])
        estados = {o["id"]: o["estado"] for o in obs}
        self.assertEqual(estados["ouvido-ref-1-drop"], "medido")
        self.assertTrue(all(estados[k] == "inferido" for k in estados if "-efeito-" in k))

    def test_notas_em_palavras(self):
        texto = mod.notas(self.rel)
        self.assertIn("Drop: aos 0:04.0", texto)
        self.assertIn("whoosh", texto)

    def test_transcricao_mede_voz_e_musica_nas_pausas(self):
        trans = Path(self.tmp.name) / "trans.json"
        trans.write_text(json.dumps({"words": [{"word": "oi", "start": 0.0, "end": 1.0}]}), encoding="utf-8")
        rel = mod.ouvir(self.ref, transcricao=trans, separar_faixas=False)
        self.assertIsNotNone(rel["loudness"]["voz_lufs"])
        self.assertIsNotNone(rel["loudness"]["musica_lufs"])
        self.assertIn("pausas", rel["separacao"])


class FerramentasDeMentiraTest(unittest.TestCase):
    def test_separacao_pelo_audio_separator(self):
        with tempfile.TemporaryDirectory() as t:
            d = Path(t)
            ref = referencia(d / "ref.wav")
            bin_ = d / "bin"
            bin_.mkdir()
            prog = bin_ / "audio-separator"
            prog.write_text("#!" + sys.executable + "\n" + r'''
import sys, shutil, pathlib, subprocess
args = sys.argv[1:]
pasta = pathlib.Path(args[args.index("--output_dir") + 1])
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", args[0], "-af", "volume=0.3",
                str(pasta / "ref_(Vocals)_m.wav")], check=True)
shutil.copy(args[0], pasta / "ref_(Instrumental)_m.wav")
''', encoding="utf-8")
            prog.chmod(prog.stat().st_mode | stat.S_IEXEC)
            with mock.patch.dict(os.environ, {"PATH": f"{bin_}{os.pathsep}{os.environ['PATH']}"}):
                rel = mod.ouvir(ref)
        self.assertEqual(rel["separacao"], "audio-separator")
        self.assertAlmostEqual(rel["loudness"]["musica_abaixo_da_voz_db"], -10.5, delta=0.6)

    def test_rotulo_audioset_quando_instalado(self):
        falso = types.ModuleType("panns_inference")
        falso.labels = ["Speech", "Whoosh, swoosh, swish", "Boom"]

        class SED:
            def __init__(self, checkpoint_path=None, device="cpu"):
                pass

            def inference(self, x):
                quadros = np.zeros((1, int(x.shape[1] / 320) + 1, 3), np.float32)
                quadros[0, :, 1] = 0.9          # tudo soa como whoosh
                return quadros

        falso.SoundEventDetection = SED
        efs = [{"tipo": "efeito", "inicio_s": 1.0, "duracao_s": 0.3, "confianca": 0.3, "rotulo_por": "formato"}]
        with mock.patch.dict(sys.modules, {"panns_inference": falso}), \
                mock.patch.object(mod, "_tem_modulo", lambda n: n == "panns_inference"):
            motor = mod.rotular_audioset(efs, np.zeros(SR * 3, np.float32))
        self.assertEqual(motor, "audioset (panns_inference)")
        self.assertEqual((efs[0]["tipo"], efs[0]["rotulo_por"]), ("whoosh", "audioset"))

    def test_rotulo_clap_com_efeitos_de_tamanhos_diferentes(self):
        falso = types.ModuleType("laion_clap")
        tamanhos = []

        class CLAP:
            def __init__(self, enable_fusion=False):
                pass

            def load_ckpt(self):
                pass

            def get_audio_embedding_from_data(self, x, use_tensor=False):
                tamanhos.append(x.shape)
                emb = np.zeros((x.shape[0], 7), np.float32)
                emb[:, 2] = 1.0                 # tudo soa como riser
                return emb

            def get_text_embedding(self, textos):
                return np.eye(len(textos), dtype=np.float32)

        falso.CLAP_Module = CLAP
        efs = [{"tipo": "efeito", "inicio_s": 0.5, "duracao_s": 0.1, "confianca": 0.3, "rotulo_por": "formato"},
               {"tipo": "efeito", "inicio_s": 2.0, "duracao_s": 1.4, "confianca": 0.3, "rotulo_por": "formato"}]
        with mock.patch.dict(sys.modules, {"laion_clap": falso}), \
                mock.patch.object(mod, "_tem_modulo", lambda n: n == "laion_clap"):
            motor = mod.rotular_clap(efs, np.zeros(SR * 4, np.float32), avisos=[])
        self.assertEqual(motor, "clap (laion_clap)")
        self.assertEqual(tamanhos, [(2, int(1.4 * 48000))])
        self.assertEqual([e["rotulo_por"] for e in efs], ["clap", "clap"])

    def test_linha_de_comando_nao_sobrescreve(self):
        with tempfile.TemporaryDirectory() as t:
            d = Path(t)
            ref = referencia(d / "ref.wav")
            saida = d / "ouvido.json"
            saida.write_text("{}", encoding="utf-8")
            r = subprocess.run([sys.executable, str(SCRIPT), str(ref), "--saida", str(saida), "--sem-separar"],
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 2)
            self.assertEqual(saida.read_text(encoding="utf-8"), "{}")
            obs = d / "obs.json"
            r = subprocess.run([sys.executable, str(SCRIPT), str(ref), "--saida", str(d / "novo.json"),
                                "--notas", str(d / "notas.md"), "--observacoes", str(obs), "--sem-separar"],
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertTrue(json.loads(obs.read_text(encoding="utf-8")))


if __name__ == "__main__":
    unittest.main()
