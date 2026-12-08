# O avatar no vídeo

## O avatar falando (`scripts/falar.mjs`)

```sh
node skills/sofia-avatar/scripts/falar.mjs --receita receita.json --estilo pop --audio fala.m4a --saida avatar.mp4 \
  [--formato vertical|quadrado|horizontal] [--fps 30] [--posicao centro|esquerda|direita] [--fundo-cor '#hex'] [--sem-fundo]
```

- **O áudio**: a pessoa lendo o roteiro (o do card, se houver), gravado no celular perto da boca, sem música. Até
  3 minutos por vídeo; mais que isso, corte em partes. Qualquer formato que o ffmpeg lê (m4a, mp3, wav, ogg).
- **A boca** abre pelo volume da fala e muda de forma pelo tipo de som (o "s" e o "i" esticam, o "o" e o "u"
  arredondam). Não é leitura de lábios: fica natural para desenho, não para close realista.
- **Os olhos** piscam a cada 3 a 5 segundos e passeiam de leve; a cabeça balança pouco e acompanha a fala.
  Tudo sai da `semente` da receita: o mesmo áudio dá sempre o mesmo vídeo.
- **Formatos**: `vertical` (1080x1920, o avatar grande, com o rosto no meio da tela e espaço em cima para o
  título), `quadrado` (1080x1080) e `horizontal` (1920x1080, com `--posicao` para deixar espaço de um lado).
- `--sem-fundo` troca o fundo do estilo por verde (#00b140), para recortar no CapCut ou no DaVinci e pôr o
  avatar em cima de outra imagem.
- Leva uns 2 segundos por segundo de vídeo. Para mais de 30 s, rode em segundo plano e avise.

Confira antes de entregar: tire uma folha de quadros do MP4 (`ffmpeg -i avatar.mp4 -vf "select='not(mod(n\,15))',scale=270:-1,tile=6x2" -frames:v 1 folha.png`)
e veja se a boca abre nas falas e fecha nas pausas.

## Dentro de um desenho animado (skill `sofia-animacao`)

O desenhista segue a regra de ouro do motor: o quadro depende só dos parâmetros, sem acaso nem relógio.

1. Copie `skills/sofia-avatar/desenhista/avatar.js` para o projeto e ponha
   `<script src="avatar.js"></script>` antes do `animation.js` no `index.html`.
2. Ponha a receita no `animation.js` (`const RECEITA = {...}`).
3. No plano, desenhe com a pose do instante:

```js
Avatar.desenhar(g, RECEITA, 'desenho-animado', {
  x: 140, y: 820, tamanho: 800,                 // a caixa quadrada do busto, em pixels do quadro
  boca: chave(t, [[2.0, 0], [2.2, 0.6], [2.5, 0.1]]), forma: 0.6, sorriso: 0.4,
  piscar: piscar(t, [1.8, 4.6]), olhar: [0.3, 0], giro: 0.04,
});
```

Os parâmetros: `boca` 0 a 1 (aberta), `forma` 0 (redonda) a 1 (larga), `sorriso` 0 a 1, `piscar` 1 (aberto) a 0
(fechado), `olhar` [x, y] de -1 a 1, `giro` da cabeça em radianos (até 0,25), `expressao` (`neutro`, `sorriso`,
`sorriso-aberto`, `serio`, `surpresa`, `falando`). No estilo `desenho-animado` o traço combina com o motor.
`Avatar.cena(g, RECEITA, estilo, { largura, altura, x, y, tamanho })` desenha também o fundo do estilo.

## Na edição de uma gravação (skill `sofia-editora`)

O MP4 com `--sem-fundo` entra como camada por cima do vídeo (recorte pelo verde, chroma key). Use para o avatar
comentar uma tela, apresentar um produto ou abrir o vídeo no lugar da pessoa.

## Foto de perfil e capa

O `<estilo>.png` de 1024 px serve de foto de perfil (o rosto fica no centro do quadrado). Para a capa do vídeo,
o `desenhar.mjs` com `--lado 2048` dá a imagem grande.
