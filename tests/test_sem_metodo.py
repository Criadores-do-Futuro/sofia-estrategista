"""O método do curso fica fora do plugin (2.9.0): ele só chega pelo conector Sofia Estrategista, depois do login.

Este repositório é público. Desde a 2.9.0 o plugin não traz o espelho do método (as peças, as cartas, os caminhos de
cada etapa, o método de venda e as peças da edição) e diz, em cada etapa, o que carregar do conector: a skill do
conector com o nome da etapa ou, nos apps sem skills do conector, a peça do `sofia_metodo`. Estes testes acusam:

- um arquivo que saiu voltando (por exemplo, numa exportação do site que ainda escreve o espelho);
- texto marcado como cópia de uma peça, ou linha de carta da equipe;
- arquivo novo nas pastas references/ das três skills da Sofia;
- skill ou peça citada que o site não serve;
- com SOFIA_WEBAPP apontando para um checkout do site, frase de 60 caracteres ou mais igual a uma peça do método
  (só o Piso do SKILL.md fica de fora: ele é público de propósito, e outro teste confere que é igual ao do site);
- com dist/ montado por scripts/empacotar.sh, arquivo que saiu dentro do .zip ou do .skill.

Para rodar: python3 -m unittest discover -s tests
"""
import os
import re
import unittest
import zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
ROOT = REPO / 'plugin'
SKILLS = ROOT / 'skills'

# Os arquivos que saíram na 2.9.0, relativos a plugin/: os 73 do espelho, references/conector.md e os que foram
# para o site (os caminhos de cada etapa, as passadas, o método de venda e as peças da edição).
REMOVIDOS = """
skills/sofia-estrategista/references/como-escrever-bem.md skills/sofia-estrategista/references/diagnostico.md
skills/sofia-estrategista/references/elementos-viciantes/conflito-e-mudanca.md skills/sofia-estrategista/references/elementos-viciantes/contraste.md
skills/sofia-estrategista/references/elementos-viciantes/curiosidade-e-aha.md skills/sofia-estrategista/references/elementos-viciantes/linguagem-familiar.md
skills/sofia-estrategista/references/elementos-viciantes/README.md skills/sofia-estrategista/references/elementos-viciantes/relevancia-emocional.md
skills/sofia-estrategista/references/elementos-viciantes/tema-e-moral.md skills/sofia-estrategista/references/estruturas-de-roteiro/aida.md
skills/sofia-estrategista/references/estruturas-de-roteiro/analise.md skills/sofia-estrategista/references/estruturas-de-roteiro/ele-eu-voce-futuro.md
skills/sofia-estrategista/references/estruturas-de-roteiro/ihc.md skills/sofia-estrategista/references/estruturas-de-roteiro/jeito-errado-jeito-certo.md
skills/sofia-estrategista/references/estruturas-de-roteiro/README.md skills/sofia-estrategista/references/exemplos-analisados/analise.md
skills/sofia-estrategista/references/exemplos-analisados/storytelling-pessoa.md skills/sofia-estrategista/references/exemplos-analisados/storytelling-visual.md
skills/sofia-estrategista/references/exemplos-analisados/tela-dividida.md skills/sofia-estrategista/references/exemplos-analisados/tela-verde.md
skills/sofia-estrategista/references/fatos-e-fontes.md skills/sofia-estrategista/references/fazer-hook.md
skills/sofia-estrategista/references/formatos/analise.md skills/sofia-estrategista/references/formatos/analogia.md
skills/sofia-estrategista/references/formatos/bastidores.md skills/sofia-estrategista/references/formatos/caixinha-de-perguntas.md
skills/sofia-estrategista/references/formatos/cine.md skills/sofia-estrategista/references/formatos/comparacao.md
skills/sofia-estrategista/references/formatos/conflito-situacional.md skills/sofia-estrategista/references/formatos/conversa-de-bar.md
skills/sofia-estrategista/references/formatos/criativo-preguicoso.md skills/sofia-estrategista/references/formatos/dialogo.md
skills/sofia-estrategista/references/formatos/dinamismo.md skills/sofia-estrategista/references/formatos/experimento-social.md
skills/sofia-estrategista/references/formatos/formato-combinado.md skills/sofia-estrategista/references/formatos/lo-fi.md
skills/sofia-estrategista/references/formatos/narrado.md skills/sofia-estrategista/references/formatos/narrador.md
skills/sofia-estrategista/references/formatos/palestrinha.md skills/sofia-estrategista/references/formatos/README.md
skills/sofia-estrategista/references/formatos/storytelling-visual.md skills/sofia-estrategista/references/formatos/tela-dividida.md
skills/sofia-estrategista/references/formatos/tela-verde.md skills/sofia-estrategista/references/formatos/the-office.md
skills/sofia-estrategista/references/formatos/trivial.md skills/sofia-estrategista/references/formatos/vlog.md
skills/sofia-estrategista/references/furar-bolha.md skills/sofia-estrategista/references/furar-bolha-resumo.md
skills/sofia-estrategista/references/glossario.md skills/sofia-estrategista/references/instrucoes/criadores-e-feed.md
skills/sofia-estrategista/references/instrucoes/critica.md skills/sofia-estrategista/references/instrucoes/estilo.md
skills/sofia-estrategista/references/instrucoes/ler-videos.md skills/sofia-estrategista/references/instrucoes/roteiro.md
skills/sofia-estrategista/references/intencao-de-comando.md skills/sofia-estrategista/references/intencao-de-comando-resumo.md
skills/sofia-estrategista/references/knowledge/arquetipos-nichos-bolhas.md skills/sofia-estrategista/references/knowledge/hooks-que-funcionam.md
skills/sofia-estrategista/references/knowledge/principios-exemplos.md skills/sofia-estrategista/references/linguagem-simples.md
skills/sofia-estrategista/references/modelo-de-ideia.md skills/sofia-estrategista/references/pesquisa-de-bolha.md
skills/sofia-estrategista/references/pesquisa-manual.md skills/sofia-estrategista/references/piso.md skills/sofia-estrategista/references/principios.md
skills/sofia-estrategista/references/principios-resumo.md skills/sofia-estrategista/references/regras-universais.md
skills/sofia-estrategista/references/sem-cara-de-ia.md skills/sofia-estrategista/references/sem-slop-resumo.md
skills/sofia-estrategista/references/storyboard.md skills/sofia-estrategista/references/voz-do-aluno.md
skills/sofia-estrategista/references/zona-de-fixacao.md skills/sofia-estrategista/references/cartas.md
skills/sofia-estrategista/references/conector.md skills/sofia-estrategista/references/caminho-ideias.md
skills/sofia-estrategista/references/caminho-roteiro.md skills/sofia-estrategista/references/caminho-modelar.md
skills/sofia-estrategista/references/caminho-gravar.md skills/sofia-estrategista/references/caminho-perfil-e-clientes.md
skills/sofia-estrategista/references/caminho-feed.md skills/sofia-estrategista/references/passadas.md
skills/sofia-estrategista/references/aprender-com-a-pessoa.md skills/sofia-estrategista/references/comentarios-de-video.md
skills/sofia-vendas/references/caminho-da-venda.md skills/sofia-vendas/references/conduzir-a-conversa.md
skills/sofia-vendas/references/prospeccao.md skills/sofia-editora/references/do-card-ao-corte.md skills/sofia-editora/references/direcao.md
skills/sofia-editora/references/formatos-sofia.md
""".split()

