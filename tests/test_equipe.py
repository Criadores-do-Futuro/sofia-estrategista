"""A equipe da Sofia: agentes, skill, comandos e o espelho do método batem com o conector.

O método mora no webapp (decisão D1 de 23/11). As referências da skill marcadas como "Cópia da peça" e o
cartas.md são gerados por `npx tsx scripts/exportar-referencias.mts <pasta-do-plugin>`, rodado no webapp; o
.espelho.json guarda o sha256 de cada arquivo gerado. Estes testes acusam edição à mão no espelho, papel sem
agente, agente que a skill não cita, ferramenta citada que o conector não tem e texto novo fora das regras.

Com a variável SOFIA_WEBAPP apontando para um checkout do webapp, a lista de ferramentas abaixo também é
comparada com as que o servidor registra.

Os testes ficam na raiz do repositório, fora do pacote: o plugin é a pasta plugin/. Desde a 2.0.0 (a Sofia
única) há um plugin só, sofia-estrategista, com a edição de vídeo. Para rodar: python3 -m unittest discover -s tests
"""
import hashlib
import json
import os
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / 'plugin'
SKILL = ROOT / 'skills/sofia-estrategista'
REFERENCIAS = SKILL / 'references'
VENDAS = ROOT / 'skills/sofia-vendas'

try:
    import yaml
except ImportError:  # pragma: no cover - sem o PyYAML (pip install pyyaml), os testes de cabeçalho são pulados
    yaml = None

# As ferramentas do conector na branch da equipe (registerTool em src/). Ao mudar o conector, atualize a lista
# e rode scripts/conferir-ferramentas.mjs. As três agenda_*_evento(s) (a agenda da turma) só aparecem para os
# administradores do site; as quatro agenda_*_compromisso(s) são a agenda pessoal de cada aluno.
FERRAMENTAS_DO_CONECTOR = set('''
agenda_apagar_compromisso agenda_criar_evento agenda_editar_compromisso agenda_editar_evento agenda_listar_eventos
agenda_marcar_compromisso agenda_meus_compromissos avatar_apagar avatar_editar avatar_listar avatar_salvar avatar_ver
buscar_no_curso cerebro_bolha cerebro_buscar
cerebro_desfazer cerebro_esquecer cerebro_guardar cerebro_habilidade_apagar cerebro_habilidade_criar
cerebro_habilidade_evoluir cerebro_habilidade_ligar cerebro_habilidades cerebro_indice cerebro_ler
cerebro_preferencia definir_onde_usa destravar escrever_abordagem glossario kit marcar_etapa onde_estou
perfil_definir_alvo perfil_desfazer_alvo perfil_evolucao perfil_ler_da_rede perfil_listar perfil_salvar_avaliacao
perfil_salvar_leitura perfil_ver planejamento_apagar_projeto planejamento_consolidar_card planejamento_criar_card
planejamento_criar_projeto planejamento_dividir_card planejamento_editar_card planejamento_editar_projeto
planejamento_estruturar_card planejamento_gravar planejamento_guardar_card planejamento_juntar_duplicado
planejamento_mover_card planejamento_postado planejamento_projetos planejamento_quadro planejamento_reusar_card
planejamento_salvar_guia_de_cena planejamento_salvar_pesquisa portfolio_conquistas portfolio_marcar_autoria preco_e_contrato preparar_reuniao prospeccao_alvos
prospeccao_atualizar_presente prospeccao_completar_alvo prospeccao_criar_alvo prospeccao_editar_alvo
prospeccao_registrar_presente prospeccao_salvar_dicas prospeccao_ver_alvo referencia_agendar_feed referencia_apagar
referencia_apagar_criador referencia_buscar referencia_criadores referencia_editar referencia_editar_criador
referencia_feed referencia_listar referencia_salvar referencia_salvar_criadores referencia_salvar_feed
referencia_usar referencia_ver sofia_apagar sofia_briefing sofia_conferir sofia_exportar sofia_grifos sofia_metodo
sofia_meus_videos sofia_perfil sofia_preparar_escrita sofia_salvar sofia_video ver_etapa ver_situacao
'''.split())
FAMILIA = re.compile(r'^(sofia|planejamento|cerebro|referencia|perfil|prospeccao|agenda|portfolio|avatar)_[a-z0-9_]+$')

