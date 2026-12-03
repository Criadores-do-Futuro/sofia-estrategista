# Atuação

Personagem bom não é o que se mexe mais, é o que se mexe com intenção: cada gesto tem um porquê, um começo
que se prepara e um fim que assenta.

## Em dois

O corpo muda de pose 12 vezes por segundo (`emDois(t)`), a câmera e o cenário andam em todos os quadros.
Passe `tt = emDois(t)` para as funções de pose e de desenho dos personagens; use `t` cheio para câmera,
vento no cenário e o que passa ao fundo. Esse descompasso é o que dá a cara de desenho à mão.

## Chaves e acelerações

- `chave(t, [[t0, v0], [t1, v1, acel.sai3], ...])`: a aceleração escrita na chave é a da chegada nela.
- Misture as curvas: um gesto rápido chega com `sai3` (dispara e freia), um movimento de peso com `suave`,
  uma volta à posição de descanso com `suave` mais lenta. Tudo com a mesma curva parece robô.
- **Antecipação**: antes de um gesto grande, um movimento pequeno ao contrário (no exemplo, o braço recua 0,06
  antes de esticar).
- **Passar do ponto e voltar**: o gesto vai um pouco além e assenta (o `reach` chega a 1, volta a 0,96).
- **Segurar**: depois do gesto, segure a pose com uma respiração (`Math.sin(tt * 2.5)` pequeno). Ninguém fica
  em movimento o tempo todo.

## Olhar e cabeça

- Os olhos chegam antes da cabeça: primeiro o olhar (`look`), uns 0,1 s depois a cabeça gira (`yaw`), e o
  corpo por último, se for o caso.
- Piscar a cada 2 a 4 s, e sempre num giro de cabeça (piscar mascara a troca de direção).
- Inclinar a cabeça (`roll`) dá emoção: para o lado do outro personagem é carinho; para trás é riso.

## Braços e mãos

- **Braço que alcança alguma coisa usa dois ossos** (`cotovelos(ombro, alvo, L1, L2)`), que devolve as duas
  posições do cotovelo. Escolha uma e não troque no meio do gesto; para mudar de lado, misture as duas aos
  poucos.
- **Confira o alcance**: se a distância do ombro ao alvo passa de `L1 + L2`, o braço estica até o limite e
  vira um palito reto. A correção é de atuação, não de traço: o corpo se inclina na direção do alvo (`dx`) e
  a mão mira a borda mais próxima do alvo.
- **O cotovelo conta a intenção**: dobrado para baixo, o braço repousa; reto e na altura do ombro, empurra.
- **A direção dos dedos conta a intenção**: dedos no eixo do antebraço leem como soco ou empurrão; dedos
  girados para baixo, sobre o outro, leem como carinho. Mão que acena: dedos abertos em leque, girando no
  pulso.
- Braço que vem na direção da câmera fica mais curto (escorço): encurte os comprimentos projetados.

## Vento e coisas que balançam

- Uma função de vento só (`windAt(t)` no exemplo) que cabelo, lenço e roupa leem. Assim tudo balança junto.
- O balanço anda da raiz para a ponta: `Math.sin(v * k - t * vel)` com amplitude crescendo com `v` (0 na raiz,
  1 na ponta).
- Pouca mecha, larga, com ponta redonda. Muita mecha fina vira espeto.

## Ritmo da história

- O gesto principal do filme (o toque, o abraço, a surpresa) ganha o melhor plano, o som mais bonito e uma
  pausa depois.
- Reação vale tanto quanto ação: depois do gesto de um, o outro reage (pisca, vira, sorri), em pelo menos
  0,4 s.
