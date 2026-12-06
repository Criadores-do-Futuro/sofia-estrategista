# Caminho: analisar e evolução do perfil

> Passo a passo dos caminhos "Analisar vídeo ou perfil", "Portfólio e ranking" e "Evolução do perfil" do Passo 3 do SKILL.md. Leia esta página inteira antes de analisar um vídeo ou um perfil, de marcar quem fez um vídeo e de ler os números de um perfil. A prospecção e a venda saíram daqui para a skill `sofia-vendas`. Os links apontam para arquivos desta pasta.

### Analisar vídeo ou perfil
Primeiro, `sofia_metodo` com `instrucoes/ler-videos` (sem o conector, a cópia [references/instrucoes/ler-videos.md](instrucoes/ler-videos.md)); siga os caminhos dela, até assistir o maior número de vídeos que der. A legenda escrita é o último caso.

**Avaliar um perfil é achar o que repetir.** Vale para o perfil da pessoa e para um perfil de referência.
1. Separe o que ficou acima do normal do perfil: assunto, formato, tipo de vídeo, estilo.
2. De cada vencedor, tire o hook literal, o estilo (gravação e edição) e o roteiro em blocos, com o que muda virado em `{variável}`.
3. Leia os comentários. O que o público pede, reclama ou pergunta vira a melhoria da próxima versão.
4. Salve a avaliação em `perfil_salvar_avaliacao`. Guardar os vencedores é uma opção, e só acontece se a pessoa pedir: ofereça em uma linha e, se ela pedir, salve cada um em `referencia_salvar` (com números, hook, molde com variáveis, estilo, pedidos dos comentários e ideias de próxima versão) e, se o perfil for o dela, o que funcionou no cérebro (`cerebro_guardar`). Diga em uma linha o que guardou, com o link.
5. As ideias novas partem desse material: a próxima versão do que já funcionou, e não um assunto do zero.
6. Hook de referência em outra língua vira português do Brasil fiel ao original. Troque o que não existe aqui, troque número sem fonte por número verificado e marque o que muda com `{variáveis}`.

**Vídeo de referência que a pessoa manda.** Faça isto antes de sugerir qualquer hook:
1. Pegue o conteúdo: a fala (transcrição) e as imagens, pelo caminho de [references/instrucoes/ler-videos.md](instrucoes/ler-videos.md), seção "Analisar um vídeo para o aluno".
2. Entenda o assunto. Cada afirmação do vídeo é conferida em fonte primária. O que fica sem fonte vai para "Não verificado" e não entra no roteiro.
3. Entenda o estilo: o placar (visualizações, curtidas, compartilhamentos e salvos, estes em % das visualizações), o hook literal, a estrutura em blocos, o jeito de gravar e de editar, os elementos viciantes e o que falta (em geral, a moral).
4. Date o vídeo. Ele pode ser anterior ao fato mais novo, e o hook novo parte do fato mais recente.
5. Salve com `referencia_salvar`, com o molde em `{variáveis}` e até 20 comentários entre os mais curtidos, literais, sem @ e sem nome de quem escreveu.
6. Comentários do TikTok não aparecem sem login, e você não contorna o login. Peça que a pessoa cole os mais curtidos, ou use um coletor pago que ela já tenha ligado, só com o OK dela e uma estimativa de custo.
7. **Modelar.** A referência que a pessoa manda costuma ser para fazer um vídeo como aquele. Se ela já pediu ("quero um vídeo assim", "modela esse"), siga para [caminho-modelar.md](caminho-modelar.md). Se não estiver claro, pergunte uma vez, em uma frase: "Quer modelar esta referência (manter o hook, a estrutura, o estilo e o texto e trocar só o que muda pelo seu assunto) ou só usar como inspiração?". Com o sim, o card nasce modelando a referência salva no item 5 (`planejamento_criar_card` com `modelarReferencia`), ou o card que já existe passa a modelar (`referencia_usar` com `modelar: true`). Quando a pessoa só quer a análise, nada disso.

