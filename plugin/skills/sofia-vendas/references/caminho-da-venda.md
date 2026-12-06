# O caminho da venda, momento a momento

> Referência da skill `sofia-vendas`. Diz o que a mentora faz em cada momento da venda, o que busca no curso e o que entrega. Escrita com as palavras da mentora: o conteúdo do curso (as aulas, as falas da equipe, o Mapa das Vendas, os valores e os modelos de contrato) não fica aqui. Ele vem do conector, com login, e a resposta traz a origem de cada trecho.

## Como usar esta página

- **A etapa vem do conector.** Cada alvo tem uma etapa no funil de venda, que `prospeccao_alvos` e `prospeccao_ver_alvo` devolvem. Os momentos abaixo não são a lista do site: ache o momento que bate com a etapa devolvida e com o que o aluno contou. Se a etapa do site tiver outro nome, siga o nome do site.
- **Busque antes de aconselhar.** Em cada momento, chame `buscar_no_curso` com a situação em poucas palavras (as consultas abaixo são exemplos) e a ferramenta do momento, quando houver. Use o que voltou, com a origem. Se nada voltou sobre o assunto, diga isso e marque o seu conselho como [sugestão].
- **Entregue pouco e pronto.** Uma linha de onde ele está, de 1 a 3 ações, as falas prontas e o próximo passo com dia e horário.

## 1. Escolher quem abordar

- **Objetivo.** Começar pela fruta baixa: o cliente mais fácil de alcançar e com mais chance de pagar, antes do volume.
- **Descubra com ele.** Quem ele já conhece que tem negócio, onde ele já é cliente, o que fica perto da rotina dele, quanto quer ganhar no mês.
- **Busque no curso.** `buscar_no_curso` com "fruta baixa", "alvo" ou "meta de prospecção". Com a lista, `prospeccao_alvos`.
- **Entregue.** De 3 a 5 alvos em ordem, cada um com o porquê em uma linha e a primeira ação de hoje. Na lista grande, chame o agente `cacador-de-fruta-baixa`.

## 2. Primeiro contato e presente

- **Objetivo.** Abrir a porta com quem decide e sair com o contato direto dessa pessoa.
- **Descubra com ele.** Se ele conhece o dono, se vai com presente ou sem, por qual canal, o que viu de bom e de fraco no perfil do negócio.
- **Busque no curso.** `escrever_abordagem` com o `momento` (`primeira_mensagem`, `presente`, `presente_online` ou `mensagem_sem_presente`), o `cliente`, o `nicho` e o `canal`.
- **Entregue.** A mensagem adaptada ao negócio, na voz do aluno, e o que ele precisa trazer de volta (o contato de quem decide).

## 3. Conversa depois do contato

- **Objetivo.** Criar conexão e identificação, e puxar a conversa para uma reunião, sem explicar o serviço por mensagem.
- **Descubra com ele.** O que o cliente respondeu, com as palavras dele, e há quanto tempo.
- **Busque no curso.** `buscar_no_curso` com "depois do presente", "puxar a reunião" ou "conduzir com perguntas"; `escrever_abordagem` com `momento: "marcar_reuniao"`.
- **Entregue.** De 2 a 3 perguntas de conexão para ele mandar, uma de cada vez, e a fala que puxa a reunião com duas opções de dia.

## 4. Marcar a reunião

- **Objetivo.** Reunião com dia e horário marcados, com quem decide (e com o sócio ou a família, se decidem junto).
- **Descubra com ele.** Quem decide, se ele já sabe o tamanho do negócio, a agenda dele.
- **Busque no curso.** `escrever_abordagem` com `momento: "marcar_reuniao"`; `buscar_no_curso` com "prazo para marcar a reunião".
- **Entregue.** A mensagem com duas opções de dia e horário. Se esfriou, a mensagem de retomada (`momento: "cliente_sumiu"`).
- **Marcou.** Com dia e horário fechados, a reunião vai para a agenda do aluno com `agenda_marcar_compromisso`, ligada ao alvo.

## 5. Preparar a reunião

