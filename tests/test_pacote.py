"""Regras de estrutura que o envio do plugin no Claude (Personalizar › Plugins) e no Codex cobram.

Fontes: claude.com/docs/plugins/build, claude.com/docs/plugins/platform-support,
code.claude.com/docs/en/skills (campos aceitos fora do Claude Code),
developers.openai.com/plugins/deploy/submission (limites do manifesto do Codex).
"""
import json
import os
import re
import struct
import subprocess
import unittest
from pathlib import Path

# Os testes ficam na raiz do repositório, fora do pacote; o plugin é a pasta plugin/.
REPO = Path(__file__).resolve().parents[1]
ROOT = REPO / 'plugin'

try:
    import yaml
except ImportError:  # pragma: no cover - o PyYAML vem com o requirements-motion.txt
    yaml = None

# No envio pelo claude.ai, campo fora desta lista no SKILL.md é erro e o envio falha.
# No chat, cada comando vira uma skill, então os comandos seguem a mesma lista.
CAMPOS_DE_SKILL = {'name', 'description', 'license', 'compatibility', 'metadata', 'allowed-tools'}
NOME_DE_SKILL = re.compile(r'[a-z0-9]+(-[a-z0-9]+)*')
# Campos que o Claude Code lê no agente de plugin (code.claude.com/docs/en/sub-agents, conferido em 17/11).
# permissionMode, hooks, mcpServers e initialPrompt são ignorados em agente de plugin e não entram.
CAMPOS_DE_AGENTE = {'name', 'description', 'model', 'effort', 'maxTurns', 'autoCompactWindow', 'tools',
                    'disallowedTools', 'skills', 'memory', 'background', 'omitClaudeMd', 'isolation', 'color',
                    'experimental'}
# Os agentes da equipe da Sofia herdam as ferramentas (sem `tools`), porque o nome do conector muda conforme
# ele veio do plugin ou do claude.ai (decisão D11, caminho A); a lista de proibidas tira o que grava.
AGENTES_DA_SOFIA = {'estrategista-de-ideias', 'especialista-em-bolha', 'pesquisador', 'redator-de-hook', 'roteirista',
                    'revisor-o-que-nao-fazer', 'revisor-de-hook', 'revisor-de-voz', 'revisor-de-estrutura',
                    'revisor-de-fatos', 'critico'}
AGENTES_DE_VENDAS = {'cacador-de-fruta-baixa', 'preparador-de-reuniao', 'quebrador-de-objecoes'}
# O modelo e o esforço de cada agente (2.9.0): quem escreve o texto principal vai no opus, quem confere e
# pesquisa no sonnet, e as listas fixas no haiku. Quem escolhe é o plugin, nunca o aluno; nada de fable, que
# pode cobrar uso à parte. O SKILL.md não leva model nem effort: o envio pelo claude.ai recusa esses campos.
ROTA_DOS_AGENTES = {
    **{n: ('opus', 'high') for n in ('redator-de-hook', 'roteirista', 'critico', 'diretor')},
    **{n: ('sonnet', 'medium') for n in (
        'pesquisador', 'estrategista-de-ideias', 'especialista-em-bolha', 'revisor-de-estrutura', 'revisor-de-fatos',
        'revisor-de-hook', 'revisor-de-voz', 'preparador-de-reuniao', 'quebrador-de-objecoes', 'enriquecedor',
        'analista-de-edicao', 'analista-de-estilo')},
    **{n: ('haiku', 'low') for n in ('revisor-o-que-nao-fazer', 'cacador-de-fruta-baixa')},
}
PROIBIDAS_AOS_AGENTES = {'Write', 'Edit', 'NotebookEdit', 'Bash', 'PowerShell', 'Agent'}
# Teste da loja: expressões recusadas em descrição de plugin, skill, comando e agente.
LOJA = re.compile(
    r'você é a sofia|comece por|prefira|pergunte ao aluno|diga ao aluno|não mostre|hotmart|checkout|\bcompre\b'
    r'|zernio|metricool|apify|mcp__|—|mediana', re.I)
