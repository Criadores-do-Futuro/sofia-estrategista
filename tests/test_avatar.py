"""A skill sofia-avatar: o desenhista não usa acaso nem relógio, os scripts carregam e, com o navegador, a receita
vira os seis estilos, a folha para escolher, o arquivo que vai para o site (até 118 KB) e o avatar falando em MP4."""
import json
import math
import os
from pathlib import Path
import shutil
import struct
import subprocess
import tempfile
import unittest
import wave

ROOT = Path(__file__).resolve().parents[1] / 'plugin'
SKILL = ROOT / 'skills/sofia-avatar'
ESTILOS = ['desenho-animado', 'colagem', 'flat', 'traco', 'pixel', 'pop']
CHROME = Path(os.environ.get('CHROME_PATH', '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'))
TEM_NODE = shutil.which('node') is not None
TEM_NAVEGADOR = TEM_NODE and CHROME.exists() and (ROOT / 'motion/node_modules/playwright-core').exists()
TEM_FFMPEG = shutil.which('ffmpeg') is not None and shutil.which('ffprobe') is not None


def node(*args, ok=True, timeout=240):
    r = subprocess.run(['node', *map(str, args)], capture_output=True, text=True, timeout=timeout)
    if ok and r.returncode != 0:
        raise AssertionError(r.stderr)
    return r


def tamanho_do_png(arquivo):
    with open(arquivo, 'rb') as f:
        cabeca = f.read(24)
    assert cabeca[:8] == b'\x89PNG\r\n\x1a\n', f'{arquivo} não é PNG'
    return struct.unpack('>II', cabeca[16:24])


class ArquivosDaSkill(unittest.TestCase):
    def test_partes_da_skill_existem(self):
        for parte in ['SKILL.md', 'desenhista/avatar.js', 'desenhista/pagina.html', 'scripts/desenhar.mjs',
                      'scripts/falar.mjs', 'scripts/navegador.mjs', 'exemplo/receita.json', 'referencias/receita.md',
                      'referencias/fotos.md', 'referencias/realista.md', 'referencias/video.md']:
            self.assertTrue((SKILL / parte).is_file(), parte)
        self.assertTrue((ROOT / 'commands/avatar.md').is_file())

    def test_quadro_depende_so_dos_parametros(self):
        # o mesmo avatar sai igual em qualquer máquina: nada de acaso sem semente nem relógio
        for arquivo in [SKILL / 'desenhista/avatar.js', SKILL / 'desenhista/pagina.html']:
            texto = arquivo.read_text(encoding='utf-8')
            for proibido in ['Math.random', 'Date.now', 'performance.now', 'requestAnimationFrame']:
                self.assertNotIn(proibido, texto, f'{arquivo.name} usa {proibido}')

    def test_os_seis_estilos_e_os_do_site(self):
        texto = (SKILL / 'desenhista/avatar.js').read_text(encoding='utf-8')
        for estilo in ESTILOS:
            self.assertIn(f"'{estilo}'" if '-' in estilo else f'{estilo}:', texto, estilo)
        skill = (SKILL / 'SKILL.md').read_text(encoding='utf-8')
        self.assertIn('name: sofia-avatar', skill)
        self.assertLessEqual(len(skill.split('description: ', 1)[1].split('\n', 1)[0]), 1024)

    def test_exemplo_cabe_no_site(self):
        receita = json.loads((SKILL / 'exemplo/receita.json').read_text(encoding='utf-8'))
        self.assertLessEqual(len(json.dumps(receita, ensure_ascii=False)), 12000)
        self.assertIn(receita['cabelo']['estilo'], (SKILL / 'referencias/receita.md').read_text(encoding='utf-8'))

    def test_skill_nao_promete_o_que_nao_faz(self):
        skill = (SKILL / 'SKILL.md').read_text(encoding='utf-8')
        self.assertIn('Nunca', skill)  # famoso, quem não autorizou, menor
        self.assertIn('menor de idade', skill)
        self.assertIn('não imita nem clona a voz', skill)
        fotos = (SKILL / 'referencias/fotos.md').read_text(encoding='utf-8')
        self.assertIn('não vão para o site', fotos)

    def test_skill_confere_a_resposta_real_do_site_e_a_autorizacao(self):
        skill = (SKILL / 'SKILL.md').read_text(encoding='utf-8')
        self.assertNotIn('Imagem recebida', skill)
        self.assertIn('Imagem guardada no avatar', skill)  # o texto de receberImagem.ts do site
        self.assertIn('autorizacaoConfirmada: true', skill)
        self.assertIn('um envio só', skill)

    def test_navegador_sem_no_sandbox_fixo_nem_caminho_de_versao(self):
        texto = (SKILL / 'scripts/navegador.mjs').read_text(encoding='utf-8')
        self.assertNotIn('chromium-1243', texto)
        self.assertNotIn("args: ['--no-sandbox']", texto)