ESCRITORES = {'redator-de-hook', 'roteirista'}
REVISORES = {'revisor-o-que-nao-fazer', 'revisor-de-hook', 'revisor-de-voz', 'revisor-de-estrutura', 'revisor-de-fatos'}
AGENTES_DA_SOFIA = ESCRITORES | REVISORES | {'estrategista-de-ideias', 'especialista-em-bolha', 'pesquisador', 'critico'}
COMANDOS_DA_EQUIPE = {'ideias', 'pesquisa', 'roteiro', 'critica'}
# A mentora de vendas (2.6.0): agentes que só leem, com a mesma trava da equipe. O exportar-referencias.mts do webapp
# só reescreve a trava dos papéis da equipe; a destes é conferida aqui contra a mesma lista.
AGENTES_DE_VENDAS = {'cacador-de-fruta-baixa', 'preparador-de-reuniao', 'quebrador-de-objecoes'}

# Arquivos escritos à mão nesta versão: valem as regras de texto do aluno e o teste da loja.
TEXTOS_NOVOS = [
    *(ROOT / 'agents' / f'{n}.md' for n in sorted(AGENTES_DA_SOFIA)),
    *(ROOT / 'commands' / f'{n}.md' for n in sorted(COMANDOS_DA_EQUIPE)),
    ROOT / 'commands' / 'atualizar.md',
    REFERENCIAS / 'passadas.md',
    SKILL / 'agents/openai.yaml',
    *(ROOT / 'agents' / f'{n}.md' for n in sorted(AGENTES_DE_VENDAS)),
    ROOT / 'commands' / 'vendas.md',
    ROOT / 'commands' / 'feed-automatico.md',
    REFERENCIAS / 'caminho-feed.md',
    REFERENCIAS / 'caminho-modelar.md',
    VENDAS / 'SKILL.md',
    VENDAS / 'agents/openai.yaml',
    *(VENDAS / 'references' / f'{n}.md' for n in ('prospeccao', 'caminho-da-venda', 'conduzir-a-conversa')),
]
# O detalhe que saiu do SKILL.md para ele entrar leve no contexto: o texto de antes, movido sem reescrever, em
# arquivos escritos à mão (fora do espelho). Os links destes arquivos são relativos à pasta references/.
DETALHE_DA_SKILL = [REFERENCIAS / f'{n}.md' for n in (
    'caminho-ideias', 'caminho-roteiro', 'caminho-gravar', 'caminho-perfil-e-clientes', 'caminho-feed', 'caminho-modelar',
    'aprender-com-a-pessoa', 'comentarios-de-video', 'indice')]
LOJA = re.compile(
    r'você é a sofia|comece por|prefira|pergunte ao aluno|diga ao aluno|não mostre|hotmart|checkout|\bcompre\b'
    r'|zernio|metricool|apify|mcp__|—|mediana', re.I)
# A mesma regra do webapp (vicios.ts): advérbio em -mente, com as palavras que só terminam assim.
MENTE = re.compile(r'\b\w+mente\b', re.I)
NAO_SAO_ADVERBIO = {'mente', 'semente', 'sementes', 'comente', 'aumente', 'lamente', 'demente', 'clemente', 'fermente',
                    'experimente', 'alimente', 'documente', 'complemente', 'implemente', 'tormente'}
MOLDE = re.compile(r'\bnão é [^.,;:]{1,40}, é\b', re.I)


def sem_trava(texto):
    """O texto sem a linha disallowedTools do frontmatter: ela é gerada e traz o nome interno das ferramentas."""
    return re.sub(r'^disallowedTools:.*$', '', texto, flags=re.M)


def trava_esperada():
    """A trava gerada pelo webapp: as do terminal e, com os dois prefixos, as ferramentas que gravam."""
    espelho = json.loads((REFERENCIAS / '.espelho.json').read_text(encoding='utf-8'))
    nome = json.loads((ROOT / '.claude-plugin/plugin.json').read_text(encoding='utf-8'))['name']
    prefixos = [f'mcp__plugin_{nome}_sofia-estrategista__', 'mcp__claude_ai_Sofia_Estrategista__']
    return espelho['ferramentasQueGravam'], ['Write', 'Edit', 'NotebookEdit', 'Bash', 'PowerShell', 'Agent'] + [
        p + f for p in prefixos for f in espelho['ferramentasQueGravam']]


def corpo_e_cabecalho(arquivo):
    texto = arquivo.read_text(encoding='utf-8')
    fim = texto.find('\n---', 4)
    return yaml.safe_load(texto[4:fim]), texto[fim + 4:]


def papeis_do_cartas():
    texto = (REFERENCIAS / 'cartas.md').read_text(encoding='utf-8')
    parte = texto.split('## Por papel', 1)[1].split('## As cartas, por peça', 1)[0]
    return dict(re.findall(r'^### .+? \(([a-z-]+)\)\n((?:- .+\n)+)', parte, re.M))


