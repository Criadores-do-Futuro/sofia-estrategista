import sys, tempfile, unittest, wave
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import trilha, acabamento, estilos


class TestTrilha(unittest.TestCase):
    def test_compor_escreve_wav_na_duracao(self):
        with tempfile.TemporaryDirectory() as t:
            saida = Path(t) / "t.wav"
            trilha.compor([{"ateS": 2.0, "clima": "abertura", "cama": "sobe"},
                           {"ateS": 4.0, "clima": "inexistente", "cama": "some"}], 4.0, saida)
            with wave.open(str(saida)) as w:
                self.assertEqual(w.getnchannels(), 2)
                self.assertAlmostEqual(w.getnframes() / w.getframerate(), 4.0, places=2)

    def test_compor_aceita_estilo_e_cai_no_padrao_sem_id_conhecido(self):
        with tempfile.TemporaryDirectory() as t:
            for estilo in ("vox", "editorial", "punk"):
                saida = Path(t) / f"{estilo}.wav"
                trilha.compor([{"ateS": 1.0, "clima": "tensao", "cama": "mantem"}], 1.0,
                              saida, estilo)
                self.assertTrue(saida.exists())

    def test_envelope_vox_sobe_mais_rapido_que_editorial(self):
        mov = {"acorde": [110.0], "ganho": 0.15, "pulso": 60, "brilho": 0.1, "tensao": 0.1}
        vox, _ = trilha.render(dict(mov), 1.0, estilos.MUSICA["vox"])
        edt, _ = trilha.render(dict(mov), 1.0, estilos.MUSICA["editorial"])
        # 0,3 s de ataque: o envelope mais curto do vox ja chegou mais perto do
        # pico do que o sustentado do editorial no mesmo instante
        i = int(0.3 * trilha.SR)
        self.assertGreater(abs(vox[i]), abs(edt[i]))

    def test_volume_da_cama(self):
        # voz -14, cama -26.2 -> 18 dB abaixo = -32 -> ganho 10^((-32+26.2)/20)
        self.assertAlmostEqual(acabamento.volume_da_cama_por_lufs(-14.0, -26.2), 0.513, places=2)


def _rms_db(*args, af=None):
    import subprocess
    medida = "astats=measure_overall=RMS_level:measure_perchannel=0"
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", *args, "-af", f"{af},{medida}" if af else medida,
                        "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace")
    return float([l for l in r.stderr.splitlines() if "RMS level dB" in l][-1].split()[-1])


class TestCamaAbreEspacoParaAVoz(unittest.TestCase):
    def test_cama_gravada_fica_cheia_sem_low_pass_fixo(self):
        tom = lambda hz, af: _rms_db("-f", "lavfi", "-i", f"sine=f={hz}:d=1", af=af)
        # o low pass fixo de 3 kHz abafava a musica o video inteiro: agora 500 Hz
        # e 6 kHz passam inteiros e so o rumor abaixo de 35 Hz cai
        self.assertGreater(tom(500, acabamento.CAMA) - tom(500, None), -0.5)
        self.assertGreater(tom(6000, acabamento.CAMA) - tom(6000, None), -0.5)
        self.assertLess(tom(15, acabamento.CAMA) - tom(15, None), -6)

    def _mistura(self, voz, hz, pasta):
        import subprocess
        saida = Path(pasta) / f"m{hz}.wav"
        grafo = ("[0:a]aresample=48000[v];[1:a]anull[m];"
                 + acabamento.mistura_voz_cama("[v]", "[m]", "[mix]") + ";[mix]anull[a]")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", voz,
                        "-f", "lavfi", "-i", f"sine=f={hz}:d=3:sample_rate=48000",
                        "-filter_complex", grafo, "-map", "[a]", str(saida)], check=True)
        return _rms_db("-ss", "1", "-t", "2", "-i", str(saida), af=f"bandpass=f={hz}:width_type=q:w=6")

    def test_sem_voz_a_cama_volta_igual_a_original(self):
        # cama - banda + banda: sem voz a soma devolve a musica, em toda frequencia
        with tempfile.TemporaryDirectory() as t:
            for hz in (300, 2600, 8000):
                ref = _rms_db("-ss", "1", "-t", "2", "-f", "lavfi", "-i", f"sine=f={hz}:d=3:sample_rate=48000",
                              af=f"bandpass=f={hz}:width_type=q:w=6")
                self.assertAlmostEqual(self._mistura("anullsrc=r=48000:cl=mono:d=3", hz, t), ref, delta=0.3)

    def test_com_voz_o_buraco_e_so_em_volta_de_2_6_khz(self):
        # voz no nivel da fala tratada (~-17 dBFS RMS): a cama inteira abaixa
        # (ducking) e a faixa da consoante desce mais, uns -8 dB a mais
        voz = "sine=f=150:d=3,volume=1.6"
        with tempfile.TemporaryDirectory() as t:
            grave, meio, agudo = (self._mistura(voz, hz, t) for hz in (300, 2600, 8000))
        self.assertLess(meio, grave - 4)
        self.assertLess(meio, agudo - 4)
        self.assertLess(abs(grave - agudo), 3)

    def test_ducking_abaixa_a_cama_so_enquanto_ha_voz(self):
        import subprocess
        with tempfile.TemporaryDirectory() as t:
            saida = Path(t) / "m.wav"
            # voz: 1 s de fala no nivel de -14 LUFS (~-12 dB RMS) e 1 s de silencio; cama: tom constante
            grafo = ("[0:a]volume=3[v];[1:a]volume=0.5[m];"
                     + acabamento.mistura_voz_cama("[v]", "[m]", "[mix]") + ";[mix]anull[a]")
            subprocess.run(["ffmpeg", "-y", "-v", "error",
                            "-f", "lavfi", "-i", "sine=f=4000:d=1,apad=pad_dur=1",
                            "-f", "lavfi", "-i", "sine=f=200:d=2",
                            "-filter_complex", grafo, "-map", "[a]", str(saida)], check=True)
            # so a cama (200 Hz) importa: tira a voz com um low pass
            com_voz = _rms_db("-t", "0.9", "-i", str(saida), af="lowpass=f=300,lowpass=f=300,lowpass=f=300")
            sem_voz = _rms_db("-ss", "1.8", "-i", str(saida), af="lowpass=f=300,lowpass=f=300,lowpass=f=300")
        self.assertLess(com_voz, sem_voz - 2)


