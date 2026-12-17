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


class TestGanhoETeto(unittest.TestCase):
    def test_mix_baixo_com_pico_sobe_sem_passar_do_teto_nem_mudar_a_amostragem(self):
        with tempfile.TemporaryDirectory() as t:
            cru, norm, m4a = Path(t) / "mix.raw", Path(t) / "norm.raw", Path(t) / "mix.m4a"
            # baixo (-26 LUFS) e com um estalo no pico: o loudnorm linear nao alcancaria o alvo
            _ffmpeg("-f", "lavfi", "-i", "sine=f=220:d=6:sample_rate=48000,volume=0.5",
                    "-f", "lavfi", "-i", "sine=f=3000:d=0.004:sample_rate=48000",
                    "-filter_complex", "[1]adelay=2000,volume=7.5[p];[0][p]amix=inputs=2:normalize=0",
                    "-ac", "2", "-f", "s16le", "-ar", "48000", cru)
            entrada = ["-f", "s16le", "-ar", "48000", "-ac", "2", "-i", str(cru)]
            filtro = acabamento.filtro_ganho_e_teto(acabamento.medir_loudnorm(cru, args_entrada=entrada))
            self.assertNotIn("loudnorm", filtro)
            _ffmpeg(*entrada, "-af", filtro, "-ar", "48000", "-ac", "2", "-f", "s16le", norm)
            self.assertEqual(norm.stat().st_size, cru.stat().st_size)      # nem atraso nem sobra
            _ffmpeg("-f", "s16le", "-ar", "48000", "-ac", "2", "-i", norm, "-c:a", "aac", m4a)
            self.assertEqual(_sonda(m4a, "stream=sample_rate")["streams"][0]["sample_rate"], "48000")
            depois = acabamento.medir_loudnorm(m4a)
            self.assertAlmostEqual(float(depois["input_i"]), acabamento.MIX_LUFS, delta=1.0)
            self.assertLessEqual(float(depois["input_tp"]), acabamento.MIX_TP)

    def test_mix_mudo_fica_como_esta(self):
        filtro = acabamento.filtro_ganho_e_teto({"input_i": "-inf"})
        self.assertTrue(filtro.startswith("volume=0.00dB,"))


class TestCelularEMono(unittest.TestCase):
    def test_estereo_largo_normal_nao_avisa_de_mono(self):
        with tempfile.TemporaryDirectory() as t:
            m = Path(t) / "largo.wav"
            # esquerdo e direito sem nada em comum: perde os 3 dB de base e mais 3, no limite
            _ffmpeg("-f", "lavfi", "-i", "anoisesrc=d=3:c=pink:seed=1:a=0.2",
                    "-f", "lavfi", "-i", "anoisesrc=d=3:c=pink:seed=2:a=0.2",
                    "-filter_complex", "[0][1]join=inputs=2:channel_layout=stereo", m)
            r = acabamento.teste_de_celular(m)
            self.assertLessEqual(r["medidas"]["mono_perda_db"], acabamento.MONO_PERDA_MAX_DB)
            self.assertFalse(any(a.startswith("mono:") for a in r["avisos"]))

    def test_voz_mono_e_cama_estereo_perdem_o_mesmo_no_celular(self):
        with tempfile.TemporaryDirectory() as t:
            mono, estereo = Path(t) / "voz.wav", Path(t) / "cama.wav"
            _ffmpeg("-f", "lavfi", "-i", "sine=f=1000:d=3:sample_rate=48000", mono)
            _ffmpeg("-f", "lavfi", "-i", "sine=f=1000:d=3:sample_rate=48000", "-ac", "2", estereo)
            perda_mono = acabamento.lufs(mono) - acabamento._lufs_af(mono, acabamento.CELULAR)
            perda_estereo = acabamento.lufs(estereo) - acabamento._lufs_af(estereo, acabamento.CELULAR)
            self.assertAlmostEqual(perda_mono, perda_estereo, delta=0.3)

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
