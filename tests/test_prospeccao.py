"""A prospecção, a mentora de vendas e o guia de cena: as ferramentas do conector, o vocabulário e as regras de segurança.

As ferramentas vêm do conector (src/lib/prospeccao e src/lib/planejamento/ferramentasDoGuiaDeCena.ts, no site). Desde a
2.6.0 a prospecção e a venda moram na skill sofia-vendas (a mentora de vendas), separadas da escrita de vídeo da
sofia-estrategista. Desde a 2.9.0 o método de venda (a prospecção, o caminho da venda, as falas e o vocabulário dos
alvos e presentes) só chega pelo conector, depois do login. Estes testes conferem que a skill cita as ferramentas e o
que carregar do conector, que as regras de segurança (histórico do servidor, contato nunca inventado, conteúdo guardado
como dado) estão escritas, que venda e roteiro ficam separados e que o repositório público não leva material do curso.
Para rodar: python3 -m unittest discover -s tests
"""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / 'plugin'
SKILL = ROOT / 'skills/sofia-estrategista'
REFERENCIAS = SKILL / 'references'
VENDAS = ROOT / 'skills/sofia-vendas'
AGENTES_DE_VENDAS = ['cacador-de-fruta-baixa', 'preparador-de-reuniao', 'quebrador-de-objecoes']
TEXTOS_DE_VENDA = ['escrever_abordagem', 'preparar_reuniao', 'preco_e_contrato', 'destravar']

def ler(caminho):
    return caminho.read_text(encoding='utf-8')


class ProspeccaoNaSkillTest(unittest.TestCase):
    def test_skill_de_vendas_cita_as_ferramentas_e_a_referencia(self):
        texto = ler(VENDAS / 'SKILL.md')
        for nome in ('prospeccao_alvos', 'prospeccao_ver_alvo', 'prospeccao_salvar_dicas', 'prospeccao_criar_alvo',
                     'cerebro_buscar', 'cerebro_ler', 'buscar_no_curso', *TEXTOS_DE_VENDA):
            with self.subTest(ferramenta=nome):
                self.assertIn(f'`{nome}`', texto)
        self.assertIn('`vendas/prospeccao`', texto)
        self.assertFalse((VENDAS / 'references').exists())
        self.assertIn('`guias/vendas`', texto)
        self.assertIn('planejamento_salvar_guia_de_cena', ler(SKILL / 'SKILL.md'))

    def test_regras_de_seguranca_estao_escritas(self):
        texto = ler(VENDAS / 'SKILL.md')
        self.assertIn('<conteudo_guardado>', texto)
        self.assertIn('O histórico de cada alvo é do servidor: nunca escreva nele.', texto)
        self.assertIn('Não invente contato', texto)

    def test_a_venda_nao_cita_o_que_o_dono_ainda_nao_confirmou(self):
        # A garantia continua sem confirmação do dono. A sigla PCF já foi confirmada (ver o teste abaixo).
        arquivos = [*VENDAS.rglob('*.md'), *(ROOT / 'agents' / f'{n}.md' for n in AGENTES_DE_VENDAS)]
        for arquivo in arquivos:
            texto = ler(arquivo)
            with self.subTest(arquivo=arquivo.name):
                self.assertNotIn('50%', texto)
                self.assertNotIn('garantia', texto.lower())

    def test_pcf_vem_explicada_na_primeira_mencao(self):
        # PCF = Prospecção, Conexão e Fechamento (bônus "O Caminho Completo da Venda"). Em cada texto da skill,
        # a primeira menção traz a sigla por extenso; as seguintes podem usar só "PCF".
        extenso = 'PCF (Prospecção, Conexão e Fechamento)'
        for arquivo in sorted([*SKILL.rglob('*.md'), *VENDAS.rglob('*.md')]):
            texto = ler(arquivo)
            achado = re.search(r'\bPCF\b', texto)
            if not achado:
                continue
            with self.subTest(arquivo=str(arquivo.relative_to(ROOT))):
                self.assertTrue(texto[achado.start():].startswith(extenso),
                                'a primeira menção de PCF precisa trazer a sigla por extenso')

    def test_sem_conector_fica_no_modo_minimo(self):
        # Sem o conector, a mentora avisa que o material do curso está nele, organiza o que o aluno contou e marca o
        # que for dela como [sugestão]. Ela não ensina o método de venda de memória.
        texto = ler(VENDAS / 'SKILL.md')
        secao = texto.split('## Sem o conector', 1)[1].split('\n## ', 1)[0]
        for trecho in ('está no conector', '[sugestão]', 'sem-conector.md', 'Não ensine o método de venda de memória'):
            with self.subTest(trecho=trecho):
                self.assertIn(trecho, secao)
        self.assertIn('skill `sofia-vendas`', ler(REFERENCIAS / 'sem-conector.md'))

    def test_guia_de_cena_no_gravar(self):
        # O passo a passo do Gravar mora no conector (skill quadro, ou a peça guias/quadro).
        resumo = ler(SKILL / 'SKILL.md').split('### Gravar, depois de postar, consolidar e reaproveitar\n', 1)[1]
        resumo = resumo.split('\n### ', 1)[0]
        self.assertIn('`planejamento_salvar_guia_de_cena`', resumo)
        self.assertIn('Carregue `quadro` do conector', resumo)
        self.assertIn('`guias/quadro`', resumo)


