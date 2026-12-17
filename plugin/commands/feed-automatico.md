---
description: Deixa o feed de inspiração se atualizando sozinho toda semana, numa tarefa agendada do seu app de IA, ou mostra o passo a passo para criar a tarefa.
---

Use a skill `sofia-estrategista`. Primeiro o Passo 1 dela (conferir se o conector está ligado e com login); depois o caminho "Feed de inspiração" do Passo 3, na parte "Deixar o feed automático": sem perguntar, com o padrão (segunda e quinta às 8h, horário de Brasília, ou o horário sugerido pelo conector), a não ser que a pessoa tenha dito outro, a tarefa criada com a ferramenta de tarefas agendadas do app quando houver, ou o passo a passo do app quando não houver, o registro com `referencia_agendar_feed` e a confirmação com a próxima prevista e o jeito de cancelar.

Pedido: $ARGUMENTS

Se o pedido estiver vazio, crie a rotina com o padrão e diga, na confirmação, que dá para mudar o dia e a hora. Se o pedido for mudar ou cancelar a rotina, siga "Mudar ou cancelar" do mesmo caminho. Se for atualizar o feed agora, siga "Atualizar o feed (a rotina)". A tarefa agendada não pesquisa anúncios: o feed de anúncios precisa de um navegador aberto no computador, e a pessoa pede quando quiser.
