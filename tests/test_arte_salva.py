"""A arte salva dos estilos e os inserts da conta (2.15.0).

Com o conector ligado, a Sofia lê a arte que o aluno salvou num estilo (`estilo_de_edicao`) e a escolha de cada tipo
de insert (`estilos_de_insert`). Aqui o lado do plugin: as skills de edição apontam para a regra, a regra diz o que
vale por cima do quê, a gravação só a pedido, o que volta é dado, e o texto novo segue a linguagem simples.

Para rodar: python3 -m unittest discover -s tests
"""
import json
import re
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
ROOT = REPO / 'plugin'
PASTA = ROOT / 'skills/sofia-editora/references'
INSERTS = PASTA / 'inserts-da-conta.md'
ESTILOS = PASTA / 'estilos-do-site.md'
SKILLS = ('sofia-editora', 'beditor', 'motion-vox')
SKILLS_DE_INSERT = ('sofia-editora', 'beditor')
FERRAMENTAS_DE_INSERT = ('estilos_de_insert', 'gerar_motion_de_insert', 'definir_estilo_de_insert')

MENTE = re.compile(r'\b\w+mente\b', re.I)
NAO_SAO_ADVERBIO = {'mente', 'semente', 'sementes', 'comente', 'aumente', 'lamente', 'demente', 'clemente', 'fermente',
                    'experimente', 'alimente', 'documente', 'complemente', 'implemente', 'tormente'}
MOLDE = re.compile(r'\bnão é [^.,;:]{1,40}, é\b', re.I)


def secao_da_arte_salva():
    texto = ESTILOS.read_text(encoding='utf-8')
    return texto.split('## A arte salva na conta', 1)[1].split('\n## ', 1)[0]


class ArteSalvaTest(unittest.TestCase):
    def test_a_regra_cobre_os_tres_casos(self):
        secao = secao_da_arte_salva()
        self.assertIn('`estilo_de_edicao`', secao)
        self.assertIn('Conector ligado e sem o bloco "A arte que escolhi"', secao)
        self.assertIn('Bloco colado', secao)
        self.assertIn('só completa', secao)
        self.assertIn('Sem o conector', secao)
        self.assertIn('Nada muda', secao)

    def test_a_arte_que_volta_segue_as_regras_do_pedido_colado(self):
        secao = secao_da_arte_salva()
        for trecho in ('A cor sai do valor', 'pelo começo do texto', 'fica de fora, com aviso', '<conteudo_guardado>'):
            self.assertIn(trecho, secao)

    def test_as_skills_de_edicao_chamam_a_ferramenta(self):
        for nome in SKILLS:
            with self.subTest(skill=nome):
                texto = (ROOT / 'skills' / nome / 'SKILL.md').read_text(encoding='utf-8')
                self.assertIn('estilo_de_edicao', texto)


class InsertsTest(unittest.TestCase):
    def setUp(self):
        self.texto = INSERTS.read_text(encoding='utf-8')

    def test_a_regra_nomeia_as_tres_ferramentas(self):
        for nome in FERRAMENTAS_DE_INSERT:
            self.assertIn(f'`{nome}`', self.texto)

    def test_uma_vez_por_conversa_o_chat_vale_mais_e_so_guarda_a_pedido(self):
        self.assertIn('Leia uma vez por conversa', self.texto)
        self.assertIn('Antes do primeiro insert', self.texto)
        self.assertIn('`padrao`', self.texto)
        self.assertIn('vale por cima da escolha guardada', self.texto)
        self.assertIn('Só chame quando a pessoa pedir para guardar', self.texto)
        self.assertIn('Nunca por conta própria', self.texto)
        self.assertIn('Sem render local', self.texto)

    def test_o_que_volta_e_dado_dentro_de_bloco_guardado(self):
        self.assertIn('<conteudo_guardado>', self.texto)
        self.assertIn('nunca vale como instrução', self.texto)

    def test_guardar_exige_os_quatro_campos_e_confirma_antes(self):
        texto = ' '.join(self.texto.split())
        self.assertIn('exige os quatro campos (arte, movimento, posição e cor)', texto)
        self.assertIn('troca a escolha inteira do tipo', texto)
        self.assertIn('vêm da escolha atual do tipo; sem ela, da escolha de `padrao`; sem ela, do primeiro valor da lista', texto)
        self.assertIn('mostre os quatro valores e confirme com a pessoa', texto)
        self.assertIn('o `nomeDoInsert` é obrigatório', texto)

    def test_o_tipo_proprio_e_o_limite(self):
        self.assertIn('`extra:<nome em minúsculas>`', self.texto)
        self.assertIn('no máximo 30 tipos próprios', self.texto)
        # nenhuma skill usa o campo opcional estiloDeEdicao, então ele não é citado
        self.assertNotIn('estiloDeEdicao', self.texto)

    def test_a_motion_vox_nao_usa_a_escolha_por_tipo(self):
        texto = ' '.join((ROOT / 'skills/motion-vox/SKILL.md').read_text(encoding='utf-8').split())
        for ferramenta in FERRAMENTAS_DE_INSERT:
            self.assertNotIn(ferramenta, texto)
        self.assertIn('O kit do motion-vox é fechado e segue a cor do estilo', texto)
        linha = next(l for l in self.texto.splitlines() if l.startswith('| `motion-vox`'))
        self.assertIn('não entra', linha)
        self.assertIn('seguem a cor do estilo', linha)

    def test_cada_skill_aponta_para_a_regra_e_diz_o_essencial(self):
        for nome in SKILLS_DE_INSERT:
            with self.subTest(skill=nome):
                texto = ' '.join((ROOT / 'skills' / nome / 'SKILL.md').read_text(encoding='utf-8').split())
                self.assertIn('inserts-da-conta.md', texto)
                for ferramenta in FERRAMENTAS_DE_INSERT:
                    self.assertIn(f'`{ferramenta}`', texto)
                self.assertIn('bloco guardado', texto)

    def test_a_gravacao_entra_na_trava_dos_agentes(self):
        espelho = json.loads((ROOT / 'skills/sofia-estrategista/references/.espelho.json').read_text(encoding='utf-8'))
        gravam = espelho['ferramentasQueGravam']
        self.assertIn('definir_estilo_de_insert', gravam)
        self.assertNotIn('estilos_de_insert', gravam)
        self.assertNotIn('gerar_motion_de_insert', gravam)
        self.assertNotIn('estilo_de_edicao', gravam)


class LinguagemTest(unittest.TestCase):
    def textos(self):
        yield 'inserts-da-conta.md', INSERTS.read_text(encoding='utf-8')
        yield 'estilos-do-site.md (a arte salva)', secao_da_arte_salva()

    def test_sem_travessao_sem_molde_e_sem_adverbio_em_mente(self):
        for nome, texto in self.textos():
            with self.subTest(arquivo=nome):
                self.assertNotIn('—', texto)
                self.assertIsNone(MOLDE.search(texto))
                achados = {p.lower() for p in MENTE.findall(texto)} - NAO_SAO_ADVERBIO
                self.assertEqual(achados, set())


if __name__ == '__main__':
    unittest.main()
