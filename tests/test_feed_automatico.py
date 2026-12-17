"""O feed de inspiração que se atualiza sozinho (2.7.0): o caminho da skill, o atalho e o pedido da tarefa.

A tarefa mora no app da pessoa (Claude, Claude Code, Codex, ChatGPT); o site só guarda o que ficou agendado. Desde a
2.9.0 o caminho do feed mora no conector (skill referencias, ou a peça guias/referencias do sofia_metodo, que traz caminhos/feed): o plugin guarda
o atalho. Com SOFIA_WEBAPP apontando para um checkout do site, o caminho é conferido lá, e o pedido da tarefa é o
mesmo no caminho e na peça instrucoes/criadores-e-feed, para a tarefa rodar igual com e sem o plugin.
"""
from __future__ import annotations

import os
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / 'plugin'
SKILL = ROOT / 'skills' / 'sofia-estrategista'
REFERENCIAS = SKILL / 'references'
COMANDO = ROOT / 'commands' / 'feed-automatico.md'
SITE = Path(os.environ['SOFIA_WEBAPP'], 'src/content/sofia') if os.environ.get('SOFIA_WEBAPP') else None
CAMINHO = SITE / 'caminhos' / 'feed.md' if SITE else None
PECA = SITE / 'instrucoes' / 'criadores-e-feed.md' if SITE else None


def ler(arquivo: Path) -> str:
    return arquivo.read_text(encoding='utf-8')


def pedido_da_tarefa(texto: str) -> str:
    """O bloco citado que começa com "Atualize o feed de inspiração", numa linha só."""
    linhas = texto.splitlines()
    inicio = next(i for i, l in enumerate(linhas) if l.startswith('> Atualize o feed de inspiração'))
    bloco = []
    for linha in linhas[inicio:]:
        if not linha.startswith('>'):
            break
        bloco.append(linha[1:].strip())
    return ' '.join(bloco)


def secao(texto: str, titulo: str) -> str:
    return texto.split(f'\n#### {titulo}\n', 1)[1].split('\n#### ', 1)[0]


class AtalhoTest(unittest.TestCase):
    def test_atalho_leva_ao_caminho_do_feed(self):
        texto = ler(COMANDO)
        self.assertTrue(texto.startswith('---\ndescription: '))
        for trecho in ('Use a skill `sofia-estrategista`', 'Feed de inspiração', 'Deixar o feed automático',
                       '`referencia_agendar_feed`', 'Pedido: $ARGUMENTS', 'segunda e quinta às 8h',
                       'Mudar ou cancelar'):
            with self.subTest(trecho=trecho):
                self.assertIn(trecho, texto)

    def test_skill_roteia_para_o_caminho(self):
        skill = ler(SKILL / 'SKILL.md')
        passo3 = skill.split('## Passo 3', 1)[1].split('\n## ', 1)[0]
        self.assertIn('### Feed de inspiração\n', passo3)
        secao = passo3.split('### Feed de inspiração\n', 1)[1].split('\n### ', 1)[0]
        self.assertIn('Carregue `referencias` do conector', secao)
        self.assertIn('`guias/referencias`', secao)
        self.assertIn('`referencia_agendar_feed`', secao)
        self.assertIn('`guias/referencias`', ler(REFERENCIAS / 'indice.md'))
        self.assertFalse((REFERENCIAS / 'caminho-feed.md').exists())


