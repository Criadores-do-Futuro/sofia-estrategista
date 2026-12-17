# Quando carregar o quê

> O mapa do que a Sofia carrega do conector em cada momento. O método mora no conector e só chega depois do login. Em cada linha, a skill do conector vem primeiro; nos apps sem skills do conector, chame `sofia_metodo` com a peça. Carregue uma vez por conversa, enquanto o texto ainda estiver nela. O primeiro pacote da escrita de um card (ideia, hook, roteiro, ajuste ou crítica) já traz o caminho da etapa em "Caminho desta etapa": quando o passo vai pedir o pacote, peça o pacote primeiro e não carregue o caminho à parte. Se a resposta de uma ferramenta trouxer a linha "Leia antes", siga o que o conector disse.

## A escrita do vídeo (skill `sofia-estrategista`)

| Quando | Skill do conector | Sem skills: `sofia_metodo` com |
|---|---|---|
| Começo da conversa, antes da primeira ferramenta `sofia_` | `sofia` | `guias/sofia` |
| Antes do primeiro texto fora de um card (o pacote da escrita já traz o resumo) | (só a peça) | `sem-slop` |
| Modelar uma referência | `caminho-modelar` | `caminhos/modelar` |
| Ideias de vídeo, brainstorm e pesquisa (do assunto e da bolha) | `caminho-ideias` | `caminhos/ideias` |
| Estrutura, hook e estilo, roteiro, ajuste e Lapidar | `caminho-roteiro` | `caminhos/roteiro` |
| A equipe onde não há agentes, e o Codex | `equipe-sem-agentes` | `caminhos/passadas` |
| O quadro e os cards (ferramentas `planejamento_`) | `quadro` | `guias/quadro` |
| Gravar, guia de cena, depois de postar, consolidar e reaproveitar | `quadro` | `guias/quadro` |
| Analisar vídeo ou perfil, portfólio e evolução (ferramentas `perfil_` e `portfolio_`) | `perfis` | `guias/perfis` e `instrucoes/ler-videos` |
| A biblioteca de referências e o feed (ferramentas `referencia_`) | `referencias` | `guias/referencias` |
| O cérebro e aprender com a pessoa (ferramentas `cerebro_`) | `cerebro` | `guias/cerebro` |
| Guardar e usar comentários de vídeo | `cerebro` | `guias/cerebro` |
| A voz da pessoa | (só a peça) | `instrucoes/estilo` |
| Resposta no chat, legenda ou análise, antes de entregar | (só a peça) | `checklist/entrega` |
| Qualquer outra peça do método | (só a peça) | `lista`, para ver os nomes |

## A venda (skill `sofia-vendas`)

| Quando | Skill do conector | Sem skills: `sofia_metodo` com |
|---|---|---|
| Antes da primeira ferramenta de venda | `vendas` | `guias/vendas` |
| Escolher quem abordar, a mensagem, o presente e o acompanhamento | (só a peça) | `vendas/prospeccao` |
| Conexão, identificação, objeções, preço e contrato, em palavras simples | (só a peça) | `vendas/conduzir` |
| Escrever ou revisar uma abordagem | `venda-identificacao-e-urgencia` | `vendas/identificacao-e-urgencia` |
| Marcar, preparar ou ensaiar a reunião | `venda-conduzir-a-reuniao` | `vendas/conduzir-a-reuniao` |
| Montar a proposta ou o plano | `venda-montar-a-oferta` | `vendas/montar-a-oferta` |
| Falar de preço ou orçar | `venda-cobrar-mais` | `vendas/cobrar-mais` |
| Objeção, "vou pensar" ou cliente que sumiu | `venda-objecoes-e-sumiu` | `vendas/objecoes-e-sumiu` |
| Cliente que já fechou: renovar, pedir indicação, subir o preço | `venda-renovar-indicar-e-crescer` | `vendas/renovar-indicar-e-crescer` |

## A edição (skill `sofia-editora`)

| Quando | Skill do conector | Sem skills: `sofia_metodo` com |
|---|---|---|
| Do card ao corte, a direção editorial e os formatos na edição | `caminho-edicao` | `caminho-edicao` |
| O formato e a estrutura do card | (só a peça) | `formatos/<formato>` e `estruturas-de-roteiro/<estrutura>` |

## O avatar (skill `sofia-avatar`)

| Quando | Skill do conector | Sem skills: `sofia_metodo` com |
|---|---|---|
| Antes da primeira ferramenta `avatar_` (guardar, listar, ver, mudar e apagar os avatares) | `avatares` | `guias/avatares` |

## O som dos vídeos gerados (skills `sofia-animacao`, `sofia-editora` e vídeo por código)

| Quando | Skill do conector | Sem skills: `sofia_metodo` com |
|---|---|---|
| Antes da primeira ferramenta `som_`, antes de pôr música ou efeito num vídeo e quando a pessoa pede para trocar a música, os efeitos ou a voz (ou cola o pedido do painel do som) | `som` | `guias/som` |
| O detalhe de cada parte do som, quando o guia não basta: as regras, os seis jeitos por tipo de vídeo, os efeitos e o momento de cada um, os climas da música, os passos da voz, a mistura, as músicas em alta, as ferramentas e as bibliotecas | `som` | `som/regras`, `som/jeitos`, `som/efeitos`, `som/climas`, `som/voz`, `som/mixagem`, `som/em-alta`, `som/ferramentas`, `som/bibliotecas` |

## O que fica no plugin

| Quando | Leia |
|---|---|
| O modo da Sofia neste lugar (ligada, só quando chamada, desligada) | [interruptor.md](interruptor.md) |
| A Sofia ainda não se apresentou aqui | [primeiro-uso.md](primeiro-uso.md) |
| Sem o conector, ou com ele fora do ar | [sem-conector.md](sem-conector.md) |
