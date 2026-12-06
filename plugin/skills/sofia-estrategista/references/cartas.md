# Cartas do método da Sofia

> Gerado do webapp (cartas ddd85de15550). Com o conector ligado, vale o sofia_briefing de cada papel. Não edite à mão.

Cada carta é uma regra com código. O texto da carta é a pergunta de conferência: passa, falha ou não se aplica.
Nos seletores, FM quer dizer as regras de escrita do formato do card (FM.<formato>.<n>) e FM.H o tipo de hook dele; ES, o checklist da estrutura do card (ES.<estrutura>.<n>). @formato, @estrutura, @exemplo e @dominantes são as peças do formato, da estrutura, do exemplo analisado e dos elementos dominantes do card; @hook-do-formato é a seção "Tipo de hook" da peça do formato.

## Regras que o código confere (sem o conector, confira à mão)

- **M1** (falha). Sem travessão.
- **M2** (falha). Sem advérbio terminado em -mente.
- **M3** (falha). Sem o molde de contraste binário da peça sem-slop: afirme direto.
- **M4** (falha). Resultado comparado com "o normal do perfil", sem termo de estatística.
- **M5** (falha). Comentário entra como fala do criador, sem metalinguagem.
- **M6** (falha). Sem as frases proibidas da peça sem-slop.
- **M7** (falha). Texto na tela de 3 a 5 palavras, em até 2 linhas.
- **M8** (falha). Fala do hook com até 3 frases.
- **M9** (falha). Hook sem saudação nem introdução no começo.
- **M10** (aviso). Problema dito com "você", e não em primeira pessoa.
- **M11** (aviso). Três frases seguidas do mesmo tamanho.
- **M12** (aviso). Pergunta só na chamada final ou quando veio de um comentário.
- **M13** (aviso). Número que não aparece na pesquisa do card.
- **M14** (aviso). Frase que abre com "o que", "por que" ou "como" no lugar da afirmação.
- **M15** (aviso). Voz passiva: diga quem faz.
- **M16** (falha). Na ideia, formato, estrutura e elementos declarados.

## Por papel

### Estrategista de ideias (estrategista-de-ideias)
- ideia (produz): cartas MI, PV, RU; peças modelo-de-ideia, principios, regras-universais, formatos/README, estruturas-de-roteiro/README, elementos-viciantes/README, intencao-de-comando-resumo, furar-bolha-resumo, knowledge/principios-exemplos, glossario.

### Especialista em bolha (especialista-em-bolha)
- ideia (produz): cartas FB, IC, PB; peças furar-bolha, intencao-de-comando, pesquisa-de-bolha, knowledge/arquetipos-nichos-bolhas.
- hook (confere): cartas FB, IC, PB; peças furar-bolha, intencao-de-comando-resumo, pesquisa-de-bolha.
- roteiro (confere): cartas FB, IC, PB; peças furar-bolha, intencao-de-comando, pesquisa-de-bolha.
- critica (confere): cartas FB, IC, PB; peças furar-bolha, intencao-de-comando, pesquisa-de-bolha.

### Pesquisador (pesquisador)
- ideia (produz): cartas FT, PB, PM; peças fatos-e-fontes, pesquisa-de-bolha, pesquisa-manual, regras-universais.
- pesquisa (produz): cartas FT, PB, PM; peças fatos-e-fontes, pesquisa-de-bolha, pesquisa-manual, regras-universais.
- modelagem (produz): cartas FT, PM; peças fatos-e-fontes, pesquisa-manual, regras-universais.

### Redator de hook (redator-de-hook)
- hook (produz): cartas P, FH, ZF, HQ, VZ, SS, LS, GL, FM.H; peças piso, fazer-hook, zona-de-fixacao, knowledge/hooks-que-funcionam, knowledge/arquetipos-nichos-bolhas, instrucoes/roteiro, @formato, @exemplo, @dominantes, voz-do-aluno, linguagem-simples, sem-slop-resumo, principios-resumo, furar-bolha-resumo.

### Roteirista (roteirista)
- roteiro (produz): cartas P, ES, FM, EV, ZF, IC, FB, FT, VZ, LS, GL, CE, RU; peças piso, instrucoes/roteiro, @estrutura, @formato, zona-de-fixacao, @dominantes, @exemplo, voz-do-aluno, como-escrever-bem, fatos-e-fontes, intencao-de-comando-resumo, furar-bolha-resumo, regras-universais, linguagem-simples, sem-slop-resumo.
- ajuste (produz): cartas P, SS, LS, GL, VZ, CE; peças piso, voz-do-aluno, como-escrever-bem, linguagem-simples, sem-slop-resumo.

### Revisor do que não fazer (revisor-o-que-nao-fazer)
- hook (confere): cartas P, SS, FH9-FH12, LS, GL; peças piso, sem-slop, fazer-hook, linguagem-simples, glossario.
- roteiro (confere): cartas P, SS, FH9-FH12, LS, GL; peças piso, sem-slop, fazer-hook, linguagem-simples, glossario.
- ajuste (confere): cartas P, SS, LS, GL; peças piso, sem-slop, linguagem-simples, glossario.
- critica (confere): cartas P, SS, FH9-FH12, LS, GL; peças piso, sem-slop, fazer-hook, linguagem-simples, glossario.
- modelagem (confere): cartas P, SS, LS, GL; peças piso, sem-slop, linguagem-simples, glossario.

### Revisor de hook (revisor-de-hook)
- hook (confere): cartas FH, ZF, HQ, FM.H; peças fazer-hook, zona-de-fixacao, knowledge/hooks-que-funcionam, @hook-do-formato.
- roteiro (confere): cartas FH1-FH8, ZF, FM.H; peças fazer-hook, zona-de-fixacao, @hook-do-formato.
- critica (confere): cartas FH1-FH8, ZF, FM.H; peças fazer-hook, zona-de-fixacao, @hook-do-formato.

### Revisor de voz (revisor-de-voz)
- hook (confere): cartas VZ, LS, SS21; peças voz-do-aluno, linguagem-simples, sem-slop.
- roteiro (confere): cartas VZ, CE, LS, SS21; peças voz-do-aluno, como-escrever-bem, linguagem-simples, sem-slop.
- ajuste (confere): cartas VZ, CE, LS; peças voz-do-aluno, como-escrever-bem, linguagem-simples.
- critica (confere): cartas VZ, CE, LS, SS21; peças voz-do-aluno, como-escrever-bem, linguagem-simples, sem-slop.

### Revisor de estrutura (revisor-de-estrutura)
- ideia (confere): cartas MI, PV, RU, EV; peças modelo-de-ideia, @formato, @estrutura, elementos-viciantes/README, principios, regras-universais.
- roteiro (confere): cartas ES, FM, EV, PV, RU; peças @estrutura, @formato, elementos-viciantes/README, @dominantes, principios, regras-universais.
- critica (confere): cartas ES, FM, EV, PV, RU; peças @estrutura, @formato, elementos-viciantes/README, @dominantes, principios, regras-universais.