# Descrições do bEditor que já tinham travessão (e, no publicar, o nome dos serviços de agendamento) antes da
# versão 0.6.0. Ficam fora até a revisão delas; arquivo novo nunca entra nesta lista.
DESCRICOES_DO_BEDITOR_A_REVER = {
    'agents/analista-de-estilo.md', 'agents/diretor.md', 'agents/enriquecedor.md', 'commands/branding.md',
    'commands/cortar.md', 'commands/dirigir.md', 'commands/editar-analise.md', 'commands/finalizar.md',
    'commands/montar.md', 'commands/motion-graficos.md', 'commands/motion.md', 'commands/plano.md',
    'commands/publicar.md', 'commands/setup.md',
}


def cabecalho(arquivo):
    texto = arquivo.read_text(encoding='utf-8')
    if not texto.startswith('---\n'):
        raise AssertionError(f'{arquivo.relative_to(ROOT)}: sem cabeçalho YAML')
    fim = texto.find('\n---', 4)
    dados = yaml.safe_load(texto[4:fim])
    if not isinstance(dados, dict):
        raise AssertionError(f'{arquivo.relative_to(ROOT)}: cabeçalho não é um mapa')
    return dados


def tamanho_do_png(arquivo):
    dados = arquivo.read_bytes()[:24]
    assert dados[:8] == b'\x89PNG\r\n\x1a\n', f'{arquivo} não é PNG'
    return struct.unpack('>II', dados[16:24])


@unittest.skipIf(yaml is None, 'PyYAML não instalado')
class CabecalhosTest(unittest.TestCase):
    def test_skills_seguem_o_padrao_aceito_no_envio(self):
        skills = sorted((ROOT / 'skills').glob('*/SKILL.md'))
        self.assertTrue(skills)
        for arquivo in skills:
            with self.subTest(arquivo=arquivo.parent.name):
                dados = cabecalho(arquivo)
                self.assertLessEqual(set(dados), CAMPOS_DE_SKILL)
                self.assertEqual(dados['name'], arquivo.parent.name)
                self.assertRegex(dados['name'], NOME_DE_SKILL)
                self.assertLessEqual(len(dados['name']), 64)
                self.assertIsInstance(dados['description'], str)
                self.assertTrue(0 < len(dados['description']) <= 1024)
                if 'compatibility' in dados:
                    self.assertLessEqual(len(str(dados['compatibility'])), 500)
                if 'metadata' in dados:
                    self.assertTrue(all(isinstance(v, str) for v in dados['metadata'].values()))

    def test_comandos_viram_skill_no_chat_sem_campo_recusado(self):
        for arquivo in sorted((ROOT / 'commands').glob('*.md')):
            with self.subTest(arquivo=arquivo.name):
                dados = cabecalho(arquivo)
                self.assertLessEqual(set(dados), CAMPOS_DE_SKILL)
                self.assertIsInstance(dados['description'], str)
                self.assertTrue(0 < len(dados['description']) <= 1024)
                self.assertRegex(arquivo.stem, NOME_DE_SKILL)

    def test_agentes_tem_cabecalho_valido(self):
        for arquivo in sorted((ROOT / 'agents').glob('*.md')):
            with self.subTest(arquivo=arquivo.name):
                dados = cabecalho(arquivo)
                self.assertEqual(dados['name'], arquivo.stem)
                self.assertIsInstance(dados['description'], str)
                self.assertLessEqual(set(dados), CAMPOS_DE_AGENTE)

    def test_cada_agente_tem_modelo_e_esforco_da_rota(self):
        agentes = {a.stem for a in (ROOT / 'agents').glob('*.md')}
        self.assertEqual(agentes, set(ROTA_DOS_AGENTES))
        for nome in sorted(agentes):
            with self.subTest(agente=nome):
                dados = cabecalho(ROOT / 'agents' / f'{nome}.md')
                self.assertEqual((dados.get('model'), dados.get('effort')), ROTA_DOS_AGENTES[nome])
                self.assertNotIn('fable', str(dados.get('model')))
        for skill in sorted((ROOT / 'skills').glob('*/SKILL.md')):
            with self.subTest(skill=skill.parent.name):
                self.assertNotIn('model', cabecalho(skill))
                self.assertNotIn('effort', cabecalho(skill))

    def test_agentes_da_sofia_herdam_o_conector_e_nao_gravam(self):
        for nome in sorted(AGENTES_DA_SOFIA | AGENTES_DE_VENDAS):
            with self.subTest(agente=nome):
                dados = cabecalho(ROOT / 'agents' / f'{nome}.md')
                self.assertNotIn('tools', dados)
                proibidas = {t.strip() for t in dados['disallowedTools'].split(',')}
                self.assertLessEqual(PROIBIDAS_AOS_AGENTES, proibidas)
                self.assertIs(dados['omitClaudeMd'], True)
                self.assertEqual((dados['model'], dados['effort']), ROTA_DOS_AGENTES[nome])
                self.assertIsInstance(dados['maxTurns'], int)

    def test_descricoes_passam_no_teste_da_loja(self):
        arquivos = [*(ROOT / 'skills').glob('*/SKILL.md'), *(ROOT / 'commands').glob('*.md'), *(ROOT / 'agents').glob('*.md')]
        for arquivo in sorted(arquivos):
            if arquivo.relative_to(ROOT).as_posix() in DESCRICOES_DO_BEDITOR_A_REVER:
                continue
            with self.subTest(arquivo=arquivo.relative_to(ROOT).as_posix()):
                self.assertEqual(LOJA.findall(cabecalho(arquivo)['description']), [])