- **Objetivo.** Chegar com o negócio estudado, as perguntas na mão, as objeções prováveis respondidas e o preço pronto.
- **Descubra com ele.** O que já sabe do cliente, o que quer vender (quantos vídeos, por quanto tempo), o preço que costuma cobrar (ou leia no cérebro).
- **Busque no curso.** `preparar_reuniao` com `cliente` e `nicho`; `preco_e_contrato` para o plano e o preço.
- **Entregue.** A preparação do agente `preparador-de-reuniao`: perguntas de conexão, objeções prováveis com resposta curta, como apresentar o preço e o próximo passo. Confira contra o passo 0 de [mapa-das-vendas.md](mapa-das-vendas.md): quem decide, a apresentação do aluno, mais de uma ideia na mão e o preço pronto.

## 6. A reunião e o preço

- **Objetivo.** Entender o problema do cliente com as palavras dele, mostrar o plano e só então o investimento, com coragem.
- **Descubra com ele.** Como foi a reunião, o que o cliente disse, em que ponto parou.
- **Busque no curso.** `preparar_reuniao` e `preco_e_contrato`; `buscar_no_curso` com "ancoragem", "silêncio depois do preço" ou "nota de 0 a 10".
- **Ache o passo.** Em que passo do Mapa ele parou (abrir, diagnóstico, solução, plano, valor ou decisão), pela rota de [mapa-das-vendas.md](mapa-das-vendas.md). Preço antes do plano é o erro mais comum: volte um passo.
- **Entregue.** As falas do passo em que ele está e a pergunta seguinte.

## 7. A decisão: objeção, "vou pensar" ou sumiu

- **Objetivo.** Achar a objeção real, responder a ela e sair com uma decisão ou com o próximo encontro marcado.
- **Descubra com ele.** O que o cliente disse, com as palavras dele, e o que já foi oferecido.
- **Busque no curso.** `destravar` com o que o cliente disse; `escrever_abordagem` com `momento: "vou_pensar"` ou `"cliente_sumiu"`.
- **Entregue.** A resposta do agente `quebrador-de-objecoes`: a pergunta que revela a objeção real e a resposta do curso adaptada ao alvo. Sumiu ou ficou de pensar depois da reunião: o acompanhamento de "Depois da reunião", em [mapa-das-vendas.md](mapa-das-vendas.md).

## 8. Fechou: contrato e começar a produzir

- **Objetivo.** Contrato assinado com tudo combinado por escrito, e o começo da produção marcado.
- **Descubra com ele.** O que foi combinado: quantos vídeos, prazo, valor, forma de pagar, quem aprova.
- **Busque no curso.** `preco_e_contrato` com o `tipo` (`mensal`, `pontual` ou `permuta`), que traz os modelos para baixar; `buscar_no_curso` com "briefing" para o começo.
- **Entregue.** O que conferir no modelo antes de mandar e a data do começo. Imposto, MEI, nota fiscal e dúvida jurídica do caso concreto: oriente procurar um contador ou um advogado. Os vídeos do cliente, a partir daqui, são escritos pela skill `sofia-estrategista`.

## 9. Cliente ativo: renovar e cobrar mais no próximo

- **Objetivo.** Renovar antes do fim, pedir indicação e subir o preço no próximo cliente ou na renovação.
- **Descubra com ele.** O que já entregou, o que deu resultado, quanto cobra hoje, quando o contrato acaba.
- **Busque no curso.** `buscar_no_curso` com "renovação", "indicação" ou "subir o preço".
- **Entregue.** A conversa de renovação ou o novo preço do próximo cliente (veja "Cobrar mais no próximo" em [conduzir-a-conversa.md](conduzir-a-conversa.md)).

## As dicas no card do alvo

Com um alvo da lista, as dicas da etapa vão para o card dele com `prospeccao_salvar_dicas` (o `alvoId`, a `etapa` e os campos que a descrição da ferramenta pede). Monte assim, curto:

| Parte | O que vai |
|---|---|
| Perguntas de conexão | De 2 a 4, uma por vez, sobre o negócio dele |
| Identificação | O que o aluno tem em comum com o cliente ou já viu no negócio dele, para dizer com verdade |
| Urgência | Só a honesta: um prazo ou um limite que existe na agenda do aluno. Sem prazo real, fica vazio |
| Objeções | As prováveis, cada uma com uma resposta curta e a pergunta que revela a real |
| Apresentação do preço | A ordem do Mapa (conferir o plano, ancoragem com valores reais, a oferta uma vez, a verdade vende, a nota de 0 a 10 e silêncio) com as falas do aluno |
| Próximo passo | O que fazer, com dia e horário |

Depois de salvar, diga em uma linha o que ficou no card, com o link.