### Revisor de fatos (revisor-de-fatos)
- roteiro (confere): cartas FT, RU1-RU10, PM, PB; peças fatos-e-fontes, regras-universais, pesquisa-manual.
- critica (confere): cartas FT, RU1-RU10; peças fatos-e-fontes, regras-universais.
- modelagem (confere): cartas FT, RU1-RU10, PM; peças fatos-e-fontes, regras-universais, pesquisa-manual.

### Crítico (critico)
- critica (confere): cartas CR; peças instrucoes/critica, diagnostico, principios-resumo.

## As cartas, por peça

### como-escrever-bem (como-escrever-bem.md)

- **CE1.** O texto soa como a pessoa fala, com contrações e palavras do dia a dia (seção 1).
- **CE2.** As frases são curtas e batem forte, e as longas são exceção (seção 2).
- **CE3.** "E", "Aí" e "Mas" abrem frase onde soa natural (seção 3).
- **CE4.** O texto narra a cena em vez de descrever (seção 4).
- **CE5.** Há um "mas" que vira a história no ponto certo (seção 5).
- **CE6.** Pergunta só na chamada final ou quando veio de um comentário (seção 6).
- **CE7.** Detalhe específico no lugar de afirmação genérica (seção 7).
- **CE8.** A emoção sobe degrau por degrau, sem descer (seção 8).
- **CE9.** O último terço sai do personagem e chega na vida de quem assiste (seção 9).
- **CE10.** As palavras criam imagem: verbo de ação e detalhe concreto (seção 10).
- **CE11.** Depois de 2 ou 3 frases de contexto, o impacto vem numa frase curta (seção 11).
- **CE12.** Pessoa e situação aparecem pelo comportamento, e a pessoa vê a cena (seção 12).
- **CE13.** Depois de uma história pesada, o fechamento é simples e leve (seção 13).
- **CE14.** Contradição, quando usada, tem as duas partes curtas e coladas (seção 14).
- **CE15.** O CTA continua o assunto do vídeo, ou não há CTA (seção 15).
- **CE16.** Cada fato diz quem fez o quê, quanto, para quê e quando, se a fonte disser (parte 1).
- **CE17.** A troca de bloco parte de um pedaço concreto do bloco anterior, sem frase de transição anunciada (parte 1).
- **CE18.** A ressalva entra dentro da história, na voz de quem fala, sem aviso colado no meio (parte 1).
- **CE19.** Palavra de dúvida ("parece que", o advérbio de "suposto") só onde a dúvida é real, uma vez, dizendo quem afirma (parte 1).
- **CE20.** Cada bloco tem uma emoção definida para quem assiste (parte 1).
- **CE21.** Os elementos viciantes estão no texto, sentidos por quem assiste, e nenhum aparece pelo nome no roteiro (parte 1).
- **CE22.** Cada bloco tem cena, detalhe e virada: o roteiro não virou lista de tópicos (parte 1).

### elementos-viciantes/README (elementos-viciantes/README.md)

- **EV1.** O tema faz parar e a moral sai dele sem forçar.
- **EV2.** A primeira frase desperta um sentimento que a bolha conhece, e a emoção não morre depois do começo.
- **EV3.** Há conflito com mudança, e a mudança combina com o conflito.
- **EV4.** A curiosidade abre no hook e fecha com um "aha" claro, ou fica aberta de propósito, com a escolha dita à pessoa.
- **EV5.** O contraste tem propósito e se resolve no fim.
- **EV6.** As palavras são do dia a dia do público e criam imagem; alguém de fora do nicho entende.
- **EV7.** Cada bloco tem pelo menos um elemento ativo, e os elementos dominantes do formato aparecem.

### estruturas-de-roteiro/aida (estruturas-de-roteiro/aida.md)

- **ES.aida.1.** O tema é interessante para a bolha?
- **ES.aida.2.** A abertura tem curiosidade ou conflito?
- **ES.aida.3.** O meio prova o ponto com história/dados/ensino?
- **ES.aida.4.** A moral gera desejo emocional?
- **ES.aida.5.** O CTA está presente (direto ou indireto)?

### estruturas-de-roteiro/analise (estruturas-de-roteiro/analise.md)

- **ES.analise.1.** O gancho é um clipe do analisado que se entende sozinho em até 4 s?
- **ES.analise.2.** O rótulo é exagerado, engraçado e não ofende quem assiste?
- **ES.analise.3.** Seguidores + views + detalhe singular, antes da promessa?
- **ES.analise.4.** A promessa cai entre 19 e 26 s, com o analisado como sujeito?
- **ES.analise.5.** Três princípios, cada um com nome → prova → mecânica → lição → ponte?
- **ES.analise.6.** Pelo menos um princípio batizado com algo do próprio analisado?
- **ES.analise.7.** O último princípio é o pilar do seu método/produto?
- **ES.analise.8.** Quem apresenta só fala de si no fechamento?
- **ES.analise.9.** Virada para o espectador antes do CTA?
- **ES.analise.10.** Clipes do analisado somam 8–16 % do tempo, cada um até 7 s, punchline no fim?
- **ES.analise.11.** Palavrão só na boca do analisado, e nenhum em tema sensível?

### estruturas-de-roteiro/ele-eu-voce-futuro (estruturas-de-roteiro/ele-eu-voce-futuro.md)

- **ES.ele-eu-voce-futuro.1.** O "Ele" gera curiosidade sobre alguém real?
- **ES.ele-eu-voce-futuro.2.** O "Eu" mostra vulnerabilidade ou posicionamento genuíno?
- **ES.ele-eu-voce-futuro.3.** O "Você" traz o público para dentro da história?
- **ES.ele-eu-voce-futuro.4.** O "Futuro" projeta algo que o público quer alcançar?
- **ES.ele-eu-voce-futuro.5.** A mensagem final está clara antes de começar a escrever?

### estruturas-de-roteiro/ihc (estruturas-de-roteiro/ihc.md)

- **ES.ihc.1.** A identificação faz o público pensar "sou eu"?
- **ES.ihc.2.** A história tem conflito, virada e consequência?
- **ES.ihc.3.** O conteúdo planta uma semente clara na cabeça do público?
- **ES.ihc.4.** O tom é de conversa (sem cara de aula)?

### estruturas-de-roteiro/jeito-errado-jeito-certo (estruturas-de-roteiro/jeito-errado-jeito-certo.md)

- **ES.jeito-errado-jeito-certo.1.** O conflito é uma dor real do público?
- **ES.jeito-errado-jeito-certo.2.** O jeito errado é algo que o público reconhece que faz?
- **ES.jeito-errado-jeito-certo.3.** A virada é crível e específica?
- **ES.jeito-errado-jeito-certo.4.** O jeito certo é claro e aplicável?
- **ES.jeito-errado-jeito-certo.5.** A mudança mostra resultado concreto?

