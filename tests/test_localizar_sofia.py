import importlib.util
import json
import subprocess
import sys
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1] / 'plugin'
SCRIPT = ROOT / 'scripts/localizar_sofia.py'
spec = importlib.util.spec_from_file_location('localizar_sofia', SCRIPT)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


class SofiaTest(unittest.TestCase):
    def test_localiza_fichas_num_acervo_e_recusa_travessia(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root/'references/formatos').mkdir(parents=True)
            (root/'references/principios.md').write_text('p')
            (root/'references/formatos/dinamismo.md').write_text('d')
            result = mod.localizar(root, 'dinamismo')
            self.assertEqual(Path(result['formato']).read_text(), 'd')
            with self.assertRaises(ValueError):
                mod.localizar(root, '../../segredo')
            with self.assertRaises(ValueError):
                mod.localizar(root, 'formato-desconhecido')

    def test_sem_acervo_aponta_para_o_sofia_metodo(self):
        # Desde a 2.9.0 o plugin não traz as fichas: o método vem do conector, depois do login.
        self.assertIsNone(mod.acervo_padrao({}))
        result = mod.pecas_do_metodo('dinamismo', 'ihc')
        self.assertEqual(result['ferramenta'], 'sofia_metodo')
        self.assertEqual(result['pecas'], ['formatos/dinamismo', 'principios', 'estruturas-de-roteiro/ihc'])
        self.assertEqual(mod.pecas_do_metodo('vlog')['pecas'], ['formatos/vlog', 'principios'])
        for ruim in ('../segredo', 'Formato', ''):
            with self.subTest(nome=ruim), self.assertRaises(ValueError):
                mod.pecas_do_metodo(ruim)
        with self.assertRaises(ValueError):
            mod.pecas_do_metodo('vlog', '../x')

    def test_linha_de_comando_sem_acervo(self):
        ambiente = {'PATH': '/usr/bin:/bin'}
        saida = subprocess.run([sys.executable, str(SCRIPT), 'tela-dividida'], capture_output=True, text=True,
                               env=ambiente, check=True)
        self.assertEqual(json.loads(saida.stdout)['pecas'], ['formatos/tela-dividida', 'principios'])

    def test_variavel_de_ambiente_vence(self):
        self.assertEqual(mod.acervo_padrao({'SOFIA_ACERVO_DIR': '/a', 'BEDITOR_SOFIA_DIR': '/b'}), Path('/a'))
        self.assertEqual(mod.acervo_padrao({'BEDITOR_SOFIA_DIR': '/b'}), Path('/b'))

    def test_o_plugin_nao_traz_as_fichas(self):
        self.assertFalse((ROOT / 'skills/sofia-estrategista/references/formatos').exists())
        self.assertFalse((ROOT / 'skills/sofia-estrategista/references/principios.md').exists())


if __name__ == '__main__':
    unittest.main()
