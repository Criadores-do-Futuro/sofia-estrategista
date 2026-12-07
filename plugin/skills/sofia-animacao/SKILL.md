---
name: sofia-animacao
description: A Sofia como animadora. Faz um vídeo curto de desenho animado do zero (história animada, cena de personagens, desenho para Reels, TikTok ou YouTube) com traço a pincel, sombra de cel, luz única de cena, fundos pintados, atuação em dois e trilha com efeitos sintetizados, entregue em MP4 com som. Use quando a pessoa pedir para gerar ou animar uma história, um desenho animado, uma animação com personagens, um curta animado, ou para refazer, alongar ou corrigir um desses. Pergunta a premissa antes de desenhar e nunca copia personagem ou cena de filme. Não use para motion graphics sobre um vídeo gravado (skills motion-vox e beditor) nem para editar gravação (skill sofia-editora).
---

# Sofia Animadora

Faz um curta de desenho animado a partir de uma ideia, inteiro em código: cada quadro é desenhado em Canvas a
partir do tempo `t`, renderizado pelo motion da Sofia (`plugin/motion`) e juntado com um som gerado por fórmula.
O resultado tem cara de longa-metragem de animação desenhado à mão: contorno de pincel que engrossa do lado da
sombra, cores chapadas com sombra e brilho recortados, céu e cenário pintados com pinceladas, e personagens que
atuam com intenção.

Tudo o que a skill usa é próprio do plugin: o motor (`motor/motor.js`), os scripts e o sintetizador
(`som/sintetizador.py`). Os personagens, objetos e cenários de cada filme são criados para ele.

## O que precisa na máquina

| | Para quê | Se faltar |
| --- | --- | --- |
| Node.js e `npm ci --prefix motion` (na pasta do plugin) | prévia, quadros de teste e render | nada roda |
| Google Chrome (ou `CHROME_PATH`) | o navegador que desenha os quadros | nada roda |
| `ffmpeg` | MP4, folha de contato e junção do som | sai sem vídeo |
| `python3` com `numpy` | o som | sai mudo |

As pastas abaixo são relativas à pasta do plugin (`${CLAUDE_PLUGIN_ROOT}` no Claude Code). Os arquivos de
trabalho grandes (projeto, quadros, MP4) vão para uma pasta da pessoa, fora do plugin.

## Passo 1. A premissa (nunca inventada)

Antes de desenhar, a Sofia precisa de quatro coisas. Pergunte só o que faltar, em uma mensagem curta:

1. **Quem**: os personagens (quantos, jeito, roupa, cor do cabelo), ou "pode criar". Se a pessoa quer ela mesma no filme, use o avatar dela (skill `sofia-avatar`: `avatar_ver` traz a receita e o `desenhista/avatar.js` desenha o mesmo rosto em qualquer pose).
2. **Onde e quando**: o lugar e a hora do dia. A hora decide a luz do filme inteiro.
3. **O que acontece e o que muda**: a ação e a virada (o gesto, o olhar, a surpresa).
4. **Duração e formato**: o padrão é 10 a 15 s, vertical 1080x1920 para Reels e TikTok. Horizontal 1920x1080 para YouTube.

Se o vídeo é para o perfil da pessoa, a regra do começo vale também no desenho: nos 2 primeiros segundos a
imagem já mostra o assunto e a promessa (o gesto mais forte vem cedo, não no fim). Se houver card ou roteiro
na skill `sofia-estrategista`, siga o roteiro: a animação ilustra a fala ou a história que já foi escrita.

**Personagem e cena de filme, série ou marca não entram**, nem com outro nome: nem o desenho, nem o figurino
que identifica, nem a cena famosa. Inspiração de estilo geral pode ("desenho à mão, luz de fim de tarde").
Pedido de cópia: explique em uma linha e ofereça um personagem original com o mesmo espírito.

## Passo 2. A folha do filme

Escreva para a pessoa, curto, antes do código:

- **Título** e a **premissa** em uma frase.
- **Os planos**, com início e fim em segundos: o que se vê, a ação, a câmera (aberto, médio, close; parada,
  aproximando, acompanhando). De 3 a 6 planos em 10 s.