@unittest.skipUnless(TEM_NODE, 'Node necessário')
class Scripts(unittest.TestCase):
    def test_javascript_sem_erro_de_sintaxe(self):
        for arquivo in [SKILL / 'desenhista/avatar.js', *SKILL.glob('scripts/*.mjs')]:
            node('--check', arquivo)

    def test_sandbox_do_chrome_so_some_no_linux_como_root(self):
        codigo = (
            "import { argumentosDoChrome as a } from '" + (SKILL / 'scripts/navegador.mjs').as_uri() + "';"
            "console.log(JSON.stringify([a('linux', 0), a('linux', 501), a('darwin', 0), a('win32', undefined)]));"
        )
        r = node('--input-type=module', '-e', codigo)
        self.assertEqual(json.loads(r.stdout), [['--no-sandbox'], [], [], []])

    def test_pede_os_argumentos(self):
        self.assertNotEqual(node(SKILL / 'scripts/desenhar.mjs', ok=False).returncode, 0)
        self.assertNotEqual(node(SKILL / 'scripts/falar.mjs', ok=False).returncode, 0)

    def test_recusa_receita_grande_demais(self):
        with tempfile.TemporaryDirectory() as temp:
            receita = Path(temp) / 'receita.json'
            receita.write_text(json.dumps({'cabelo': {'estilo': 'curto'}, 'nota': 'x' * 13000}))
            r = node(SKILL / 'scripts/desenhar.mjs', '--receita', receita, '--saida', Path(temp) / 'saida', ok=False)
            self.assertNotEqual(r.returncode, 0)
            self.assertIn('12000', r.stderr)


@unittest.skipUnless(TEM_NAVEGADOR, 'Node, Chrome e playwright-core necessários')
class Desenhar(unittest.TestCase):
    def test_seis_estilos_folha_e_envio(self):
        with tempfile.TemporaryDirectory() as temp:
            saida = Path(temp) / 'desenhos'
            r = node(SKILL / 'scripts/desenhar.mjs', '--receita', SKILL / 'exemplo/receita.json', '--saida', saida,
                     '--lado', '512', '--chrome', CHROME)
            feito = json.loads(r.stdout)
            self.assertEqual([e['estilo'] for e in feito['estilos']], ESTILOS)
            for e in feito['estilos']:
                self.assertEqual(tamanho_do_png(e['imagem']), (512, 512))
                self.assertTrue(e['envio'] and Path(e['envio']).is_file(), e['estilo'])
                self.assertLessEqual(e['bytesDoEnvio'], 118000, e['estilo'])
            largura, altura = tamanho_do_png(feito['folha'])
            self.assertGreater(largura, 1000)
            self.assertGreater(altura, 500)

    def test_estilo_errado_para_com_a_lista(self):
        with tempfile.TemporaryDirectory() as temp:
            r = node(SKILL / 'scripts/desenhar.mjs', '--receita', SKILL / 'exemplo/receita.json', '--saida', temp,
                     '--estilos', 'realista', '--chrome', CHROME, ok=False)
            self.assertNotEqual(r.returncode, 0)
            self.assertIn('flat', r.stderr)

    def test_mesma_receita_mesmo_desenho(self):
        with tempfile.TemporaryDirectory() as temp:
            temp = Path(temp)
            for pasta in ['a', 'b']:
                node(SKILL / 'scripts/desenhar.mjs', '--receita', SKILL / 'exemplo/receita.json', '--saida', temp / pasta,
                     '--estilos', 'pixel', '--lado', '256', '--chrome', CHROME)
            self.assertEqual((temp / 'a/pixel.png').read_bytes(), (temp / 'b/pixel.png').read_bytes())


@unittest.skipUnless(TEM_NAVEGADOR and TEM_FFMPEG, 'Node, Chrome, playwright-core e FFmpeg necessários')
class Falar(unittest.TestCase):
    def test_avatar_falando_vira_mp4_com_som(self):
        with tempfile.TemporaryDirectory() as temp:
            temp = Path(temp)
            audio = temp / 'fala.wav'
            taxa = 16000
            with wave.open(str(audio), 'wb') as w:
                w.setnchannels(1)
                w.setsampwidth(2)
                w.setframerate(taxa)
                quadros = bytearray()
                for i in range(int(taxa * 1.6)):
                    t = i / taxa
                    envelope = 0.6 if int(t * 4) % 2 == 0 else 0.02  # fala e pausa a cada 0,25 s
                    quadros += struct.pack('<h', int(12000 * envelope * math.sin(2 * math.pi * 220 * t)))
                w.writeframes(bytes(quadros))
            video = temp / 'avatar.mp4'
            r = node(SKILL / 'scripts/falar.mjs', '--receita', SKILL / 'exemplo/receita.json', '--estilo', 'flat',
                     '--audio', audio, '--saida', video, '--formato', 'quadrado', '--fps', '12', '--chrome', CHROME)
            feito = json.loads(r.stdout)
            self.assertEqual((feito['largura'], feito['altura']), (1080, 1080))
            sonda = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_type,codec_name',
                                    '-of', 'json', str(video)], capture_output=True, text=True, check=True)
            tipos = {s['codec_type']: s['codec_name'] for s in json.loads(sonda.stdout)['streams']}
            self.assertEqual(tipos.get('video'), 'h264')
            self.assertIn('audio', tipos)


if __name__ == '__main__':
    unittest.main()
