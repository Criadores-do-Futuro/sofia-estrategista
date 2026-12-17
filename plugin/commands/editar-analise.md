---
description: Edita um vídeo do formato `analise` (comentário sobre a peça de outra pessoa) em quatro chamadas com cache — transcrever, cortar, renderizar, medir — refaz só o que o ajuste tocou e fecha com o registro de custos
---

Argumentos: `$ARGUMENTS` = pasta do projeto (`Projetos/NN - Nome/`) com os takes
listados em `edicao/dados.json` (ou os caminhos dos takes, para um projeto novo).

Se o pedido veio colado do site (`estilo de edição "Análise" (analise)`), leia
antes `skills/sofia-editora/references/estilos-do-site.md`: o "Jeito das letras"
vira `dados.estilos.legenda` (`minusculo` ou `explicativo`) e "Como a prova entra"
vira a preferência de modo do cartão, sem perguntar de novo. O que faltar (os takes,
os posts e o momento de cada prova) você pede numa mensagem só.

Leia `referencias/formato-analise.md` (o formato) e `referencias/eficiencia.md`
(as regras de custo) antes. A regra deste comando: **uma etapa é um script do
plugin em uma chamada.** Nada de pipeline na pasta de rascunho.

1. **Transcrever** — uma vez por conteúdo de áudio; rodar de novo é grátis.
   `python3 ${CLAUDE_PLUGIN_ROOT}/skills/beditor/scripts/transcrever.py edicao/oficina/transcricao <take1.mov> <take2.mov> ... --contexto "<nomes próprios que aparecem na fala>"`
2. **Decupar e cortar** — as decisões do diretor vão para `edicao/dados.json`
   no que é dele: `takes` (só `arq`), `momentos` com `take`, `localDeS`,
   `localAteS`, `decisao`, `porque`; `recusas`, `cortesInternos` (também em
   segundos locais), `correcoes`, `estrutura` (só `nome`, `de`, `ate`). O resto é
   conta, e `decupar.py` faz: offsets da linha virtual, palavras em ms, wav
   costurado. `silencio.py` carimba a tabela do corte (cabeça, miolo, cauda,
   folga). `decupar.py --estrutura` preenche as porcentagens dos blocos para
   conferir os portões sem assistir; `decupar.py --em 004:16.3` diz onde um
   segundo do take cai no corte (para comentar o vídeo em minutos do master).
   **O `de`/`ate` do `plano.json` é em segundos da LINHA VIRTUAL** (offset do
   take que o decupar imprimiu + segundo local da palavra), nunca do corte: o
   render converte, e um cartão escrito em segundo do corte cai fora e é pulado.
   `python3 ${CLAUDE_PLUGIN_ROOT}/skills/beditor/scripts/decupar.py <projeto>`
   `python3 ${CLAUDE_PLUGIN_ROOT}/skills/beditor/scripts/silencio.py edicao/dados.json <linha.wav que o decupar imprimiu>`
   `python3 ${CLAUDE_PLUGIN_ROOT}/skills/beditor/scripts/decupar.py <projeto> --estrutura`
3. **Renderizar** — `edicao/plano.json` tem fontes, cartões, marcadores, hook e
   cama (formato na docstring de `render_analise.py`). Com o conector, a cama vem
   da biblioteca de sons do site, com licença aberta (`som_buscar` pelo clima, com o
   jeito do som do vídeo): baixe a faixa e escreva o bloco `musicas` com `arq`, `src`,
   `url`, `titulo` e `autor` dela, e a linha de crédito (CC BY) vai para a descrição.
   A pasta local (`python3 ${CLAUDE_PLUGIN_ROOT}/skills/beditor/scripts/biblioteca.py cama --clima <clima>`
   imprime o bloco `musicas` pronto para colar) tem versões instrumentais de músicas
   famosas com licença desconhecida: só quando a pessoa pedir, nunca em conta de
   cliente, e o aviso de licença de cada faixa vai junto para o `provas.json` — regras
   em `referencias/biblioteca.md`. O render abaixa a cama na fala sozinho. Em
   segundo plano, com `Monitor` filtrando `segmentos|MASTER|Traceback|!!`.
   `python3 ${CLAUDE_PLUGIN_ROOT}/skills/beditor/scripts/render_analise.py <projeto> --revisao`
   A primeira rodada paga tudo (rosto, A-roll, clipes, 100% dos segmentos). As
   seguintes refazem só o que mudou, e `edicao/oficina/manifesto.json` diz o quê.
   A chave do trecho inclui só as funções de desenho que ELE usa: mexer no título
   não refaz os trechos de legenda (medido no 16: 0 de 111 contra 111 de 111).
   Material de terceiro sai da midiateca, nunca de `edicao/acervo/`:
   `python3 ${CLAUDE_PLUGIN_ROOT}/skills/beditor/scripts/midiateca.py buscar "<assunto>"`
   antes de procurar fora, e `midiateca.py baixar <url> --projeto <projeto>` quando
   não houver. No `plano.json` a fonte fica como `"arq": "midia:videos/…"`.
   Terminado o render, o vídeo vai para o painel (`painel/revisao.py`), não para um
   aviso de pasta (veja `/sofia-estrategista:painel`).
   **E o dono é avisado.** O script já notifica a máquina (`avisar.py`, disparado no
   fim do render); a sessão manda o push para o celular com a ferramenta de
   notificação do harness, uma linha, dizendo o que ficou pronto e onde ver:
   «16 pronto para revisar no painel · 6 de 111 trechos refeitos». Só nestes dois
   momentos — pronto para **revisar** e pronto para **publicar** —, nunca a cada passo.
