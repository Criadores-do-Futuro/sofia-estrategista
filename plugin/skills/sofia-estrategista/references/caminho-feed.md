# Caminho: o feed de inspiração

> Detalhe do caminho "Feed de inspiração" do Passo 3 do [SKILL.md](../SKILL.md). Com o conector ligado, a peça `instrucoes/criadores-e-feed` do `sofia_metodo` é a versão mais nova das regras do feed; a cópia dela está em [instrucoes/criadores-e-feed.md](instrucoes/criadores-e-feed.md).

### Feed de inspiração

O feed fica no site, na página `/feed`: os vídeos mais vistos da semana dos criadores que a pessoa monitora, com o hook e o roteiro, para ela se inspirar. Tudo aqui precisa do conector com login. Sem o conector, diga em uma frase que o feed mora no site e precisa do conector ligado (veja "Como ligar" no SKILL.md).

Achar criadores e escolher quais monitorar seguem a peça `instrucoes/criadores-e-feed`. Este caminho cobre duas coisas: atualizar o feed agora e deixar o feed atualizando sozinho toda semana.

#### Atualizar o feed (a rotina)

Os mesmos passos valem quando a pessoa pede e quando a tarefa agendada dispara. Repetir não estraga nada: o vídeo que já está no feed fica de fora, e o mesmo link salvo de novo só é atualizado.

1. `referencia_criadores` com `monitorados: true`. A resposta traz os criadores, a última atualização do feed e a rotina agendada, se houver. Sem nenhum monitorado: na conversa, ofereça achar e escolher os criadores; na tarefa agendada, pare com a nota do passo 8.
2. `referencia_feed`, para ver os links que já estão no feed nesta semana. Eles ficam de fora desta rodada.
3. De cada criador, ache os vídeos que saíram nos últimos 7 dias e fique com os 2 ou 3 de mais views. Teto da rodada: 20 vídeos. Criador sem vídeo novo fica de fora.
4. Leia cada vídeo como uma referência, pela peça `instrucoes/ler-videos` (ou [instrucoes/ler-videos.md](instrucoes/ler-videos.md)): o hook literal e com {keywords}, a transcrição por partes e os números com a fonte e a data. O que não deu para ler fica vazio, sem estimativa.
5. Salve com `referencia_salvar_feed`, de 10 em 10, os mais vistos primeiro. Salvar marca a última atualização do feed no site.
6. Nenhum vídeo novo em nenhum criador: chame `referencia_agendar_feed` com `acao: "nada-novo"`, para o site saber que o feed foi conferido.
7. Feche com quantos vídeos entraram, o link do feed e, em até 5 linhas, o que vale copiar da semana (hook, formato, assunto).
8. Faltou o conector, o login, a rede (a página pediu login) ou o acesso a um vídeo: pare ali e deixe uma nota curta com o que faltou e o que a pessoa faz para resolver.

Nada contorna login nem captcha, e coletor pago fica de fora. Na tarefa agendada, ninguém está olhando: nenhuma pergunta, nenhuma escolha deixada para a pessoa. Termine sempre com o resumo do passo 7 ou com a nota do passo 8.

#### Deixar o feed automático

A pessoa pede (o botão "Atualizar sozinho toda semana" do feed traz o pedido pronto, ou o atalho `/sofia-estrategista:feed-automatico`). Quem dispara a tarefa é o app de IA dela; o site só guarda o que ficou agendado e mostra no feed a última atualização e a próxima prevista.

1. **Uma pergunta só, com a sugestão pronta:** "Posso deixar duas vezes por semana, na segunda e na quinta às 8h (horário de Brasília)?" Aceite um dia só, outros dias ou outra hora. Antes, confira com `referencia_criadores` que existe criador monitorado; sem nenhum, ajude a escolher primeiro.
2. **Veja em que app a conversa está** (pelo contexto, ou pelo `onde_estou`, que diz onde a pessoa usa a Sofia). Na dúvida, pergunte em uma frase.
3. **Se esta conversa tem uma ferramenta para criar tarefa agendada que continua depois que a conversa fecha, crie a tarefa com ela.** Olhe as ferramentas que você tem: o nome muda de app para app (algo como criar tarefa agendada, `create_scheduled_task`, ou criar gatilho, `create_trigger`). Lembrete que só vale enquanto a sessão está aberta (o `/loop` e o `CronCreate` do Claude Code) não serve: ele para quando a conversa fecha e vence em 30 dias. A tarefa leva:
   - nome: "Feed da Sofia";
   - o texto: o pedido da tarefa, no fim deste arquivo, inteiro;
   - o horário: na forma que a ferramenta pede. Em cron, segunda e quinta às 8h de Brasília é `CRON_TZ=America/Sao_Paulo 0 8 * * 1,4`; sem o prefixo de fuso, a nuvem do Claude Code lê o cron em UTC, e aí fica `0 11 * * 1,4`. Um dia só por tarefa: duas tarefas, uma para cada dia;
   - o conector Sofia Estrategista incluído, e a tarefa na nuvem quando o app deixa escolher (ela dispara com o computador desligado).