# O que pode ficar em cada pasta references/ das skills da Sofia.
PERMITIDOS = {
    'sofia-estrategista': {'.espelho.json', 'indice.md', 'interruptor.md', 'primeiro-uso.md', 'sem-conector.md'},
    'sofia-editora': {'aprender-edicao.md', 'editores.md', 'estilo.md', 'motion.md', 'estilos-do-site.md', 'estilos-do-site.json',
                      'inserts-da-conta.md'},
    'sofia-vendas': set(),
}

# O que o site serve (origin/main em d7bc980, depois do PR 212, com as habilidades video-* do PR 211, mais o guia
# avatares da 2.10.0, o guia carrosseis da 2.14.0, os guias laboratorio e cadernos com o caminho-estudo-de-perfil, que
# o site ganhou depois, o guia som da 2.19.0 e as peças som/* da 2.20.0). Com SOFIA_WEBAPP, vale o checkout.
SKILLS_DO_CONECTOR = set("""
sofia quadro vendas perfis referencias cerebro avatares carrosseis caminho-ideias caminho-roteiro caminho-modelar equipe-sem-agentes
caminho-edicao venda-cobrar-mais venda-montar-a-oferta venda-conduzir-a-reuniao venda-identificacao-e-urgencia
venda-objecoes-e-sumiu venda-renovar-indicar-e-crescer caminho-gravar caminho-perfil caminho-feed caminho-da-venda
video-pedido video-direcao video-por-codigo video-personagem video-previa-low-poly video-conector-pago
laboratorio cadernos caminho-estudo-de-perfil som
""".split())
GUIAS = {'sofia', 'quadro', 'vendas', 'perfis', 'referencias', 'cerebro', 'avatares', 'carrosseis', 'laboratorio', 'cadernos', 'som'}
PECAS_DO_METODO = set("""
caminhos/aprender-com-a-pessoa caminhos/comentarios caminhos/feed caminhos/gravar caminhos/ideias caminhos/modelar
caminhos/passadas caminhos/perfil caminhos/roteiro checklist/entrega como-escrever-bem diagnostico edicao/direcao
edicao/do-card-ao-corte edicao/formatos-sofia elementos-viciantes/README elementos-viciantes/conflito-e-mudanca
elementos-viciantes/contraste elementos-viciantes/curiosidade-e-aha elementos-viciantes/linguagem-familiar
elementos-viciantes/relevancia-emocional elementos-viciantes/tema-e-moral estruturas-de-roteiro/README
estruturas-de-roteiro/aida estruturas-de-roteiro/analise estruturas-de-roteiro/ele-eu-voce-futuro estruturas-de-roteiro/ihc
estruturas-de-roteiro/jeito-errado-jeito-certo exemplos-analisados/analise exemplos-analisados/storytelling-pessoa
exemplos-analisados/storytelling-visual exemplos-analisados/tela-dividida exemplos-analisados/tela-verde
fatos-e-fontes fazer-hook formatos/README formatos/analise formatos/analogia formatos/bastidores formatos/caixinha-de-perguntas
formatos/cine formatos/comparacao formatos/conflito-situacional formatos/conversa-de-bar formatos/criativo-preguicoso
formatos/dialogo formatos/dinamismo formatos/experimento-social formatos/formato-combinado formatos/lo-fi
formatos/narrado formatos/narrador formatos/palestrinha formatos/storytelling-visual formatos/tela-dividida
formatos/tela-verde formatos/the-office formatos/trivial formatos/vlog furar-bolha furar-bolha-resumo
glossario instrucoes/anuncios instrucoes/criadores-e-feed instrucoes/critica instrucoes/estilo instrucoes/ler-videos instrucoes/roteiro
intencao-de-comando intencao-de-comando-resumo knowledge/arquetipos-nichos-bolhas knowledge/hooks-que-funcionam
knowledge/principios-exemplos linguagem-simples modelo-de-ideia pesquisa-de-bolha pesquisa-manual piso
principios principios-resumo regras-universais sem-slop sem-slop-resumo storyboard vendas/caminho-da-venda
vendas/cobrar-mais vendas/conduzir vendas/conduzir-a-reuniao vendas/identificacao-e-urgencia vendas/montar-a-oferta
vendas/objecoes-e-sumiu vendas/prospeccao vendas/renovar-indicar-e-crescer voz-do-aluno zona-de-fixacao
som/regras som/jeitos som/efeitos som/climas som/voz som/mixagem som/em-alta som/ferramentas som/bibliotecas
""".split())

