"""limpar_voz.py: cada passo com o plano B, e as ferramentas de IA de mentira.

As ferramentas pesadas (DPDFNet, DeepFilterNet, audio-separator, DNSMOS) nao
rodam aqui: um programa falso no PATH (ou um modulo falso em sys.modules) faz
o papel delas, para provar a ordem, o alinhamento, a mistura seca e a recusa
quando a nota cai.
"""
import json, os, stat, sys, tempfile, types, unittest
from pathlib import Path
from unittest import mock

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import acabamento, fala, limpar_voz  # noqa: E402

SR = 48000


def _tom(f, dur, amp=0.4):
    t = np.arange(int(dur * SR)) / SR
    # "vogal": fundamental e dois harmonicos, como uma voz sem consoante
    return (amp * (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(4 * np.pi * f * t)
                   + 0.25 * np.sin(6 * np.pi * f * t)) / 1.75).astype(np.float32)


def _respiro(dur, amp=0.05, semente=1):
    rng = np.random.default_rng(semente)
    r = rng.normal(0, 1, int(dur * SR))
    # ar: ruido sem tom, com o grosso entre 0,5 e 3 kHz
    r = np.convolve(r, np.ones(8) / 8, mode="same") - np.convolve(r, np.ones(64) / 64, mode="same")
    return (amp * r / (np.abs(r).max() + 1e-9)).astype(np.float32)


def _take(ruido_amp=0.0008, semente=2):
    """fala 1,2 s | pausa 0,5 s | respiro 0,4 s | fala 1,2 s, com ruido de sala."""
    x = np.concatenate([_tom(180, 1.2), np.zeros(int(0.5 * SR), np.float32),
                        _respiro(0.4), _tom(220, 1.2)])
    rng = np.random.default_rng(semente)
    return (x + ruido_amp * rng.normal(0, 1, len(x))).astype(np.float32)


def _rms_db(x):
    return float(fala.db(np.sqrt(np.mean(np.asarray(x, np.float64) ** 2))))


def _programa(pasta, nome, corpo):
    arq = Path(pasta) / nome
    arq.write_text("#!" + sys.executable + "\n" + corpo, encoding="utf-8")
    arq.chmod(arq.stat().st_mode | stat.S_IEXEC)
    return arq


# um "dpdfnet" que atrasa 120 amostras e abaixa o ruido pela metade
DPDFNET_FALSO = r'''
import sys, subprocess, numpy as np
args = sys.argv[1:]
assert args[0] == "enhance" and "--attn-limit-db" in args, args
ent, sai = args[1], args[2]
x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", ent, "-f", "f32le", "-"],
                                 capture_output=True, check=True).stdout, np.float32)
y = np.concatenate([np.zeros(120, np.float32), x[:-120]]) * 0.5
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", "48000", "-ac", "1", "-i", "-",
                sai], input=y.tobytes(), check=True)
open(sai + ".usado", "w").write(" ".join(args))
'''

FALHA = "import sys\nsys.exit(3)\n"

DEEPFILTER_FALSO = r'''
import sys, shutil, pathlib
args = sys.argv[1:]
assert "--atten-lim-db" in args, args
saida = pathlib.Path(args[args.index("-o") + 1])
shutil.copy(args[-1], saida / "entrada.wav")
'''

SEPARADOR_FALSO = r'''
import sys, shutil, pathlib
args = sys.argv[1:]
pasta = pathlib.Path(args[args.index("--output_dir") + 1])
shutil.copy(args[0], pasta / "entrada_(Vocals)_modelo.wav")
'''


class TestEmendas(unittest.TestCase):
    def test_fade_so_nas_emendas_internas_sem_mudar_tamanho_nem_tipo(self):
        a = np.full((4800, 2), 10000, np.int16)
        b = np.full((4800, 2), 10000, np.int16)
        c = np.full((4800, 2), 10000, np.int16)
        out = limpar_voz.suavizar_emendas([a, b, c], SR, ms=6)
        self.assertEqual([o.shape for o in out], [a.shape, b.shape, c.shape])
        self.assertTrue(all(o.dtype == np.int16 for o in out))
        n = int(0.006 * SR)
        self.assertEqual(int(out[0][0, 0]), 10000)            # o comeco do video nao tem emenda
        self.assertEqual(int(out[2][-1, 0]), 10000)           # nem o fim
        self.assertLess(abs(int(out[0][-1, 0])), 50)           # a cauda chega a zero na emenda
        self.assertLess(abs(int(out[1][0, 0])), 50)            # e a cabeca sai do zero
        self.assertEqual(int(out[1][n + 5, 0]), 10000)         # o miolo fica intacto


