"""A prospecção, a mentora de vendas e o guia de cena: as ferramentas do conector, o vocabulário e as regras de segurança.

As ferramentas vêm do conector (src/lib/prospeccao e src/lib/planejamento/ferramentasDoGuiaDeCena.ts, no site). Desde a
2.6.0 a prospecção e a venda moram na skill sofia-vendas (a mentora de vendas), separadas da escrita de vídeo da
sofia-estrategista. Estes testes conferem que a skill e as referências citam todas as ferramentas, que o vocabulário
bate com o do site, que as regras de segurança (histórico do servidor, contato nunca inventado, conteúdo guardado como
dado) estão escritas, que venda e roteiro ficam separados e que o repositório público não leva material do curso.
Para rodar: python3 -m unittest discover -s tests
"""
import os
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / 'plugin'
SKILL = ROOT / 'skills/sofia-estrategista'
REFERENCIAS = SKILL / 'references'
VENDAS = ROOT / 'skills/sofia-vendas'
REF_VENDAS = VENDAS / 'references'
AGENTES_DE_VENDAS = ['cacador-de-fruta-baixa', 'preparador-de-reuniao', 'quebrador-de-objecoes']
TEXTOS_DE_VENDA = ['escrever_abordagem', 'preparar_reuniao', 'preco_e_contrato', 'destravar']

FERRAMENTAS_DE_PROSPECCAO = [
    'prospeccao_alvos', 'prospeccao_ver_alvo', 'prospeccao_criar_alvo', 'prospeccao_completar_alvo',
    'prospeccao_editar_alvo', 'prospeccao_registrar_presente', 'prospeccao_atualizar_presente', 'prospeccao_salvar_dicas',
]
STATUS_DO_ALVO = ['a-abordar', 'conexao', 'reuniao-marcada', 'proposta', 'cliente', 'produzindo', 'nao-agora']
ETAPAS_DO_PRESENTE = ['enviado', 'entregue', 'respondeu', 'reuniao', 'cliente']
FORMATOS_DO_PRESENTE = ['video-do-lugar', 'analise-do-perfil', 'ideias-de-conteudo', 'roteiro', 'outro']
COMO_CHEGOU = ['conhecido', 'perto', 'instagram', 'google-maps', 'indicacao', 'outro']


def ler(caminho):
    return caminho.read_text(encoding='utf-8')