def anotacoes_do_servidor():
    """As listas de anotações do site (SOFIA_WEBAPP), ou None sem o checkout: PEDEM_CONFIRMACAO e as duas listas do teste."""
    webapp = os.environ.get('SOFIA_WEBAPP')
    if not webapp:
        return None
    base = Path(webapp)
    fonte = (base / 'src/lib/mcp/anotacoes.ts').read_text(encoding='utf-8')
    pedem = re.findall(r'"([a-z_]+)"', re.search(r'export const PEDEM_CONFIRMACAO = \[(.*?)\] as const', fonte, re.S).group(1))
    teste = (base / 'tests/anotacoes-das-ferramentas.test.mts').read_text(encoding='utf-8')

    def chaves(nome):
        corpo = re.search(rf'const {nome}: Record<string, \[boolean, string\]> = \{{(.*?)\n\}};', teste, re.S).group(1)
        return re.findall(r'^\s+([a-z_]+): \[(?:true|false),', corpo, re.M)

    return {'pedem_confirmacao': pedem, 'so_soma': chaves('SO_SOMA'), 'muda': chaves('MUDA')}


class TextoDoPacoteTest(unittest.TestCase):
    def test_nenhum_markdown_cita_o_prefixo_interno_das_ferramentas(self):
        # O prefixo muda conforme o conector veio do plugin ou do claude.ai; o plugin cita só o nome curto. A
        # exceção é a linha disallowedTools dos agentes, gerada pelo webapp com os dois prefixos (a trava).
        fora = {'node_modules', 'tests', '.git'}
        achados = []
        for arquivo in ROOT.rglob('*.md'):
            if fora & set(arquivo.relative_to(ROOT).parts):
                continue
            texto = arquivo.read_text(encoding='utf-8', errors='ignore')
            if arquivo.parent.name == 'agents':
                texto = re.sub(r'^disallowedTools:.*$', '', texto, flags=re.M)
            if arquivo.relative_to(ROOT).as_posix() == 'README.md':
                # A única exceção: a seção do README que ensina a pessoa a liberar as ferramentas no Claude Code,
                # onde o nome com prefixo é o que ela digita na regra de permissão.
                texto = re.sub(r'## Menos janelas de permissão.*?(?=\n## )', '', texto, flags=re.S)
            if 'mcp__' in texto:
                achados.append(arquivo.relative_to(ROOT).as_posix())
        self.assertEqual(achados, [])

    def test_readme_ensina_a_liberar_as_ferramentas_sem_mexer_nas_permissoes(self):
        readme = (ROOT / 'README.md').read_text(encoding='utf-8')
        secao = readme.split('## Menos janelas de permissão', 1)[1].split('\n## ', 1)[0]
        self.assertIn('mcp__plugin_sofia-estrategista_sofia-estrategista__*', secao)
        # Sempre permitir para quase tudo, e as que apagam, juntam ou desfazem seguem perguntando.
        self.assertIn('Customize › Connectors › Sofia › Tool permissions', secao)
        self.assertIn('Needs approval', secao)
        pedem = set(re.findall(r'mcp__plugin_sofia-estrategista_sofia-estrategista__([a-z_]+)"', secao.split('"ask"', 1)[1]))
        self.assertEqual(len(pedem), 17)
        self.assertIn('Deixe as dezessete que apagam', secao)
        # A lista vem do servidor quando o checkout do site está à mão (SOFIA_WEBAPP); sem ele, só a conta.
        servidor = anotacoes_do_servidor()
        if servidor:
            self.assertEqual(pedem, set(servidor['pedem_confirmacao']))
        self.assertIn('O plugin não escreve em nenhum `settings.json`', secao)
        # O plugin em si não traz regra de permissão nenhuma.
        for manifesto in (ROOT / '.claude-plugin/plugin.json', ROOT / '.codex-plugin/plugin.json'):
            with self.subTest(manifesto=manifesto.name):
                self.assertNotIn('permissions', manifesto.read_text(encoding='utf-8'))

    @unittest.skipUnless(os.environ.get('SOFIA_WEBAPP'), 'sem SOFIA_WEBAPP')
    def test_a_lista_de_destrutivas_do_readme_vem_do_servidor(self):
        # Nenhum nome fixado à mão: a tabela atual do README (em "Menos janelas de permissão") traz as listas e os
        # números do site, lidos de src/lib/mcp/anotacoes.ts (PEDEM_CONFIRMACAO) e de
        # tests/anotacoes-das-ferramentas.test.mts (SO_SOMA e MUDA).
        servidor = anotacoes_do_servidor()
        self.assertTrue(set(servidor['pedem_confirmacao']) <= set(servidor['muda']))
        self.assertFalse(set(servidor['so_soma']) & set(servidor['muda']))
        readme = (ROOT / 'README.md').read_text(encoding='utf-8')
        secao = readme.split('## Menos janelas de permissão', 1)[1].split('\n## ', 1)[0]
        linha_so_soma = next(l for l in secao.splitlines() if l.lstrip().startswith('| Só somam |'))
        self.assertIn(f"| {len(servidor['so_soma'])} (", linha_so_soma)
        self.assertEqual(set(re.findall(r'`([a-z_]+)`', linha_so_soma)) - {'destructiveHint', 'false'}, set(servidor['so_soma']))
        linha_muda = next(l for l in secao.splitlines() if l.lstrip().startswith('| Podem mudar o que já existe |'))
        self.assertIn(f"| {len(servidor['muda'])} (", linha_muda)
        self.assertEqual(set(re.findall(r'`([a-z_]+)`', linha_muda)) - {'destructiveHint', 'true'}, set(servidor['pedem_confirmacao']))
        outras = len(servidor['muda']) - len(servidor['pedem_confirmacao'])
        self.assertIn(f'As outras {outras} gravam', linha_muda)
        numeros = {3: 'três', 6: 'seis', 9: 'nove', 10: 'dez', 11: 'onze', 12: 'doze', 16: 'dezesseis', 17: 'dezessete'}
        self.assertIn(f"Deixe as {numeros[len(servidor['pedem_confirmacao'])]} que apagam", secao)
        self.assertIn(f"as {len(servidor['muda'])} estão marcadas", secao)

    @unittest.skipUnless(os.environ.get('SOFIA_WEBAPP'), 'sem SOFIA_WEBAPP')
    def test_o_envio_a_openai_e_um_registro_da_epoca(self):
        # docs/envio-openai.md registra o envio feito na 2.4.1 e não é reescrito: ele fica com os números daquele
        # envio (8 que só somam, 30 destrutivas, 6 que perguntam), e cada ferramenta que ele cita ainda existe no site
        # do mesmo lado.
        servidor = anotacoes_do_servidor()
        envio = (REPO / 'docs/envio-openai.md').read_text(encoding='utf-8')
        passo = envio.split('4. Espere a varredura das ferramentas', 1)[1].split('### 5.', 1)[0]
        self.assertIn('8 que só somam', passo)
        self.assertIn('30 com `destructiveHint: true`', passo)
        so_soma = re.search(r'8 que só somam \((.*?)\)', passo).group(1)
        perguntam = re.search(r'seis ainda perguntam antes de agir \((.*?)\)', passo).group(1)
        so_soma_da_epoca = set(re.findall(r'`([a-z_]+)`', so_soma))
        perguntam_da_epoca = set(re.findall(r'`([a-z_]+)`', perguntam))
        self.assertEqual((len(so_soma_da_epoca), len(perguntam_da_epoca)), (8, 6))
        self.assertTrue(so_soma_da_epoca <= set(servidor['so_soma']))
        self.assertTrue(perguntam_da_epoca <= set(servidor['pedem_confirmacao']))


