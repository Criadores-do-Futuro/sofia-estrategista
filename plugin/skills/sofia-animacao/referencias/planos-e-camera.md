# Planos e câmera

## Quantos planos

- 10 s: 3 a 4 planos. 15 s: 4 a 6. Plano com menos de 1,5 s só para impacto.
- Uma progressão que sempre funciona: **aberto** (onde estamos) → **médio** (quem são, o que fazem) →
  **close** (o que sentem). O momento mais importante fica no close.
- No vertical, o aberto dura pouco; a história mora no médio e no close.

## Cortes

- Corte seco é o padrão. Fusão (`entrada: { tipo: 'fusao', dur: 0.4 }`) para passagem de tempo; preto
  (`tipo: 'preto'`) para mudar de lugar.
- Corte na ação: o gesto começa num plano e termina no outro, e o corte some.
- Mantenha o lado: se ela está à esquerda dele num plano, continua à esquerda no próximo.
- Um som de passagem (`sopro`) uns 0,3 s antes do corte para um plano mais rápido ou mais perto.

## A câmera

- **A câmera nunca está morta**: um avanço lento (zoom de 1,00 a 1,06 no plano) ou um deslize lateral pequeno,
  com `acel.suave` ao longo do plano.
- Movimento grande só com motivo (acompanhar o carro, revelar o cenário).
- `camera(g, cx, cy, zoom)`: centro do quadro no ponto (cx, cy) do mundo. Desenhe o mundo um pouco maior que o
  quadro (60 px de sobra em cada lado) para o zoom e o deslize não mostrarem borda.
- Sacudida de veículo: 1 a 3 px com seno mais ruído, nos personagens e no carro, não no céu.

## Velocidade e profundidade

- Para dar a sensação de movimento, faça o que está perto passar rápido e o que está longe ficar parado:
  céu e montanha parados na placa, postes e grades em perspectiva andando com `t` (veja `referencias/motor.md`).
- Camadas de profundidade: fundo (placa), meio (o que se move devagar), personagens, primeiro plano (placa da
  frente: cabos, grade, galhos) por cima de tudo.

## Formato

| Formato | Tamanho | Quando |
| --- | --- | --- |
| vertical | 1080x1920 | Reels, TikTok, Shorts (padrão) |
| horizontal | 1920x1080 | YouTube, apresentação |
| quadrado | 1080x1080 | feed |

24 quadros por segundo é o ritmo de cinema e o padrão da skill; com atuação em dois, fica com cara de desenho.
