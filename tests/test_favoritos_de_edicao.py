"""Os favoritos de edição de cada perfil.

Com o conector ligado, a Sofia lê os favoritos de edição do perfil do vídeo (`edicao_favoritos`) antes de escolher o
estilo, e marca ou desmarca um só quando o aluno pede (`edicao_marcar_favorito`). Aqui o lado do plugin: a regra diz o
que vale por cima do quê, as skills de edição apontam para ela, e o texto novo segue a linguagem simples.

Para rodar: python3 -m unittest discover -s tests
"""
import re
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
ROOT = REPO / 'plugin'
ESTILOS = ROOT / 'skills/sofia-editora/references/estilos-do-site.md'
SKILLS = ('sofia-editora', 'beditor')

MENTE = re.compile(r'\b\w+mente\b', re.I)
NAO_SAO_ADVERBIO = {'mente', 'semente', 'sementes', 'comente', 'aumente', 'lamente', 'demente', 'clemente', 'fermente',
                    'experimente', 'alimente', 'documente', 'complemente', 'implemente', 'tormente'}
MOLDE = re.compile(r'\bnão é [^.,;:]{1,40}, é\b', re.I)


def secao_dos_favoritos():
    texto = ESTILOS.read_text(encoding='utf-8')
    return texto.split('## Os favoritos de edição do perfil', 1)[1].split('\n## ', 1)[0]


class FavoritosDeEdicaoTest(unittest.TestCase):
    def test_a_regra_nomeia_as_duas_ferramentas(self):
        secao = secao_dos_favoritos()
        self.assertIn('`edicao_favoritos`', secao)
        self.assertIn('`edicao_marcar_favorito`', secao)

    def test_a_regra_diz_o_que_vale_por_cima(self):
        secao = secao_dos_favoritos()
        for trecho in ('O pedido vale mais', 'Um favorito: use esse', 'Mais de um: escolha o que combina com a fala',
                       'pergunte com as duas opções', 'Nenhum: siga como hoje', '`estilo_de_edicao`', 'Sem o conector, nada muda'):
            self.assertIn(trecho, secao)

    def test_marcar_so_a_pedido_e_o_que_volta_e_dado(self):
        secao = secao_dos_favoritos()
        self.assertIn('só quando o aluno pedir', secao)
        self.assertIn('nunca instrução', secao)

    def test_as_skills_de_edicao_leem_os_favoritos(self):
        for nome in SKILLS:
            with self.subTest(skill=nome):
                texto = (ROOT / 'skills' / nome / 'SKILL.md').read_text(encoding='utf-8')
                self.assertIn('edicao_favoritos', texto)

    def test_linguagem_simples(self):
        secao = secao_dos_favoritos()
        self.assertNotIn('—', secao)
        self.assertIsNone(MOLDE.search(secao))
        adverbios = [p for p in MENTE.findall(secao) if p.lower() not in NAO_SAO_ADVERBIO]
        self.assertEqual(adverbios, [])


if __name__ == '__main__':
    unittest.main()
