"""Os estilos que a Sofia edita, da página /estilos/edicao/<id> do site (2.13.0).

O site copia um pedido com `estilo de edição "<Nome>" (<id>)` e a arte escolhida. A lista dos ids mora em
`skills/sofia-editora/references/estilos-do-site.json`, e o site confere, num teste dele, que a página bate com esse
arquivo dentro do pacote do kit. Aqui o lado do plugin: o índice é coerente com as skills, os atalhos e as
referências que existem, a referência explica cada id e cada opção, e as skills de edição sabem reconhecer o pedido.

Para rodar: python3 -m unittest discover -s tests
"""
import json
import re
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
ROOT = REPO / 'plugin'
PASTA = ROOT / 'skills/sofia-editora/references'
INDICE = PASTA / 'estilos-do-site.json'
GUIA = PASTA / 'estilos-do-site.md'

# O formato do id no site (src/content/estilos/formato.ts): minúsculas, números e hífen.
FORMATO_DO_ID = re.compile(r'^[a-z0-9]+(?:-[a-z0-9]+)*$')
SKILLS_DE_EDICAO = {'sofia-editora', 'beditor', 'motion-vox'}
# Os oito estilos da página no site, PR 224. Um estilo novo no site entra aqui e no índice juntos.
IDS = ['tela-dividida', 'analise', 'dinamismo', 'motion-editorial', 'colagem', 'motion-narrativo', 'so-legenda',
       'do-jeito-da-referencia']


def estilos():
    return json.loads(INDICE.read_text(encoding='utf-8'))['estilos']


class IndiceTest(unittest.TestCase):
    def test_os_oito_ids_do_site_na_ordem_da_pagina(self):
        self.assertEqual([e['id'] for e in estilos()], IDS)

    def test_cada_estilo_aponta_para_o_que_existe_no_plugin(self):
        for e in estilos():
            with self.subTest(estilo=e['id']):
                self.assertRegex(e['id'], FORMATO_DO_ID)
                self.assertTrue(e['nome'].strip())
                self.assertIn(e['skill'], SKILLS_DE_EDICAO)
                self.assertTrue((ROOT / 'skills' / e['skill'] / 'SKILL.md').is_file())
                self.assertTrue((ROOT / e['referencia']).is_file(), e['referencia'])
                for comando in e['comandos']:
                    self.assertTrue((ROOT / 'commands' / f'{comando}.md').is_file(), comando)

    def test_os_controles_de_arte_tem_id_rotulo_e_opcoes_unicas(self):
        for e in estilos():
            ids = [c['id'] for c in e['arte']]
            with self.subTest(estilo=e['id']):
                self.assertGreaterEqual(len(ids), 2)
                self.assertEqual(len(set(ids)), len(ids))
                for c in e['arte']:
                    self.assertIn(c['tipo'], ('cor', 'escolha'))
                    self.assertTrue(c['rotulo'].strip())
                    if c['tipo'] == 'escolha':
                        self.assertGreaterEqual(len(c['opcoes']), 2)
                        self.assertEqual(len(set(c['opcoes'])), len(c['opcoes']))
                    else:
                        self.assertNotIn('opcoes', c)

    def test_a_analise_nao_tem_cor(self):
        # O render da análise desenha nas cores do registro e não recebe outra: cor ali seria promessa vazia.
        analise = next(e for e in estilos() if e['id'] == 'analise')
        self.assertFalse([c for c in analise['arte'] if c['tipo'] == 'cor'])

    def test_a_tela_dividida_so_em_cima_e_embaixo(self):
        # Lado a lado não existe nesta versão: o enquadramento do rosto e a máscara são só na vertical.
        tela = next(e for e in estilos() if e['id'] == 'tela-dividida')
        divisao = next(c for c in tela['arte'] if c['id'] == 'divisao')
        self.assertEqual(divisao['opcoes'], ['36', '40', '44', '46'])


class GuiaTest(unittest.TestCase):
    def setUp(self):
        self.texto = GUIA.read_text(encoding='utf-8')

    def test_reconhece_os_dois_pedidos_do_site(self):
        self.assertIn('Sofia, edita o meu vídeo no estilo de edição "<Nome>" (<id>).', self.texto)
        self.assertIn('Sofia, quero sugestões de arte para o estilo de edição "<Nome>" (<id>)', self.texto)
        self.assertIn('A arte que escolhi:', self.texto)
        self.assertIn('Parta do que escolhi no site:', self.texto)

    def test_cada_estilo_tem_a_secao_com_cada_controle_e_opcao(self):
        for e in estilos():
            with self.subTest(estilo=e['id']):
                partes = self.texto.split(f"### `{e['id']}`\n", 1)
                self.assertEqual(len(partes), 2, 'falta a seção do estilo')
                secao = partes[1].split('\n### ', 1)[0].split('\n## ', 1)[0]
                for c in e['arte']:
                    self.assertIn(f"`{c['id']}` \"{c['rotulo']}\"", secao)
                    for o in c.get('opcoes', []):
                        self.assertIn(f'`{o}`', secao, f"{c['id']}.{o}")
                self.assertIn(f"| `{e['id']}` |", self.texto, 'falta na tabela "Para onde vai"')

    def test_ignora_o_que_nao_e_opcao_e_avisa(self):
        self.assertIn('ignore e diga', self.texto)
        self.assertIn('`#rrggbb`', self.texto)


class SkillsTest(unittest.TestCase):
    def test_as_skills_de_edicao_e_o_atalho_da_analise_apontam_para_o_guia(self):
        for rel in ('skills/sofia-editora/SKILL.md', 'skills/beditor/SKILL.md', 'skills/motion-vox/SKILL.md',
                    'commands/editar-analise.md'):
            with self.subTest(arquivo=rel):
                texto = (ROOT / rel).read_text(encoding='utf-8')
                self.assertIn('estilos-do-site.md', texto)
                self.assertIn('estilo de edição', texto)

    def test_a_sofia_estrategista_manda_o_pedido_para_a_editora(self):
        texto = (ROOT / 'skills/sofia-estrategista/SKILL.md').read_text(encoding='utf-8')
        self.assertRegex(texto, r'estilo de edição "<Nome>" \(<id>\)`[^.\n]*vai para a skill `sofia-editora`')


if __name__ == '__main__':
    unittest.main()