class EspelhoTest(unittest.TestCase):
    def test_arquivos_do_espelho_sem_edicao_a_mao(self):
        espelho = json.loads((REFERENCIAS / '.espelho.json').read_text(encoding='utf-8'))
        self.assertTrue(espelho['arquivos'])
        for relativo, sha in espelho['arquivos'].items():
            with self.subTest(arquivo=relativo):
                dados = (REFERENCIAS / relativo).read_bytes()
                self.assertEqual(hashlib.sha256(dados).hexdigest(), sha,
                                 'arquivo gerado mudou à mão: rode exportar-referencias.mts no webapp')

    def test_pecas_que_cada_papel_le_estao_no_espelho(self):
        nomes = {'sem-slop': 'sem-cara-de-ia'}
        for papel, linhas in papeis_do_cartas().items():
            for pecas in re.findall(r'peças ([^.]+)\.', linhas):
                for peca in (p.strip() for p in pecas.split(',')):
                    if peca.startswith('@'):
                        continue
                    with self.subTest(papel=papel, peca=peca):
                        self.assertTrue((REFERENCIAS / f'{nomes.get(peca, peca)}.md').exists())

    def test_referencias_citadas_pela_skill_e_pelos_agentes_existem(self):
        arquivos = [SKILL / 'SKILL.md', REFERENCIAS / 'passadas.md', *(ROOT / 'agents' / f'{n}.md' for n in AGENTES_DA_SOFIA)]
        for arquivo in arquivos:
            texto = arquivo.read_text(encoding='utf-8')
            citadas = set(re.findall(r'\]\((references/[^)#]+)\)', texto))
            citadas |= {f'references/{c}' for c in re.findall(r'`((?:[a-z-]+/)?[a-z-]+\.md)`', texto)}
            citadas |= set(re.findall(r'`skills/sofia-estrategista/(references/[^`]+)`', texto))
            for citada in citadas:
                with self.subTest(arquivo=arquivo.name, citada=citada):
                    self.assertTrue((SKILL / citada).exists())

    def test_links_do_detalhe_da_skill_existem(self):
        for arquivo in DETALHE_DA_SKILL:
            texto = arquivo.read_text(encoding='utf-8')
            citadas = {arquivo.parent / c for c in re.findall(r'\]\(([^)#:]+)\)', texto)}
            citadas |= {REFERENCIAS / c for c in re.findall(r'`((?:[a-z-]+/)?[a-z-]+\.md)`', texto)}
            self.assertTrue(citadas)
            for citada in citadas:
                with self.subTest(arquivo=arquivo.name, citada=citada.relative_to(SKILL).as_posix()):
                    self.assertTrue(citada.exists())

    def test_detalhe_da_skill_fica_fora_do_espelho(self):
        # O exportar-referencias.mts só escreve os arquivos do espelho: o detalhe da skill não pode estar lá.
        espelho = json.loads((REFERENCIAS / '.espelho.json').read_text(encoding='utf-8'))
        for arquivo in DETALHE_DA_SKILL:
            with self.subTest(arquivo=arquivo.name):
                self.assertNotIn(arquivo.relative_to(REFERENCIAS).as_posix(), espelho['arquivos'])
                self.assertNotIn('Cópia da peça', arquivo.read_text(encoding='utf-8'))


class CaminhosTest(unittest.TestCase):
    """O SKILL.md guarda o resumo de cada caminho e manda ler o arquivo com o passo a passo inteiro."""

    LEIA = re.compile(r'Antes de começar este caminho, leia \[[^\]]+\]\(references/([a-z-]+\.md)\) inteiro\.')

    def test_cada_caminho_resumido_aponta_para_o_arquivo_que_tem_o_caminho(self):
        skill = (SKILL / 'SKILL.md').read_text(encoding='utf-8')
        passo3 = skill.split('## Passo 3', 1)[1].split('\n## ', 1)[0]
        self.assertIn('ler o arquivo de cada um é obrigatório', passo3)
        resumidos = 0
        for nome, corpo in re.findall(r'^### ([^\n]+)\n(.*?)(?=^### |\Z)', passo3, re.M | re.S):
            leia = self.LEIA.findall(corpo)
            if not leia:
                continue
            resumidos += 1
            with self.subTest(caminho=nome):
                self.assertEqual(len(leia), 1)
                self.assertIn(f'\n### {nome}\n', (REFERENCIAS / leia[0]).read_text(encoding='utf-8'))
        # A prospecção saiu para a skill sofia-vendas na 2.6.0: ficou só o encaminhamento, sem arquivo de caminho.
        # O feed de inspiração entrou na 2.7.0, o portfólio e ranking na 2.7.1, e o modelar uma referência na 2.8.0.
        self.assertEqual(resumidos, 16)

    def test_skill_cita_todo_arquivo_do_detalhe(self):
        skill = (SKILL / 'SKILL.md').read_text(encoding='utf-8')
        onde = skill.split('## Onde está o resto', 1)[1]
        for arquivo in DETALHE_DA_SKILL:
            with self.subTest(arquivo=arquivo.name):
                self.assertIn(arquivo.name, onde)


