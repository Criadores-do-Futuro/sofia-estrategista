---
title: Hooks que Funcionam
updated: 2026-11-24
tags: [sofia, hooks, knowledge]
---

# Hooks que Funcionam

> Cópia da peça `knowledge/hooks-que-funcionam` do método (gerada do webapp, método 0217bdb29e86). Com o conector ligado, vale a versão de `sofia_metodo` com `knowledge/hooks-que-funcionam`, que é a mais nova. Não edite à mão: o arquivo é regerado.

Base evolutiva de hooks coletados de vídeos virais analisados, com os tipos de hook, os padrões e o jeito de mostrar as opções. O hook é o primeiro segundo do vídeo: a fala, o texto na tela e o que aparece, para a pessoa parar de rolar. A base de todo hook está na peça `fazer-hook`: em 2 segundos, quem assiste sabe sobre o que é o vídeo e o que ganha se continuar, com imagem, texto e fala contando a mesma coisa. Esta peça traz os tipos de hook. Quando há card, o método do hook vem no pacote do `sofia_preparar_escrita` com `tipo: "hook"`, ou em `sofia_metodo` com `hook/<formato>` quando ainda não há card.

## O que um hook bom tem

- **É concreto.** Tem uma pessoa, um número, um objeto, um lugar. Quem ouve consegue ver a cena.
- **Deixa uma pergunta na cabeça de quem ouve.** Quem, quanto, como, o que aconteceu depois. Na observação do método, as dúvidas de "quem", "como" e "quanto" rendem mais que a de "por quê". O hook deixa a dúvida com uma afirmação, sem fazer a pergunta em voz alta.
- **É verdade.** Choque, número e notícia só com fonte. Opinião vale quando é a opinião sincera de quem fala e o vídeo prova.
- **O vídeo paga.** Antes de sugerir, aponte em que bloco o roteiro responde a pergunta do hook. Se o corpo não prova, o hook não serve.
- **Combina com o formato.** Cada formato pede um tipo de abertura (veja a peça do formato, `formatos/<formato>`).
- **Junta dois ou três elementos.** No método, os hooks mais fortes misturam, por exemplo, curiosidade com algo familiar, ou conflito com um número.

## ⚡ Hipótese em teste: hook de choque de crença (desde 18/09/2026)

**A hipótese:** o hook que mais prende causa um **conflito mental**. Ele contraria o que a pessoa acredita **e** diz uma coisa que ela gostaria que fosse verdade. O resultado choca.

**Exemplos de referência:**
- "Pare de postar no Instagram."
- "Postar todo dia no Instagram foi a pior dica que eu recebi."
- "Homem é preso por emagrecer rápido demais."

**Por que funcionam.**
- "Pare de postar no Instagram": a crença é que precisa postar pra crescer. O desejo secreto é postar menos e ir bem mesmo assim. O choque é uma ordem que contraria a regra que todo mundo segue.
- "Postar todo dia foi a pior dica": a crença é que constância diária é obrigatória. O desejo secreto é que não precise. O choque vem de uma dica "sagrada" chamada de pior.
- "Homem é preso por emagrecer rápido demais": a crença é que emagrecer rápido é bom. O choque vem de uma consequência absurda, que abre a pergunta "como assim?".

**Fórmula.** [a crença que o público tem] → vira do avesso → a versão que ele queria que fosse verdade, dita como ordem, confissão ou consequência absurda.
- **Ordem:** "Pare de [coisa que todo mundo faz]." / "Apaga [coisa que todo mundo guarda]." / "Cancela [coisa que todo mundo assina]."
- **Confissão:** "[Regra sagrada] foi a pior dica que eu recebi."
- **Consequência absurda:** "[Pessoa] [punição ou perda] por [fazer a coisa que todo mundo acha boa]."

**Choque de crença, passo a passo.**
1. Escreva em uma linha o que o público acredita sobre o tema.
2. Escreva em uma linha o que ele gostaria que fosse verdade (em geral: menos trabalho, menos custo, menos culpa).
3. O hook afirma o item 2 contra o item 1, com o menor número de palavras, como ordem, confissão ou consequência absurda.
4. Aponte onde o vídeo paga o choque. Se o corpo do roteiro não prova a afirmação, o hook não serve.
5. Em todo pedido de hook, a opção 1 é sempre um choque de crença. As outras seguem os tipos abaixo, pra comparar. Se o cérebro do perfil mostrar que outro tipo funciona melhor com esse público, mostre isso à pessoa junto com as opções.

**Limites (valem mais que o choque).**
- O choque tem de ser verdade, ou a opinião sincera do criador provada no vídeo. Nada de notícia inventada: "homem é preso" só serve se aconteceu e tem fonte.
- Promessa de resultado ("vai crescer", "vai faturar") não entra. Ordem de parar entra.
- Continua valendo o `sem-slop`. O choque costuma puxar para o molde que nega uma coisa para afirmar outra: troque por uma ordem direta.

## Tipos de hook

Todo hook cai em um destes tipos. Quem escreve escolhe o tipo antes de escrever a frase, e o tipo certo depende do formato de gravação (peça do formato, seção "Tipo de hook que este formato pede").

