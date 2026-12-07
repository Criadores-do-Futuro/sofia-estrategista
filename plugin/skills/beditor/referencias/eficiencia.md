# Eficiência — onde o tempo e os tokens foram, e as regras que saíram disso

Medido na sessão que editou os projetos **14** e **15** (11 a 15 de setembro de
2026), lendo o registro completo da conversa, não a memória dela.

## O que a medição mostrou

| Medida | Valor |
| --- | --- |
| pedidos do dono | 110 |
| turnos do modelo | 3 817 |
| chamadas de ferramenta | 2 023 |
| tokens de contexto **relidos** (cache) | 1,25 bilhão |
| tokens escritos pelo modelo | 3,8 milhões |
| imagens lidas | 154 |
| chamadas `Bash` / minutos esperando por elas | 557 / 107 min |
| execuções do render do 15 / do 14 | 32 / 58 |
| execuções de `Edit` | 529 |

A leitura que importa: **cada turno relê ~330 mil tokens de contexto.** O
custo do trabalho não está no que o modelo escreve (3,8 M) — está nas 3 817
vezes em que ele releu a conversa inteira (1 250 M). Uma chamada de ferramenta
a mais custa mais que qualquer script inteiro. Isso muda a pergunta certa de
«como faço este passo mais rápido?» para **«como faço este passo em UMA
chamada, e nunca mais?»**

### Os cinco desperdícios, por tamanho

1. **Retrabalho no render.** Cada ajuste («abaixa a música 20%», «conserta o
   insert de 1:48») recompunha os 4 591 quadros num processo só, salvava 4 591
   PNGs e recodificava o vídeo inteiro: ~10 min de máquina, mais os turnos de
   vigiar. O render do 15 rodou 32 vezes; o do 14, 58. A entrega final do 14
   recodificou o corpo inteiro duas vezes (18 min) só para pôr a capa na frente.
2. **Pipeline reescrito por projeto.** `render14.py`, `render_full.py`,
   `render15.py`, `plano14.py`, `plano15.py`, `cortar15.py`, `qa14.py`,
   `qa15.py`, `entrega14.py`, `entrega15.py` — dez scripts na pasta de rascunho,
   cada um editado dezenas de vezes (529 `Edit`). O que aprendia num vídeo tinha
   de ser reescrito no seguinte, e cada reescrita trazia os erros de novo (a
   legenda perdida na fresta, o cartão que sumia na fronteira do corte).
3. **Olhar em vez de medir.** 154 imagens lidas — folhas de contato de 600 KB,
   várias com mais de 2 000 px, reduzidas a 1 568 px antes de chegar ao modelo.
   Cada leitura é um turno. Boa parte respondia a perguntas que um número
   responde («o split edit está no lugar?», «a cama está 20 dB abaixo?»).
4. **Transcrição repetida.** A do 15 (3 takes, 8,7 min de áudio) rodou duas
   vezes inteiras, 7 min cada, em FP32 na CPU, quando havia GPU e um motor
   para ela na máquina — porque nada guardava que o áudio não tinha mudado.
5. **Vigiar processo longo por turnos.** 445 s de `while … sleep`, 157 s de
   `until …`, `TaskOutput` de 120 s: turnos inteiros gastos esperando.

## As regras (para quem opera o plugin)

1. **Uma etapa, um script do plugin, uma chamada.** Não se escreve pipeline na
   pasta de rascunho. O formato `analise` tem `transcrever.py` →
   `silencio.py` → `render_analise.py` → `qa_analise.py`. O que faltar entra
   **no plugin**, com docstring do porquê, e é commitado — não some com a sessão.
2. **Ajuste é uma chamada do `ajustar.py`, e o render decide o que refazer.**
   Mudou o ganho da música: `ajustar.py <projeto> --set ganho=0.02`. Ele refaz
   a mistura (3 s) e zero segmentos de imagem. Mudou um insert: refaz os
   segmentos daquele insert. O `manifesto.json` e a última linha do script
   dizem o que foi refeito; se dizem que refez tudo, alguma chave está errada,
   investigue antes de esperar. Nunca um script de ajuste na pasta de rascunho
   e nunca `--limpar` para ajustar: veja "Ajustar sem refazer o vídeo inteiro".