@unittest.skipIf(yaml is None, 'PyYAML não instalado')
class EquipeTest(unittest.TestCase):
    def test_todo_papel_tem_agente(self):
        papeis = set(papeis_do_cartas())
        self.assertEqual(papeis, AGENTES_DA_SOFIA)
        for papel in papeis:
            with self.subTest(papel=papel):
                self.assertTrue((ROOT / 'agents' / f'{papel}.md').exists())

    def test_agente_busca_o_proprio_briefing(self):
        for nome in AGENTES_DA_SOFIA:
            with self.subTest(agente=nome):
                _, corpo = corpo_e_cabecalho(ROOT / 'agents' / f'{nome}.md')
                self.assertIn('`sofia_briefing`', corpo)
                self.assertIn(f'papel: "{nome}"', corpo)
                self.assertIn('references/cartas.md', corpo)
                self.assertIn('sem acesso ao conector', corpo)
                if nome in ESCRITORES:
                    self.assertIn('`sofia_conferir`', corpo)

    def test_skill_cita_todo_agente_e_os_caminhos_de_cada_app(self):
        texto = (SKILL / 'SKILL.md').read_text(encoding='utf-8')
        for nome in AGENTES_DA_SOFIA:
            with self.subTest(agente=nome):
                self.assertIn(f'`{nome}`', texto)
        for trecho in ('## A equipe e a conferência', 'sofia-estrategista:<papel>', 'entrega: "orquestrar"',
                       '`conferencia`', 'No máximo 2 rodadas', 'passou pela conferência', 'references/passadas.md',
                       'No Codex', 'Espere a equipe inteira voltar'):
            with self.subTest(trecho=trecho):
                self.assertIn(trecho, texto)

    def test_skill_abaixo_de_500_linhas(self):
        linhas = (SKILL / 'SKILL.md').read_text(encoding='utf-8').count('\n')
        self.assertLess(linhas, 500)

    def test_piso_da_skill_igual_ao_da_peca(self):
        def sem_remissao(item):
            # A remissão final muda de nome entre a skill (arquivo) e a peça (nome de peça); a regra não muda.
            return re.sub(r'\s*(As listas estão|Veja) .*$', '', item.strip())

        skill = (SKILL / 'SKILL.md').read_text(encoding='utf-8').split('## Piso', 1)[1].split('\n## ', 1)[0]
        da_skill = [sem_remissao(i) for i in re.findall(r'^\d+\. (.+)$', skill, re.M)]
        peca = (REFERENCIAS / 'piso.md').read_text(encoding='utf-8')
        da_peca = [sem_remissao(i) for i in re.findall(r'^- \*\*P\d+\.\*\* (.+)$', peca, re.M)]
        self.assertEqual(len(da_skill), 7)
        self.assertEqual(da_skill, da_peca)


class FerramentasTest(unittest.TestCase):
    def citadas(self, arquivo):
        return {n for n in re.findall(r'`([a-z][a-z0-9_]*)`', arquivo.read_text(encoding='utf-8')) if FAMILIA.match(n)}

    def test_agentes_comandos_e_skill_so_citam_ferramentas_do_conector(self):
        arquivos = [*(ROOT / 'agents').glob('*.md'), *(ROOT / 'commands').glob('*.md'), SKILL / 'SKILL.md',
                    REFERENCIAS / 'passadas.md', REFERENCIAS / 'conector.md', *DETALHE_DA_SKILL,
                    VENDAS / 'SKILL.md', *(VENDAS / 'references').glob('*.md')]
        for arquivo in arquivos:
            with self.subTest(arquivo=arquivo.relative_to(ROOT).as_posix()):
                self.assertEqual(self.citadas(arquivo) - FERRAMENTAS_DO_CONECTOR, set())

    @unittest.skipUnless(os.environ.get('SOFIA_WEBAPP'), 'sem SOFIA_WEBAPP')
    def test_lista_bate_com_o_servidor(self):
        registradas = set()
        for arquivo in Path(os.environ['SOFIA_WEBAPP'], 'src').rglob('*.ts*'):
            registradas |= set(re.findall(r'registerTool\(\s*["\'`]([a-z][a-z0-9_]*)', arquivo.read_text(encoding='utf-8')))
        self.assertEqual(FERRAMENTAS_DO_CONECTOR, registradas)