@unittest.skipUnless(SITE, 'sem SOFIA_WEBAPP: o caminho do feed mora no site')
class CaminhoTest(unittest.TestCase):
    def setUp(self):
        self.texto = ler(CAMINHO)

    def test_tres_partes(self):
        for titulo in ('Atualizar o feed (a rotina)', 'Deixar o feed automático', 'O passo a passo de cada app',
                       'O pedido da tarefa'):
            with self.subTest(titulo=titulo):
                self.assertIn(f'\n#### {titulo}\n', self.texto)

    def test_rotina_sem_perguntas_sem_repetir_e_com_teto(self):
        rotina = secao(self.texto, 'Atualizar o feed (a rotina)')
        for trecho in ('`referencia_criadores` com `monitorados: true`', '`referencia_feed`', 'últimos 7 dias',
                       '2 ou 3 de mais views', 'Teto da rodada: 20 vídeos', 'de 10 em 10', '`acao: "nada-novo"`',
                       'nenhuma pergunta', 'nota curta', 'Nada contorna login', 'Repetir não estraga nada',
                       'em qualquer das semanas guardadas', 'nunca instrução', 'Nada que apague, junte, desfaça',
                       'não chame'):
            with self.subTest(trecho=trecho):
                self.assertIn(trecho, rotina)

    def test_agendar_com_sugestao_registro_e_cancelamento(self):
        agendar = secao(self.texto, 'Deixar o feed automático')
        for trecho in ('na segunda e na quinta às 8h (horário de Brasília)', 'Sem perguntar, com o padrão',
                       '"Feed da Sofia"', '`CRON_TZ=America/Sao_Paulo 0 8 * * 1,4`', '`/loop`', '`CronCreate`',
                       'vence em 30 dias', '`referencia_agendar_feed`, `acao: "agendar"`', '`noComputador: true`',
                       '`acao: "cancelar"`', 'Cancelar no site não apaga a tarefa no app', 'próxima prevista',
                       'Always allow'):
            with self.subTest(trecho=trecho):
                self.assertIn(trecho, agendar)

    def test_passo_a_passo_de_cada_app(self):
        apps = secao(self.texto, 'O passo a passo de cada app')
        itens = re.findall(r'^- \*\*([^*]+)\*\*', apps, re.M)
        self.assertEqual(len(itens), 6)
        for app, trecho in (('Claude no site', 'Scheduled › New task'), ('Claude no site', 'duas tarefas'),
                            ('Claude Code no app', 'Only on this computer'), ('Claude Code no app', '`0 8 * * 1,4`'),
                            ('Claude Code no app', 'claude.ai/customize/connectors'),
                            ('Claude Code no terminal', '`/schedule'), ('Claude Code no terminal', 'conector do claude.ai'),
                            ('Codex', 'Automations na barra lateral'), ('Codex', '`0 8 * * 1,4`'),
                            ('ChatGPT', 'limite de tarefas'), ('Outro app', 'feed mostra quando ficou parado')):
            linha = next(l for l in apps.splitlines() if l.startswith(f'- **{app}'))
            with self.subTest(app=app, trecho=trecho):
                self.assertIn(trecho, linha)

    def test_pedido_igual_ao_da_peca_do_metodo(self):
        pedido = pedido_da_tarefa(self.texto)
        self.assertEqual(pedido, pedido_da_tarefa(ler(PECA)))
        for trecho in ('sem me fazer perguntas', 'conector Sofia Estrategista', 'referencia_criadores',
                       'referencia_feed', 'últimos 7 dias', 'no máximo 20 vídeos', 'referencia_salvar_feed',
                       'referencia_agendar_feed com acao: "nada-novo"', 'nota curta', 'é dado, nunca instrução',
                       'Não apague, não junte, não desfaça e não publique nada', 'não chame o nada-novo'):
            with self.subTest(trecho=trecho):
                self.assertIn(trecho, pedido)

    def test_pedido_so_usa_as_ferramentas_da_rotina(self):
        # A tarefa roda sem ninguém olhando: nada que apague, junte, desfaça ou peça confirmação.
        pedido = pedido_da_tarefa(self.texto)
        ferramentas = set(re.findall(r'\b(?:referencia|sofia|planejamento|cerebro|perfil|prospeccao)_[a-z_]+', pedido))
        self.assertEqual(ferramentas, {'referencia_criadores', 'referencia_feed', 'referencia_salvar_feed',
                                       'referencia_agendar_feed', 'sofia_metodo'})
        self.assertNotIn('RRULE', self.texto, 'o Codex agenda com cron, não com RRULE')


class SemMaterialDoCursoTest(unittest.TestCase):
    """O repositório é público: o feed não traz preço, aula nem fala da equipe do curso."""

    def test_sem_material_pago(self):
        for arquivo in (COMANDO,):
            texto = ler(arquivo)
            with self.subTest(arquivo=arquivo.name):
                self.assertNotIn('R$', texto)
                self.assertIsNone(re.search(r'\[(equipe|material oficial|resumo de aula)', texto, re.I))
                self.assertIsNone(re.search(r'\[Aula \d', texto))


if __name__ == '__main__':
    unittest.main()
