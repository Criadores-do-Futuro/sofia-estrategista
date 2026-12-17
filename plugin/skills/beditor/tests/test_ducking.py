"""ducking.py e fala.py: a musica abaixa e abre o buraco da voz so na fala,
com os numeros do motor da plataforma, para CapCut (keyframes) e DaVinci
(WAV ja abaixado)."""
import json, subprocess, sys, tempfile, types, unittest
from pathlib import Path
from unittest import mock

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import ducking, fala  # noqa: E402

SR = 48000


def _banda_db(x, hz):
    """nivel de `x` numa banda estreita em volta de `hz` (FFT)."""
    x = np.asarray(x, np.float64)
    pot = np.abs(np.fft.rfft(x * np.hanning(len(x)))) ** 2
    f = np.fft.rfftfreq(len(x), 1 / SR)
    m = (f > hz * 0.97) & (f < hz * 1.03)
    return float(10 * np.log10(pot[m].sum() + 1e-30))


class TestKeyframes(unittest.TestCase):
    def test_rampa_do_medio_desce_em_90_ms_e_volta_em_360(self):
        pts = ducking.keyframes([(1.0, 2.0)], 4.0, abaixa_db=8, velocidade="medio")
        self.assertEqual(pts, [(0.0, 0.0), (0.91, 0.0), (1.0, -8.0), (2.0, -8.0), (2.36, 0.0), (4.0, 0.0)])

    def test_juntar_alarga_e_funde_trechos_perto(self):
        desce, volta = ducking.tempos_da_rampa("medio")
        self.assertEqual(fala.juntar([(1.0, 1.5), (1.8, 2.2), (4.0, 4.5)], 0.08, 0.05, desce + volta),
                         [(0.92, 2.25), (3.92, 4.55)])

    def test_transcricao_dos_dois_formatos(self):
        bed = {"words": [{"word": "oi", "start": 0.5, "end": 0.8}, {"word": "tudo", "start": 0.9, "end": 1.2}]}
        ref = [{"texto": "oi", "inicio_segundos": 0.0, "fim_segundos": 2.0,
                "palavras": [{"texto": "oi", "inicio_segundos": 3.0, "fim_segundos": 3.4}]}]
        self.assertEqual(fala.trechos_da_transcricao(bed), [(0.5, 1.2)])
        self.assertEqual(fala.trechos_da_transcricao(ref), [(3.0, 3.4)])


class TestAbaixar(unittest.TestCase):
    def setUp(self):
        t = np.arange(4 * SR) / SR
        self.musica = (0.1 * (np.sin(2 * np.pi * 300 * t) + np.sin(2 * np.pi * 2600 * t)
                              + np.sin(2 * np.pi * 8000 * t))).astype(np.float32)

    def test_sem_fala_a_musica_volta_igual_vezes_o_ganho(self):
        y, _ = ducking.abaixar(self.musica, [], SR, ganho_base=0.5)
        self.assertLess(np.abs(y - 0.5 * self.musica).max(), 2e-4)

    def test_na_fala_abaixa_tudo_e_a_faixa_da_voz_desce_mais(self):
        y, _ = ducking.abaixar(self.musica, [(1.0, 3.0)], SR, ganho_base=1.0)
        fala_ = slice(int(1.5 * SR), int(2.5 * SR))
        pausa = slice(int(3.5 * SR), int(4.0 * SR) - 1)
        for hz, esperado in ((300, -8), (8000, -8), (2600, -16)):
            caiu = _banda_db(y[fala_], hz) - _banda_db(self.musica[fala_], hz)
            self.assertAlmostEqual(caiu, esperado, delta=1.5, msg=f"{hz} Hz")
        self.assertAlmostEqual(_banda_db(y[pausa], 2600), _banda_db(self.musica[pausa], 2600), delta=0.5)

    def test_estereo_funciona(self):
        st = np.stack([self.musica, self.musica * 0.5], axis=1)
        y, _ = ducking.abaixar(st, [(1.0, 2.0)], SR)
        self.assertEqual(y.shape, st.shape)