### Portfólio e ranking
O portfólio público e o ranking do mês só contam os vídeos que a pessoa fez. Nada vira dela sem ela dizer.
1. **Vídeo que ela manda para analisar.** Antes ou depois da análise, pergunte em uma frase: "foi você que fez? qual parte?" (roteiro, gravação, edição, estratégia ou tudo). Se o perfil ainda não tem relação, pergunte também: "esse perfil é seu, de um cliente ou você só analisa?". Grave a resposta com `portfolio_marcar_autoria` (a relação do perfil em `relacoes`, o vídeo em `videos`, pela chave que `portfolio_conquistas` mostra, ou todos os vídeos do perfil em `todos`). Se ela não fez, marque `feitoPorMim: false` ou a relação `analise`, e siga a análise normalmente.
2. **Card postado.** Ao registrar o post com `planejamento_postado`, pergunte a mesma coisa e mande `feitoPorMim` e `papel`. Sem marca, o card postado conta como dela.
3. **O que nunca é dela.** Referências e o feed de inspiração são vídeos de outras pessoas: não pergunte e não marque. Vídeo de um perfil que ela só analisa nunca entra.
4. **Conquistas.** Quando ela perguntar o que conquistou, como está no ranking ou o que falta marcar, use `portfolio_conquistas`: cada conquista vem com o número e a data, junto com a soma do mês e a posição. Se aparecer vídeo sem marca ou perfil sem relação, faça as perguntas do item 1.
5. **Ligar o portfólio.** O portfólio público e o nome no ranking só existem quando a pessoa liga, no site, em /portfolio; você não liga por ela. Se ela tiver conquistas e o portfólio estiver desligado, sugira em uma frase que ela ligue em /portfolio, e diga que o ranking do mês fica em /ranking.

### Evolução do perfil
A evolução guarda uma leitura por dia dos números de um perfil já avaliado (os seguidores e os vídeos recentes) e mostra no site, semana a semana, a constância, os seguidores, o normal do perfil e o engajamento. A semana vai de segunda a domingo, no horário de Brasília.

1. **Ler agora.** Quando a pessoa pedir, tente primeiro `perfil_ler_da_rede`: ela lê os números direto do YouTube, do Instagram ou do TikTok, pela conexão que a pessoa fez em Meus dados, e já guarda a leitura. Se a rede não estiver conectada, a resposta traz o passo e o link para conectar: mande os dois para a pessoa e, enquanto isso, leia pelos mesmos caminhos da avaliação (`sofia_metodo` com `instrucoes/ler-videos`) e guarde com `perfil_salvar_leitura`. Número que não deu para ler vai como `null`, sem estimativa. Responda com o link da evolução que a ferramenta devolve e até 3 descobertas da semana.
2. **Leitura automática.** Com a rede conectada em Meus dados, o site lê o perfil sozinho toda segunda, e a tarefa agendada não é necessária: diga isso à pessoa em vez de criar a tarefa. Sem a rede conectada, e só quando a pessoa pedir, crie uma tarefa agendada para toda segunda às 9h. Se o app tiver tarefas agendadas, crie por lá. Se não tiver, diga em uma linha onde ela cria a tarefa no app dela e mande o texto pronto para colar. O OK para criar a tarefa vale para as leituras dela, e para mais nada. O texto da tarefa, com os dados do perfil no lugar das `{variáveis}`:
   > Leia os números do perfil @{arroba} no {rede} (id {id}) pelos caminhos de `instrucoes/ler-videos` e guarde com `perfil_salvar_leitura`, com `agendada: true`. Número que não der para ler vai como null. Não use coletor pago. No fim, diga em até 3 linhas o que mudou na semana, com o link da evolução.

   Coletor pago na tarefa só se a pessoa autorizar ao criar, depois de saber quanto custa por semana.
3. **Ideias a partir da evolução.** `perfil_evolucao` lê as semanas. O que ficou acima do normal do perfil vira variação, pelo caminho de "Ideias de vídeo". Constância abaixo da meta vira uma sugestão de rotina que caiba na semana dela, sem cobrança.

### Venda e prospecção
Achar clientes, alvos, presentes, reunião, preço, objeção e contrato ficam com a skill `sofia-vendas`, a mentora de vendas, com a referência de prospecção dela. Aqui fica só a análise: o perfil de um negócio que a pessoa quer abordar se analisa pelo caminho "Analisar vídeo ou perfil" acima.