3. **Número antes de imagem.** `qa_analise.py` sem `--folha` primeiro. A folha
   entra quando um número reprova e é preciso ver ONDE, ou para a conferência
   final de um cartão novo. Uma imagem por pergunta, nunca uma por dúvida.
   `--comparar aprovado.mp4` prova que um ajuste pontual não mexeu no resto —
   sem olhar nada.
4. **Imagem que vai ser lida nasce em 1 568 px.** `oficina.folha()` já faz
   isso. Folha maior não chega maior ao modelo; chega borrada e custa o mesmo.
5. **Processo longo roda em segundo plano e avisa quando acaba.** `Bash` com
   `run_in_background`, ou `Monitor` filtrando as linhas que importam
   (`segmentos|MASTER|Traceback|!!`). Nunca `sleep` em turno.
6. **Batch onde as perguntas são vizinhas.** Um `ctx_batch_execute` com seis
   comandos e cinco queries custa um turno; seis `Bash` custam seis. O mesmo
   para `Read`: se três arquivos vão ser lidos, vão na mesma resposta.
7. **Cache tem chave de conteúdo — sempre.** Identidade do arquivo
   (`oficina.identidade`, tamanho + cabeça + cauda), hash da receita, hash do
   código que desenha. Chave por posição ou por nome de slot não é cache: é um
   erro adiado. Foi a regra do clipe do cartão; agora é a do pipeline inteiro.
8. **Paralelo onde não há estado compartilhado.** Segmentos de vídeo,
   extração de A-roll e de clipes, rastreio de rosto por take, imagens
   geradas. O teto (8 processos) é de memória, não de CPU. Transcrição fica
   em fila: dois modelos grandes numa máquina de 16 GB disputam memória.
9. **Antes de criar regra a partir de um defeito, meça o defeito.** (Já
   estava em `formato-analise.md`; vale também para desempenho: «está lento»
   não é diagnóstico. `manifesto.json` e o relógio do log são.)

## O que o pipeline novo faz por conta própria

| Peça | Antes | Agora |
| --- | --- | --- |
| composição | 1 processo, PNG por quadro, recodifica tudo | N processos, pipe direto ao ffmpeg, segmentos de 2 s com chave de conteúdo, master por concatenação sem recodificar |
| ajuste de música | render inteiro (~10 min) | só a mistura (~3 s), em `ajustar.py --set ganho=…` |
| ajuste de um insert | render inteiro | os segmentos daquele insert, por endereço (`ajustar.py --set M03_1.ate=…`) |
| entrega com capa | recodificar o corpo (18 min no 14) | capa vira segmento; concatenação (segundos) |
| A-roll | extraído por posição no corte | por quadro LOCAL do take: mudar o corte não invalida |
| transcrição | sempre do zero, CPU FP32 | cache por conteúdo; MLX na GPU quando existe |
| rosto (Vision) | por take, em fila, a cada render | uma vez por take, em paralelo, cacheado |
| QA | folha de 600 KB e olho | cinco números em texto; folha só a pedido, em 1 568 px; `--comparar` |
| prova do que foi refeito | nenhuma | `oficina/manifesto.json` |

O ganho não é só de relógio. É de **turnos**: um ajuste que antes eram
«editar o script → rodar → vigiar → ler a folha → corrigir → rodar de novo»
vira «editar o JSON → rodar → ler seis linhas».

## Ajustar sem refazer o vídeo inteiro (versão 2.11.0)

O pedido do dono: quando a pessoa pede um ajuste, a Sofia não refaz o vídeo inteiro. Muda só o
item afetado, de um jeito que gaste pouco token e pouco tempo.

**O que já existia, e o que era só texto.** Das nove regras acima, o motor já cumpria as de cache
(7), de paralelo (8) e de master sem recodificar. A regra 2 («ajuste é edição de JSON») era só
texto: a Sofia abria o `plano.json`, achava o item pela posição, editava, rodava o render, rodava o
QA e olhava a folha do vídeo inteiro. Cinco ou mais chamadas por ajuste, e cada uma dependia dela
lembrar o comando. Faltava também endereço fixo para os itens (a posição muda quando entra um
item), ganho da voz e efeito sonoro (só o ganho da música existia), um jeito de desfazer, uma
conta do custo antes de gastar e uma folha só do trecho que mudou.

**O que mudou (tudo em `scripts/ajustar.py`, uma chamada por pedido).**