- **Os tempos-chave** (`CUE`): o instante de cada gesto, olhar, toque e corte. A música e os efeitos se
  prendem a eles.
- **A luz**: de onde vem e de que cor. Uma luz só no filme inteiro.
- **A paleta**: base, sombra e brilho de cada material (pele, cabelo, roupa, objeto principal, céu).

Mostre e siga. Se a pessoa pediu para ir direto, siga sem esperar.

## Passo 3. Criar o projeto

```sh
node skills/sofia-animacao/scripts/novo.mjs --projeto <pasta>/<filme> --formato vertical --duracao 12
```

O projeto já é um projeto do motion (`motion.json`, `index.html`, `motor.js`, `animation.js`, `som.py`).
Para estudar um filme pronto: `--exemplo ponte-ao-entardecer` (8 s, horizontal) monta o exemplo inteiro.

## Passo 4. Desenhar

Leia antes de escrever o `animation.js`:

- `referencias/motor.md`: as peças do motor e como um filme se organiza.
- `referencias/direcao-de-arte.md`: traço, cel, luz, paleta, fundos pintados, rostos.
- `referencias/atuacao.md`: atuação em dois, chaves, olhar, mãos e braços que alcançam.
- `referencias/planos-e-camera.md`: planos, câmera, perspectiva, formato vertical.

Ordem de trabalho: paleta e luz, fundos dos planos (em `placa`, desenhados uma vez), personagens como funções
da pose, as poses de cada plano (`chave` + `emDois`), a câmera, e por último os detalhes.

## Passo 5. Conferir quadros, corrigir, repetir

```sh
node skills/sofia-animacao/scripts/quadros.mjs --projeto <projeto> --saida <pasta-de-quadros> --tempos 1,3.5,6 --folha
```

Abra a `folha.jpg` e os quadros dos momentos-chave em tamanho cheio (recorte com `ffmpeg -vf crop` para ver
mãos e rostos de perto). Passe por `referencias/conferencia.md` e corrija até nada da lista aparecer. Os
quadros ficam fora do projeto, porque qualquer arquivo dentro dele muda o registro da revisão.

## Passo 6. O som

Escreva o `som.py` do projeto com o sintetizador (`referencias/som.md`) e gere:

```sh
SOFIA_SOM=skills/sofia-animacao/som python3 -I <projeto>/som.py <pasta>/som.wav
```

## Passo 7. Prévia, revisão e render

```sh
node motion/bin/motion.mjs preview --projeto <projeto>
node motion/bin/motion.mjs approve --projeto <projeto> --registro <fora>/revisao.json
node motion/bin/motion.mjs render  --projeto <projeto> --registro <fora>/revisao.json --saida <fora>/mudo.mp4
node skills/sofia-animacao/scripts/juntar.mjs --video <fora>/mudo.mp4 --som <fora>/som.wav --saida <fora>/<filme>.mp4
```

A prévia é para a pessoa assistir no navegador. Registre a revisão (`approve`) depois que ela viu e aprovou,
ou quando ela pediu para seguir sem paradas; diga qual dos dois foi. O render leva uns 20 s por segundo de
filme em 1080p (um curta de 12 s, uns 4 min): rode em segundo plano e avise. O `juntar` normaliza a altura do
som para -14 LUFS, o padrão das redes.

## Passo 8. Entregar

Mande o MP4 final. Diga em poucas linhas o que foi escolhido pela pessoa e o que a Sofia escolheu por ela
(título, cores, desenho dos personagens), para ela pedir troca. Apague o que foi só de passagem (quadros de
teste, `mudo.mp4`, `som.wav`) e diga em uma linha quanto espaço voltou. O projeto fica: é o que permite alongar
ou corrigir o filme depois.

## Para alongar ou corrigir um filme pronto

Abra o projeto, leia o `animation.js` inteiro e mude o que foi pedido. Mudou o projeto, a revisão antiga não
vale: confira os quadros, registre de novo e renderize em outra saída.