CARREGUE = re.compile(r'[Cc]arregue `([a-z0-9-]+)` do conector')
COM = re.compile(r'`sofia_metodo` com ((?:`[^`]+`(?:,? e |, | ou )?)+)')
PECA = re.compile(r'peça `([^`]+)` (?:\(`sofia_metodo`|do conector)')
CARTA = re.compile(r'^\s*[-*]?\s*\*\*[A-Z]{1,3}\d+\.\*\*', re.M)
TEXTOS = ('.md', '.yaml', '.yml', '.json', '.py', '.txt', '.html', '.sh', '.mjs', '.js', '.ts', '.tsx')


def textos_do_plugin():
    for arquivo in sorted(ROOT.rglob('*')):
        if arquivo.is_file() and arquivo.suffix in TEXTOS and 'node_modules' not in arquivo.parts:
            yield arquivo


def citacoes():
    """As skills e as peças do conector que o plugin manda carregar, com o arquivo de cada uma."""
    skills, pecas = [], []
    for arquivo in [*ROOT.rglob('*.md'), *ROOT.rglob('*.yaml')]:
        if arquivo == ROOT / 'README.md' or 'node_modules' in arquivo.parts:
            continue  # O README traz o histórico das versões, com nomes de antes.
        texto = arquivo.read_text(encoding='utf-8')
        rel = arquivo.relative_to(ROOT).as_posix()
        skills += [(rel, n) for n in CARREGUE.findall(texto)]
        for grupo in COM.findall(texto):
            pecas += [(rel, n) for n in re.findall(r'`([^`]+)`', grupo)]
        pecas += [(rel, n) for n in PECA.findall(texto)]
        if arquivo.name == 'indice.md':
            for linha in texto.splitlines():
                colunas = [c.strip() for c in linha.strip().strip('|').split('|')]
                if len(colunas) == 3 and linha.startswith('|') and colunas[0] not in ('Quando', '---'):
                    skills += [(rel, n) for n in re.findall(r'`([^`]+)`', colunas[1])]
                    pecas += [(rel, n) for n in re.findall(r'`([^`]+)`', colunas[2])]
        if arquivo.name == 'sofia-no-fluxo.md':
            lista = texto.split('Peça seletivamente', 1)[1].split('\n\n', 2)[1]
            pecas += [(rel, n) for n in re.findall(r'`([^`]+)`', lista)]
    return skills, pecas


