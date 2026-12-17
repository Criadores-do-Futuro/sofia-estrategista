"""acabamento: o mix inteiro em duas passadas e o teste do celular e do mono."""
import json, subprocess, sys, tempfile, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import acabamento, medir  # noqa: E402


def _ffmpeg(*args):
    subprocess.run(["ffmpeg", "-y", "-v", "error", *map(str, args)], check=True)


def _sonda(arq, entradas):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", entradas, "-of", "json", str(arq)],
                       capture_output=True, text=True, check=True)
    return json.loads(r.stdout)


class TestNormalizarMix(unittest.TestCase):
    def test_duas_passadas_acertam_loudness_e_teto_sem_mexer_no_video(self):
        with tempfile.TemporaryDirectory() as t:
            v = Path(t) / "master.mp4"
            # voz alta (-8 LUFS de sobra) com um pico batendo no teto
            _ffmpeg("-f", "lavfi", "-i", "color=c=gray:s=160x284:r=30:d=4",
                    "-f", "lavfi", "-i", "sine=f=440:d=4:sample_rate=48000,volume=6",
                    "-shortest", "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", v)
            video_antes = _sonda(v, "stream=codec_name,nb_frames,width")["streams"][0]
            r = acabamento.normalizar_mix(v, motor="loudnorm")
            self.assertEqual(r["motor"], "loudnorm-2-passadas")
            self.assertAlmostEqual(r["depois"], acabamento.MIX_LUFS, delta=1.0)
            self.assertLessEqual(r["pico"], acabamento.MIX_TP + 0.6)
            video_depois = _sonda(v, "stream=codec_name,nb_frames,width")["streams"][0]
            self.assertEqual(video_antes, video_depois)
            self.assertFalse((Path(t) / "master.norm.mp4").exists())

    def test_audio_cru_pela_entrada_em_args(self):
        with tempfile.TemporaryDirectory() as t:
            cru = Path(t) / "mix.raw"
            _ffmpeg("-f", "lavfi", "-i", "sine=f=300:d=3:sample_rate=48000", "-ac", "2",
                    "-f", "s16le", "-ar", "48000", cru)
            entrada = ["-f", "s16le", "-ar", "48000", "-ac", "2", "-i", str(cru)]
            filtro = acabamento.filtro_loudnorm_2passes(acabamento.medir_loudnorm(cru, args_entrada=entrada))
            self.assertIn("linear=true", filtro)
            self.assertIn("measured_I=", filtro)


class TestCelularEMono(unittest.TestCase):
    def test_fase_invertida_vira_aviso(self):
        with tempfile.TemporaryDirectory() as t:
            m = Path(t) / "invertido.wav"
            _ffmpeg("-f", "lavfi", "-i", "sine=f=300:d=2:sample_rate=48000",
                    "-af", "pan=stereo|c0=c0|c1=-1*c0", m)
            r = acabamento.teste_de_celular(m)
            self.assertLess(r["medidas"]["correlacao"], -0.9)
            self.assertTrue(any("fase invertida" in a for a in r["avisos"]))
            self.assertTrue(any("mono" in a for a in r["avisos"]))

    def test_mix_mono_seguro_nao_avisa(self):
        with tempfile.TemporaryDirectory() as t:
            m = Path(t) / "ok.wav"
            _ffmpeg("-f", "lavfi", "-i", "sine=f=300:d=2:sample_rate=48000", "-ac", "2", m)
            r = acabamento.teste_de_celular(m)
            self.assertEqual(r["avisos"], [])

    def test_musica_de_medio_engole_a_fala_no_celular(self):
        with tempfile.TemporaryDirectory() as t:
            d = Path(t)
            voz, cama, mix, previa = d / "voz.wav", d / "cama.wav", d / "mix.wav", d / "cel.m4a"
            # voz grave (fica no fone, some no celular) e cama so de medio (o celular realca)
            _ffmpeg("-f", "lavfi", "-i", "sine=f=150:d=3:sample_rate=48000,volume=4", voz)
            _ffmpeg("-f", "lavfi", "-i", "sine=f=2500:d=3:sample_rate=48000,volume=0.6", cama)
            _ffmpeg("-i", voz, "-i", cama, "-filter_complex", "amix=inputs=2:normalize=0,pan=stereo|c0=c0|c1=c0", mix)
            r = acabamento.teste_de_celular(mix, voz, cama, 1.0, previa)
            self.assertGreater(r["medidas"]["separacao_db"], r["medidas"]["separacao_celular_db"])
            self.assertTrue(any(a.startswith("celular:") for a in r["avisos"]))
            self.assertTrue(previa.exists())

    def test_medir_junta_os_avisos_sem_reprovar(self):
        with tempfile.TemporaryDirectory() as t:
            v = Path(t) / "v.mp4"
            _ffmpeg("-f", "lavfi", "-i", "color=c=gray:s=160x284:r=30:d=2",
                    "-f", "lavfi", "-i", "sine=f=300:d=2:sample_rate=48000",
                    "-af", "pan=stereo|c0=c0|c1=-1*c0", "-shortest",
                    "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", "-c:a", "aac", v)
            plano = {"duracaoMs": 2000, "planos": [{"id": "P0", "tipo": "fala", "t0": 0, "t1": 2000,
                                                    "duracaoMs": 2000}]}
            avisos = []
            erros = medir.avaliar(v, plano, avisos=avisos)
            self.assertEqual(erros, [])
            self.assertTrue(any("fase invertida" in a for a in avisos))


if __name__ == "__main__":
    unittest.main()