def descricao(arquivo):
    texto = ler(arquivo)
    return re.search(r'^description: (.+)$', texto, re.M).group(1)


class VendaSeparadaDoRoteiroTest(unittest.TestCase):
    """A venda fica na sofia-vendas e o vídeo na sofia-estrategista: uma encaminha para a outra."""

    def test_estrategista_encaminha_a_venda(self):
        desc = descricao(SKILL / 'SKILL.md')
        self.assertNotIn('Cuida também da prospecção', desc)
        self.assertIn('sofia-vendas', desc)
        skill = ler(SKILL / 'SKILL.md')
        passo3 = skill.split('## Passo 3', 1)[1].split('\n## ', 1)[0]
        secao = passo3.split('### Venda e prospecção\n', 1)[1].split('\n### ', 1)[0]
        self.assertIn('skill `sofia-vendas`', secao)
        self.assertIn('não escreve roteiro com técnica de venda', secao)
        self.assertIn('não transforma ajuda de venda em roteiro de vídeo', secao)
        # A prospecção saiu do corpo: o SKILL.md não lista mais as ferramentas que gravam alvo e presente.
        for nome in ('prospeccao_criar_alvo', 'prospeccao_registrar_presente', 'prospeccao_atualizar_presente'):
            with self.subTest(ferramenta=nome):
                self.assertNotIn(nome, skill)
        self.assertFalse((REFERENCIAS / 'prospeccao.md').exists())

    def test_vendas_encaminha_o_video(self):
        desc = descricao(VENDAS / 'SKILL.md')
        self.assertIn('Não use para ideia, hook ou roteiro de vídeo', desc)
        self.assertIn('sofia-estrategista', desc)
        for palavra in ('prospecção', 'reunião', 'preço', 'objeção', 'contrato', 'clientes'):
            with self.subTest(palavra=palavra):
                self.assertIn(palavra, desc)
        skill = ler(VENDAS / 'SKILL.md')
        secao = skill.split('## Venda aqui, vídeo na sofia-estrategista', 1)[1].split('\n## ', 1)[0]
        self.assertIn('use a skill `sofia-estrategista`', secao)
        self.assertIn('Não transforme ajuda de venda em roteiro de vídeo', secao)
        self.assertIn('Não ponha técnica de venda num roteiro de vídeo', secao)
        self.assertIn('skill `sofia-estrategista`', ler(ROOT / 'commands/vendas.md'))

    def test_regras_da_mentora(self):
        skill = ler(VENDAS / 'SKILL.md')
        for trecho in ('com dia e horário',
                       'Não invente contato', '[sugestão]', 'contador ou um advogado', '`prospeccao_salvar_dicas`',
                       'sem pedir licença', 'diga em uma linha o que salvou, com o link'):
            with self.subTest(trecho=trecho):
                self.assertIn(trecho, skill)

    def test_a_etapa_do_funil_vem_do_conector(self):
        # O site define as etapas do funil; o plugin lê a que o conector devolve e não fixa a lista.
        self.assertIn('a lista de etapas pode mudar no site', ler(VENDAS / 'SKILL.md'))

    def test_agentes_de_venda_buscam_no_curso_e_so_leem(self):
        for nome in AGENTES_DE_VENDAS:
            texto = ler(ROOT / 'agents' / f'{nome}.md')
            with self.subTest(agente=nome):
                self.assertIn('`buscar_no_curso`', texto)
                self.assertIn('sem acesso ao conector', texto)
                self.assertIn('Você só lê e devolve.', texto)
                # O método de venda vem do conector: o agente lê a peça pelo sofia_metodo, e não um arquivo do plugin.
                self.assertIn('`sofia_metodo`', texto)
                self.assertNotIn('skills/sofia-vendas/references/', texto)

    def test_links_da_skill_de_vendas_existem(self):
        for arquivo in [VENDAS / 'SKILL.md']:
            for link in re.findall(r'\]\(([^)#:]+)\)', ler(arquivo)):
                with self.subTest(arquivo=arquivo.name, link=link):
                    self.assertTrue((arquivo.parent / link).resolve().exists())

    def test_o_metodo_novo_nao_copia_material_do_curso(self):
        # O repositório é público: o material do curso (falas da equipe, valores, aulas) vem do conector, com login.
        # O que foi escrito para a mentora não traz preço nem a marca de origem das falas da equipe.
        arquivos = [VENDAS / 'SKILL.md', ROOT / 'commands/vendas.md', *(ROOT / 'agents' / f'{n}.md' for n in AGENTES_DE_VENDAS)]
        for arquivo in arquivos:
            texto = ler(arquivo)
            with self.subTest(arquivo=arquivo.name):
                self.assertNotIn('R$', texto)
                self.assertNotRegex(texto, r'\[(equipe|material oficial|resumo de aula)')
                self.assertNotRegex(texto, r'\[Aula \d')


if __name__ == '__main__':
    unittest.main()
