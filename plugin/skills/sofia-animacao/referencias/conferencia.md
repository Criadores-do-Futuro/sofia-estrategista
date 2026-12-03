# Conferência dos quadros

Rode `scripts/quadros.mjs` nos momentos-chave e olhe cada quadro em tamanho cheio. Recorte para ver mãos e
rostos de perto (`ffmpeg -i q.png -vf "crop=900:560:620:240" zoom.png`). Corrija tudo o que aparecer abaixo
antes de registrar a revisão.

## Lista

- [ ] Uma luz só: sombras e brilhos do mesmo lado em todos os planos.
- [ ] Nenhuma linha de peso constante no contorno dos personagens.
- [ ] Nenhuma área grande de uma cor só sem desenho (capô, parede, roupa).
- [ ] Olhos com brilho; expressão legível em tamanho de celular.
- [ ] Mãos legíveis: dá para dizer se acena, segura ou acaricia.
- [ ] Rosto e ação fora das faixas da interface (vertical: 250 px no topo, 400 px na base).
- [ ] Nada ferve: dois quadros seguidos de uma pose parada são iguais (sem `Math.random`).
- [ ] O gesto principal tem o melhor plano e um som próprio.
- [ ] Os planos cobrem a duração (o console avisa se não).
- [ ] Nenhum personagem, figurino ou cena reconhecível de filme, série ou marca.

## Defeitos conhecidos, com causa e correção

| Parece | Causa | Correção |
| --- | --- | --- |
| Braço reto feito palito, punho no fim (soco) | o alvo está além de `L1 + L2`; o braço estica até o limite | incline o corpo para o alvo, mire a borda mais próxima, cotovelo dobrado para baixo |
| Mão de soco onde devia ser carinho | dedos no eixo do antebraço, `curl` alto | gire os dedos para baixo sobre o alvo, `curl` 0,3, `spread` pequeno |
| Mechas viram espetos | mecha fina demais, ponta afinando para cima | menos mechas, mais largas, caindo para trás com o vento |
| Tufos no alto da cabeça viram orelhinhas | tufos curtos de base estreita, pior em três quartos | tire os tufos; a franja já basta, ou faça uma mecha deitada larga |
| Pontas pretas do lado do rosto | o cabelo de trás desce abaixo da orelha | encurte o arco do cabelo de trás até a altura da orelha |
| Barra cromada terminando em ponta de flecha | `fita` afinando nas pontas | perfil constante (`() => 1`) e cantos redondos (um círculo de cromado) |
| Para-brisa que parece uma barra solta | só a moldura, sem vidro | vidro com degradê, reflexos em faixas largas, borracha escura embaixo da moldura |
| Área lisa enorme (capô) | uma cor só | vincos, faixa de reflexo do céu, entradas de ar, ornamento |
| Sombra trocando de lado no corte | luz diferente em cada plano | uma `estilo({ luz })` só, no topo do arquivo |
| Desenho tremendo parado | `Math.random` ou semente que muda com `t` | `sorteio(semente)`, `hashInt(i, s)`, sementes fixas |
| Personagem duro | todas as chaves com a mesma curva, sem pausa | misture `sai3` e `suave`, antecipe, passe do ponto, segure com respiração |
| Figura some no fundo | cor da figura parecida com a do céu | cor de destaque complementar ao fundo, brilho de contraluz no contorno |
