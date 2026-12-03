# O motor (`motor/motor.js`)

O `index.html` do projeto carrega o `motor.js` e depois o `animation.js`. O filme pega as peças com
`const { ... } = Motor;`. O exemplo `exemplo/ponte-ao-entardecer/animation.js` usa quase todas.

## A regra de ouro

Um quadro depende só de `t`. Nada de `Math.random()`, `Date.now()`, estado guardado entre quadros ou animação do
navegador. O que parece "à mão" usa semente: `sorteio(7)` dá sempre a mesma sequência, `ruido(x, semente)` e
`hashInt(i, semente)` dão sempre o mesmo valor. O render pode pedir os quadros em qualquer ordem.

## Como um filme se organiza

```js
const CUE = { corte1: 3.2, aceno: 3.6, toque: 5.8 };          // os tempos da história num lugar só
estilo({ tinta: '#2b1d24', luz: [-0.55, -0.83] });             // tinta do contorno e direção PARA a luz
plano('abertura', 0, CUE.corte1,
  () => ({ fundo: placa(x0, y0, w, h, 1.3, g => { /* céu, nuvens, cenário: desenhado uma vez */ }) }),
  (g, t, tLocal, S) => { g.save(); camera(g, cx, cy, zoom); colar(g, S.fundo); /* personagens */ g.restore(); },
  { entrada: { tipo: 'fusao', dur: 0.4 } });                   // opcional: fusão ou passagem pelo preto
filme({ largura: 1080, altura: 1920, duracao: 12, abre: 0.6, fecha: 1.0, papel: 0.15, vinheta: 0.3 });
```

`filme()` liga o `window.drawMotion` que o motion chama. Ele escolhe o plano do instante, faz a transição de
entrada, aplica o grão do papel (parado), a queda de luz nas bordas e o fade de abertura e fechamento.
Um aviso no console aparece se os planos não cobrem a duração.

## As peças

| Grupo | Peças | Para quê |
| --- | --- | --- |
| tempo | `chave(t, [[t, v, acel?], ...])`, `acel.{linear,entra2,entra3,sai2,sai3,suave,suave3,volta}`, `emDois(t)`, `piscar(t, [instantes])`, `faixa(t, a, b)`, `mistura(a, b, k)`, `lim`, `suaviza` | poses no tempo; a aceleração de cada chave é a da chegada |
| acaso | `sorteio(semente)()`, `ruido(x, s)` (-1..1), `ruido2(x, y, s)`, `camadas(x, y, s, oitavas)`, `hashInt(i, s)` (0..1) | tudo o que varia, sempre igual |
| cor | `cor('#hex')`, `rgba(c, alfa)`, `misturaCor(a, b, k)`, `variar(c, r, quanto)`, `escala([[y, cor], ...], y)`, `tingir(paleta, alvo, k)` | paletas, degradês, variação de pincel |
| geometria | `curva(pts, fechada, passos)`, `amostrar`, `elipse`, `tubo(a, b, l0, l1)`, `fita(linha, largura, entra, sai, perfil?)`, `polar`, `deslocar`, `Mat.de / Mat.aplica / Mat.vezes`, `cotovelos(ombro, alvo, L1, L2)` | formas dos personagens e objetos |
| traço | `pincelada(g, pts, peso, {cor, entra, sai, fino, tremor, semente, alfa})`, `vinco(g, pts, peso, cor, semente, alfa)`, `contorno(g, pts, peso, luz)` | linhas abertas, dobras, contornos |
| cel | `cel(g, pts, {cor, sombra, d, brilho, b, brilhoAlfa, manchas, depois, peso, semente})` | a forma pintada: base, sombra própria, brilho, contorno |
| pintura | `ceu`, `regiao(g, pts, corEm(x, y), semente, {comp, larg, alfa, ang})`, `nuvem(g, cx, cy, larg, alt, {corpo, luz, sombra, base}, semente)`, `estrato`, `nevoa`, `toque`, `cerdas` | fundos pintados |
| cena | `placa`, `colar`, `camera`, `plano`, `filme`, `estilo`, `tela` | planos, câmera e acabamento |

## Personagens

Desenhe cada personagem como uma função da pose: `ela(g, x, y, escala, pose, t)`. Dentro dela, uma unidade
local (cabeça = 100) e uma matriz `Mat.de(x, y, giro, escala)` aplicada com `Mat.aplica`. A ordem de pintura é
a ordem de profundidade: cabelo de trás, corpo, braço de trás, cabeça, cabelo da frente, braço da frente.
Os números de proporção ficam num objeto só (`BODY` no exemplo) para não variar entre planos.

## Perspectiva para dar velocidade

Para um cenário que passa (estrada, ponte, trilho), projete pontos 3D com
`pj = (X, Y, z) => [VP[0] + FOC * X / z, VP[1] + FOC * (CAMH - Y) / z]`, faça `z` andar com `t` e corte o que
passar perto da câmera. O exemplo tem `barra3d` (segmento que afina com a distância e some na névoa).