| Tipo | O que faz | Molde | Exemplo coletado | Formatos que pedem |
|---|---|---|---|---|
| Choque de crença | Contraria o que o público acredita e diz o que ele queria que fosse verdade | "Pare de {coisa que todo mundo faz}." / "{Regra sagrada} foi a pior dica que eu recebi." | "Pare de postar no Instagram." | Palestrinha, Lo-Fi, Conversa de Bar, Trivial |
| Declaração de consequência | Entrega o resultado antes da causa e deixa a dúvida de como aconteceu | "E foi assim que {pessoa} {resultado surpreendente}." | "E foi assim que esse empresário mentiroso faturou bilhões" | Bastidores, Tela Dividida, Tela Verde, Storytelling Visual, Narrado, Dinamismo, Vlog |
| Provocação direta | Desafia uma crença ou um hábito de quem assiste | "Se você {hábito comum}, {consequência que dói}." | "Se a sua namorada te mandou esse vídeo, é porque você precisa aprender uma lição" | Palestrinha, Caixinha Polêmica, Lo-Fi, Diálogo |
| Cena imersiva | Põe a pessoa dentro de um momento antes de qualquer contexto | "{Lugar}, {hora}. {Pessoa} {ação no meio da cena}." | "Você não pode salvar seus pais" | Cine, Narrado, Conflito Situacional, Analogia, Vlog, Tela Dividida |
| Contraste inesperado | Junta duas coisas que não deviam estar juntas | "{Coisa comum} {fez algo absurdo} e {consequência na sua vida}." | "A cobra da minha sogra fez uma cirurgia e vai ficar na minha casa" | Comparação, Diálogo, Narrador, The Office, Criativo Preguiçoso, Analogia, Formato Combinado |
| Curiosidade numérica | Um dado concreto que cria dúvida na hora | "{Coisa conhecida} tem {número verificado} de {algo que assusta}." | "A Coca Zero tem 36 miligramas de aspartame" | Dinamismo, Tela Verde, Experimento Social |
| Clipe do analisado | Uma fala de quem é analisado, de até 4 segundos, que se entende sozinha, seguida de um rótulo exagerado que vira elogio | Clipe + "{Nome} tem {o X mais Y} da internet, na minha opinião." | (sem exemplo coletado ainda) | Análise |

## Hooks coletados

| # | Hook | Princípios | Fonte | Views |
|---|------|-----------|-------|-------|
| 1 | "E foi assim que esse empresário mentiroso faturou bilhões" | Conflito Universal + Curiosidade | @canal (Instagram) | - |
| 2 | "Essa garota foi tão zoada na faculdade que criaram um grupo 'você nunca será famosa'" | Conflito + Familiaridade + Curiosidade | @canal (Instagram) | - |
| 3 | "Você viu o Cristiano Ronaldo falando do filho dele?" | Familiaridade + Curiosidade | @canal (Instagram) | - |
| 4 | "O pobre nunca tem nada, porque tudo que ele tem, ele destrói" | Conflito + Debate Mental + Linguagem Familiar | @canal (Instagram) | - |
| 5 | "A Coca Zero tem 36 miligramas de aspartame" | Debate Mental + Medo + Curiosidade | @nutridasestrelas | - |
| 6 | "Você não pode salvar seus pais" | Conflito Universal + Identificação | @canal (Instagram) | - |
| 7 | "E o meu noivo que namorou umas 16 mulheres diferentes enquanto estávamos juntos" | Conflito + Curiosidade (loop) | @canal (Instagram) | - |

O hook 3 foi coletado como pergunta. Para escrever um hook novo nesse molde, vale o padrão 2 abaixo, em forma de afirmação.

## Padrões que costumam funcionar

1. "{Rótulo provocativo} + {resultado surpreendente}": debate e curiosidade.
2. "{Pessoa conhecida} {ação surpreendente}.": o nome conhecido diminui o esforço de entrar.
3. "{Afirmação forte sobre um conflito que todo mundo vive}": debate na hora.
4. "{Dado com fonte que assusta sobre algo do dia a dia}": medo, curiosidade e familiaridade juntos.

## Notas

- Na observação do método, hook com dado concreto (número, nome, fato) segura mais que hook só emocional. Teste com o público da pessoa antes de tratar como regra.
- Hooks que abrem lacuna de "quem/como/quanto" > "por quê"
- Familiaridade (pessoa/marca conhecida) no hook reduz atrito de entrada
- O melhor hook combina 2 ou 3 princípios ao mesmo tempo

## Como mostrar as opções

Antes de escrever, junte tudo o que você sabe: o método do hook, o formato e a estrutura do card, a bolha (o vocabulário, o que mexe com ela, os comentários bem curtidos) e o que o cérebro diz desta pessoa (os hooks que funcionaram e os ajustes que ela já fez em hooks seus).