class TravaTest(unittest.TestCase):
    """Nenhum agente da equipe grava no site: só a conversa principal, com o OK do aluno (achado 9, 24/11)."""

    def test_lista_das_que_gravam_e_do_conector(self):
        gravam, _ = trava_esperada()
        self.assertTrue(gravam)
        self.assertEqual(set(gravam) - FERRAMENTAS_DO_CONECTOR, set())
        for nome in ('sofia_salvar', 'sofia_grifos', 'sofia_apagar', 'cerebro_guardar', 'cerebro_esquecer',
                     'planejamento_mover_card', 'planejamento_editar_card', 'planejamento_salvar_pesquisa',
                     'referencia_apagar', 'perfil_ler_da_rede'):
            with self.subTest(ferramenta=nome):
                self.assertIn(nome, gravam)
        for nome in ('sofia_briefing', 'sofia_conferir', 'sofia_metodo', 'sofia_video'):
            with self.subTest(ferramenta=nome):
                self.assertNotIn(nome, gravam)

    @unittest.skipIf(yaml is None, 'PyYAML não instalado')
    def test_todo_agente_tem_a_trava_completa(self):
        _, esperada = trava_esperada()
        for nome in sorted(AGENTES_DA_SOFIA | AGENTES_DE_VENDAS):
            with self.subTest(agente=nome):
                dados, _ = corpo_e_cabecalho(ROOT / 'agents' / f'{nome}.md')
                self.assertNotIn('tools', dados)
                self.assertEqual([t.strip() for t in dados['disallowedTools'].split(',')], esperada)

    @unittest.skipUnless(os.environ.get('SOFIA_WEBAPP'), 'sem SOFIA_WEBAPP')
    def test_lista_bate_com_as_anotacoes_do_servidor(self):
        import subprocess
        codigo = ("import('./src/lib/mcp/gravacao.ts').then((m) => "
                  "console.log('GRAVAM=' + JSON.stringify(m.ferramentasQueGravam())))")
        saida = subprocess.run(['npx', 'tsx', '--eval', codigo], cwd=os.environ['SOFIA_WEBAPP'], capture_output=True,
                               text=True, env={**os.environ, 'CONVERSAS_SEGREDO': 'so-para-listar-as-ferramentas-0000000000'},
                               timeout=300)
        linha = next(l for l in saida.stdout.splitlines() if l.startswith('GRAVAM='))
        gravam, _ = trava_esperada()
        self.assertEqual(json.loads(linha[len('GRAVAM='):]), gravam, 'rode exportar-referencias.mts no webapp')


class SofiaUnicaTest(unittest.TestCase):
    def test_skill_diz_a_versao_que_o_conector_compara(self):
        # O conector lê "Esta é a versão X" na seção "Versão e atualização": sem a frase, quem já está na versão
        # atual recebe o aviso de atualizar.
        texto = (SKILL / 'SKILL.md').read_text(encoding='utf-8')
        secao = texto.split('## Versão e atualização', 1)[1].split('\n## ', 1)[0]
        versao = json.loads((ROOT / '.claude-plugin/plugin.json').read_text(encoding='utf-8'))['version']
        self.assertEqual(versao, '2.9.0')
        self.assertIn(f'Esta é a versão {versao}', secao)

    def test_chave_de_volta_na_skill_e_nas_passadas(self):
        # Contrato da chave de volta: com SOFIA_EQUIPE=desligada, o pacote vem sem a seção da equipe ou com a
        # linha da equipe desligada, e a Sofia segue o pacote inteiro na conversa, como antes.
        frase = ('Se o pacote não trouxer a seção "Passos e equipe desta etapa", ou disser que a equipe está '
                 'desligada, siga o pacote inteiro na conversa principal, sem agentes e sem passadas.')
        for arquivo in (SKILL / 'SKILL.md', REFERENCIAS / 'passadas.md'):
            with self.subTest(arquivo=arquivo.name):
                self.assertIn(frase, arquivo.read_text(encoding='utf-8'))

    def test_atualizar_usa_o_marketplace_criadores_do_futuro(self):
        texto = (ROOT / 'commands/atualizar.md').read_text(encoding='utf-8')
        for trecho in ('claude plugin marketplace update criadores-do-futuro',
                       'claude plugin update sofia-estrategista@criadores-do-futuro',
                       'codex plugin marketplace upgrade criadores-do-futuro', 'prompt de migração'):
            with self.subTest(trecho=trecho):
                self.assertIn(trecho, texto)
        self.assertNotIn('sofia-plugins`\n', texto)
        self.assertNotIn('@sofia-plugins', texto)