class ManifestosTest(unittest.TestCase):
    def setUp(self):
        self.claude = json.loads((ROOT / '.claude-plugin/plugin.json').read_text())
        self.codex = json.loads((ROOT / '.codex-plugin/plugin.json').read_text())

    def test_pasta_claude_plugin_so_tem_manifestos(self):
        # O pacote leva só o plugin.json e o ícone; o marketplace.json fica na raiz do repositório,
        # fora do plugin, para instalar pelo GitHub.
        nomes = {p.name for p in (ROOT / '.claude-plugin').iterdir() if p.name != 'types'}
        self.assertEqual(nomes, {'plugin.json', 'icon.png'})
        self.assertTrue((REPO / '.claude-plugin/marketplace.json').is_file())

    def test_icone_existe_e_e_quadrado(self):
        caminhos = {self.claude['icon'], self.codex['interface']['composerIcon'], self.codex['interface']['logo']}
        for caminho in caminhos:
            with self.subTest(caminho=caminho):
                self.assertTrue(caminho.startswith('./assets/'))
                largura, altura = tamanho_do_png(ROOT / caminho)
                self.assertEqual(largura, altura)
                self.assertTrue(48 <= largura <= 4096)

    def test_ficha_do_codex_cabe_nos_limites(self):
        ficha = self.codex['interface']
        self.assertLessEqual(len(ficha['displayName']), 30)
        self.assertLessEqual(len(ficha['shortDescription']), 30)
        self.assertLessEqual(len(ficha['longDescription']), 4000)
        self.assertLessEqual(len(ficha['developerName']), 80)
        self.assertLessEqual(len(ficha['defaultPrompt']), 3)
        self.assertTrue(all(len(p) <= 128 for p in ficha['defaultPrompt']))
        self.assertLessEqual(len(ficha['capabilities']), 20)
        self.assertTrue(all(len(c) <= 120 for c in ficha['capabilities']))
        for campo in ('websiteURL', 'supportURL', 'privacyPolicyURL', 'termsOfServiceURL'):
            self.assertTrue(ficha[campo].startswith('https://'), campo)
        self.assertLessEqual(len(self.codex['description']), 4000)

    def test_links_do_manifesto_do_claude_sao_https(self):
        for campo in ('homepage', 'supportUrl', 'privacyPolicyUrl', 'termsOfServiceUrl'):
            self.assertTrue(self.claude[campo].startswith('https://'), campo)
        self.assertTrue(self.claude['author']['url'].startswith('https://'))

    def test_caminhos_do_pacote_so_tem_caracteres_aceitos_no_envio(self):
        # O envio de plugin do Claude recusa o .zip inteiro ("Zip file contains path with
        # invalid characters") se um único caminho tiver colchete, vírgula, espaço ou acento.
        script = (REPO / 'scripts/empacotar.sh').read_text()
        itens = re.search(r'ITENS=\(\n(.*?)\n\)', script, re.S).group(1).split()
        saida = subprocess.run(['git', 'ls-files', '-z', '--', *itens], cwd=ROOT,
                               capture_output=True, check=True).stdout
        caminhos = [c.decode('utf-8') for c in saida.split(b'\0') if c]
        self.assertTrue(caminhos)
        aceito = re.compile(r'[A-Za-z0-9._/-]+')
        recusados = [c for c in caminhos if not aceito.fullmatch(c)]
        self.assertEqual(recusados, [])

    def test_conector_no_dominio_proprio(self):
        mcp = json.loads((ROOT / '.mcp.json').read_text())
        servidor = mcp['mcpServers']['sofia-estrategista']
        self.assertEqual(servidor['type'], 'http')
        self.assertEqual(servidor['url'], 'https://plataforma.criadorestrategista.com.br/api/mcp')


if __name__ == '__main__':
    unittest.main()