| Peça | Como funciona |
| --- | --- |
| item com endereço | cada insert, efeito, capítulo e faixa tem um `id` (`M03_1`, `fx1`, `cap1`, `musica.cama`). O id é gravado no `plano.json` na primeira vez e fica; pôr um item antes de outro não renomeia ninguém |
| ajuste por endereço | `--set M03_1.ate=14.2`, `--remover`, `--adicionar`, `--ops`; o script confere endereço, campo, tempo e número antes de compor e diz os endereços parecidos quando há erro de digitação |
| o que o ajuste toca | compara o plano novo com o do último vídeo e diz se mexeu em imagem, em som ou só numa nota (`porque`); só a imagem recompõe quadros |
| som nunca recompõe imagem | `ganho`, `vozGanho`, `cruzada`, troca de faixa e `efeitos` entram só na chave da mistura de áudio |
| só o que mudou | o render é o mesmo de antes (chave de conteúdo por trecho, concatenação `-c copy`); a capa e a entrega também não recodificam o corpo |
| medir em vez de olhar | `manifesto.json` ganhou `quadrosRecompostos` e `trechos` (de, até, em segundos); a última linha do script diz «refeito: X de Y trechos · N de M quadros»; a folha é só do trecho que mudou (`oficina/ajuste/folha.jpg`) |
| conta antes, volta depois | `--simular` diz quantos quadros vai compor, sem gravar nada (nem com `--desfazer`); `--desfazer` volta ao plano anterior e o vídeo anterior sai da cache, sem compor, já depois do primeiro ajuste |
| confere tudo antes de gravar | endereço, campo, número, tempo e se cada arquivo citado (`arq` de fonte, faixa e efeito) existe; o `plano.json` só muda para renderizar e volta byte a byte se o render falhar; o histórico só avança com o vídeo pronto |
| todo campo na chave certa | cada campo que o render lê entra na chave do trecho (imagem) ou na da mistura (áudio); `test_cada_campo_do_plano_toca_a_chave_certa` percorre `CAMPOS` e falha se um campo novo ficar sem chave |

Tudo isso vale para o formato `analise`. No CapCut e no DaVinci a regra é a mesma (mudar só o
clipe, o texto ou a faixa afetada e reler só ele), mas sem cache de trecho: lá a montagem fica na
timeline do editor.

### Prova com números

Projeto sintético (`tests/projeto_demo.py`, sem mídia de terceiros): um take de 12 s a 1080×1920
feito pelo `lavfi` do ffmpeg, três momentos, cinco cartões, um capítulo, música de fundo e um
efeito sonoro. Medição repetível: `python3 tests/prova_ajuste.py <pasta> [--segundos N]`.
Os quadros e os trechos são contas exatas (os três ensaios deram o mesmo número); o tempo é a
mediana de três ensaios, numa máquina com carga de outras sessões (a carga variou de 15 a 100),
então vale como ordem de grandeza.

| Ajuste pedido (vídeo de 12 s, 360 quadros) | Quadros recompostos | Trechos refeitos | Tempo |
| --- | --- | --- | --- |
| primeira rodada (tudo é novo) | 360 (100%) | 13 de 13 | 39,0 s |
| um insert: cartão do modo 3 para o 2 | 45 (12%) | 1 de 14 | 16,4 s |
| um insert: o cartão entra 0,3 s depois | 62 (17%) | 3 de 17 | 18,1 s |
| insert novo, antes de outro (M03) | 36 (10%) | 3 de 20 | 8,7 s |
| volume da música (`ganho` 0,034 para 0,02) | 0 | 0 | 2,6 s |
| volume do efeito sonoro | 0 | 0 | 2,3 s |
| desfazer o ajuste anterior | 0 | 0 | 1,8 s |
| entrega com capa (capa vira um trecho a mais) | 24 (a capa) | 1 de 21 | 3,8 s |
| controle: refazer tudo (`--limpar`) | 360 (100%) | 13 de 13 | 27,9 s |

