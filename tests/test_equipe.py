"""A equipe da Sofia: agentes, skill e comandos batem com o conector.

O método mora no webapp (decisão D1 de 23/11) e, desde a 2.9.0, só chega pelo conector, depois do login: o plugin
não traz mais o espelho do método (veja tests/test_sem_metodo.py). O .espelho.json guarda só a lista das
ferramentas que gravam, que monta a trava dos agentes. Estes testes acusam papel sem agente, agente que a skill
não cita, ferramenta citada que o conector não tem e texto novo fora das regras.

Com a variável SOFIA_WEBAPP apontando para um checkout do webapp, a lista de ferramentas abaixo também é
comparada com as que o servidor registra, e o Piso da skill com a peça piso do site.

Os testes ficam na raiz do repositório, fora do pacote: o plugin é a pasta plugin/. Desde a 2.0.0 (a Sofia
única) há um plugin só, sofia-estrategista, com a edição de vídeo. Para rodar: python3 -m unittest discover -s tests
"""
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
agenda_marcar_compromisso agenda_meus_compromissos aulas_buscar_cortes aulas_montar_feed avatar_apagar avatar_editar avatar_listar avatar_salvar avatar_ver
carrossel_apagar carrossel_ideias carrossel_listar carrossel_postado carrossel_salvar carrossel_ver
buscar_no_curso cerebro_bolha cerebro_buscar
cerebro_desfazer cerebro_esquecer cerebro_guardar cerebro_habilidade_apagar cerebro_habilidade_criar
cerebro_habilidade_evoluir cerebro_habilidade_ligar cerebro_habilidades cerebro_indice cerebro_ler
cerebro_preferencia definir_estilo_de_insert definir_onde_usa destravar escrever_abordagem estilo_de_edicao estilos_de_insert estilos_de_video
gerar_motion_de_insert glossario kit marcar_etapa onde_estou
perfil_definir_alvo perfil_desfazer_alvo perfil_evolucao perfil_ler_da_rede perfil_listar perfil_salvar_avaliacao
perfil_salvar_leitura perfil_ver planejamento_apagar_projeto planejamento_consolidar_card planejamento_criar_card
planejamento_criar_projeto planejamento_dividir_card planejamento_editar_card planejamento_editar_projeto
planejamento_estruturar_card planejamento_gravar planejamento_guardar_card planejamento_juntar_duplicado
planejamento_mover_card planejamento_postado planejamento_projetos planejamento_quadro planejamento_reusar_card
planejamento_salvar_guia_de_cena planejamento_salvar_pesquisa portfolio_conquistas portfolio_marcar_autoria preco_e_contrato preparar_reuniao prospeccao_alvos
prospeccao_atualizar_presente prospeccao_completar_alvo prospeccao_criar_alvo prospeccao_editar_alvo
prospeccao_registrar_presente prospeccao_salvar_dicas prospeccao_ver_alvo referencia_agendar_feed referencia_anuncios referencia_apagar
referencia_apagar_criador referencia_buscar referencia_criadores referencia_editar referencia_editar_criador
referencia_feed referencia_listar referencia_salvar referencia_salvar_anuncios referencia_salvar_criadores referencia_salvar_feed
referencia_usar referencia_ver sofia_apagar sofia_briefing sofia_conferir sofia_exportar sofia_grifos sofia_metodo
sofia_meus_videos sofia_perfil sofia_preparar_escrita sofia_salvar sofia_video ver_etapa ver_situacao
sofia_buscar sofia_ler sofia_executar edicao_favoritos edicao_marcar_favorito
planejamento_entrevista planejamento_guardar_fala planejamento_conferir_costura
cadernos_apagar cadernos_apagar_pasta cadernos_criar cadernos_editar cadernos_ler cadernos_listar cadernos_pasta
laboratorio_anotar laboratorio_apagar laboratorio_buscar laboratorio_compartilhar laboratorio_enviar laboratorio_ler
laboratorio_notas som_aplicado som_buscar som_salvar_video som_ver_video som_videos elenco_apagar elenco_listar elenco_salvar elenco_ver cenario_salvar cenario_ver
'''.split())
FAMILIA = re.compile(r'^(sofia|planejamento|cerebro|referencia|perfil|prospeccao|agenda|portfolio|avatar|cadernos|laboratorio|som|elenco|cenario)_[a-z0-9_]+$')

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
    SKILL / 'agents/openai.yaml',
    *(ROOT / 'agents' / f'{n}.md' for n in sorted(AGENTES_DE_VENDAS)),
    ROOT / 'commands' / 'vendas.md',
    ROOT / 'commands' / 'feed-automatico.md',
    REFERENCIAS / 'sem-conector.md',
    REFERENCIAS / 'indice.md',
    VENDAS / 'SKILL.md',
    VENDAS / 'agents/openai.yaml',
]
# O que fica da skill no plugin desde a 2.9.0: o SKILL.md e as referências que não são do método.
DA_SKILL = [SKILL / 'SKILL.md', *(REFERENCIAS / f'{n}.md' for n in ('indice', 'interruptor', 'primeiro-uso', 'sem-conector'))]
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
    """A trava dos agentes: as do terminal e, com cada prefixo do conector, as ferramentas que gravam."""
    espelho = json.loads((REFERENCIAS / '.espelho.json').read_text(encoding='utf-8'))
    nome = json.loads((ROOT / '.claude-plugin/plugin.json').read_text(encoding='utf-8'))['name']
    # O conector aparece com três nomes: o do plugin, o do claude.ai e, em algumas sessões, o nome do conector sem
    # prefixo do claude.ai. A trava cobre os três, para o agente nunca gravar por um nome que ficou de fora.
    prefixos = [f'mcp__plugin_{nome}_sofia-estrategista__', 'mcp__claude_ai_Sofia_Estrategista__', 'mcp__Sofia_Estrategista__']
    return espelho['ferramentasQueGravam'], ['Write', 'Edit', 'NotebookEdit', 'Bash', 'PowerShell', 'Agent'] + [
        p + f for p in prefixos for f in espelho['ferramentasQueGravam']]


def corpo_e_cabecalho(arquivo):
    texto = arquivo.read_text(encoding='utf-8')
    fim = texto.find('\n---', 4)
    return yaml.safe_load(texto[4:fim]), texto[fim + 4:]


class LinksTest(unittest.TestCase):
    def test_links_locais_da_skill_existem(self):
        for arquivo in DA_SKILL + [VENDAS / 'SKILL.md']:
            texto = arquivo.read_text(encoding='utf-8')
            citadas = {arquivo.parent / c for c in re.findall(r'\]\(([^)#:]+)\)', texto)}
            for citada in citadas:
                with self.subTest(arquivo=arquivo.relative_to(ROOT).as_posix(), citada=str(citada)):
                    self.assertTrue(citada.exists())

    def test_skill_cita_o_que_fica_no_plugin(self):
        onde = (SKILL / 'SKILL.md').read_text(encoding='utf-8').split('## Onde está o resto', 1)[1]
        for arquivo in DA_SKILL[1:]:
            with self.subTest(arquivo=arquivo.name):
                self.assertIn(arquivo.name, onde)


@unittest.skipIf(yaml is None, 'PyYAML não instalado')
class EquipeTest(unittest.TestCase):
    def test_todo_papel_tem_agente(self):
        for papel in AGENTES_DA_SOFIA | AGENTES_DE_VENDAS:
            with self.subTest(papel=papel):
                self.assertTrue((ROOT / 'agents' / f'{papel}.md').exists())

    def test_agente_busca_o_proprio_briefing(self):
        for nome in AGENTES_DA_SOFIA:
            with self.subTest(agente=nome):
                _, corpo = corpo_e_cabecalho(ROOT / 'agents' / f'{nome}.md')
                self.assertIn('`sofia_briefing`', corpo)
                self.assertIn(f'papel: "{nome}"', corpo)
                self.assertNotIn('references/cartas.md', corpo)
                self.assertIn('sem acesso ao conector', corpo)
                if nome in ESCRITORES:
                    self.assertIn('`sofia_conferir`', corpo)

    def test_skill_cita_todo_agente_e_os_caminhos_de_cada_app(self):
        texto = (SKILL / 'SKILL.md').read_text(encoding='utf-8')
        for nome in AGENTES_DA_SOFIA:
            with self.subTest(agente=nome):
                self.assertIn(f'`{nome}`', texto)
        for trecho in ('## A equipe e a conferência', 'sofia-estrategista:<papel>', 'entrega: "orquestrar"',
                       '`conferencia`', 'No máximo 2 rodadas', 'passou pela conferência', '`equipe-sem-agentes`',
                       'No Codex', 'Espere a equipe inteira voltar'):
            with self.subTest(trecho=trecho):
                self.assertIn(trecho, texto)

    def test_skill_abaixo_de_500_linhas(self):
        linhas = (SKILL / 'SKILL.md').read_text(encoding='utf-8').count('\n')
        self.assertLess(linhas, 500)

    def test_piso_da_skill_tem_sete_itens(self):
        skill = (SKILL / 'SKILL.md').read_text(encoding='utf-8').split('## Piso', 1)[1].split('\n## ', 1)[0]
        self.assertEqual(len(re.findall(r'^\d+\. (.+)$', skill, re.M)), 7)

    @unittest.skipUnless(os.environ.get('SOFIA_WEBAPP'), 'sem SOFIA_WEBAPP')
    def test_piso_da_skill_igual_ao_da_peca_do_site(self):
        def sem_remissao(item):
            # A remissão final muda de nome entre a skill e a peça; a regra não muda.
            return re.sub(r'\s*(As listas estão|Veja) .*$', '', item.strip())

        skill = (SKILL / 'SKILL.md').read_text(encoding='utf-8').split('## Piso', 1)[1].split('\n## ', 1)[0]
        da_skill = [sem_remissao(i) for i in re.findall(r'^\d+\. (.+)$', skill, re.M)]
        peca = Path(os.environ['SOFIA_WEBAPP'], 'src/content/sofia/piso.md').read_text(encoding='utf-8')
        da_peca = [sem_remissao(i) for i in re.findall(r'^- \*\*P\d+\.\*\* (.+)$', peca, re.M)]
        self.assertEqual(da_skill, da_peca)


class FerramentasTest(unittest.TestCase):
    def citadas(self, arquivo):
        return {n for n in re.findall(r'`([a-z][a-z0-9_]*)`', arquivo.read_text(encoding='utf-8')) if FAMILIA.match(n)}

    def test_agentes_comandos_e_skill_so_citam_ferramentas_do_conector(self):
        arquivos = [*(ROOT / 'agents').glob('*.md'), *(ROOT / 'commands').glob('*.md'), *DA_SKILL, VENDAS / 'SKILL.md', ROOT / 'skills/sofia-editora/SKILL.md']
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
        self.assertEqual(versao, '2.20.0')
        self.assertIn(f'Esta é a versão {versao}', secao)

    def test_chave_de_volta_na_skill(self):
        # Contrato da chave de volta: com SOFIA_EQUIPE=desligada, o pacote vem sem a seção da equipe ou com a
        # linha da equipe desligada, e a Sofia segue o pacote inteiro na conversa, como antes.
        frase = ('Se o pacote não trouxer a seção "Passos e equipe desta etapa", ou disser que a equipe está '
                 'desligada, siga o pacote inteiro na conversa principal, sem agentes e sem passadas.')
        self.assertIn(frase, (SKILL / 'SKILL.md').read_text(encoding='utf-8'))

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
        *DA_SKILL, ROOT / 'agents/pesquisador.md', ROOT / 'agents/estrategista-de-ideias.md', ROOT / 'commands/ideias.md',
        ROOT / 'commands/pesquisa.md', ROOT / 'README.md',
    )

    def test_nenhum_texto_da_pesquisa_diz_que_ela_roda_sem_pedido(self):
        for arquivo in self.ARQUIVOS:
            texto = arquivo.read_text(encoding='utf-8')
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
        self.assertIn('Criar o card não abre o brainstorm.', skill)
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

    def test_pesquisador_salva_cada_secao_no_seu_tipo(self):
        # O passo a passo da pesquisa mora no conector (caminho-ideias); o pesquisador guarda os tipos do card.
        pesquisador = (ROOT / 'agents/pesquisador.md').read_text(encoding='utf-8')
        for tipo in ('resumo', 'contexto', 'como-funciona', 'conceito', 'crenca-errada', 'caso-real', 'ponto-chave',
                     'fato', 'descoberta'):
            with self.subTest(tipo=tipo):
                self.assertIn(f'`{tipo}`', pesquisador)
        skill = (SKILL / 'SKILL.md').read_text(encoding='utf-8')
        pesquisa = skill.split('### Pesquisa\n', 1)[1].split('\n### ', 1)[0]
        self.assertIn('Carregue `caminho-ideias` do conector', pesquisa)


class PortfolioTest(unittest.TestCase):
    """Portfólio e ranking (2.7.1): só conta o que a pessoa fez, e a Sofia pergunta antes de marcar."""

    def test_skill_pergunta_antes_de_marcar_e_carrega_perfis(self):
        skill = (SKILL / 'SKILL.md').read_text(encoding='utf-8')
        secao = skill.split('### Analisar vídeo ou perfil, portfólio e evolução\n', 1)[1].split('\n### ', 1)[0]
        for trecho in ('pergunte antes de marcar com `portfolio_marcar_autoria`', 'Carregue `perfis` do conector',
                       '`guias/perfis`'):
            with self.subTest(trecho=trecho):
                self.assertIn(trecho, secao)


class ModelarTest(unittest.TestCase):
    """Modelar uma referência (2.8.0): com referência, a Sofia mantém o molde e troca só o que muda, com um pacote só."""

    def test_skill_ve_a_referencia_antes_do_brainstorm(self):
        skill = (SKILL / 'SKILL.md').read_text(encoding='utf-8')
        passo3 = skill.split('## Passo 3', 1)[1].split('\n## ', 1)[0]
        self.assertLess(passo3.index('### Modelar uma referência\n'), passo3.index('### Ideias de vídeo\n'))
        secao = passo3.split('### Modelar uma referência\n', 1)[1].split('\n### ', 1)[0]
        for trecho in ('Carregue `caminho-modelar` do conector', '`caminhos/modelar`', '`tipo: "modelagem"`',
                       '"quer modelar esta referência?"', 'UM roteiro'):
            with self.subTest(trecho=trecho):
                self.assertIn(trecho, secao)

    def test_escritores_so_variam_sem_referencia(self):
        for nome in ('roteirista', 'redator-de-hook'):
            with self.subTest(agente=nome):
                texto = (ROOT / 'agents' / f'{nome}.md').read_text(encoding='utf-8')
                self.assertIn('**Com referência para modelar**', texto)
                self.assertIn('vale só sem referência', texto)


class PesquisaNoNavegadorTest(unittest.TestCase):
    """A pesquisa da bolha no navegador (2.8.0): a pessoa entra sozinha, só leitura, e os vídeos vão para o feed."""

    def test_pesquisador_sabe_da_bolha_no_navegador(self):
        texto = (ROOT / 'agents/pesquisador.md').read_text(encoding='utf-8')
        self.assertIn('**A bolha no navegador.**', texto)
        self.assertIn('nunca pede, digita nem lê senha', texto)
        self.assertIn('`caminho-ideias`', texto)


class MenosChamadasTest(unittest.TestCase):
    """O começo da conversa lê menos (2.8.1): onde a pessoa usa a Sofia vem do onde_estou sem a lista de clientes."""

    def test_onde_usa_sem_ler_os_clientes(self):
        skill = (SKILL / 'SKILL.md').read_text(encoding='utf-8')
        passo2 = skill.split('## Passo 2', 1)[1].split('\n## ', 1)[0]
        self.assertIn('`onde_estou` com `clientes: false`', passo2)
        self.assertIn('`clientes: false`', (ROOT / 'commands/atualizar.md').read_text(encoding='utf-8'))

    def test_comeco_da_escrita_nao_repete_o_que_o_pacote_traz(self):
        # A auditoria de requisições (F10): o pacote já traz o como-trabalhar e a sem-slop; texto de card vai direto a ele.
        skill = (SKILL / 'SKILL.md').read_text(encoding='utf-8')
        passo2 = skill.split('## Passo 2', 1)[1].split('\n## ', 1)[0]
        for trecho in ('Não chame de novo o que o pacote ou uma resposta anterior desta conversa já trouxe',
                       'vá direto ao `sofia_preparar_escrita`', 'não chame `cerebro_buscar` nem `sofia_metodo` para isso',
                       '`perfil_listar` só quando', 'depois do primeiro texto'):
            with self.subTest(trecho=trecho):
                self.assertIn(trecho, passo2)

    def test_sempre_manda_ja_tenho(self):
        # Sem ja_tenho, o site grava o preparo a cada pacote; com [] ou as partes e o selo, não.
        passo3 = (SKILL / 'SKILL.md').read_text(encoding='utf-8').split('## Passo 3', 1)[1].split('\n## ', 1)[0]
        for trecho in ('Mande sempre `ja_tenho` ao `sofia_preparar_escrita`', '`ja_tenho: []`', '`caminho`', '`selo`'):
            with self.subTest(trecho=trecho):
                self.assertIn(trecho, passo3)


if __name__ == '__main__':
    unittest.main()
