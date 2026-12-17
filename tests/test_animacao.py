"""A skill sofia-animacao: o motor carrega, o projeto nasce no formato pedido, os quadros saem e o som tem a duração certa."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
import wave

ROOT = Path(__file__).resolve().parents[1] / 'plugin'
SKILL = ROOT / 'skills/sofia-animacao'
CHROME = Path(os.environ.get('CHROME_PATH', '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'))
TEM_NODE = shutil.which('node') is not None
TEM_NAVEGADOR = TEM_NODE and shutil.which('ffmpeg') and CHROME.exists() and (ROOT / 'motion/node_modules/playwright-core').exists()
try:
    import numpy  # noqa: F401
    TEM_NUMPY = True
except ImportError:  # pragma: no cover
    TEM_NUMPY = False


def node(*args, ok=True, timeout=120):
    r = subprocess.run(['node', *map(str, args)], capture_output=True, text=True, timeout=timeout)
    if ok and r.returncode != 0:
        raise AssertionError(r.stderr)
    return r


class ArquivosDaSkill(unittest.TestCase):
    def test_partes_da_skill_existem(self):
        for parte in ['SKILL.md', 'motor/motor.js', 'scripts/novo.mjs', 'scripts/quadros.mjs', 'scripts/juntar.mjs',
                      'som/sintetizador.py', 'modelo/animation.js', 'modelo/motion.json', 'modelo/som.py',
                      'exemplo/ponte-ao-entardecer/animation.js', 'exemplo/ponte-ao-entardecer/som.py',
                      'referencias/motor.md', 'referencias/direcao-de-arte.md', 'referencias/atuacao.md',
                      'referencias/planos-e-camera.md', 'referencias/som.md', 'referencias/conferencia.md']:
            self.assertTrue((SKILL / parte).is_file(), parte)

    def test_quadro_depende_so_do_tempo(self):
        # nada de acaso sem semente nem relógio no motor e nos filmes que vêm com a skill
        for arquivo in [SKILL / 'motor/motor.js', SKILL / 'modelo/animation.js', SKILL / 'exemplo/ponte-ao-entardecer/animation.js']:
            texto = arquivo.read_text(encoding='utf-8')
            for proibido in ['Math.random', 'Date.now', 'performance.now', 'requestAnimationFrame']:
                self.assertNotIn(proibido, texto, f'{arquivo.name} usa {proibido}')


@unittest.skipUnless(TEM_NODE, 'Node necessário')
class ProjetoNovo(unittest.TestCase):
    def test_javascript_sem_erro_de_sintaxe(self):
        for arquivo in [SKILL / 'motor/motor.js', SKILL / 'modelo/animation.js', SKILL / 'exemplo/ponte-ao-entardecer/animation.js', *SKILL.glob('scripts/*.mjs')]:
            node('--check', arquivo)

    def test_cria_projeto_vertical_com_o_motor_antes_do_filme(self):
        with tempfile.TemporaryDirectory() as temp:
            projeto = Path(temp) / 'filme'
            node(SKILL / 'scripts/novo.mjs', '--projeto', projeto, '--formato', 'vertical', '--duracao', '12')
            cfg = json.loads((projeto / 'motion.json').read_text())
            self.assertEqual((cfg['width'], cfg['height'], cfg['duration']), (1080, 1920, 12))
            html = (projeto / 'index.html').read_text()
            self.assertLess(html.index('motor.js'), html.index('animation.js'))
            self.assertTrue((projeto / 'som.py').is_file())
            self.assertNotEqual(node(SKILL / 'scripts/novo.mjs', '--projeto', projeto, ok=False).returncode, 0)  # não sobrescreve

    def test_exemplo_traz_o_formato_dele(self):
        with tempfile.TemporaryDirectory() as temp:
            projeto = Path(temp) / 'ponte'
            node(SKILL / 'scripts/novo.mjs', '--projeto', projeto, '--exemplo', 'ponte-ao-entardecer')
            cfg = json.loads((projeto / 'motion.json').read_text())
            self.assertEqual((cfg['width'], cfg['height'], cfg['duration']), (1920, 1080, 8))


@unittest.skipUnless(TEM_NAVEGADOR, 'Node, FFmpeg, Chrome e playwright-core necessários')
class Quadros(unittest.TestCase):
    def test_tira_quadros_e_folha_fora_do_projeto(self):
        with tempfile.TemporaryDirectory() as temp:
            temp = Path(temp)
            projeto, saida = temp / 'filme', temp / 'quadros'
            node(SKILL / 'scripts/novo.mjs', '--projeto', projeto)
            (projeto / 'motion.json').write_text(json.dumps({'width': 216, 'height': 384, 'fps': 24, 'duration': 2}))
            node(SKILL / 'scripts/quadros.mjs', '--projeto', projeto, '--saida', saida, '--tempos', '0.5,1.5', '--folha', timeout=180)
            self.assertEqual(len(list(saida.glob('q_*.png'))), 2)
            self.assertTrue((saida / 'folha.jpg').is_file())
            self.assertNotEqual(node(SKILL / 'scripts/quadros.mjs', '--projeto', projeto, '--saida', projeto / 'q', ok=False).returncode, 0)


@unittest.skipUnless(TEM_NUMPY, 'numpy necessário')
class Som(unittest.TestCase):
    def test_som_do_exemplo_tem_a_duracao_do_filme(self):
        with tempfile.TemporaryDirectory() as temp:
            saida = Path(temp) / 'som.wav'
            env = {**os.environ, 'SOFIA_SOM': str(SKILL / 'som')}
            r = subprocess.run([sys.executable, '-I', str(SKILL / 'exemplo/ponte-ao-entardecer/som.py'), str(saida)], capture_output=True, text=True, env=env, timeout=120)
            self.assertEqual(r.returncode, 0, r.stderr)
            with wave.open(str(saida)) as w:
                self.assertEqual((w.getnchannels(), w.getframerate()), (2, 48000))
                self.assertAlmostEqual(w.getnframes() / w.getframerate(), 8.0, places=2)


@unittest.skipUnless(TEM_NODE and shutil.which('ffmpeg'), 'node e ffmpeg necessários')
class Juntar(unittest.TestCase):
    """O juntar põe a trilha da biblioteca e, por baixo, o foley do sintetizador, e normaliza para as redes."""

    def _arquivos(self, temp):
        video, trilha, foley = Path(temp) / 'mudo.mp4', Path(temp) / 'trilha.wav', Path(temp) / 'foley.wav'
        ff = ['ffmpeg', '-y', '-v', 'error']
        subprocess.run([*ff, '-f', 'lavfi', '-i', 'color=c=black:s=64x112:d=2:r=10', '-pix_fmt', 'yuv420p', str(video)], check=True)
        subprocess.run([*ff, '-f', 'lavfi', '-i', 'sine=f=220:d=2', '-ac', '2', str(trilha)], check=True)
        subprocess.run([*ff, '-f', 'lavfi', '-i', 'sine=f=3000:d=2', '-ac', '2', str(foley)], check=True)
        return video, trilha, foley

    def _tem_audio(self, arquivo):
        r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'a', '-show_entries', 'stream=codec_name',
                            '-of', 'csv=p=0', str(arquivo)], capture_output=True, text=True)
        return r.stdout.strip()

    def test_junta_trilha_e_foley(self):
        with tempfile.TemporaryDirectory() as temp:
            video, trilha, foley = self._arquivos(temp)
            saida = Path(temp) / 'filme.mp4'
            node(SKILL / 'scripts/juntar.mjs', '--video', video, '--som', trilha, '--foley', foley, '--saida', saida)
            self.assertEqual(self._tem_audio(saida), 'aac')
            sem = Path(temp) / 'sem-foley.mp4'
            node(SKILL / 'scripts/juntar.mjs', '--video', video, '--som', trilha, '--saida', sem)
            self.assertEqual(self._tem_audio(sem), 'aac')

    def test_recusa_volume_do_foley_fora_da_faixa(self):
        with tempfile.TemporaryDirectory() as temp:
            video, trilha, foley = self._arquivos(temp)
            r = node(SKILL / 'scripts/juntar.mjs', '--video', video, '--som', trilha, '--foley', foley,
                     '--volume-do-foley', '6', '--saida', Path(temp) / 'x.mp4', ok=False)
            self.assertNotEqual(r.returncode, 0)
            self.assertIn('--volume-do-foley', r.stderr)


if __name__ == '__main__':
    unittest.main()
