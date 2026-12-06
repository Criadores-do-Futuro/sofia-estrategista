# A receita do avatar

A receita é o JSON que o desenhista (`desenhista/avatar.js`) lê. Ela guarda só os traços e as cores: a mesma
receita desenha o avatar em qualquer estilo, pose ou fala. Vai para o site junto com o avatar (até 12 000
caracteres; uma receita normal tem uns 600). Campo que falta usa o padrão; valor fora da lista também. O exemplo
abaixo está em `exemplo/receita.json`, para testar o desenhista antes de ter a receita da pessoa.

```json
{
  "rosto": { "formato": "oval", "largura": 1, "queixo": 0.5 },
  "pele": { "tom": "#c98d6b" },
  "cabelo": { "estilo": "curto", "cor": "#2a1d17", "risca": "esquerda", "volume": 1, "comprimento": "medio" },
  "olhos": { "formato": "amendoa", "cor": "#4b2f1f", "tamanho": 1, "distancia": 1, "cilios": false },
  "sobrancelhas": { "espessura": 1, "arco": 0.5 },
  "nariz": { "formato": "reto", "tamanho": 1 },
  "boca": { "largura": 1, "espessura": 1 },
  "orelhas": { "tamanho": 1 },
  "barba": { "estilo": "curta" },
  "oculos": { "estilo": "nenhum" },
  "brincos": "nenhum",
  "sardas": false,
  "roupa": { "estilo": "camiseta", "cor": "#2f5d8a", "detalhe": "#f2efe8" },
  "fundo": "#f0d9b5",
  "expressao": "sorriso",
  "semente": 7
}
```

## Os campos

| Campo | Valores | Como ler na foto |
| --- | --- | --- |
| `rosto.formato` | `oval`, `redondo`, `quadrado`, `coracao`, `longo` | a foto de frente, com o cabelo para trás: largura da testa, das bochechas e do maxilar |
| `rosto.largura` | 0,85 a 1,15 | rosto estreito 0,9; largo 1,1 |
| `rosto.queixo` | 0 (fino) a 1 (largo) | o queixo na foto de frente |
| `pele.tom` | cor `#rrggbb` | a bochecha na luz da janela, sem a parte brilhante nem a sombra. `pele.sombra` e `pele.bochecha` são opcionais |
| `cabelo.estilo` | `careca`, `raspado`, `curto`, `franja`, `medio`, `longo`, `cacheado`, `crespo`, `coque`, `rabo`, `trancas` | `medio` vai até o queixo ou o pescoço; `longo`, abaixo dos ombros; `franja` é corte reto na testa; `crespo` é o volume redondo (black power); `cacheado` usa `comprimento` |
| `cabelo.cor` | cor | o meio do cabelo, nem o brilho nem a raiz. `cabelo.mechas` (cor) para luzes ou mechas |
| `cabelo.risca` | `esquerda`, `direita`, `meio`, `nenhuma` | o lado como aparece na foto (lado de quem olha) |
| `cabelo.volume` | 0,6 a 1,6 | rente 0,8; armado 1,3 |
| `cabelo.comprimento` | `curto`, `medio`, `longo` | só para `cacheado` |
| `olhos.formato` | `amendoa`, `redondo`, `puxado`, `caido` | o canto de fora: subindo (`puxado`), descendo (`caido`) |
| `olhos.cor` | cor | a íris |
| `olhos.tamanho`, `olhos.distancia` | 0,8 a 1,25 e 0,85 a 1,15 | só quando chama atenção |
| `olhos.cilios` | `true` ou `false` | cílio marcado (ou maquiagem) |
| `sobrancelhas.espessura`, `.arco` | 0,5 a 1,8 e 0 a 1 | grossa 1,4; reta 0,2; arqueada 0,8. `sobrancelhas.cor` se for diferente do cabelo |
| `nariz.formato` | `reto`, `arredondado`, `largo`, `fino` | a foto de frente e a de perfil |
| `boca.largura`, `.espessura` | 0,8 a 1,25 e 0,6 a 1,5 | lábios cheios 1,3. `boca.labios` (cor) para batom |
| `barba.estilo` | `nenhuma`, `rala`, `curta`, `cheia`, `cavanhaque`, `bigode` | `rala` é a barba por fazer. `barba.cor` se for diferente do cabelo (barba grisalha) |
| `oculos.estilo` | `nenhum`, `redondo`, `quadrado`, `gatinho` | só se a pessoa usa nos vídeos. `oculos.cor` |
| `brincos` | `nenhum`, `ponto`, `argola` | |
| `sardas` | `true` ou `false` | |
| `pinta` | `{ "x": -0,6 a 0,6, "y": -0,5 a 0,9 }` | pinta marcante no rosto: x para o lado (positivo é a direita de quem olha), y para baixo a partir do meio do rosto |
| `roupa.estilo` | `camiseta`, `gola-v`, `camisa`, `blazer`, `moletom`, `regata`, `gola-alta` | a roupa dos vídeos, não a da foto, se a pessoa disser |
| `roupa.cor`, `roupa.detalhe` | cores | `detalhe` é a camisa por baixo do blazer e o cordão do moletom |
| `fundo` | cor | escolha uma que contraste com a roupa e o cabelo (cor da marca da pessoa, se houver) |
| `expressao` | `neutro`, `sorriso`, `sorriso-aberto`, `serio` | a do avatar parado |
| `semente` | número inteiro | muda o tremor do traço e os detalhes do fundo; mantenha a mesma para o avatar sair igual |

## Cores

Tire a cor olhando a foto, não pela palavra: "castanho" pode ser `#3b2a20` ou `#7a4a2a`. Para a pele, prefira a
foto de frente com luz de janela. Na dúvida entre dois tons, desenhe os dois (mude só `pele.tom` e rode o
`desenhar.mjs` com `--estilos flat`) e pergunte.

## O que a receita não faz

Ela não guarda a foto, nem medidas do rosto, nem nada que identifique a pessoa fora do desenho: só os traços que
um ilustrador anotaria. Pose de três quartos e corpo inteiro não existem: o desenhista faz o busto de frente,
com giro leve da cabeça.