class TextoNovoTest(unittest.TestCase):
    def test_regras_de_texto_e_teste_da_loja(self):
        for arquivo in TEXTOS_NOVOS:
            texto = sem_trava(arquivo.read_text(encoding='utf-8'))
            # A regra citada entre aspas ("não é X, é Y") é o nome da regra, e não um uso dela.
            sem_citacao = re.sub(r'"[^"\n]*"', '', texto)
            nome = arquivo.relative_to(ROOT).as_posix()
            with self.subTest(arquivo=nome, regra='loja'):
                self.assertEqual(LOJA.findall(texto), [])
            with self.subTest(arquivo=nome, regra='-mente'):
                adverbios = [p for p in MENTE.findall(sem_citacao) if p.lower() not in NAO_SAO_ADVERBIO]
                self.assertEqual(adverbios, [])
            with self.subTest(arquivo=nome, regra='não é X, é Y'):
                self.assertEqual(MOLDE.findall(sem_citacao), [])


class PesquisaDoBrainstormTest(unittest.TestCase):
    """A política do diretório proíbe induzir a chamar outras ferramentas sem pedido do usuário. A pesquisa
    padrão continua sem confirmação, mas o texto diz que abrir o brainstorm é o pedido dela, que a Sofia avisa
    em uma linha e que para se a pessoa não quiser. Estas frases não podem voltar."""

    # "Sem perguntar" e "sem pedir" existem em outros assuntos (a bolha, o corte do roteiro): só contam perto da pesquisa.
    SEM_PEDIDO = (r'sem perguntar|sem o aluno pedir|sem a pessoa pedir|sem ela pedir|sem você pedir|sem esperar pedido|'
                  r'sem pedir|sem confirmar|automaticamente')
    PROIBIDAS = re.compile(
        rf'pesquis[^.\n]{{0,160}}({SEM_PEDIDO})|({SEM_PEDIDO})[^.\n]{{0,160}}pesquis|'
        r'roda sozinha|pesquisa o assunto sozinha|rode-a sem|rode sem', re.IGNORECASE)
    ARQUIVOS = (
        SKILL / 'SKILL.md', REFERENCIAS / 'conector.md', REFERENCIAS / 'sem-conector.md',
        REFERENCIAS / 'passadas.md', REFERENCIAS / 'instrucoes/roteiro.md', REFERENCIAS / 'fatos-e-fontes.md',
        ROOT / 'agents/pesquisador.md', ROOT / 'agents/estrategista-de-ideias.md', ROOT / 'commands/ideias.md',
        ROOT / 'commands/pesquisa.md', ROOT / 'README.md', *DETALHE_DA_SKILL,
    )

    def test_nenhum_texto_da_pesquisa_diz_que_ela_roda_sem_pedido(self):
        for arquivo in self.ARQUIVOS:
            texto = arquivo.read_text(encoding='utf-8')
            if arquivo.name == 'roteiro.md':
                # Só o parágrafo da pesquisa: o resto da peça fala de outras coisas ("siga sem perguntar", da bolha).
                texto = texto.split('**Pesquisa.**', 1)[1].split('Achado sem link de fonte', 1)[0]
            with self.subTest(arquivo=arquivo.relative_to(ROOT).as_posix()):
                self.assertEqual([m.group(0) for m in self.PROIBIDAS.finditer(texto)], [])

    def test_o_teste_acusa_as_frases_que_nao_podem_voltar(self):
        for frase in ('A pesquisa padrão roda sozinha no brainstorm.', 'rode a pesquisa, sem perguntar e sem esperar',
                      'a Sofia pesquisa o assunto sem a pessoa pedir', 'faça a pesquisa padrão sem esperar pedido',
                      'rode-a sem perguntar e salve no card', 'A pesquisa do assunto roda automaticamente no card novo.',
                      'Faça a pesquisa sem pedir nada à pessoa.', 'Sem confirmar, pesquise o assunto do card.'):
            with self.subTest(frase=frase):
                self.assertIsNotNone(self.PROIBIDAS.search(frase))
        for frase in ('Com certeza de qual é, siga sem perguntar.', 'Nunca encurte nem resuma sem ela pedir.',
                      'Salve sem pedir nada o que a pessoa já disse.', 'O link abre automaticamente no navegador.'):
            with self.subTest(frase=frase):
                self.assertIsNone(self.PROIBIDAS.search(frase))

    def test_abrir_o_brainstorm_e_o_pedido_e_a_sofia_avisa(self):
        skill = (SKILL / 'SKILL.md').read_text(encoding='utf-8')
        self.assertIn('abrir o brainstorm de um card com você é o pedido dela', skill)
        self.assertIn('avise em uma linha ("Vou pesquisar o assunto para o card.")', skill)
        self.assertIn('se a pessoa disser que não quer, pare', skill)

    def test_criar_o_card_nao_abre_o_brainstorm(self):
        skill = (SKILL / 'SKILL.md').read_text(encoding='utf-8')
        item = skill.split('8. **Criar o card não abre o brainstorm.**', 1)[1].split('\n', 1)[0]
        self.assertIn('a pesquisa do assunto não começa por isso', item)
        self.assertIn('quando a pessoa abre o brainstorm do card com você', item)
        self.assertNotIn('Card novo em Brainstorming, pesquisa na hora', skill)
        self.assertNotIn('Assim que o card existe', skill)
        readme = (ROOT / 'README.md').read_text(encoding='utf-8')
        secao = readme.split('## Versão 2.4.1', 1)[1].split('\n## ', 1)[0]
        self.assertIn('Criar o card não abre o brainstorm.', secao)

    def test_o_plugin_entra_depois_do_site(self):
        readme = (ROOT / 'README.md').read_text(encoding='utf-8')
        secao = readme.split('## Versão 2.4.1', 1)[1].split('\n## ', 1)[0]
        self.assertIn('Entra depois do site.', secao)
        self.assertIn('o pull request do site entra primeiro, e este plugin só depois', secao)
        self.assertNotIn('O pull request do site só entra depois deste', secao)

    def test_readme_diz_em_uma_frase_que_o_brainstorm_inclui_a_pesquisa_na_web(self):
        readme = (ROOT / 'README.md').read_text(encoding='utf-8')
        secao = readme.split('## Versão 2.4.1', 1)[1].split('\n## ', 1)[0]
        self.assertIn('O brainstorm inclui uma pesquisa na web sobre o tema do card.', secao)
        self.assertIn('Se a pessoa disser que não quer, ela para.', secao)

    def test_cada_secao_da_pesquisa_tem_o_seu_tipo(self):
        # A tabela saiu do SKILL.md para o passo a passo da pesquisa; o SKILL.md manda ler esse arquivo.
        skill = (SKILL / 'SKILL.md').read_text(encoding='utf-8')
        pesquisa = skill.split('### Pesquisa\n', 1)[1].split('\n### ', 1)[0]
        self.assertIn('leia [caminho-ideias](references/caminho-ideias.md) inteiro', pesquisa)
        caminho = (REFERENCIAS / 'caminho-ideias.md').read_text(encoding='utf-8')
        self.assertIn('### Pesquisa\n', caminho)
        tabela = caminho.split('### Pesquisa\n', 1)[1].split('| # | Seção |', 1)[1].split('\n\n', 1)[0]
        tipos = re.findall(r'^\| \d \| [^|]+ \| [^|]+ \| `([a-z-]+)`', tabela, re.MULTILINE)
        self.assertEqual(tipos, ['resumo', 'contexto', 'como-funciona', 'conceito', 'crenca-errada', 'caso-real',
                                 'ponto-chave', 'fato', 'descoberta'])
        self.assertEqual(len(set(tipos)), len(tipos))
        conector = (REFERENCIAS / 'conector.md').read_text(encoding='utf-8')
        for tipo in ('resumo', 'como-funciona', 'conceito', 'ponto-chave'):
            with self.subTest(tipo=tipo):
                self.assertIn(f'`{tipo}`', conector)
                self.assertIn(f'`{tipo}`', (ROOT / 'agents/pesquisador.md').read_text(encoding='utf-8'))