def nomes_do_site(raiz):
    """As skills e as peças que o checkout do site serve."""
    conteudo = raiz / 'src/content/sofia'
    pecas = {p.relative_to(conteudo).with_suffix('').as_posix() for p in conteudo.rglob('*.md')}
    caminhos = (raiz / 'src/lib/sofia/caminhos.ts').read_text(encoding='utf-8')
    guias = (raiz / 'src/lib/mcp/guias.ts').read_text(encoding='utf-8')
    skills_do_metodo = set(re.findall(r'^\s+nome: "([a-z0-9-]+)"', caminhos, re.M))
    nomes_de_guia = set(re.findall(r'^\s+nome: "([a-z0-9-]+)"', guias, re.M))
    pecas |= set(re.findall(r'^\s+peca: "([a-z0-9/-]+)"', caminhos, re.M))
    return skills_do_metodo | nomes_de_guia, pecas, nomes_de_guia


def existe(nome, skills, pecas, guias):
    """Se o `sofia_metodo` serve o nome: uma peça, um guia, uma skill, o hook, a lista ou um molde como formatos/<x>."""
    if nome in ('lista', 'hook') or nome in pecas or nome in skills:
        return True
    if nome.startswith('guias/'):
        return nome[len('guias/'):] in guias
    if nome.startswith('hook/'):
        return True
    if '<' in nome:
        prefixo = nome.split('<', 1)[0]
        return bool(prefixo) and any(p.startswith(prefixo) for p in pecas)
    return False


class ArquivosTest(unittest.TestCase):
    def test_lista_dos_removidos(self):
        self.assertEqual(len(REMOVIDOS), 89)
        self.assertEqual(len(set(REMOVIDOS)), 89)

    def test_os_arquivos_do_metodo_nao_voltam(self):
        for rel in REMOVIDOS:
            with self.subTest(arquivo=rel):
                self.assertFalse((ROOT / rel).exists(), 'o método mora no conector: apague o arquivo')

    def test_pastas_references_so_com_o_que_fica(self):
        for skill, permitidos in PERMITIDOS.items():
            pasta = SKILLS / skill / 'references'
            achados = {p.relative_to(pasta).as_posix() for p in pasta.rglob('*') if p.is_file()} if pasta.exists() else set()
            with self.subTest(skill=skill):
                self.assertEqual(achados - permitidos, set())

    def test_espelho_so_com_a_trava(self):
        import json
        espelho = json.loads((SKILLS / 'sofia-estrategista/references/.espelho.json').read_text(encoding='utf-8'))
        self.assertEqual(set(espelho), {'ferramentasQueGravam'})

    def test_nenhuma_copia_de_peca_nem_carta(self):
        for arquivo in textos_do_plugin():
            texto = arquivo.read_text(encoding='utf-8', errors='ignore')
            with self.subTest(arquivo=arquivo.relative_to(ROOT).as_posix()):
                self.assertNotIn('Cópia da peça', texto)
                if arquivo != ROOT / 'README.md':  # o README guarda o histórico das versões
                    self.assertNotIn('cartas.md', texto)
                if arquivo.suffix == '.md':
                    self.assertEqual(CARTA.findall(texto), [])