### fatos-e-fontes (fatos-e-fontes.md)

- **FT1.** Cada fato, número e caso do texto aparece na pesquisa do card, com fonte.
- **FT2.** O que ficou sem fonte está fora do texto e listado em "Não verificado".
- **FT3.** Acusação, versão de uma parte, opinião e hipótese entram como tal, dizendo de quem é.
- **FT4.** O texto conta a versão mais nova do fato.
- **FT5.** Número arredondado para baixo, e comparação só com conta feita a partir de dado verificado.
- **FT6.** Motivo, dinheiro e uso de IA só aparecem com fonte.
- **FT7.** Comentário usado no roteiro entrou como fala do criador, sem aspas e sem metalinguagem.
- **FT8.** As palavras do comentário ficaram perto do original, com o ajuste só para ficar coerente e falável.
- **FT9.** Achado de print diz que veio de print (`acesso: "print"`) e traz a data que o print mostra.

### fazer-hook (fazer-hook.md)

- **FH9.** Demorar a dizer o assunto. Saudação ("oi, gente", "fala, pessoal"), introdução ou rodeio como "hoje vi a coisa mais inacreditável do mundo", sem dizer o assunto. O público sai nos 2 primeiros segundos. Corte o que enrola e diga o assunto exato no primeiro ou no segundo segundo.
- **FH10.** Confundir. Frase longa, na voz passiva, cortada no meio ou com dois sentidos. Se a pessoa precisa parar para decifrar a frase, ela pula. Voz ativa, palavras do dia a dia e o menor número de palavras.
- **FH11.** Parecer que não é para ela. A pessoa entende o assunto, mas não se vê nele. Acontece muito quando o criador fala de si: "Eu tenho esse problema" cria distância. Fale com quem assiste ("Se você passa por esse problema", "o seu negócio") e prenda a frase numa dor que a pessoa conhece ou num resultado prático que ela quer.
- **FH12.** Não dar vontade de saber mais. O hook é claro e é para ela, mas não abre curiosidade nenhuma. O contraste resolve: o que a maioria faz ou acredita, ao lado de um jeito mais rápido, mais simples ou inesperado que funciona (passo 3).
- **FH1.** Em 2 segundos dá para saber sobre o que é o vídeo e o que se ganha.
- **FH2.** Um assunto e uma dúvida, sem saudação, introdução nem rodeio.
- **FH3.** A fala tem de 1 a 3 frases curtas, em voz ativa, com o assunto nas primeiras palavras e o que está em jogo.
- **FH4.** O texto na tela tem de 3 a 5 palavras, em até duas linhas.
- **FH5.** Imagem, texto e fala tratam da mesma coisa (sem som e só ouvindo).
- **FH6.** O problema é dito com "você".
- **FH7.** Um contraste concreto dá vontade de saber mais.
- **FH8.** O segundo seguinte entrega valor e abre a zona de fixação (peça `zona-de-fixacao`).

### formatos/analise (formatos/analise.md)

- **FM.analise.H.** Um clipe do próprio analisado, de no máximo 4 s, que se entende sozinho e termina na punchline. Logo depois, um rótulo exagerado sobre algo inofensivo dele (notícia falsa cômica, "o/a X mais Y da internet brasileira" ou insulto carinhoso), virado em elogio com "A verdade é que…".
- **FM.analise.1.** Gancho = clipe do analisado (≤ 4 s, autossuficiente, punchline no fim). Sem clipe assim, troque de analisado.
- **FM.analise.2.** Credencial antes da promessa: seguidores arredondados + média ou pico de views + um detalhe singular.
- **FM.analise.3.** Promessa entre 19 e 26 s, com o analisado como sujeito: "Por isso hoje a gente vai analisar os três princípios que [nome] usa pra…".
- **FM.analise.4.** Três princípios, cada um em nome → prova (lista de 3 com anticlímax + clipe que mostra sozinho) → mecânica → lição imperativa para "você" → ponte para o próximo.
- **FM.analise.5.** Pelo menos um princípio com nome tirado do próprio analisado; o último princípio é o pilar do método/produto de quem apresenta.
- **FM.analise.6.** Separe fato verificável (números, clipes) de interpretação ("o que eu chamo de…").
- **FM.analise.7.** Quem apresenta só fala de si no fechamento; antes do CTA, vire para o espectador (pergunta-espelho, bronca ou objeção dramatizada).
- **FM.analise.8.** CTA com callback do analisado: "pena que [nome] não ensina [X]… mas eu ensino".
- **FM.analise.9.** Rótulo e piadas nunca ofendem o próprio público; palavrão só na boca do analisado.

### formatos/analogia (formatos/analogia.md)

- **FM.analogia.H.** Cena imersiva com o objeto concreto em ação, segurando o significado. Ou um contraste inesperado entre o objeto e o assunto ("Este copo explica por que você não consegue guardar dinheiro.").
- **FM.analogia.1.** Escolha um concreto familiar cujo funcionamento realmente corresponda à ideia.
- **FM.analogia.2.** Mostre ou conte a situação antes de explicar o significado.
- **FM.analogia.3.** Preserve a lacuna por tempo suficiente para gerar curiosidade.
- **FM.analogia.4.** Declare a ponte com clareza: “isso é o que acontece quando…”.
- **FM.analogia.5.** Mapeie apenas correspondências que se sustentam; analogia forçada perde credibilidade.
- **FM.analogia.6.** Feche com consequência prática ou mudança de perspectiva.

### formatos/bastidores (formatos/bastidores.md)

- **FM.bastidores.H.** Declaração do resultado surpreendente antes de revelar o processo ("fiz X em Y tempo: aqui está o que ninguém mostra").
- **FM.bastidores.1.** Abra com o resultado, nunca com o processo
- **FM.bastidores.2.** Use o roteiro para construir a narrativa do processo como uma sequência de descobertas
- **FM.bastidores.3.** Inclua os erros e obstáculos reais: bastidores sem fricção não são autênticos
- **FM.bastidores.4.** Use linguagem coloquial e íntima, como se estivesse mostrando para um amigo
- **FM.bastidores.5.** A virada narrativa é o momento em que algo deu errado (ou muito certo) inesperadamente
- **FM.bastidores.6.** O Efeito Ahá é a revelação do que realmente importou no processo
- **FM.bastidores.7.** A moral deve ser uma lição aprendida no processo, não uma teoria prévia
- **FM.bastidores.8.** O CTA deve convidar o espectador a tentar o mesmo processo ou a seguir para ver mais bastidores

### formatos/caixinha-de-perguntas (formatos/caixinha-de-perguntas.md)