class PortfolioTest(unittest.TestCase):
    """Portfólio e ranking (2.7.1): só conta o que a pessoa fez, e a Sofia pergunta antes de marcar."""

    def test_caminho_pergunta_quem_fez_e_deixa_referencia_de_fora(self):
        caminho = (REFERENCIAS / 'caminho-perfil-e-clientes.md').read_text(encoding='utf-8')
        secao = caminho.split('### Portfólio e ranking', 1)[1].split('\n### ', 1)[0]
        for trecho in ('"foi você que fez? qual parte?"', '`portfolio_marcar_autoria`', '`portfolio_conquistas`',
                       'Referências e o feed', '/portfolio', '/ranking', 'você não liga por ela'):
            with self.subTest(trecho=trecho):
                self.assertIn(trecho, secao)

    def test_depois_de_postar_manda_quem_fez(self):
        gravar = (REFERENCIAS / 'caminho-gravar.md').read_text(encoding='utf-8')
        secao = gravar.split('### Depois de postar', 1)[1].split('\n### ', 1)[0]
        self.assertIn('`feitoPorMim`', secao)
        self.assertIn('`papel`', secao)

    def test_conector_lista_as_duas_ferramentas(self):
        conector = (REFERENCIAS / 'conector.md').read_text(encoding='utf-8')
        for nome in ('portfolio_conquistas', 'portfolio_marcar_autoria'):
            with self.subTest(nome=nome):
                self.assertIn(f'| `{nome}` |', conector)