O mesmo projeto com 36 s (1 080 quadros, um ensaio): primeira rodada 1 080 quadros e 66,3 s; refazer
tudo, 1 080 quadros e 43,6 s; um insert, 45 quadros e 21,2 s; volume, 0 quadros e 8,0 s; efeito
sonoro, 0 quadros e 5,1 s; desfazer, 0 quadros e 3,7 s. O ajuste de insert continua em torno de
20 s, e o vídeo inteiro passou de 28 s para 44 s (a primeira rodada, de 39 s para 66 s): o ganho
cresce com o tamanho do vídeo, porque o ajuste custa o trecho e o vídeo inteiro custa tudo. O corpo do vídeo não foi
recodificado em nenhum ajuste (o vídeo do master sai com o mesmo hash depois de um ajuste de som e
depois de um desfazer; `tests/test_ajustar.py`).

**Um achado que o número obriga a dizer.** O motor de antes, medido do mesmo jeito
(`prova_ajuste.py --antes <scripts antigos>`), já recompunha os mesmos 45 quadros num insert (14,0 s)
e 0 no volume da música (3,9 s). Ou seja: a economia de quadros e de relógio já estava no motor. O
que esta versão acrescenta é o que o motor não fazia: endereço fixo, o ajuste em uma chamada, o
som que antes não tinha ganho próprio (voz e efeito), a conta antes (`--simular`), o desfazer de
graça, a medição de quadros recompostos, a folha só do trecho (87 KB e 1 568×714 px, contra 217 KB
e 1 568×1 098 px da folha do vídeo inteiro de 12 s; num vídeo de minutos a folha inteira cresce, a do
trecho não) e a extração do A-roll, que refazia a última linha do corte em toda rodada (1,3 s a mais
por ajuste). Cada ajuste passou de «ler o plano, editar, rodar o render, rodar o QA, abrir a folha
inteira» (5 chamadas ou mais) para uma.

**Copiar ou mover o projeto não invalida a cache.** A chave de cada trecho não leva mais o caminho
absoluto dos quadros: cada arquivo entra pelo caminho relativo à pasta do projeto mais o conteúdo
(tamanho e cabeça e cauda de 8 MB, que num JPEG de quadro é o arquivo inteiro). Numa cópia do projeto
para outra pasta, o render refaz 0 quadros e um ajuste de volume também (teste
`test_projeto_copiado_para_outra_pasta_nao_recompoe_nada`). Custo único: a primeira rodada depois de
atualizar recompõe os projetos antigos, porque a chave mudou de formato.

**Próximos passos (registrados, não feitos).** (1) Legenda, cena e zoom ainda não têm endereço próprio
no `ajustar.py`: a legenda só pela grafia (`grafia.PALAVRA`) e o zoom vem do `cartao.py`. (2) A chave do
trecho lê e faz o hash de cada JPEG de quadro a cada chamada: no vídeo de 12 s são 361 arquivos, 50 MB e
0,3 s; o custo cresce com o vídeo (um vídeo de 4 600 quadros fica em torno de 4 s e 0,6 GB lidos por
ajuste, mesmo no de volume), longe dos minutos de refazer tudo, mas é custo por vídeo, não por ajuste.
Guardar a assinatura em disco por (caminho, tamanho, data) zera isso.

## Como se mede, hoje

A tabela do topo foi feita uma vez, à mão. Agora a medida é contínua e
determinística (mesma entrada → mesma tabela), em duas camadas:

**Camada 1 — tempo de máquina, gravado pelos próprios scripts.**
`oficina.Cronometro` embrulha o trabalho principal de `transcrever.py`,
`silencio.py`, `render_analise.py`, `qa_analise.py` e `biblioteca.py catalogar`
e faz append de uma linha JSON em `edicao/oficina/telemetria.jsonl` (para
`catalogar`, que não tem projeto, em `~/.beditor/`): etapa, script, início, fim,
segundos, `rc` (1 se estourou — e a exceção segue), args e o que a etapa
produziu (palavras, emendas, segmentos refeitos/da cache). Append, nunca
sobrescrita: o histórico do projeto é o dado; o manifesto é só a última rodada.

**Camada 2 — tokens e tempo de sessão, lidos do registro do Claude Code.**
`custos.py` lê `~/.claude/projects/<cwd>/<sessão>.jsonl` (e os subagentes em
`<sessão>/subagents/`), conta o `usage` **uma vez por `requestId`** (o registro
tem uma linha por bloco da resposta) e atribui cada turno a uma etapa pelo seu
primeiro `tool_use`. Tempo de parede por etapa = soma dos intervalos entre
eventos consecutivos da etapa, com teto de 120 s por intervalo (acima disso é
espera do dono, não custo da etapa).