- **FM.caixinha-de-perguntas.H.** Provocação direta: a pergunta da caixinha lida em voz alta, seguida da reação do criador.
- **FM.caixinha-de-perguntas.1.** Escolha uma pergunta que encoste numa crença, dor ou divisão real da audiência.
- **FM.caixinha-de-perguntas.2.** Mostre e leia a pergunta cedo; ela precisa ser entendida sem contexto extra.
- **FM.caixinha-de-perguntas.3.** Reaja antes de entregar a resposta para criar expectativa.
- **FM.caixinha-de-perguntas.4.** Dê posição específica, sustentada por caso, raciocínio ou contraste.
- **FM.caixinha-de-perguntas.5.** Faça a resposta servir também a quem não enviou a pergunta.
- **FM.caixinha-de-perguntas.6.** Feche convidando novas perguntas ou uma tomada de posição.

### formatos/cine (formatos/cine.md)

- **FM.cine.H.** Cena imersiva que coloca o espectador dentro de um momento específico antes de qualquer contexto.
- **FM.cine.1.** Abra in media res: dentro da cena, não antes dela
- **FM.cine.2.** Cada linha do roteiro deve corresponder a uma cena ou plano específico
- **FM.cine.3.** O conflito deve ser mostrado, não explicado
- **FM.cine.4.** Use diálogo ou narração interna para revelar o estado emocional do personagem
- **FM.cine.5.** A virada deve ser um momento visual claro, não só uma frase
- **FM.cine.6.** A moral nunca é dita explicitamente: emerge da última cena
- **FM.cine.7.** O ritmo do texto deve refletir o ritmo do corte (frases curtas = cortes rápidos)
- **FM.cine.8.** O CTA, se houver, deve ser integrado naturalmente ao final da cena

### formatos/comparacao (formatos/comparacao.md)

- **FM.comparacao.H.** Contraste inesperado que opõe os dois elementos na primeira frase de forma que surpreende.
- **FM.comparacao.1.** Apresente os dois lados com equidade antes de revelar a conclusão
- **FM.comparacao.2.** Use critérios claros e verificáveis para a comparação
- **FM.comparacao.3.** Cada critério comparado deve escalar o contraste, do mais superficial ao mais profundo
- **FM.comparacao.4.** Nunca revele qual é "o melhor" antes de construir a comparação completa
- **FM.comparacao.5.** Use exemplos reais para cada lado: não compare no abstrato
- **FM.comparacao.6.** A virada narrativa é o critério decisivo que muda tudo
- **FM.comparacao.7.** A moral deve ser a lição que emerge da comparação, não a preferência pessoal do criador
- **FM.comparacao.8.** O CTA deve convidar o espectador a aplicar o critério decisivo na própria vida

### formatos/conflito-situacional (formatos/conflito-situacional.md)

- **FM.conflito-situacional.H.** Cena imersiva dentro da ação: a primeira imagem e a primeira fala já estão no meio do conflito.
- **FM.conflito-situacional.1.** Comece dentro da ação; não explique a cena antes de ela acontecer.
- **FM.conflito-situacional.2.** Dê a cada personagem um objetivo simples e oposto.
- **FM.conflito-situacional.3.** Use falas curtas, reativas e naturais; conflito explicado soa falso.
- **FM.conflito-situacional.4.** Plante uma pergunta imediata: “o que aconteceu?” ou “como isso vai terminar?”.
- **FM.conflito-situacional.5.** Faça a transição para a mensagem sem quebrar a promessa da abertura.
- **FM.conflito-situacional.6.** A conclusão precisa ressignificar a cena, não apenas abandoná-la.
- **FM.conflito-situacional.7.** Evite encenações que possam causar risco real ou enganar terceiros fora do contexto do vídeo.

### formatos/conversa-de-bar (formatos/conversa-de-bar.md)

- **FM.conversa-de-bar.H.** Choque de crença dito como confissão ("Demorei dez anos para admitir que {crença} estava errada.").
- **FM.conversa-de-bar.1.** Escreva como fala dirigida a uma pessoa específica, não a uma plateia.
- **FM.conversa-de-bar.2.** Abra no meio de um pensamento, pergunta ou confissão.
- **FM.conversa-de-bar.3.** Use exemplos pessoais, interrupções e perguntas retóricas com moderação.
- **FM.conversa-de-bar.4.** Evite enumerações rígidas, títulos falados e tom de aula.
- **FM.conversa-de-bar.5.** Preserve uma linha de raciocínio clara por baixo da naturalidade.
- **FM.conversa-de-bar.6.** Feche como conclusão de conversa, não como slogan publicitário.

### formatos/criativo-preguicoso (formatos/criativo-preguicoso.md)

- **FM.criativo-preguicoso.H.** Contraste inesperado visual nos primeiros 3 a 6 segundos, com uma frase que só faz sentido junto da imagem.
- **FM.criativo-preguicoso.1.** Faça a primeira frase depender do que aparece na abertura.
- **FM.criativo-preguicoso.2.** Crie uma pergunta visual que a fala prometa resolver.
- **FM.criativo-preguicoso.3.** Transicione rapidamente para o enquadramento simples sem parecer outro vídeo.
- **FM.criativo-preguicoso.4.** Use o restante para pagar a curiosidade criada pelo hook.
- **FM.criativo-preguicoso.5.** Não mantenha o mesmo nível de estímulo o vídeo inteiro; o contraste define o formato.
- **FM.criativo-preguicoso.6.** Retome o elemento inicial no payoff quando isso fortalecer a unidade.

### formatos/dialogo (formatos/dialogo.md)

- **FM.dialogo.H.** Primeira fala de um dos personagens que cria tensão ou contraste imediato sem contexto prévio.
- **FM.dialogo.1.** Cada personagem deve ter voz e vocabulário distintos: o espectador precisa saber quem está falando
- **FM.dialogo.2.** O conflito entre os personagens deve ser o motor do roteiro
- **FM.dialogo.3.** Use cortes rápidos de câmera ou indicadores visuais para distinguir os personagens
- **FM.dialogo.4.** Cada fala deve avançar o conflito: nunca enrole
- **FM.dialogo.5.** Um dos personagens representa o espectador (sua dúvida, seu erro, sua crença)
- **FM.dialogo.6.** A virada narrativa é o momento em que um personagem muda de posição ou é surpreendido
- **FM.dialogo.7.** A moral emerge da resolução do conflito entre os personagens
- **FM.dialogo.8.** O CTA deve conectar o espectador com o personagem que representa sua posição atual

### formatos/dinamismo (formatos/dinamismo.md)

- **FM.dinamismo.H.** Declaração direta de benefício ou resultado em 1 frase, seguida de corte imediato para o primeiro ponto.
- **FM.dinamismo.1.** Cada frase corresponde a um corte ou movimento de câmera: escreva curto
- **FM.dinamismo.2.** Use listas numeradas implícitas: o espectador deve sentir progressão
- **FM.dinamismo.3.** Linguagem direta e objetiva, sem introduções longas
- **FM.dinamismo.4.** Cada ponto deve ser mais surpreendente ou valioso que o anterior
- **FM.dinamismo.5.** Varie o tipo de informação: estatística → exemplo → pergunta → afirmação
- **FM.dinamismo.6.** Evite conectivos longos: use cortes para fazer a transição
- **FM.dinamismo.7.** O Efeito Ahá deve ser o ponto mais forte: posicione no clímax do ritmo
- **FM.dinamismo.8.** O CTA deve ser entregue no pico da energia: não desacelere antes de terminar