class CitacoesTest(unittest.TestCase):
    def test_achou_as_citacoes(self):
        skills, pecas = citacoes()
        self.assertGreaterEqual(len({n for _, n in skills}), 15)
        self.assertGreaterEqual(len({n for _, n in pecas}), 25)

    def test_cada_skill_e_peca_citada_existe_no_site(self):
        skills, pecas = citacoes()
        for rel, nome in skills:
            with self.subTest(arquivo=rel, skill=nome):
                self.assertIn(nome, SKILLS_DO_CONECTOR)
        for rel, nome in pecas:
            with self.subTest(arquivo=rel, peca=nome):
                self.assertTrue(existe(nome, SKILLS_DO_CONECTOR, PECAS_DO_METODO, GUIAS), nome)

    @unittest.skipUnless(os.environ.get('SOFIA_WEBAPP'), 'sem SOFIA_WEBAPP')
    def test_cada_skill_e_peca_citada_existe_no_checkout_do_site(self):
        skills_do_site, pecas_do_site, guias = nomes_do_site(Path(os.environ['SOFIA_WEBAPP']))
        self.assertEqual(skills_do_site, SKILLS_DO_CONECTOR, 'o site mudou as skills: atualize a lista')
        self.assertLessEqual(PECAS_DO_METODO, pecas_do_site, 'o site tirou peças: atualize a lista')
        skills, pecas = citacoes()
        for rel, nome in skills:
            with self.subTest(arquivo=rel, skill=nome):
                self.assertIn(nome, skills_do_site)
        for rel, nome in pecas:
            with self.subTest(arquivo=rel, peca=nome):
                self.assertTrue(existe(nome, skills_do_site, pecas_do_site, guias), nome)


# Frases que são contrato entre o plugin e o site (o test_equipe exige cada uma), e não método.
CONTRATOS = (
    'Se o pacote não trouxer a seção "Passos e equipe desta etapa", ou disser que a equipe está desligada, siga o '
    'pacote inteiro na conversa principal, sem agentes e sem passadas.',
)


def normalizar(texto):
    return re.sub(r'\s+', ' ', re.sub(r'[*_`>#|\[\]()-]', ' ', texto)).strip().lower()


@unittest.skipUnless(os.environ.get('SOFIA_WEBAPP'), 'sem SOFIA_WEBAPP')
class SemTextoDoMetodoTest(unittest.TestCase):
    """Nenhuma frase de 60 caracteres ou mais de uma peça do método aparece no plugin."""

    def test_nenhuma_frase_do_metodo_no_plugin(self):
        conteudo = Path(os.environ['SOFIA_WEBAPP'], 'src/content/sofia')
        frases = {}
        for peca in conteudo.rglob('*.md'):
            for linha in peca.read_text(encoding='utf-8').splitlines():
                for parte in re.split(r'(?<=[.!?:;])\s+', linha):
                    n = normalizar(parte)
                    # Uma lista de nomes de ferramenta não é texto do método.
                    if len(n) >= 60 and len(normalizar(re.sub(r'\b[a-z]+_[a-z_]+\b', '', parte)).split()) >= 8:
                        frases.setdefault(n, peca.relative_to(conteudo).as_posix())
        self.assertGreater(len(frases), 500)
        for arquivo in textos_do_plugin():
            texto = arquivo.read_text(encoding='utf-8', errors='ignore')
            if arquivo == SKILLS / 'sofia-estrategista/SKILL.md':
                # O Piso é público de propósito; o test_equipe confere que ele é igual à peça piso do site.
                piso = texto.split('## Piso', 1)[1].split('\n## ', 1)[0]
                texto = texto.replace(piso, '')
            for frase in CONTRATOS:
                texto = texto.replace(frase, '')
            texto = normalizar(texto)
            achados = sorted({f'{origem}: {n[:80]}' for n, origem in frases.items() if n in texto})
            with self.subTest(arquivo=arquivo.relative_to(ROOT).as_posix()):
                self.assertEqual(achados, [])


class PacoteTest(unittest.TestCase):
    """Os arquivos que saíram não entram no .zip nem no .skill de scripts/empacotar.sh."""

    def conferir(self, pacote, raiz):
        if not pacote.exists():
            self.skipTest(f'sem {pacote.name}: rode bash scripts/empacotar.sh')
        with zipfile.ZipFile(pacote) as z:
            nomes = set(z.namelist())
        for rel in REMOVIDOS:
            with self.subTest(pacote=pacote.name, arquivo=rel):
                self.assertNotIn(raiz(rel), nomes)
        self.assertFalse([n for n in nomes if '/references/cartas.md' in n or '/references/formatos/' in n])

    def test_zip_sem_o_metodo(self):
        self.conferir(REPO / 'dist/sofia-estrategista.zip', lambda rel: f'sofia-estrategista/{rel}')

    def test_skill_sem_o_metodo(self):
        prefixo = 'skills/sofia-estrategista/'
        self.conferir(REPO / 'dist/sofia-estrategista.skill',
                      lambda rel: 'sofia-estrategista/' + rel[len(prefixo):] if rel.startswith(prefixo) else rel)


if __name__ == '__main__':
    unittest.main()