```
python3 ${CLAUDE_PLUGIN_ROOT}/skills/beditor/scripts/custos.py --sessao atual --por-pedido --desde 2026-09-15T00:00
python3 ${CLAUDE_PLUGIN_ROOT}/skills/beditor/scripts/custos.py --projeto <projeto>      # + edicao/oficina/custos.json e a tabela máquina × sessão
```

Atribuição (a ordem é a precedência; a tabela completa está no topo de `custos.py`):

| etapa | casa com |
| --- | --- |
| transcrever · cortar · renderizar · medir | `transcrever.py` · `silencio.py`/`escutar.py`/`dados.json` · `render_analise.py` · `qa_analise.py` |
| provas | `plano.json`, `cartao.py`, `varrer.py`, `lupa.py`, `yt-dlp`, acervo |
| biblioteca · setup · publicar | `biblioteca.py` · `setup.py`/manual · `publicacao.py`/zernio/metricool |
| git · olhar · delegar · artifact | `git ` · `Read` de imagem · `Agent` · `Artifact` |
| editar · investigar · outros | `Edit`/`Write` · `ctx_*`/`Grep`/`Glob`/`Read`/`Bash` que não casou acima · qualquer outra ferramenta |
| conversa | turno sem ferramenta |

O que a primeira leitura real (15/09, projeto 16) já mostrou: das 14 etapas,
**investigar** (23%), **provas** (22%), **editar** (11%) e **olhar** (11%)
levaram 69% dos tokens; as quatro etapas do pipeline (`transcrever`, `cortar`,
`renderizar`, `medir`) juntas, 15%. O custo está em volta do pipeline, não dentro.

## Auditoria de 15/09 — o que já está otimizado e o que não estava

Varredura de todos os scripts atrás de trabalho repetido, paralelismo, cache e
lote. O resultado curto: **a máquina está bem; o gasto é de conversa.**

| Frente | Situação |
| --- | --- |
| paralelismo | `oficina.paralelo` é a única porta: processos para compor segmentos (8 nesta máquina: 10 núcleos − 2, teto de memória), threads para o que é I/O (extrair quadros, transcrever takes, catalogar biblioteca). Erro de um item não derruba o lote. |
| cache | por conteúdo em sete camadas — transcrição, rosto, A-roll, clipe, matte, segmento, áudio — e a do segmento é por **função de desenho usada** (`oficina.assinatura`). |
| trabalho repetido | o A-roll extrai só a janela usada da take (com a folga do split edit) e nomeia por quadro **local**: mudar o corte não invalida nada. O master é concatenação `-c copy` — o corpo nunca recodifica, nem na entrega com capa. |
| lote | `ctx_batch_execute` para investigar; `--comparar` no QA em vez de reler o vídeo; `midiateca.py buscar` antes de sair baixando. |
| scripts em vez de conversa | as quatro etapas são um script cada, com saída de seis linhas. |

Três pontos que **não** estavam resolvidos, e o que se fez:

1. **Ninguém avisava quando terminava.** Um render de 8 min terminava no
   silêncio; ou o dono vigiava o terminal, ou descobria meia hora depois.
   Agora `avisar.py` notifica a máquina no fim do render, e a sessão empurra
   para o celular (regra em `/sofia-estrategista:editar-analise` e `/sofia-estrategista:painel`).
2. **A cache não prestava contas.** Ela funcionava, mas a prova era o relógio.
   Agora cada rodada imprime qual função de desenho mudou e quantos trechos
   isso custou, e grava em `oficina/assinaturas.json`.
3. **O gasto real é de leitura, não de CPU.** 212 M de tokens lidos contra
   35 min de máquina no último vídeo. Dá para cortar onde mais dói:
   - **provas (22%)** — uma folha de contato de 1 568 px responde o que dez
     frames soltos respondem; imagem só quando um número reprova;
   - **investigar (23%)** — **pergunta que pode ser agrupada, agrupa**:
     `ctx_batch_execute(commands, queries)` e `ctx_search(queries: [...])`
     aceitam listas, e uma chamada com cinco perguntas custa uma ida e volta,
     não cinco. Nunca `cat`/`grep` para ler com os próprios olhos.
   - **olhar (11%) fica como está.** Decisão do dono em 15/09: assistir ao
     vídeo é o trabalho, não o desperdício. Não economize aqui.