### formatos/experimento-social (formatos/experimento-social.md)

- **FM.experimento-social.H.** Declaração da premissa do experimento de forma que cria expectativa imediata ("fiz X com Y pessoas para descobrir Z").
- **FM.experimento-social.1.** A premissa do experimento deve ser o hook: direta e específica
- **FM.experimento-social.2.** Explique as "regras" do experimento em 1-2 frases, não mais
- **FM.experimento-social.3.** Documente as reações de forma imparcial: deixe o espectador tirar conclusões antes do criador
- **FM.experimento-social.4.** Construa suspense antes de revelar o resultado
- **FM.experimento-social.5.** O Efeito Ahá é o resultado do experimento: guarde para o momento de maior tensão
- **FM.experimento-social.6.** A moral deve emergir dos resultados, não ser imposta pelo criador
- **FM.experimento-social.7.** Use pessoas reais identificáveis: o anonimato enfraquece o impacto
- **FM.experimento-social.8.** O CTA deve conectar o resultado do experimento com uma reflexão pessoal do espectador

### formatos/formato-combinado (formatos/formato-combinado.md)

- **FM.formato-combinado.H.** O hook do formato que conduz. Quando a própria mistura surpreende (por exemplo, uma Palestrinha que vira Cine no meio da frase), use um contraste inesperado.
- **FM.formato-combinado.1.** Declare internamente qual formato conduz a narrativa e qual amplia a execução.
- **FM.formato-combinado.2.** Dê função diferente a cada formato; evite duplicar o mesmo efeito.
- **FM.formato-combinado.3.** Planeje onde cada camada entra, sai ou se sobrepõe.
- **FM.formato-combinado.4.** Preserve os sinais mínimos que tornam cada formato identificável.
- **FM.formato-combinado.5.** Faça as transições carregar significado, não apenas variedade.
- **FM.formato-combinado.6.** Revise o roteiro pelas regras dos dois formatos e resolva conflitos conscientemente.
- **FM.formato-combinado.7.** Ao analisar, nomeie a combinação como `Formato A + Formato B`.

### formatos/lo-fi (formatos/lo-fi.md)

- **FM.lo-fi.H.** Choque de crença ou provocação direta: a opinião forte dita na primeira frase, sem preparação.
- **FM.lo-fi.1.** Comece rápido, como se a ideia tivesse acabado de surgir.
- **FM.lo-fi.2.** Use uma tese forte o bastante para sustentar a ausência de produção elaborada.
- **FM.lo-fi.3.** Escreva para fala natural: frases curtas, contrações e pausas.
- **FM.lo-fi.4.** Evite introduções formais, listas excessivas e texto com cara de teleprompter.
- **FM.lo-fi.5.** Mantenha imperfeições que geram humanidade, mas corte repetições que não acrescentam.
- **FM.lo-fi.6.** Não tente compensar a simplicidade com excesso de efeitos na edição.

### formatos/narrado (formatos/narrado.md)

- **FM.narrado.H.** Cena imersiva ou declaração de consequência que cria imagem mental forte na primeira frase.
- **FM.narrado.1.** Cada frase deve criar uma imagem mental: escreva para os olhos do espectador
- **FM.narrado.2.** Use frases curtas e rítmicas: a narração precisa de respiração entre as frases
- **FM.narrado.3.** Construa a narrativa como se fosse um documentário em miniatura
- **FM.narrado.4.** A progressão deve ser visual: onde estamos → conflito → virada → resolução
- **FM.narrado.5.** Evite abstrações: tudo deve ser traduzível em imagem
- **FM.narrado.6.** Use tempo verbal presente para criar imersão ("ele entra", não "ele entrou")
- **FM.narrado.7.** O Efeito Ahá deve ser entregue no exato momento em que o visual confirma o argumento
- **FM.narrado.8.** O CTA deve ser falado como consequência inevitável do que acabou de ser mostrado

### formatos/narrador (formatos/narrador.md)

- **FM.narrador.H.** Contraste inesperado: o narrador diz algo e o personagem reage contra, já na primeira troca.
- **FM.narrador.1.** Dê ao narrador função clara: apresentar, expor, pressionar ou contradizer.
- **FM.narrador.2.** Faça o personagem reagir de modo visível e verbal; não escreva dois monólogos paralelos.
- **FM.narrador.3.** Alterne falas curtas para manter ritmo e relação de causa e efeito.
- **FM.narrador.4.** Deixe o narrador saber ou revelar algo que tensiona o personagem.
- **FM.narrador.5.** Escale a interação até uma decisão, confissão ou virada.
- **FM.narrador.6.** Diferencie vozes por vocabulário, intenção e legenda, não só por timbre.

### formatos/palestrinha (formatos/palestrinha.md)

- **FM.palestrinha.H.** Provocação direta ou declaração de consequência que desafia uma crença do espectador.
- **FM.palestrinha.1.** O hook deve desafiar uma crença ou comportamento que o espectador tem
- **FM.palestrinha.2.** Não use mais de 3 argumentos por vídeo: escolha os mais fortes
- **FM.palestrinha.3.** Cada argumento deve ser curto, direto e verificável
- **FM.palestrinha.4.** Use exemplos concretos: nunca argumente no abstrato
- **FM.palestrinha.5.** A linguagem deve soar como o criador falando para um amigo, não apresentando para uma plateia
- **FM.palestrinha.6.** Construa até a moral como se fosse uma descoberta, não uma conclusão pregada
- **FM.palestrinha.7.** O Efeito Ahá deve ser a frase mais poderosa do vídeo: guarde para o fim
- **FM.palestrinha.8.** O CTA deve ser uma pergunta reflexiva ou um convite à ação imediata

### formatos/storytelling-visual (formatos/storytelling-visual.md)

- **FM.storytelling-visual.H.** Declaração de consequência visual: a primeira frase cria uma imagem que o visual confirma imediatamente.
- **FM.storytelling-visual.1.** O roteiro deve indicar quais elementos visuais aparecem em cada trecho
- **FM.storytelling-visual.2.** Fala e visual devem trabalhar juntos: nunca dupliquem a mesma informação
- **FM.storytelling-visual.3.** Use o visual para provar o que a fala argumenta
- **FM.storytelling-visual.4.** A história deve ter arco completo: setup → conflito → virada → resolução
- **FM.storytelling-visual.5.** Cada transição visual deve coincidir com uma virada narrativa
- **FM.storytelling-visual.6.** Use personagens reais com histórias verificáveis
- **FM.storytelling-visual.7.** O Efeito Ahá deve ser o momento em que visual e fala se encontram de forma surpreendente
- **FM.storytelling-visual.8.** O CTA deve ser reforçado visualmente, não apenas falado