4. **Medir** — cinco números; imagem só se um número reprovar.
   `python3 ${CLAUDE_PLUGIN_ROOT}/skills/beditor/scripts/qa_analise.py <projeto>`
   Com `--comparar edicao/master-aprovado.mp4` depois de um ajuste: prova que o
   resto não mudou. Com `--folha`: a folha de contato em 1 568 px, em `edicao/qa.jpg`.

5. **Custos** — fecha o registro do vídeo: tokens e tempo de sessão por etapa,
   cruzados com os segundos de máquina que os scripts gravaram em
   `edicao/oficina/telemetria.jsonl`; escreve `edicao/oficina/custos.json`.
   `python3 ${CLAUDE_PLUGIN_ROOT}/skills/beditor/scripts/custos.py --projeto <projeto>`
   (`--por-pedido` abre por pedido do dono; `--desde <ISO>` recorta o dia.)

**Ajuste pedido pelo dono** («abaixa a música», «troca o insert de 1:48», «tira esse
cartão»): **uma chamada do `ajustar.py`, em todo ajuste.** Nunca refaça o vídeo
inteiro e nunca escreva script na pasta de rascunho.
`python3 ${CLAUDE_PLUGIN_ROOT}/skills/beditor/scripts/ajustar.py <projeto> listar`
mostra o endereço de cada item do plano (`M03_1` é um insert, `fx1` um efeito sonoro,
`cap1` um capítulo, `musica.cama` uma faixa). O endereço é fixo: pôr um item novo antes
de outro não muda o nome dos que já existem. Depois, o pedido inteiro em uma chamada:

```
ajustar.py <projeto> --set M03_1.ate=14.2 --set ganho=0.02     # muda campos
ajustar.py <projeto> --remover M05_0                           # tira um insert ou efeito
ajustar.py <projeto> --adicionar M03 '{"tipo":"frase","de":9,"ate":10,"linhas":["..."]}'
ajustar.py <projeto> --set M03_1.ate=14.2 --simular            # só conta o custo, não grava
ajustar.py <projeto> --desfazer                                # volta ao vídeo anterior
```

O script confere o pedido antes de compor (endereço, campo, tempo, número), diz o que o
ajuste toca (imagem, som ou só uma nota) e refaz só isso: ajuste de **som** (volume da
música `ganho`, `vozGanho`, `cruzada`, efeito sonoro, troca de faixa) nunca recompõe um
quadro; ajuste de **insert** recompõe só os trechos dele; o master é montado por
concatenação sem recodificar, e a capa e a entrega também (`--entrega N`). No fim ele
mede (os mesmos números do passo 4) e imprime quantos trechos e quadros foram refeitos.
Se o trecho mudou, gera uma folha pequena só dele (`edicao/oficina/ajuste/folha.jpg`,
`--quadros N`, `--sem-folha` para não gerar): é a única imagem a abrir, nunca o vídeo
inteiro. Se o número de quadros refeitos for muito maior do que o ajuste explica,
investigue a chave antes de repetir. Corte (`dados.json`) ainda é com `decupar.py` e
`silencio.py`; depois, passo 3 e passo 4.

**Entrega**: escolhido o quadro limpo da capa (N) e escrito `publicacao.json`,
`python3 ${CLAUDE_PLUGIN_ROOT}/skills/beditor/scripts/render_analise.py <projeto> --entrega N`
gera `edicao/entrega/master-final.mp4` sem recodificar o corpo. Num projeto que já tem
ajustes, use `python3 ${CLAUDE_PLUGIN_ROOT}/skills/beditor/scripts/ajustar.py <projeto> --set <campo>=<valor> --entrega N`
(o `--set` pode repetir o valor que já está no plano; sozinho, `--entrega N` não faz
nada no `ajustar.py`), para o histórico do `--desfazer` acompanhar. Publicar segue `referencias/publicacao.md` — nunca sem
o sim explícito na conversa.
