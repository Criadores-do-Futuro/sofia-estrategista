# Hook: as palavras vêm do conector

O que o hook fala é método do curso. Ele mora no conector Sofia Estrategista e só chega
depois do login: este arquivo não traz esse método.

- **O card já tem o hook.** Se o vídeo veio de um card do planejamento, o hook aprovado
  está no card. Use o texto do card, palavra por palavra, sem reescrever.
- **Precisa escrever ou trocar o hook?** Peça à skill `sofia-estrategista`, que carrega o
  caminho do roteiro do conector. Nos apps sem skills do conector, `sofia_metodo` com
  `hook` traz o método do hook (com `hook/<formato>`, os exemplos do formato).
- **Sem o conector,** use só o hook que a pessoa escreveu ou aprovou. Não invente um.

O desenho do hook (fonte, corpo, sombra, entrada) está em
[galeria-estilos.md](galeria-estilos.md). O lugar do hook no ritmo do vídeo está em
[retencao.md](retencao.md).

## O hook na tela

Regras de edição que o portão confere quadro a quadro:

- **Tempo:** pelo menos 3 s na tela. O padrão do bEditor é `ateMs: 3800`. No formato
  `analise`, 3.000 ms exatos (veja [formato-analise.md](formato-analise.md)).
- **Posição:** terço superior, ou perto do meio, sem tapar o rosto. Nunca sobre os
  olhos nem sobre a boca. No `dinamismo`, o bloco começa em 9% da altura (abaixo da
  faixa que TikTok e Reels cobrem) e termina no máximo em 1/3; se não couber, todas
  as linhas encolhem na mesma proporção.
- **Acentuação correta.** O hook é texto escrito, não transcrição.
- **Nenhuma letra cortada,** nem na borda nem no acento de maiúscula (Ê, Ã, Ç).
- **Estilo `impacto`,** quando o dono mandar referência de apoio pequeno e destaque
  grande: Montserrat 800 em caixa alta, apoio creme `#F7F5F0`, destaque âmbar
  `#FFB629` a 1,55× o corpo.
- **Configuração:** `hook: { linhas: [...], destaque: n, ateMs: 3800 }`, com três linhas
  e uma em destaque. A legenda fica logo abaixo da boca (`formatos.md`), separada do hook.
