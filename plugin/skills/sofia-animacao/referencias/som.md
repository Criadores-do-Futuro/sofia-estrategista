# Som

O som do filme tem duas camadas:

1. **A trilha**: música e efeitos da biblioteca de sons do site, com licença aberta (guia `som` do conector,
   `som_buscar`, `som_salvar_video`). O `mixar.mjs` mistura no computador da pessoa e grava `som/trilha.wav`.
   Música feita por código não entra: soa artificial, e o dono do curso não aprova.
2. **O foley**: o som do personagem e do lugar, que a biblioteca não tem (roupa, respiração, riso, passos, vento,
   motor). Ele é gerado por fórmula com `som/sintetizador.py` (só numpy), num `som.py` dentro do projeto, e grava
   `som/foley.wav`. O `juntar.mjs` põe o foley por baixo da trilha (`--foley`).

As duas nascem dos mesmos tempos-chave (`CUE`) do `animation.js`: copie os números, porque o som tem de bater com
a imagem.

## A trilha

- **O jeito do som** vem antes da música: `som_buscar` com `o_que: "jeito"` traz os seis, e o escolhido vai em
  `opcoes.jeito` da receita. O `som_salvar_video` avisa o que passou do jeito (efeitos demais, um que não entra).
- **A música** pelo clima do filme (alegria, encanto, saudade, tensão, humor), instrumental e uma só no curta.
  Ela começa no primeiro quadro, com subida curta.
- **Os efeitos** no ponto exato: o whoosh no corte com movimento, o pop no texto ou no objeto que aparece, o
  impacto e o riser grosso terminando na virada, o brilho no encanto, o "ooooh" da plateia e o tape stop só em humor. Nível 1 no
  gancho e na virada, 2 no resto. Efeito em todo corte vira ruído.
- Na receita (`som_salvar_video`): a duração, as cenas (o início de cada plano), os momentos (gancho, virada,
  revelação), os efeitos com o ponto e o nível, e `arquivos.video` com o nome do MP4 final na pasta do filme.
  Filme com fala: uma fala por arquivo, com o começo e o fim medidos no áudio.

## O foley

```python
m = Mesa(DUR)                                    # efeitos e ambiente (o barramento de música fica vazio)
m.efeito(CUE['aceno'], tecido(0.5), 0.35, pan=-0.5)
m.efeito(CUE['aceno'] + 0.15, respiro(0.5, riso=True), 0.3)
m.cama(0, DUR, vento, 0.4)                       # ambiente contínuo com entrada e saída suaves
m.gravar(sys.argv[1], sai=1.0)                   # sala (reverb), saturação suave, normalização, WAV estéreo
```

| Peça | Som | Uso |
| --- | --- | --- |
| `tecido(dur)` | roupa | aceno, abraço, braço que alcança |
| `respiro(dur, riso)` | respiração, riso | suspiro, surpresa, riso |
| `sopro(dur, subindo)` | passagem de ar | antes de um corte, objeto que passa |
| `vento`, `motor` | camas de ambiente | lugar e movimento |
| `gaivota(dur)` | piado | vida no cenário |
| `brilho(dur)` | cintilação aguda | magia (se a biblioteca não tiver um brilho que combine) |

## Regras

- **Cada ação visível tem som**: o aceno tem tecido, o riso tem respiração, o toque tem tecido. Som sem imagem
  confunde; imagem importante sem som perde força.
- **Volumes de partida do foley**: efeitos 0,25 a 0,5; vento 0,3 a 0,4; motor 0,1 (longe) a 0,22 (perto). O
  `juntar.mjs` desce o foley 12 dB antes de somar à trilha; se ainda brigar com a música, use
  `--volume-do-foley -16`.
- **Sem `m.acordes`, `m.arpejo` nem `m.musica`**: a música é a da biblioteca.
- A junção final (`scripts/juntar.mjs`) normaliza para -14 LUFS. Não normalize antes.