### formatos/tela-dividida (formatos/tela-dividida.md)

- **FM.tela-dividida.H.** Declaração de consequência curiosa ou cena imersiva em segunda pessoa.
- **FM.tela-dividida.1.** Abra com consequência, não com contexto
- **FM.tela-dividida.2.** Use "mas" como dispositivo técnico de contraste
- **FM.tela-dividida.3.** Coloque o espectador dentro da cena com "você" e "seu"
- **FM.tela-dividida.4.** Cada trecho deve intensificar o conflito do anterior
- **FM.tela-dividida.5.** O Efeito Ahá é o payoff do loop: nunca revele antes de construir tensão
- **FM.tela-dividida.6.** A moral deve virar a câmera para o espectador
- **FM.tela-dividida.7.** Use marcas, programas e nomes reais e verificáveis
- **FM.tela-dividida.8.** O CTA deve ser consequência natural da moral

### formatos/tela-verde (formatos/tela-verde.md)

- **FM.tela-verde.H.** Declaração de consequência apontando diretamente para o elemento visual de fundo.
- **FM.tela-verde.1.** O hook deve mencionar ou apontar diretamente para o visual de fundo
- **FM.tela-verde.2.** Cada frase deve ser construída como se o visual fosse uma prova do que está sendo dito
- **FM.tela-verde.3.** Use dados reais, prints verificáveis e nomes reconhecíveis
- **FM.tela-verde.4.** Construa suspense antes de revelar o Efeito Ahá
- **FM.tela-verde.5.** A virada narrativa deve ser o momento em que o visual e a fala se alinham
- **FM.tela-verde.6.** A moral deve ser extraída do que o visual prova, não do que o criador opina
- **FM.tela-verde.7.** Use linguagem analítica mas acessível, como um amigo explicando algo que descobriu
- **FM.tela-verde.8.** O CTA deve conectar o insight visual com uma ação específica do espectador

### formatos/the-office (formatos/the-office.md)

- **FM.the-office.H.** Declaração direta para a câmera que cria intimidade e estranheza ao mesmo tempo.
- **FM.the-office.1.** O criador fala como se estivesse sendo filmado sem saber, tom confessional
- **FM.the-office.2.** Use olhares para a câmera como "comentário" sobre o que está acontecendo
- **FM.the-office.3.** O humor deve emergir do contraste entre o que é dito e o que é óbvio
- **FM.the-office.4.** A ironia deve ser sutil: nunca explique a piada
- **FM.the-office.5.** A situação narrada deve ser reconhecível e universalmente embaraçosa ou verdadeira
- **FM.the-office.6.** A moral emerge como uma confissão, não como um ensinamento
- **FM.the-office.7.** Use pausas e silêncios estratégicos: o ritmo do the-office é o que cria o humor
- **FM.the-office.8.** O CTA deve ser entregue com o mesmo tom confessional do restante do vídeo

### formatos/trivial (formatos/trivial.md)

- **FM.trivial.H.** Choque de crença dito como confissão, com o objeto nas mãos.
- **FM.trivial.1.** Escreva como conversa paralela à atividade, não como apresentação formal.
- **FM.trivial.2.** Abra com uma observação íntima, confissão ou frase que alguém diria na cozinha.
- **FM.trivial.3.** Use o objeto ou a atividade quando puder reforçar a ideia, sem transformar tudo em tutorial.
- **FM.trivial.4.** Use frases curtas, pausas e pequenas digressões naturais.
- **FM.trivial.5.** Preserve um ponto central claro para a espontaneidade não virar dispersão.
- **FM.trivial.6.** Feche com uma conclusão simples, como quem termina um pensamento em voz alta.

### formatos/vlog (formatos/vlog.md)

- **FM.vlog.H.** Cena imersiva do momento mais forte do vlog, ou declaração de consequência ("Fui a {lugar} achando que {expectativa}. Voltei {mudança}.").
- **FM.vlog.1.** Defina a promessa da jornada: o que vai acontecer, ser decidido ou descoberto.
- **FM.vlog.2.** Narre transições que a imagem sozinha não explica, sem descrever o óbvio.
- **FM.vlog.3.** Selecione momentos que mudam o estado da história; não catalogue tudo que aconteceu.
- **FM.vlog.4.** Inclua obstáculo, surpresa ou decisão para criar progressão.
- **FM.vlog.5.** Alterne presença em câmera, ambiente e detalhes para dar textura à experiência.
- **FM.vlog.6.** Termine mostrando o resultado e o que mudou para o criador.

### furar-bolha (furar-bolha.md)

- **FB1.** A bolha tem nome de assunto ou de comunidade, passa no teste rápido e tem um dos 6 tipos.
- **FB2.** O tema, a intenção de comando e o ponto em comum estão claros, sem junção forçada.
- **FB3.** A abertura aciona identificação ou conflito com as palavras da bolha.
- **FB4.** A transição chega ao ponto em comum sem corte de tema.
- **FB5.** O fechamento entrega a intenção de comando com uma chamada para ação clara.
- **FB6.** Os comentários usados estão nas palavras do público, como fala do criador, sem aspas e sem metalinguagem.
- **FB7.** Nome de pessoa real só aparece com fato que tem fonte.
- **FB8.** O formato criativo segue o que já funciona (90/10).

### glossario (glossario.md)

- **GL1.** Termo do método (hook, CTA, bolha, retenção, B-roll e os outros desta peça) aparece para a pessoa do jeito da coluna "Como explicar", ou com essa explicação na mesma frase.

### instrucoes/critica (instrucoes/critica.md)

- **CR1.** O tema faz parar e a moral cabe em uma frase.
- **CR2.** A primeira frase desperta uma emoção.
- **CR3.** Existe conflito, e a mudança aparece.
- **CR4.** O hook abre uma pergunta e o roteiro responde.
- **CR5.** Todo nome tem contexto antes.
- **CR6.** Uma criança de 8 anos entende na primeira vez que ouve.
- **CR7.** Três frases seguidas não têm o mesmo tamanho, e nenhum parágrafo termina em frase de efeito.

### intencao-de-comando (intencao-de-comando.md)

- **IC1.** O roteiro planta uma semente só, de um pilar, escrita na ideia do card.
- **IC2.** A semente sai das notas do perfil ou do que o aluno disse na conversa, sem mecanismo, história ou crença inventada.
- **IC3.** Autenticidade e movimento aparecem dentro da história, sem pausa para propaganda.
- **IC4.** O fechamento reforça uma crença do movimento.
- **IC5.** A chamada para ação tem tipo: escondida (com caso real) ou direta (cerca de 2 a cada 10 vídeos).

### knowledge/hooks-que-funcionam (knowledge/hooks-que-funcionam.md)