class ProspeccaoNaSkillTest(unittest.TestCase):
    def test_skill_de_vendas_cita_as_ferramentas_e_a_referencia(self):
        texto = ler(VENDAS / 'SKILL.md')
        for nome in ('prospeccao_alvos', 'prospeccao_ver_alvo', 'prospeccao_salvar_dicas', 'prospeccao_criar_alvo',
                     'cerebro_buscar', 'cerebro_ler', 'buscar_no_curso', *TEXTOS_DE_VENDA):
            with self.subTest(ferramenta=nome):
                self.assertIn(f'`{nome}`', texto)
        self.assertIn('](references/prospeccao.md)', texto)
        self.assertIn('`guias/vendas`', texto)
        self.assertIn('planejamento_salvar_guia_de_cena', ler(SKILL / 'SKILL.md'))

    def test_conector_mapeia_as_ferramentas_novas(self):
        texto = ler(REFERENCIAS / 'conector.md')
        for nome in (*FERRAMENTAS_DE_PROSPECCAO, *TEXTOS_DE_VENDA, 'planejamento_salvar_guia_de_cena'):
            with self.subTest(ferramenta=nome):
                self.assertIn(f'`{nome}`', texto)

    def test_referencia_cita_toda_ferramenta_de_prospeccao(self):
        texto = ler(REF_VENDAS / 'prospeccao.md')
        for nome in FERRAMENTAS_DE_PROSPECCAO:
            with self.subTest(ferramenta=nome):
                self.assertIn(f'`{nome}`', texto)

    def test_vocabulario_igual_ao_do_site(self):
        texto = ler(REF_VENDAS / 'prospeccao.md')
        for grupo in (STATUS_DO_ALVO, ETAPAS_DO_PRESENTE, FORMATOS_DO_PRESENTE, COMO_CHEGOU):
            for valor in grupo:
                with self.subTest(valor=valor):
                    self.assertIn(f'`{valor}`', texto)

    @unittest.skipUnless(os.environ.get('SOFIA_WEBAPP'), 'sem SOFIA_WEBAPP')
    def test_vocabulario_bate_com_o_modelo_do_site(self):
        modelo = (Path(os.environ['SOFIA_WEBAPP']) / 'src/lib/prospeccao/modelo.ts').read_text(encoding='utf-8')

        def lista(nome):
            achado = re.search(rf'export const {nome} = \[([^\]]*)\] as const', modelo)
            self.assertIsNotNone(achado, nome)
            return re.findall(r'"([^"]+)"', achado.group(1))

        self.assertEqual(lista('STATUS_DO_ALVO'), STATUS_DO_ALVO)
        self.assertEqual(lista('ETAPAS_DO_PRESENTE'), ETAPAS_DO_PRESENTE)
        self.assertEqual(lista('FORMATOS_DO_PRESENTE'), FORMATOS_DO_PRESENTE)
        self.assertEqual(lista('COMO_CHEGOU'), COMO_CHEGOU)
        mapa = re.search(r'export const STATUS_PELA_ETAPA[^{]*\{([^}]*)\}', modelo)
        self.assertIsNotNone(mapa)
        self.assertEqual(dict(re.findall(r'(\w+): "([a-z-]+)"', mapa.group(1))),
                         {'enviado': 'conexao', 'entregue': 'conexao', 'respondeu': 'conexao',
                          'reuniao': 'reuniao-marcada', 'cliente': 'cliente'})

    def test_etapa_leva_o_status_certo(self):
        texto = ler(REF_VENDAS / 'prospeccao.md')
        tabela = texto.split('**Etapa do presente**', 1)[1].split('\n\n', 2)[1]
        linhas = {}
        for etapa, status in re.findall(r'^\| `([a-z]+)` \| [^|]+ \| `([a-z-]+)` \|$', tabela, re.M):
            linhas[etapa] = status
        self.assertEqual(linhas, {'enviado': 'conexao', 'entregue': 'conexao',
                                  'respondeu': 'conexao', 'reuniao': 'reuniao-marcada', 'cliente': 'cliente'})

    def test_regras_de_seguranca_estao_escritas(self):
        for arquivo in (VENDAS / 'SKILL.md', REF_VENDAS / 'prospeccao.md', REFERENCIAS / 'conector.md'):
            texto = ler(arquivo)
            with self.subTest(arquivo=arquivo.name):
                self.assertIn('<conteudo_guardado>', texto)
                self.assertIn('histórico', texto)
                self.assertIn('Não invente contato', texto.replace('não invente contato', 'Não invente contato'))
        # O histórico é do servidor: a skill não manda usar o campo `contatos`.
        self.assertIn('não use o campo `contatos`', ler(REF_VENDAS / 'prospeccao.md'))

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
        referencia = ler(REF_VENDAS / 'prospeccao.md')
        self.assertIn(extenso, referencia)
        self.assertIn('O Caminho Completo da Venda', referencia)
        for arquivo in sorted([*SKILL.rglob('*.md'), *VENDAS.rglob('*.md')]):
            texto = ler(arquivo)
            achado = re.search(r'\bPCF\b', texto)
            if not achado:
                continue
            with self.subTest(arquivo=str(arquivo.relative_to(ROOT))):
                self.assertTrue(texto[achado.start():].startswith(extenso),
                                'a primeira menção de PCF precisa trazer a sigla por extenso')

    def test_sem_conector_traz_as_sete_perguntas(self):
        texto = ler(VENDAS / 'SKILL.md')
        secao = texto.split('## Sem o conector', 1)[1].split('\n## ', 1)[0]
        perguntas = re.findall(r'^\d\. .+$', secao, re.M)
        self.assertEqual(len(perguntas), 7)
        self.assertIn('Só o nome é obrigatório', secao)
        # Sem o conector, a mentora avisa que o material completo do curso está nele e marca o método geral.
        self.assertIn('está no conector', secao)
        self.assertIn('[sugestão]', secao)
        self.assertIn('skill `sofia-vendas`', ler(REFERENCIAS / 'sem-conector.md'))

    def test_guia_de_cena_no_gravar(self):
        # O passo a passo do Gravar saiu do SKILL.md para references/caminho-gravar.md. O resumo no SKILL.md cita a
        # ferramenta e manda ler o arquivo; o detalhe do guia de cena é conferido no arquivo.
        resumo = ler(SKILL / 'SKILL.md').split('### Gravar\n', 1)[1].split('\n### ', 1)[0]
        self.assertIn('`planejamento_salvar_guia_de_cena`', resumo)
        self.assertIn('leia [caminho-gravar](references/caminho-gravar.md) inteiro', resumo)
        gravar = ler(REFERENCIAS / 'caminho-gravar.md').split('### Gravar\n', 1)[1].split('\n### ', 1)[0]
        self.assertIn('`planejamento_salvar_guia_de_cena`', gravar)
        # É uma oferta de entrega extra, não um pedido de licença: só depois que a pessoa aceita é que ela grava.
        self.assertIn('Ofereça o guia de cena', gravar)
        self.assertIn('Se a pessoa aceitar', gravar)
        for campo in ('enquadramento', 'B-roll', 'texto na tela', 'gesto ou objeto'):
            with self.subTest(campo=campo):
                self.assertIn(campo, gravar)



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
        self.assertNotIn('### Prospecção', ler(REFERENCIAS / 'caminho-perfil-e-clientes.md'))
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
        for trecho in ('Fruta baixa primeiro', 'Valor antes do preço', 'Urgência só honesta', 'com dia e horário',
                       'Não invente contato', '[sugestão]', 'contador ou um advogado', '`prospeccao_salvar_dicas`',
                       'sem pedir licença', 'diga em uma linha o que salvou, com o link'):
            with self.subTest(trecho=trecho):
                self.assertIn(trecho, skill)

    def test_a_etapa_do_funil_vem_do_conector(self):
        # O site define as etapas do funil; o plugin lê a que o conector devolve e não fixa a lista.
        self.assertIn('a lista de etapas pode mudar no site', ler(VENDAS / 'SKILL.md'))
        self.assertIn('a lista de etapas não fica fixa aqui', ler(REF_VENDAS / 'prospeccao.md'))
        self.assertIn('A etapa vem do conector.', ler(REF_VENDAS / 'caminho-da-venda.md'))

    def test_agentes_de_venda_buscam_no_curso_e_so_leem(self):
        for nome in AGENTES_DE_VENDAS:
            texto = ler(ROOT / 'agents' / f'{nome}.md')
            with self.subTest(agente=nome):
                self.assertIn('`buscar_no_curso`', texto)
                self.assertIn('sem acesso ao conector', texto)
                self.assertIn('Você só lê e devolve.', texto)
                self.assertIn('skills/sofia-vendas/references/', texto)
                for citada in re.findall(r'`skills/sofia-vendas/(references/[^`]+)`', texto):
                    self.assertTrue((VENDAS / citada).exists(), citada)

    def test_links_da_skill_de_vendas_existem(self):
        for arquivo in [VENDAS / 'SKILL.md', *REF_VENDAS.glob('*.md')]:
            for link in re.findall(r'\]\(([^)#:]+)\)', ler(arquivo)):
                with self.subTest(arquivo=arquivo.name, link=link):
                    self.assertTrue((arquivo.parent / link).resolve().exists())

    def test_o_metodo_novo_nao_copia_material_do_curso(self):
        # O repositório é público: o material do curso (falas da equipe, valores, aulas) vem do conector, com login.
        # O que foi escrito para a mentora não traz preço nem a marca de origem das falas da equipe.
        arquivos = [VENDAS / 'SKILL.md', REF_VENDAS / 'caminho-da-venda.md', REF_VENDAS / 'conduzir-a-conversa.md',
                    REF_VENDAS / 'mapa-das-vendas.md', ROOT / 'commands/vendas.md', *(ROOT / 'agents' / f'{n}.md' for n in AGENTES_DE_VENDAS)]
        for arquivo in arquivos:
            texto = ler(arquivo)
            with self.subTest(arquivo=arquivo.name):
                self.assertNotIn('R$', texto)
                self.assertNotRegex(texto, r'\[(equipe|material oficial|resumo de aula)')
                self.assertNotRegex(texto, r'\[Aula \d')


    def test_a_rota_do_mapa_das_vendas(self):
        # A reunião segue o Mapa das Vendas: passos 0 a 6 e o depois, com o preço só no passo 5.
        mapa = ler(REF_VENDAS / 'mapa-das-vendas.md')
        for passo in ('### Passo 0', '### Passo 1', '### Passo 2', '### Passo 3', '### Passo 4', '### Passo 5',
                      '### Passo 6', '### Depois da reunião', '## Objeções, pelo mapa', '## Os nomes do mapa'):
            with self.subTest(passo=passo):
                self.assertIn(passo, mapa)
        self.assertIn('**Preço aqui não.**', mapa)
        self.assertIn('uma vez só', mapa)
        self.assertIn('](references/mapa-das-vendas.md)', ler(VENDAS / 'SKILL.md'))
        self.assertIn('](mapa-das-vendas.md)', ler(REF_VENDAS / 'prospeccao.md'))
        for nome in ('preparador-de-reuniao', 'quebrador-de-objecoes'):
            with self.subTest(agente=nome):
                self.assertIn('`skills/sofia-vendas/references/mapa-das-vendas.md`', ler(ROOT / 'agents' / f'{nome}.md'))

if __name__ == '__main__':
    unittest.main()