class TestPreparar(unittest.TestCase):
    def test_gera_wav_e_keyframes_com_a_separacao_medida(self):
        with tempfile.TemporaryDirectory() as t:
            d = Path(t)
            tt = np.arange(5 * SR) / SR
            voz = (0.3 * np.sin(2 * np.pi * 180 * tt) * ((tt > 1) & (tt < 2.5))).astype(np.float32)
            rng = np.random.default_rng(1)
            mus = np.stack([0.2 * rng.normal(0, 1, len(tt))] * 2, axis=1).astype(np.float32)
            fala.gravar(d / "voz.wav", voz)
            fala.gravar(d / "mus.wav", mus)
            rel = ducking.preparar(d / "voz.wav", d / "mus.wav", d / "abaixada.wav", d / "k.json",
                                   motor="energia", log=None)
            self.assertTrue((d / "abaixada.wav").exists())
            gravado = json.loads((d / "k.json").read_text(encoding="utf-8"))
            self.assertEqual(gravado["motor_fala"], "energia")
            self.assertEqual(len(gravado["fala"]), 1)
            self.assertEqual(gravado["capcut"][0]["tempo_us"], 0)
            self.assertEqual(len(gravado["capcut"]), len(gravado["keyframes"]))
            ks = [k["db"] for k in gravado["keyframes"]]
            self.assertAlmostEqual(max(ks) - min(ks), 8.0, places=1)
            med = rel["medicao"]
            self.assertGreater(med["separacao_na_fala_db"], med["separacao_nas_pausas_db"] + 6)
            self.assertEqual(len(fala.ler(d / "abaixada.wav", canais=2)), len(mus))

    def test_silero_quando_instalado(self):
        torch = types.ModuleType("torch")
        torch.from_numpy = lambda a: a
        silero = types.ModuleType("silero_vad")
        silero.load_silero_vad = lambda: object()
        silero.get_speech_timestamps = lambda x, m, sampling_rate, return_seconds: [{"start": 1.0, "end": 2.0}]
        with mock.patch.dict(sys.modules, {"torch": torch, "silero_vad": silero}):
            trechos, motor = fala.trechos(np.zeros(3 * SR, np.float32), SR, log=None)
        self.assertEqual((trechos, motor), ([(1.0, 2.0)], "silero"))

    def test_sem_silero_avisa_e_usa_a_energia(self):
        avisos = []
        with mock.patch.object(fala, "trechos_silero", return_value=None):
            _, motor = fala.trechos(np.zeros(SR, np.float32), SR, log=avisos.append)
        self.assertEqual(motor, "energia")
        self.assertIn("silero-vad", avisos[0])

    def test_linha_de_comando(self):
        with tempfile.TemporaryDirectory() as t:
            d = Path(t)
            fala.gravar(d / "v.wav", np.zeros(SR, np.float32))
            fala.gravar(d / "m.wav", 0.1 * np.ones((SR, 2), np.float32))
            r = subprocess.run([sys.executable, str(Path(ducking.__file__)), "--voz", str(d / "v.wav"),
                                "--musica", str(d / "m.wav"), "--keyframes", str(d / "k.json"),
                                "--motor", "energia"], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertTrue((d / "k.json").exists())
            # o jeito do video vem como cama-db: 20 dB na fala => 12 dB nas pausas
            r = subprocess.run([sys.executable, str(Path(ducking.__file__)), "--voz", str(d / "v.wav"),
                                "--musica", str(d / "m.wav"), "--keyframes", str(d / "k2.json"),
                                "--motor", "energia", "--cama-db", "20"], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(json.loads((d / "k2.json").read_text())["separacao_db"], 12.0)
            r = subprocess.run([sys.executable, str(Path(ducking.__file__)), "--voz", str(d / "v.wav"),
                                "--musica", str(d / "m.wav"), "--keyframes", str(d / "k3.json"),
                                "--cama-db", "6"], capture_output=True, text=True)
            self.assertEqual(r.returncode, 2)


if __name__ == "__main__":
    unittest.main()