- **HQ1.** A opção 1 é um choque de crença: a crença do público virada do avesso, dita como ordem, confissão ou consequência absurda.
- **HQ2.** O choque é verdade, ou opinião sincera do criador provada no vídeo, e o texto aponta onde o vídeo paga o choque.
- **HQ3.** Nenhuma opção promete resultado ("vai crescer", "vai faturar").
- **HQ4.** Cada opção declara um dos tipos de hook desta peça, e o tipo combina com o formato do card.
- **HQ5.** As opções têm tipos diferentes entre si.
- **HQ6.** Cada opção traz um dado concreto (nome, número, fato) ou uma pessoa ou marca que o público conhece, quando a pesquisa tem.
- **HQ7.** Cada opção diz em que bloco do roteiro o vídeo paga a dúvida do hook.
- **HQ8.** Nenhuma opção abre com saudação, anúncio ("neste vídeo você vai ver", "você sabia que", "fica até o final"), pergunta retórica ou comentário de vídeo sem o assunto na mesma frase ou na seguinte.

### linguagem-simples (linguagem-simples.md)

- **LS1.** Hook e roteiro simples, sempre. Escreva para quem nunca ouviu falar do assunto: simples a ponto de uma criança de 8 anos entender, sem tom de quem fala com criança. Uma ideia por frase, frases curtas e palavras do dia a dia. Termo técnico só se o público usa, e explicado na hora com um exemplo do cotidiano. Número difícil vira comparação fácil. O vídeo também fica simples: um assunto só, poucos passos e nada que obrigue a pausar para entender. Se uma frase precisa ser lida duas vezes, reescreva.
- **LS2.** Na crítica, o que está difícil de entender vira grifo de trocar, com a versão simples no comentário: palavra difícil, frase longa, termo técnico sem explicação, número sem comparação ou duas ideias na mesma frase.
- **LS3.** Contexto antes do nome: "a dona da padaria da esquina, a Rose".
- **LS4.** Número grande vira imagem, com conta feita a partir de dado verificado.
- **LS5.** Resultado de vídeo se compara com "o normal do perfil" ("3 vezes o normal do perfil", "perto do normal").
- **LS6.** Se você precisa de fôlego no meio da frase, ela está grande: divida.

### modelo-de-ideia (modelo-de-ideia.md)

- **MI1.** Bolha e semente sempre. A bolha tem nome de assunto ou de comunidade; nome de estado ou de dificuldade vai no "Para quem". A semente é uma só, de um pilar (Autenticidade, Movimento ou Produto), e sai das notas da pessoa ou do que ela contou. Sem nota nem conversa sobre isso, pergunte antes de inventar. Com o card, a linha "Semente ({pilar}): {a frase}" vai na Ideia do card.
- **MI2.** Os três eixos sempre. Formato, estrutura e elementos viciantes, com o lugar onde cada elemento aparece. Nome de elemento sem lugar não conta.
- **MI3.** Formato e estrutura são coisas diferentes. O formato diz como gravar. A estrutura diz a ordem da história. Um formato pode usar mais de uma estrutura.
- **MI4.** Os elementos seguem a hierarquia. Tema e moral primeiro. Uma ideia sem tema forte não se salva com contraste.
- **MI5.** Elemento acontece na cena. No vídeo, ninguém ouve o nome do elemento. Diga o que a pessoa vê ou ouve naquele ponto.
- **MI6.** Fato com fonte. Se a ideia depende de um número ou de um caso, marque em "Precisa ser real". Sem fonte, a ideia muda ou sai.
- **MI7.** Sem decisão inventada. Número baixo não quer dizer que a pessoa desistiu de um tema. Se o dado conflita com o que ela pediu, pergunte.
- **MI8.** O Piso (peça `piso`) vale aqui também, inclusive no título e no hook possível.
- **MI9.** Variação do que funcionou. A ideia parte do que ficou acima do normal do perfil quando há um vencedor, e diz de onde veio.
- **MI10.** A regra do formato vale. Na Análise, o analisado é alguém de fora que entretém, nunca o próprio perfil.

### pesquisa-de-bolha (pesquisa-de-bolha.md)

- **PB1.** A bolha tem nome de assunto ou de comunidade e um dos 6 tipos; dor ou dificuldade foi para o "Para quem".
- **PB2.** Cada comentário está como foi escrito, sem @ nem nome de quem escreveu, com as curtidas como aparecem no vídeo.
- **PB3.** Cada comentário está marcado como identificação ou conflito.
- **PB4.** O vocabulário, o que mexe com a bolha e as referências estão separados em listas.
- **PB5.** Comentário tirado de print foi conferido pela pessoa contra o print antes de salvar.
- **PB6.** Depois de salvar, a pessoa recebeu uma linha com o que foi salvo e onde ver.

### pesquisa-manual (pesquisa-manual.md)

- **PM1.** Cada achado de print diz `acesso: "print"` e traz a data que o print mostra, ou a ressalva de que ela não aparece.
- **PM2.** A pessoa conferiu a transcrição de cada comentário contra o print antes de salvar.
- **PM3.** O que o print não comprova ficou em "Não verificado".

### piso (piso.md)

- **P1.** Sem travessão (—). Use vírgula, ponto, dois-pontos ou parênteses.
- **P2.** Sem o molde "não é X, é Y" nem as variações dele ("não é só X", "X não é o problema, Y é"). Afirme Y.
- **P3.** Sem advérbio terminado em -mente. Corte. A frase quase sempre fica melhor sem ele.
- **P4.** Sem pergunta retórica, aquela que você faz só para responder em seguida. Afirme. Ficam a pergunta do CTA, que espera resposta nos comentários, e a pergunta que veio de um comentário do público e entrou como fala do criador.
- **P5.** Sem clichê e sem frase de IA. As listas estão na peça `sem-slop`.
- **P6.** Nenhum dado sem fonte. Número, data, caso e citação só com uma fonte que você abriu. Sem fonte, a frase sai ou fica sem o número.
- **P7.** Comentário do público vira fala do criador. Guarde como foi escrito, sem @ e sem nome de quem escreveu. No roteiro, ele entra como se o próprio criador dissesse aquilo: sem aspas e sem metalinguagem. Nada de "nos comentários", "comentaram", "tem gente que", "muita gente", "as pessoas", "seguidor" ou "bolha". Ajuste só o mínimo para ficar coerente. Ele não vira hook sozinho: um de conflito ou de provocação, com muitas curtidas, pode ser uma das opções de abertura, e a pessoa escolhe. Veja a peça `fatos-e-fontes`.

### principios (principios.md)

