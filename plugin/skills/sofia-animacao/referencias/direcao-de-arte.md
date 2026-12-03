# Direção de arte

O alvo é um quadro que pareça pintado à mão para um longa de animação, não um gráfico de computador. Cada
regra abaixo existe porque, sem ela, o quadro volta a parecer vetor chapado.

## Traço

- **Tinta marrom quase preta** (`#2b1d24` ou parecida), nunca preto puro. Nos olhos e na boca, a mesma tinta.
- **Peso que varia.** O `contorno` do `cel` engrossa do lado de costas para a luz e afina do lado da luz.
  As linhas abertas (`pincelada`) nascem finas, enchem e morrem finas. Linha de peso constante denuncia o
  computador.
- **Hierarquia de peso:** contorno de fora do personagem mais grosso (2,2 a 2,6 na escala dele), linhas
  internas (dobra, costura, mecha) finas e transparentes com `vinco` (1 a 1,4, alfa 0,5 a 0,8).
- **Cenário longe sem contorno**: só pintura. Objeto perto da câmera (capô, para-brisa) com contorno.

## Cel: cor chapada com sombra desenhada

Cada material tem três tons: **base**, **sombra** (mais escura e mais fria) e **brilho** (a cor da luz).

- `sombra` + `d`: a sombra própria nasce do lado contrário à luz. `d` é a espessura (5 a 12 na escala do
  personagem; maior em formas grandes como tronco e capô).
- `brilho` + `b`: a borda de luz do lado da luz, fina (2 a 4), na cor da luz da cena. É ela que "acende" o
  cabelo e os ombros num contraluz.
- `manchas`: sombras desenhadas que o deslocamento não dá (o cabelo fazendo sombra na testa, a sombra do
  queixo no pescoço, o reflexo do céu no capô).
- **Área grande lisa precisa de desenho**: vinco, faixa de reflexo, mudança de tom. Um capô ou uma parede de uma
  cor só vira um buraco no quadro.

## Luz

- **Uma luz só no filme inteiro**, decidida na folha do filme. `estilo({ luz: [x, y] })` aponta PARA a luz.
  Todos os planos usam a mesma: a sombra que troca de lado entre um plano e outro quebra o filme.
- **Contraluz** (sol atrás dos personagens) dá o visual mais rico: borda quente no cabelo e nos ombros,
  rosto em meia-sombra suave.
- A cor da luz tinge tudo: no pôr do sol, brilhos `#ffd296`, névoa `#f3b58e`, sombras puxadas para o roxo.

## Paleta

- Escolha a paleta pela hora do dia: manhã (azuis claros e amarelos), meio-dia (saturada, sombra azul),
  fim de tarde (laranja, rosa e roxo), noite (azul-petróleo com luzes quentes).
- Personagens com cor de destaque própria e diferente entre si (no exemplo: blusa coral, camisa clara, carro
  verde-água contra o céu laranja). Complementar ao fundo é o que separa a figura do cenário.
- Sem cor pura de tela (`#ff0000`, `#00ff00`): toda cor passa um pouco pela cor da luz.

## Fundos pintados

- **Céu**: `ceu` com 5 a 7 paradas de cor e toques horizontais. Estratos finos (`estrato`) acesos por baixo no
  fim de tarde; nuvens de tempo bom (`nuvem`) com topo aceso pela luz e base reta.
- **Profundidade pelo ar**: quanto mais longe, mais clara e mais parecida com a cor do céu perto do horizonte.
  `nevoa` na linha do horizonte e cidade distante quase da cor do céu.
- **Água e chão** com `regiao` e toques compridos na horizontal; a trilha do sol na água com toques curtos.
- Tudo isso vai numa `placa` (desenhada uma vez por plano). No quadro, só o que se move.

## Rostos

- Cabeça com unidade 100 (topo do crânio ao queixo). Olhos grandes, a meia altura da cabeça ou pouco abaixo.
- **Olho vivo tem brilho**: íris escura, pupila, um ponto de luz grande do lado da luz e a sombra da pálpebra
  em cima. Olho sem brilho parece morto.
- Expressões por forma: olho feliz é um arco para cima; olho fechado é um arco para baixo; boca de sorriso é
  uma curva; risada é uma forma aberta com língua.
- Rosto girando (três quartos): desloque os traços para o lado do giro e empurre o queixo; a orelha do lado
  que se afasta some.
- Rubor: elipse rosada transparente embaixo dos olhos, nunca círculo forte.

## Formato vertical (1080x1920)

- Empilhe: céu e cenário em cima, personagem no meio, primeiro plano embaixo.
- Rosto e ação no terço de cima e no centro. Fuja das faixas que a interface cobre: uns 250 px no topo e uns
  400 px na base (legenda, botões e nome do perfil).
- Close de rosto funciona melhor no vertical do que plano aberto: use o aberto só para situar, e curto.