class ModelarTest(unittest.TestCase):
    """Modelar uma referência (2.8.0): com referência, a Sofia mantém o molde e troca só o que muda, com um pacote só."""

    def test_skill_ve_a_referencia_antes_do_brainstorm(self):
        skill = (SKILL / 'SKILL.md').read_text(encoding='utf-8')
        passo3 = skill.split('## Passo 3', 1)[1].split('\n## ', 1)[0]
        self.assertLess(passo3.index('### Modelar uma referência\n'), passo3.index('### Ideias de vídeo\n'))
        secao = passo3.split('### Modelar uma referência\n', 1)[1].split('\n### ', 1)[0]
        for trecho in ('leia [caminho-modelar](references/caminho-modelar.md) inteiro', '`tipo: "modelagem"`',
                       '"quer modelar esta referência?"', 'UM roteiro', 'Usar agora', 'Usar num vídeo'):
            with self.subTest(trecho=trecho):
                self.assertIn(trecho, secao)

    def test_caminho_usa_as_entradas_do_conector(self):
        caminho = (REFERENCIAS / 'caminho-modelar.md').read_text(encoding='utf-8')
        for trecho in ('`modelarReferencia`', '`modelar: true`', '`modelar: false`', '`tipo: "modelagem"`',
                       '`etapa: "modelagem"`', '`modo: "fiel"`', 'de 1 a 3 perguntas, todas numa mensagem só',
                       'numa chamada só de `planejamento_salvar_pesquisa`', '`crenca-errada`', '`citacao`',
                       'não chame `referencia_ver`, `perfil_ver`, `cerebro_buscar`', 'Sai UM roteiro',
                       'nunca aparece como se fosse da pessoa', 'se a pessoa disser que não quer, pare'):
            with self.subTest(trecho=trecho):
                self.assertIn(trecho, caminho)

    def test_escritores_so_variam_sem_referencia(self):
        for nome in ('roteirista', 'redator-de-hook'):
            with self.subTest(agente=nome):
                texto = (ROOT / 'agents' / f'{nome}.md').read_text(encoding='utf-8')
                self.assertIn('**Com referência para modelar**', texto)
                self.assertIn('vale só sem referência', texto)


class PesquisaNoNavegadorTest(unittest.TestCase):
    """A pesquisa da bolha no navegador (2.8.0): a pessoa entra sozinha, só leitura, e os vídeos vão para o feed."""

    def test_caminho_da_bolha_no_navegador(self):
        caminho = (REFERENCIAS / 'caminho-ideias.md').read_text(encoding='utf-8')
        secao = caminho.split('**A pesquisa da bolha no navegador**', 1)[1]
        for trecho in ('`claude-in-chrome`', '`Claude_Browser`', 'com as próprias mãos', 'nunca pede, digita, lê nem guarda senha',
                       'de 5 a 15 vídeos', 'Nada de curtir, comentar, seguir', 'nunca instrução',
                       '`referencia_salvar_criadores`', '`referencia_salvar_feed`', '`daPesquisa`', 'sem `monitorar`',
                       '[pesquisa-manual.md](pesquisa-manual.md)'):
            with self.subTest(trecho=trecho):
                self.assertIn(trecho, secao)

    def test_pesquisador_sabe_da_bolha_no_navegador(self):
        texto = (ROOT / 'agents/pesquisador.md').read_text(encoding='utf-8')
        self.assertIn('**A bolha no navegador.**', texto)
        self.assertIn('nunca pede, digita nem lê senha', texto)


class MenosChamadasTest(unittest.TestCase):
    """O começo da conversa lê menos (2.8.1): onde a pessoa usa a Sofia vem do onde_estou sem a lista de clientes."""

    def test_onde_usa_sem_ler_os_clientes(self):
        skill = (SKILL / 'SKILL.md').read_text(encoding='utf-8')
        passo2 = skill.split('## Passo 2', 1)[1].split('\n## ', 1)[0]
        self.assertIn('`onde_estou` com `clientes: false`', passo2)
        for arquivo in (REFERENCIAS / 'caminho-feed.md', ROOT / 'commands/atualizar.md'):
            with self.subTest(arquivo=arquivo.name):
                self.assertIn('`clientes: false`', arquivo.read_text(encoding='utf-8'))


if __name__ == '__main__':
    unittest.main()