class TestRespiracaoERoomTone(unittest.TestCase):
    def test_acha_o_respiro_e_abaixa_10_db(self):
        x = _take()
        achados = limpar_voz.respiracoes(x, SR)
        self.assertEqual(len(achados), 1, achados)
        a, b = achados[0]
        self.assertAlmostEqual(a, 1.7, delta=0.06)
        self.assertAlmostEqual(b, 2.1, delta=0.06)
        y = limpar_voz.abaixar_trechos(x, achados, SR, -10)
        meio = slice(int(1.8 * SR), int(2.0 * SR))
        self.assertAlmostEqual(_rms_db(y[meio]) - _rms_db(x[meio]), -10, delta=0.5)
        fala1 = slice(int(0.2 * SR), int(1.0 * SR))
        self.assertTrue(np.allclose(y[fala1], x[fala1]))       # a fala nao foi tocada

    def test_room_tone_enche_o_buraco_e_nao_mexe_na_pausa_com_ar(self):
        rng = np.random.default_rng(5)
        ar = 0.001 * rng.normal(0, 1, 3 * SR).astype(np.float32)
        x = np.concatenate([_tom(200, 1.0) + ar[:SR], ar[SR:2 * SR],
                            np.zeros(SR // 2, np.float32), _tom(200, 1.0)])
        tom = limpar_voz.tom_de_sala(x, SR)
        self.assertIsNotNone(tom)
        self.assertAlmostEqual(_rms_db(tom), _rms_db(ar), delta=2)
        y = limpar_voz.colocar_tom(x, tom, SR)
        self.assertEqual(len(y), len(x))
        buraco = slice(int(2.1 * SR), int(2.4 * SR))
        self.assertAlmostEqual(_rms_db(y[buraco]), _rms_db(ar), delta=2.5)
        pausa = slice(int(1.2 * SR), int(1.8 * SR))
        self.assertAlmostEqual(_rms_db(y[pausa]), _rms_db(x[pausa]), delta=1.0)

    def test_sem_ar_limpo_nao_inventa_room_tone(self):
        self.assertIsNone(limpar_voz.tom_de_sala(np.zeros(2 * SR, np.float32), SR))


class TestDiagnostico(unittest.TestCase):
    def test_take_limpo_nao_pede_nada(self):
        d = limpar_voz.diagnosticar(_take(ruido_amp=0.00005), SR)
        self.assertEqual(d["decide"], {"isolar": False, "eco": False, "ruido": False})

    def test_piso_alto_pede_a_ia_de_ruido(self):
        d = limpar_voz.diagnosticar(_take(ruido_amp=0.01), SR)
        self.assertTrue(d["decide"]["ruido"])

    def test_musica_nas_pausas_pede_isolar(self):
        t = np.arange(int(3.6 * SR)) / SR
        musica = (0.02 * (np.sin(2 * np.pi * 330 * t) + np.sin(2 * np.pi * 440 * t))).astype(np.float32)
        x = np.concatenate([_tom(180, 1.2), np.zeros(int(1.2 * SR), np.float32), _tom(220, 1.2)]) + musica
        d = limpar_voz.diagnosticar(x, SR, [(0.0, 1.2), (2.4, 3.6)])
        self.assertTrue(d["decide"]["isolar"])
        self.assertEqual(d["fundo"], "musica")

    def test_eco_longo_e_medido(self):
        x = _take(ruido_amp=0.00005)
        cauda = np.exp(-np.arange(int(0.8 * SR)) / SR * 6.9 / 0.9)    # RT60 ~0,9 s
        rng = np.random.default_rng(3)
        ir = np.concatenate([[1.0], 0.3 * rng.normal(0, 1, len(cauda) - 1) * cauda[1:]])
        molhado = np.convolve(x, ir)[:len(x)].astype(np.float32)
        self.assertGreater(limpar_voz.diagnosticar(molhado, SR)["eco_rt60_s"],
                           limpar_voz.diagnosticar(x, SR)["eco_rt60_s"])


class TestFerramentasDeMentira(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.bin = Path(self.tmp.name) / "bin"
        self.bin.mkdir()
        self.path = mock.patch.dict(os.environ, {"PATH": f"{self.bin}{os.pathsep}{os.environ['PATH']}"})
        self.path.start()

    def tearDown(self):
        self.path.stop()
        self.tmp.cleanup()

    def test_dpdfnet_primeiro_com_limite_12_db_alinhado_e_15_por_cento_seco(self):
        _programa(self.bin, "dpdfnet", DPDFNET_FALSO)
        _programa(self.bin, "deep-filter", FALHA)
        x = _take(ruido_amp=0.01)
        y, motor = limpar_voz.tirar_ruido(x, SR, log=None)
        self.assertEqual(motor, "dpdfnet")
        self.assertEqual(len(y), len(x))
        # a saida falsa e 0,5 x atrasada 120 amostras: alinhada, fica 0,85*0,5 + 0,15 = 0,575 x
        esperado = 0.575 * x
        meio = slice(SR // 2, SR)
        self.assertLess(np.abs(y[meio] - esperado[meio]).max(), 0.01)

    def test_dpdfnet_falhando_cai_no_deepfilternet(self):
        _programa(self.bin, "dpdfnet", FALHA)
        _programa(self.bin, "deep-filter", DEEPFILTER_FALSO)
        _, motor = limpar_voz.tirar_ruido(_take(), SR, log=None)
        self.assertEqual(motor, "deepfilternet")

    def test_sem_ia_fica_o_afftdn_da_cadeia_e_avisa_como_instalar(self):
        avisos = []
        real = limpar_voz.shutil.which
        sem_ia = lambda nome: None if nome in ("dpdfnet", "deep-filter", "deepFilter") else real(nome)
        with mock.patch.object(limpar_voz.shutil, "which", side_effect=sem_ia):
            y, motor = limpar_voz.tirar_ruido(_take(), SR, log=avisos.append)
        self.assertIsNone(y)
        self.assertIsNone(motor)
        self.assertIn("dpdfnet", avisos[0])
        self.assertIn("afftdn", avisos[0])

    def test_isolar_pelo_audio_separator(self):
        _programa(self.bin, "audio-separator", SEPARADOR_FALSO)
        x = _take()
        y, motor = limpar_voz.isolar(x, SR, log=None)
        self.assertEqual(motor, "audio-separator")
        self.assertEqual(len(y), len(x))

    def test_tratar_mantem_a_duracao_e_tira_o_afftdn(self):
        _programa(self.bin, "dpdfnet", DPDFNET_FALSO)
        d = Path(self.tmp.name)
        ent, sai, rel = d / "take.wav", d / "limpa.wav", d / "limpeza.json"
        fala.gravar(ent, _take(ruido_amp=0.01))
        r = limpar_voz.tratar(ent, sai, rel, log=None)
        self.assertTrue(r["ruido_ia"])
        self.assertTrue(any(p.startswith("ruido (dpdfnet") for p in r["passos"]))
        self.assertEqual(len(fala.ler(sai)), len(fala.ler(ent)))
        self.assertEqual(json.loads(rel.read_text(encoding="utf-8"))["versao"], limpar_voz.VERSAO)
        self.assertNotIn("afftdn", acabamento.cadeia_voz(None, sem_afftdn=r["ruido_ia"]))
        self.assertIn("afftdn", acabamento.cadeia_voz(None))

    def test_nota_dnsmos_caindo_recusa_a_ia(self):
        _programa(self.bin, "dpdfnet", DPDFNET_FALSO)
        notas = iter([{"sig_mos": 3.4, "bak_mos": 3.0, "ovrl_mos": 3.0},   # antes
                      {"sig_mos": 2.9, "bak_mos": 3.9, "ovrl_mos": 3.1},   # depois da IA: voz pior
                      {"sig_mos": 3.4, "bak_mos": 3.0, "ovrl_mos": 3.0}])  # sem a IA
        falso = types.ModuleType("speechmos")
        falso.dnsmos = types.SimpleNamespace(run=lambda x, sr: next(notas))
        d = Path(self.tmp.name)
        fala.gravar(d / "take.wav", _take(ruido_amp=0.01))
        with mock.patch.dict(sys.modules, {"speechmos": falso}):
            r = limpar_voz.tratar(d / "take.wav", d / "limpa.wav", log=None)
        self.assertFalse(r["ruido_ia"])
        self.assertTrue(any("recusado" in a for a in r["avisos"]))
        self.assertEqual(r["nota_antes"]["motor"], "dnsmos")

    def test_ferramenta_que_quebra_rodando_nao_derruba_a_limpeza(self):
        wpe_falso = types.ModuleType("nara_wpe")
        utils = types.ModuleType("nara_wpe.utils")
        utils.stft = lambda y, size, shift: (_ for _ in ()).throw(MemoryError("sem memoria"))
        utils.istft = lambda Z, size, shift: Z
        modulo_wpe = types.ModuleType("nara_wpe.wpe")
        modulo_wpe.wpe = lambda *a, **k: None
        vad = types.ModuleType("silero_vad")
        vad.load_silero_vad = lambda: (_ for _ in ()).throw(RuntimeError("modelo JIT nao carrega"))
        vad.get_speech_timestamps = lambda *a, **k: []
        x = _take()
        with mock.patch.dict(sys.modules, {"nara_wpe": wpe_falso, "nara_wpe.utils": utils,
                                           "nara_wpe.wpe": modulo_wpe, "silero_vad": vad,
                                           "torch": types.ModuleType("torch")}):
            self.assertEqual(limpar_voz.tirar_eco(x, log=None), (None, None))
            self.assertIsNone(fala.trechos_silero(x))
            self.assertEqual(fala.trechos(x, log=None)[1], "energia")

    def test_assinatura_muda_com_a_ferramenta_instalada(self):
        antes = limpar_voz.assinatura()
        _programa(self.bin, "dpdfnet", FALHA)
        self.assertNotEqual(limpar_voz.assinatura(), antes)
        self.assertTrue(limpar_voz.assinatura().startswith(f"limpeza v{limpar_voz.VERSAO}"))


if __name__ == "__main__":
    unittest.main()