class TestFaixaDaBiblioteca(unittest.TestCase):
    def test_expressao_do_ganho_rampa_so_onde_a_cama_muda(self):
        movs = [{"ateS": 2.0, "cama": "mantem"}, {"ateS": 4.0, "cama": "mantem"},
                {"ateS": 6.0, "cama": "some"}]
        self.assertEqual(trilha.expressao_do_ganho(movs), "1.000+(-1.000)*clip((t-3.750)/0.5,0,1)")
        self.assertEqual(trilha.expressao_do_ganho([]), "1")

    def test_faixa_curta_repete_ate_o_fim_e_some_onde_o_guia_manda(self):
        import subprocess
        with tempfile.TemporaryDirectory() as t:
            faixa, saida = Path(t) / "faixa.mp3", Path(t) / "cama.wav"
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "sine=f=220:d=1",
                            str(faixa)], check=True)
            trilha.da_biblioteca(faixa, [{"ateS": 2.0, "cama": "mantem"},
                                         {"ateS": 5.0, "cama": "some"}], 5.0, saida)
            with wave.open(str(saida)) as w:
                self.assertEqual((w.getnchannels(), w.getframerate()), (2, 48000))
                self.assertAlmostEqual(w.getnframes() / w.getframerate(), 5.0, places=1)
            tocando = _rms_db("-ss", "1.2", "-t", "0.5", "-i", str(saida))
            sumiu = _rms_db("-ss", "3.0", "-t", "0.5", "-i", str(saida))
        self.assertGreater(tocando, -30)
        self.assertLess(sumiu, tocando - 40)

    @staticmethod
    def _faixa_com_drop(caminho, drop=3.5, dur=6.0):
        # um pad agudo o tempo todo e o baixo (60 Hz) entrando de uma vez no drop
        import subprocess
        subprocess.run(["ffmpeg", "-y", "-v", "error",
                        "-f", "lavfi", "-i", f"sine=f=880:d={dur},volume=0.2",
                        "-f", "lavfi", "-i", f"sine=f=60:d={dur - drop},volume=0.8,adelay={int(drop * 1000)}",
                        "-filter_complex", "[0:a][1:a]amix=inputs=2:duration=first:normalize=0",
                        str(caminho)], check=True)
        return caminho

    def test_acha_o_drop_pelo_salto_do_grave(self):
        with tempfile.TemporaryDirectory() as t:
            quando, salto = trilha.achar_drop(self._faixa_com_drop(Path(t) / "f.wav"))
            plana, _ = trilha.achar_drop(self._faixa_com_drop(Path(t) / "p.wav", drop=0.0))
        self.assertAlmostEqual(quando, 3.5, delta=0.15)
        self.assertGreater(salto, 20)
        self.assertIsNone(plana)                 # baixo do comeco ao fim: nada salta

    def test_de_onde_a_faixa_comeca_para_o_drop_cair_no_tempo(self):
        self.assertEqual(trilha.inicio_para_o_drop(3.5, 2.0), 1.5)
        self.assertIsNone(trilha.inicio_para_o_drop(1.0, 2.0))   # atrasar deixaria o gancho mudo
        self.assertIsNone(trilha.inicio_para_o_drop(None, 2.0))

    def test_o_drop_da_faixa_cai_na_revelacao(self):
        with tempfile.TemporaryDirectory() as t:
            faixa, saida = self._faixa_com_drop(Path(t) / "f.wav"), Path(t) / "cama.wav"
            avisos = []
            inicio = trilha.da_biblioteca(faixa, [{"ateS": 5.0, "cama": "mantem"}], 5.0, saida,
                                          drop_em=2.0, log=avisos.append)
            grave = "lowpass=f=120,lowpass=f=120"
            antes = _rms_db("-ss", "1.3", "-t", "0.5", "-i", str(saida), af=grave)
            depois = _rms_db("-ss", "2.3", "-t", "0.5", "-i", str(saida), af=grave)
            # drop cedo demais para a revelacao pedida: entra do comeco e avisa
            cedo = trilha.da_biblioteca(faixa, [], 5.0, Path(t) / "c2.wav", drop_em=4.0, log=avisos.append)
        self.assertAlmostEqual(inicio, 1.5, delta=0.15)
        self.assertGreater(depois, antes + 15)
        self.assertEqual(cedo, 0.0)
        self.assertIn("vem antes da revelacao", avisos[-1])

    def test_faixa_que_nao_existe_para_com_o_caminho(self):
        with tempfile.TemporaryDirectory() as t:
            with self.assertRaises(SystemExit) as erro:
                trilha.da_biblioteca(Path(t) / "nada.mp3", [], 2.0, Path(t) / "c.wav")
        self.assertIn("nada.mp3", str(erro.exception))


if __name__ == "__main__":
    unittest.main()