4. **Sem essa ferramenta, mostre o passo a passo do app**, curto, com o nome dos menus e o pedido da tarefa para colar (veja "O passo a passo de cada app", abaixo).
5. **Registre no site** com `referencia_agendar_feed`, `acao: "agendar"`: os dias, a hora, o app, `noComputador: true` quando a tarefa só dispara com o computador ligado e o nome da tarefa. Quando foi a pessoa quem criou pelo passo a passo, registre depois que ela disser que criou.
6. **Confirme em até 4 linhas:** o que ficou agendado e quando, onde dispara (na nuvem do app, ou só com o computador ligado e o app aberto), a próxima prevista e como cancelar: pausar ou apagar a tarefa na página das tarefas agendadas do app, ou pedir à Sofia.
7. **Libere as ferramentas.** Se o app pede licença a cada ferramenta, a tarefa para esperando alguém responder. Diga em uma linha para deixar as ferramentas do Sofia Estrategista em "sempre permitir" nesse app (no Claude: Customize › Connectors › Sofia › Tool permissions › Always allow).

**Mudar ou cancelar.** Mude ou apague a tarefa pela mesma ferramenta, quando houver; sem ela, mostre onde fica a tarefa no app. Depois registre com `referencia_agendar_feed`: `acao: "agendar"` com os dados novos, ou `acao: "cancelar"`. Cancelar no site não apaga a tarefa no app: avise isso em uma frase.

#### O passo a passo de cada app

Os nomes dos menus seguem a documentação oficial de cada app em dezembro de 2026 e podem mudar. Se o menu não estiver lá, procure por tarefas agendadas (em inglês, Scheduled).

- **Claude no site, no app do computador ou no celular, no chat e no Cowork** (planos pagos): na barra lateral, Scheduled › New task. Em Create with Claude, cole o pedido e diga a frequência; em Set up manually, preencha o nome, o pedido, a frequência Weekly e a hora. Cada tarefa semanal tem um dia: para segunda e quinta, são duas tarefas. A tarefa dispara na nuvem, com o computador desligado; se a pessoa escolher uma pasta do computador, ela só dispara com o computador ligado e o app aberto. Para mudar, pausar ou apagar: Scheduled, clique na tarefa.
- **Claude Code no app do computador (aba Code):** Scheduled na barra lateral (ou no menu More) › New task. Na nuvem (Cloud), a tarefa dispara com o computador desligado e usa os conectores da conta do claude.ai: o Sofia Estrategista precisa estar ligado em Customize › Connectors. Neste computador (Local, ou a opção Only on this computer), ela precisa de uma pasta, do computador ligado e do app aberto. Para dois dias numa tarefa só, depois de criar abra Edit › Custom e escreva o cron: `0 8 * * 1,4` na tarefa local (lido no horário do computador) ou `CRON_TZ=America/Sao_Paulo 0 8 * * 1,4` na nuvem. Para pausar ou apagar: Scheduled, clique na tarefa.
- **Claude Code no terminal:** a pessoa digita `/schedule toda segunda e quinta às 8h, horário de Brasília:` seguido do pedido da tarefa. Precisa estar com login de uma conta paga do claude.ai. `/schedule list` mostra as tarefas, e a página claude.ai/code/routines também.
- **Codex (app do computador):** a página Scheduled, ou o pedido numa conversa do Codex ("cria uma tarefa agendada que..."). Para dois dias, a agenda personalizada aceita a regra `RRULE:FREQ=WEEKLY;BYDAY=MO,TH;BYHOUR=8;BYMINUTE=0`. Tarefa que mexe em arquivos do computador precisa dele ligado e do app aberto. A extensão de editor e o terminal do Codex não mostram as tarefas: elas ficam no app.
- **ChatGPT (site ou app):** Scheduled na barra lateral › New task, ou o pedido na própria conversa ("cria uma tarefa agendada que..."). Cada plano tem um limite de tarefas ativas. Quando uma ferramenta grava, o ChatGPT pode pausar a tarefa para pedir aprovação: a pessoa aprova no painel da tarefa.
- **Outro app:** se ele tiver tarefas agendadas, o caminho é parecido; se não tiver, a pessoa pede "Sofia, atualiza o meu feed" quando quiser, e o feed mostra quando ficou parado.

#### O pedido da tarefa

O texto da tarefa, para criar com a ferramenta ou para a pessoa colar, como está:

> Atualize o feed de inspiração da Sofia, sem me fazer perguntas. Use o conector Sofia Estrategista. Leia os
> criadores com referencia_criadores (monitorados: true) e os vídeos que já estão no feed com referencia_feed.
> De cada criador, busque os vídeos dos últimos 7 dias que ainda não estão no feed e fique com os 2 ou 3 de
> mais views, no máximo 20 vídeos nesta rodada. Leia cada um como diz a peça instrucoes/ler-videos do
> sofia_metodo e salve com referencia_salvar_feed, de 10 em 10. Nada inventado: o que não deu para ler fica
> vazio. Se nenhum criador tiver vídeo novo, chame referencia_agendar_feed com acao: "nada-novo". Se faltar o
> conector, o login ou o acesso a uma rede, pare e deixe uma nota curta dizendo o que faltou. No fim, resuma
> em 5 linhas o que vale copiar desta semana, com o link do feed.

O pedido não depende desta skill: ele funciona na nuvem do app, onde a tarefa pode disparar sem o plugin, só com o conector.