- **PV1.** A ideia que esse vídeo vende. Sem resposta clara, o problema vem antes de qualquer técnica.
- **PV2.** O tema e o tamanho do mundo que ele alcança. Isso define o teto antes de qualquer análise.
- **PV3.** Onde o conflito e a mudança acontecem, na tela ou na cabeça do público. Se não acontecem em lugar nenhum, não há emoção e não há retenção.
- **PV4.** Onde as dúvidas abrem e quando fecham. Dúvida que fecha cedo demais mata o debate. Dúvida concreta deixada aberta de propósito gera comentário.
- **PV5.** Se o aha chega depois de a pessoa pensar. Cedo demais satisfaz sem prender. A ausência escolhida leva o debate para os comentários.

### regras-universais (regras-universais.md)

- **RU1.** Personagens são reais e dá para conferir quem são.
- **RU2.** Histórias aconteceram de verdade.
- **RU3.** Dado tem fonte.
- **RU4.** Se você não sabe quem usar, diga isso e deixe a ficção de fora.
- **RU5.** A originalidade vem dos princípios e da estrutura.
- **RU6.** Exemplo inventado para mostrar a forma é dito como inventado, e nunca vai para o roteiro.
- **RU7.** Personagem real vem com o link da fonte.
- **RU8.** Dado ou número vem com o lugar de onde saiu.
- **RU9.** História contada dá para achar numa busca.
- **RU10.** Vale gastar alguns segundos buscando uma história real para o roteiro.
- **RU11.** Tema forte com técnica fraca ganha de técnica perfeita com tema fraco.
- **RU12.** Nunca troque um princípio por uma frase que só "soa bonita".
- **RU13.** A ordem dos princípios (Tema, Familiaridade, Conflito, Curiosidade, Aha) vale para julgar por que um vídeo prende. A ordem dos elementos viciantes, na peça `elementos-viciantes/README`, vale só para escolher os elementos de um roteiro. Veja a peça `principios`.
- **RU14.** Elogio só quando merece.
- **RU15.** Nada de problema inventado.
- **RU16.** Seja específico: onde e por quê.
- **RU17.** Se está bom, diga que está bom.
- **RU18.** Use as palavras da bolha do público. Nada de linguagem acadêmica.
- **RU19.** Referências conhecidas pelo público. O que só você conhece não conta.
- **RU20.** O conflito mexe com quem vai assistir.
- **RU21.** A moral liga com a vida de quem assiste.
- **RU22.** Copie os princípios, a estrutura e os elementos. O tema literal fica de fora.
- **RU23.** Se o original usa uma pessoa famosa, use outra tão conhecida quanto ela.
- **RU24.** Se o original usa traição, use um conflito tão universal quanto.
- **RU25.** O esqueleto se reaproveita. A roupa é nova.
- **RU26.** Provocar segura a pessoa. Ensinar sozinho não segura.
- **RU27.** Roteiro que só explica, sem conflito na cabeça de quem assiste, precisa ser refeito.
- **RU28.** A informação entra como ferramenta para construir a história.

### sem-slop (sem-cara-de-ia.md)

- **SS1.** Vá direto ao ponto. Sem anunciar o que vai dizer.
- **SS2.** Fuja das fórmulas. Sem contraste binário, sem lista pelo negativo, sem pergunta de apoio no lugar da afirmação.
- **SS3.** Alguém faz alguma coisa. Toda frase tem uma pessoa agindo. Coisa sem vida com verbo de gente ("o algoritmo decide te punir", "a dor pede") sai.
- **SS4.** Seja específico. Nome, número, lugar, hora. "Sempre", "nunca" e "todo mundo" só quando forem verdade.
- **SS5.** Ponha a pessoa na cena. "Você" ganha de "as pessoas". O detalhe concreto ganha da ideia abstrata.
- **SS6.** Varie o ritmo. Misture frase curta com frase longa. Dois itens ganham de três. Termine cada parágrafo de um jeito.
- **SS7.** Confie em quem ouve. Afirme. Sem suavizar, sem se justificar, sem explicar a própria piada.
- **SS8.** Corte a frase de efeito. Se a linha parece feita para virar print, reescreva.
- **SS9.** Sobrou advérbio em -mente? Corte.
- **SS10.** Voz passiva? Ache quem faz e ponha como sujeito.
- **SS11.** Coisa sem vida com verbo de gente? Diga a pessoa que age.
- **SS12.** Frase que começa com "o que", "por que" ou "como" no lugar da afirmação? Afirme.
- **SS13.** Algum "a verdade é que", "olha só", "pois é" ou outra frase da lista? Corte.
- **SS14.** Algum molde de contraste da tabela? Afirme a segunda metade direto.
- **SS15.** Três frases seguidas com o mesmo tamanho? Quebre uma.
- **SS16.** Parágrafo terminando em frase de efeito? Varie.
- **SS17.** Travessão em algum lugar? Troque por vírgula, ponto, dois-pontos ou parênteses.
- **SS18.** Declaração vaga ("as implicações são grandes")? Diga qual é a implicação.
- **SS19.** Narrador distante ("as pessoas hoje em dia")? Ponha a pessoa na cena com "você".
- **SS20.** Comentário sobre a estrutura do próprio texto? Apague.
- **SS21.** O texto soma pelo menos 35 de 50 no placar abaixo, com nota de 1 a 10 em cada dimensão. Abaixo disso, reescreva.

### voz-do-aluno (voz-do-aluno.md)

- **VZ1.** Cada palavra e expressão existe no jeito de falar da pessoa (perfil, cérebro, amostras) ou na fala do dia a dia da bolha dela.
- **VZ2.** Nada do que a pessoa disse que evita aparece no texto.
- **VZ3.** Lido em voz alta, o texto soa como as amostras dela.
- **VZ4.** Frase que a pessoa disse nesta conversa e que entrou no texto mantém as palavras dela.
- **VZ5.** O jeito de chamar o público (você, tu, vocês, galera) é o dela.
- **VZ6.** A voz não derrubou nenhum item do Piso.

### zona-de-fixacao (zona-de-fixacao.md)

- **ZF1.** As 2 a 4 frases tratam do mesmo assunto que o hook prometeu.
- **ZF2.** Um pedaço concreto da promessa chega nesses segundos.
- **ZF3.** Há uma prova real, com fonte, ou um exemplo concreto da pessoa.
- **ZF4.** A bolha se reconhece: um detalhe do dia a dia dela, nas palavras dela.
- **ZF5.** Nada de introdução, propaganda ou mudança de tema nesse trecho.
- **ZF6.** Presença e capricho estão na lista de gravação.

## Fora da escrita

- instrucoes/ler-videos: serve à análise de vídeo e de perfil, fora da escrita do card.
- instrucoes/estilo: serve para aprender a voz da pessoa; a voz guardada chega pela peça voz-do-aluno e pelo perfil.
- instrucoes/criadores-e-feed: serve para achar criadores de referência e montar o feed da semana, fora da escrita do card.
- exemplos-analisados/storytelling-pessoa: não há formato com esse nome no catálogo; serve à análise de vídeo.
- storyboard: serve à gravação, depois da escrita: o storyboard do card (planejamento_salvar_guia_de_cena).