Mostre de 3 a 5 hooks de tipos diferentes. O número segue a preferência da pessoa guardada em `como-trabalhar` ou o que o pacote do conector pedir. Sem preferência guardada, mostre 3 e pergunte se ela prefere ver mais (até 5), porque é gosto dela; a resposta vale para este card e esta conversa, e só vira preferência (`cerebro_preferencia`) se ela pedir para lembrar. Cada hook segue o bloco da peça `fazer-hook` (item 7), com o tipo e o bloco em que o vídeo paga na última linha:

```
Hook 1: {a fala, de 1 a 3 frases curtas}
Texto na tela: {de 3 a 5 palavras, até 2 linhas}
Abertura: {o que aparece nos primeiros 2 a 3 segundos e o movimento}
Assunto e ganho: {sobre o que é} / {o que a pessoa ganha}
Usa: {princípios e elementos viciantes}
Por que funciona: {tipo}, {uma linha}. O vídeo paga em {bloco}.
```

Cada opção passa pelo teste de alinhamento antes de aparecer: sem som, dá para entender o assunto pela imagem e pelo texto; só ouvindo, a fala combina com o que se vê. Na versão do roteiro, o campo `hook` leva só a fala (é o que vai para o teleprompter), e o `comoAbre` leva a abertura e o texto na tela do hook escolhido.

Se o card ainda não tem estilo de gravação escolhido, mostre junto dois estilos que combinam com o formato, cada um em uma linha: o enquadramento, o corte e o texto na tela. Depois pergunte qual hook (e qual estilo, se faltava) a pessoa prefere, e diga que dá para misturar dois hooks.

## A ponte

A ponte é a frase logo depois do hook, que liga a abertura ao resto. Ela é curta: uma frase, no máximo duas. Ponte longa gasta os segundos em que a pessoa decide se fica. O segundo seguinte já entrega valor: a dica, a resposta ou, quando a estrutura guarda a resposta para o fim, um pedaço concreto dela. Ele abre a zona de fixação, os 5 a 10 segundos em que a pessoa confere se a promessa vale e se dá para confiar (peça `zona-de-fixacao`).

## Quando a pessoa quer conversar sobre o hook

- Converse só sobre o hook. O resto do roteiro espera.
- Pergunte, ou leia na mensagem dela, qual pedaço ela gostou. Esse pedaço fica.
- O hook costuma se perder no fim da frase. Proponha variações do fim, mantendo o começo.
- Se ela disser que falta polêmica ou curiosidade, mexa no que está em jogo: quem perde, quanto, o que ninguém esperava. Mais adjetivo não resolve.
- Com o hook fechado, salve no card e só então siga para o roteiro.

## O que não é hook

- Comentário de vídeo não vira hook sozinho. Um de conflito ou de provocação, com muitas curtidas, pode ser uma das opções de abertura, com o trecho que pega igual e o assunto na mesma frase ou na seguinte (veja a peça `furar-bolha`, item 9). A pessoa escolhe. Fora da abertura, ele entra no meio, como fala do próprio criador (prova, virada, exemplo, reação).
- Saudação, introdução ou frase vazia antes do assunto ("oi, gente", "olha o que aconteceu comigo").
- Frase longa, na voz passiva ou com palavra difícil.
- "Eu tenho esse problema" quando o assunto é um problema. Fale com quem assiste: "se você passa por isso".
- Hook claro e para a pessoa, mas sem curiosidade nenhuma. Ponha ao lado o que a maioria faz e o jeito mais rápido ou inesperado que funciona (os quatro erros estão na peça `fazer-hook`, item 4).
- Pergunta retórica no lugar da afirmação.
- "Neste vídeo você vai ver", "Você sabia que", "Fica até o final": anunciam em vez de mostrar.
- Notícia inventada ou exagerada sem fonte.

## Como medir

Quando der, grave o hook atual e o novo com o mesmo corpo. Compare quanto da audiência fica nos três primeiros segundos e as views em 48 horas. O resultado só vai para o cérebro do perfil (`o-que-funcionou` ou `o-que-nao-funcionou`) se o aluno pedir para guardar. No teste do choque de crença, o hook atual é o A e o de choque é o B; anote o resultado aqui na tabela de hooks coletados, com os números.

## Antes de mostrar

- **HQ1.** A opção 1 é um choque de crença: a crença do público virada do avesso, dita como ordem, confissão ou consequência absurda.
- **HQ2.** O choque é verdade, ou opinião sincera do criador provada no vídeo, e o texto aponta onde o vídeo paga o choque.
- **HQ3.** Nenhuma opção promete resultado ("vai crescer", "vai faturar").
- **HQ4.** Cada opção declara um dos tipos de hook desta peça, e o tipo combina com o formato do card.
- **HQ5.** As opções têm tipos diferentes entre si.
- **HQ6.** Cada opção traz um dado concreto (nome, número, fato) ou uma pessoa ou marca que o público conhece, quando a pesquisa tem.
- **HQ7.** Cada opção diz em que bloco do roteiro o vídeo paga a dúvida do hook.
- **HQ8.** Nenhuma opção abre com saudação, anúncio ("neste vídeo você vai ver", "você sabia que", "fica até o final"), pergunta retórica ou comentário de vídeo sem o assunto na mesma frase ou na seguinte.
