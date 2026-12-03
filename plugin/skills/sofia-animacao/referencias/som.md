# Som

O som é gerado por fórmula com `som/sintetizador.py` (só numpy), num `som.py` dentro do projeto. Ele nasce
dos mesmos tempos-chave (`CUE`) do `animation.js`: copie os números, porque o som tem de bater com a imagem.

## A mesa

```python
m = Mesa(DUR)                                    # três barramentos: música, efeitos, ambiente
m.acordes([(0.2, 3.0, 'D', 'add9'), (3.2, 2.4, 'G', 'maj7')], volume=0.3)   # cama de acordes
m.arpejo([(3.2, 2.4, 'G', 'maj7')], passo=0.25, volume=0.1)                 # cordas dedilhadas por cima
m.musica(CUE['toque'], sino(nota('A5')), 0.34)   # nota pontual num momento
m.efeito(CUE['aceno'], tecido(0.5), 0.35, pan=-0.5)
m.cama(0, DUR, vento, 0.4)                       # ambiente contínuo com entrada e saída suaves
m.gravar(sys.argv[1], sai=1.0)                   # sala (reverb), saturação suave, normalização, WAV estéreo
```

## Instrumentos e efeitos

| Peça | Som | Uso |
| --- | --- | --- |
| `tapete(freqs, dur)` / `m.acordes` | acorde longo e quente | a harmonia de cada plano |
| `corda(f)` / `m.arpejo` | corda dedilhada | movimento, viagem |
| `kalimba(f)` | nota de lâmina, doce | motivo do personagem, gestos leves |
| `sino(f)` | sino pequeno | o momento-chave (toque, sorriso, revelação) |
| `brilho(dur)` | cintilação aguda | magia, encanto, paixão |
| `vento`, `motor` | camas de ambiente | lugar e movimento |
| `sopro(dur, subindo)` | passagem de ar | antes de um corte |
| `tecido(dur)`, `respiro(dur, riso)` | roupa, respiração, riso | gestos dos personagens |
| `gaivota(dur)` | piado | vida no cenário |

`nota('F#5')` dá a frequência; `acorde('D', 'add9', 3)` dá as notas (tipos: `maj`, `min`, `maj7`, `min7`,
`add9`, `sus2`, `sus4`, `6`, `7`).

## Regras

- **Um tom só** no filme curto, com no máximo três acordes. Tom maior com `add9` e `maj7` dá calor; menor
  para saudade.
- **A música muda nos cortes**: o acorde troca no instante do corte (ou um pouco antes, em antecipação).
- **Cada ação visível tem som**: o aceno tem tecido, o riso tem respiração, o toque tem tecido e sino. Som sem
  imagem confunde; imagem importante sem som perde força.
- **Volumes de partida**: acordes 0,3; arpejo 0,1; sino 0,2 a 0,35; efeitos 0,25 a 0,5; vento 0,3 a 0,4;
  motor 0,1 (longe) a 0,22 (perto). Ajuste de ouvido.
- A junção final (`scripts/juntar.mjs`) normaliza para -14 LUFS. Não normalize antes.
