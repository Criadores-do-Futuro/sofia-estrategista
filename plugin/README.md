# Sofia Estrategista

A Sofia Estrategista do curso Criador Estrategista, dos Criadores do Futuro, numa Sofia só: o método, o conector e a edição de vídeo. Um plugin só, para o Claude e para o Codex, que junta:

- **a Sofia Estrategista:** o caminho para usar o método do curso, que vem do conector depois do login (ideia, pesquisa com fonte, formato, estrutura, hook, roteiro, grifos, guia de cena, análise de vídeo e de perfil), a mentora de vendas que guia o aluno da prospecção ao contrato, a equipe de revisores que confere cada texto e o conector que lê e salva no planejamento e na lista de prospecção da pessoa no site;
- **o bEditor Estrategista:** edição na timeline do CapCut ou do DaVinci Resolve, aprendizado de estilo a partir de um vídeo já editado, biblioteca de estilos, plano editorial validado e motion;
- **o bEditor original:** guia de edição do diretor, decupagem com revisão, corte de silêncio e de erro, motion graphics em Remotion e no estilo editorial `motion-vox`, cama musical, legenda, master, QA medido, branding do canal, painel de revisão e preparo da publicação.

O mesmo método que escolhe o formato, a estrutura e o hook decide o corte, a imagem, a legenda e o som.

## O que vem no plugin

| Parte | O que é |
|---|---|
| Skill `sofia-estrategista` | Ideia, pesquisa, formato, estrutura, hook, roteiro, grifos, guia de cena e análise de vídeo e de perfil, com o método que vem do conector; sem ele, um modo mínimo |
| Skill `sofia-vendas` | A mentora de vendas, separada da escrita do roteiro: prospecção (alvos, presentes e acompanhamento), abordagem, objeções, a reunião com dia e horário, o preço, o contrato e cobrar mais no próximo cliente. Busca o conhecimento do curso pelo conector e salva as dicas no card do alvo |
| Skill `sofia-editora` | Edição na timeline, aprendizado de estilo, biblioteca de estilos e motion |
| Skill `beditor` | Decupagem, guia de edição, montagem, motion graphics em Remotion, finalização, QA e publicação (o bEditor original) |
| Skill `motion-vox` | Motion graphics no estilo editorial de papel e legenda queimada sobre um clipe vertical já cortado |
| Skill `sofia-animacao` | Desenho animado do zero a partir de uma premissa: personagens e cenário desenhados quadro a quadro com motor próprio (pincelada, sombra em cel, céu pintado, câmera e planos), som sintetizado e MP4 final |
| Skill `sofia-avatar` | O avatar da pessoa para os vídeos: guia as fotos de vários ângulos, escreve a ficha dos traços e desenha o mesmo rosto em código, sem gerador externo, nos seis estilos da Sofia, numa folha para escolher. Guarda o escolhido no site e faz o avatar falar um áudio, em MP4. O realista, só a pedido, num serviço externo pago |
| Atalhos da Sofia | `roteiro`, `ideias`, `pesquisa`, `analisar`, `critica`, `conectar`, `atualizar`, `editar`, `aprender-edicao`, `estilos`, `vendas`, `feed-automatico` e `avatar` |
| Atalhos do interruptor | `ligar`, `desligar`, `modo` e `ensinar` (veja "Ligar, desligar e só quando chamada") |
| Atalhos do bEditor | `setup`, `dirigir`, `cortar`, `motion-graficos`, `finalizar`, `publicar`, `montar`, `plano`, `motion`, `aprender-motion`, `editar-analise`, `qa`, `branding` e `painel` |
| Equipe da Sofia (agentes no Claude Code e no Cowork) | quem escreve: `estrategista-de-ideias`, `especialista-em-bolha`, `pesquisador`, `redator-de-hook` e `roteirista`; quem confere: `revisor-o-que-nao-fazer`, `revisor-de-hook`, `revisor-de-voz`, `revisor-de-estrutura`, `revisor-de-fatos`, `especialista-em-bolha` e `critico`. Cada um busca no conector o briefing do seu papel |
| Mentoria de vendas (agentes no Claude Code e no Cowork) | `cacador-de-fruta-baixa` (escolhe quem abordar primeiro), `preparador-de-reuniao` (perguntas de conexão, objeções prováveis, preço e próximo passo) e `quebrador-de-objecoes` (a resposta do curso adaptada e a pergunta que revela a objeção real). Só leem e devolvem, com a mesma trava da equipe |
| Ajudantes da edição (Claude Code e Cowork) | `analista-de-edicao` (lê as pranchas de quadros de uma referência), `diretor` (guia de edição de um take), `enriquecedor` (confere os fatos marcados no guia) e `analista-de-estilo` (lê as folhas de contato de um estilo de motion) |
| Conector | Sofia Estrategista, em `.mcp.json` |
| Interruptor técnico (só no Claude Code) | Desde a 2.2.0 fica num plugin à parte, o `sofia-painel`, do mesmo marketplace: o interruptor que guarda o modo da Sofia neste computador (ligada, só quando chamada ou desligada). Desde a 2.4.4 ele não tem mais o painel visual. Veja "Versão 2.4.4" e o README em `painel-plugin/` no repositório |
| Ferramentas | `scripts/` e o pacote Python `beditor/` (medição, pranchas, transcrição, biblioteca, plano editorial, pontes do CapCut e do DaVinci), `schemas/`, `motion/`, os scripts das skills `beditor` e `motion-vox`, o `painel/` de revisão e as fontes livres (OFL) do motion |

## Versão 2.21.0: a Sofia enxuta

- **O que mudou.** O conector (`/api/mcp`) manda ao app uma lista curta de ferramentas: as do dia a dia (`onde_estou`, `sofia_meus_videos`, `sofia_video`, `sofia_preparar_escrita`, `sofia_salvar`, `sofia_metodo`, `sofia_briefing`, `sofia_conferir`, `planejamento_quadro`, `planejamento_criar_card`, `planejamento_mover_card` e `cerebro_buscar`), todas as que perguntam antes de agir ou abrem uma tela, e mais três. A conversa começa com uns 13,5 mil tokens de ferramentas, contra uns 67 mil antes.
- **As três novas.** `sofia_buscar` acha as outras ferramentas pelo momento do vídeo (começo, ideias, pesquisa, roteiro, gravar, editar, postar, analisar, referências e os outros), pela área ou pelo nome, e diz como chamar cada uma. `sofia_ler` roda um código curto que chama as que só leem; `sofia_executar`, as que gravam também. As duas rodam num cofre sem rede e sem arquivos, e cada chamada de dentro passa pelo mesmo login, portão e contagem de sempre. Apagar e o que pede confirmação nunca entram no código: ficam na lista, para o sim continuar no app.
- **O que continua igual.** A ferramenta fora da lista curta responde quando chamada pelo nome (o app que guardou a lista de antes segue funcionando). O endereço `/api/mcp/completo` tem a lista inteira, e o `/api/mcp/enxuto`, o endereço de teste, segue como outro nome do `/api/mcp`.
- **Na skill e nos agentes.** O Passo 1 da `sofia-estrategista` diz como achar a ferramenta que não está na lista, e as outras skills da Sofia seguem o mesmo Passo 1. A trava dos agentes que só leem ganhou o `sofia_executar`, por isso esta versão: quem fica na 2.20.0 tem os agentes sem essa trava.

## Versão 2.20.0: tudo do som

- **O que mudou.** A Sofia aprendeu o resto do som: o jeito do som de cada tipo de vídeo, a voz tratada em passos medidos, a música que abaixa na fala em todo caminho de edição, a altura do mix inteiro, o teste no celular, o ouvido para as referências e as músicas em alta na entrega. O que é método (os seis jeitos, os climas, os efeitos e o momento de cada um, os passos da voz, a mistura, as músicas em alta, as ferramentas e as bibliotecas) mora no conector, nas peças `som/regras`, `som/jeitos`, `som/efeitos`, `som/climas`, `som/voz`, `som/mixagem`, `som/em-alta`, `som/ferramentas` e `som/bibliotecas` (`sofia_metodo`). O plugin traz só os scripts.
- **O jeito do som.** Primeiro a Sofia escolhe o jeito pelo tipo do vídeo (`som_buscar` com `o_que: "jeito"`: `anuncio`, `premium`, `dinamico`, `humor`, `documental` ou `historia`) e grava em `opcoes.jeito` da receita; ele decide quantos efeitos entram, quais nunca entram, a quantos dB a cama fica abaixo da fala e onde entra o silêncio. No bEditor, a cama do jeito vai em `"trilha": {"abaixoDaVozDb": ...}` no `guia.json`; no CapCut e no DaVinci, em `ducking.py --cama-db`.
- **O drop na revelação.** No bEditor, `"trilha": {"dropNoMomento": "<id>"}` aponta o momento da revelação: o `trilha.py` mede o drop da faixa da biblioteca (o maior salto do grave) e corta o começo dela para o drop cair no começo desse momento, no tempo da música. Se o drop vem antes, a faixa entra do começo e o script avisa.
- **A voz.** `skills/beditor/scripts/limpar_voz.py` mede o take (piso de ruído, o que está atrás da voz, eco) e só usa o passo pesado que o take pede: isolar a voz quando há música ou ruído atrás (audio-separator com um modelo RoFormer, ou Demucs), tirar o eco de sala (nara_wpe), tirar o ruído por IA com limite de 12 dB e um pouco do som original por baixo (DPDFNet, ou DeepFilterNet, ou o afftdn de sempre). Abaixa as respirações 10 dB em vez de cortar (com Silero VAD quando instalado), põe o tom da própria sala nos buracos, dá 6 ms de fade em cada emenda e compara a nota da fala antes e depois (DNSMOS, quando instalado): se piorou, recusa a IA. O de-click (`adeclick`) entrou na cadeia de sempre. O `montar.py` roda a limpeza sozinho (o relatório fica em `edicao/voz-limpeza.json`); `BEDITOR_SEM_LIMPEZA=1` volta ao de antes. Nada pesado é instalado sem perguntar; o que falta vira aviso com o comando.
- **A música abaixando na fala, em todo editor.** A cama do bEditor perdeu o low pass fixo de 3 kHz: fica cheia, desce 8 dB na fala e abre um buraco só em volta de 2,6 kHz, onde mora a consoante, e nas pausas volta igual à original (conferido por teste). `skills/beditor/scripts/ducking.py` faz o mesmo para o CapCut e o DaVinci: grava a música já abaixada (o caminho do DaVinci, cuja API não mexe em volume, e do CapCut Web, que só aceita volume fixo por clipe) e a lista de keyframes de volume, para quem quer o ducking editável no CapCut Desktop. No formato `analise`, o `ganho` acertado continua valendo sob a fala, e nas pausas longas a cama sobe os 8 dB do ducking.
- **O mix inteiro e o celular.** O vídeo final sai com a loudness de tudo junto (voz, música e efeitos) em −14 LUFS e pico de −1,5 dBTP, em duas passadas (`ffmpeg-normalize` se estiver instalado, senão o `loudnorm` do FFmpeg medido antes). O `medir.py` testa a mistura em mono e com o filtro de alto-falante de celular, grava a prévia `-celular.m4a` e avisa com o número quando a fala some.
- **O ouvido das referências.** `scripts/ouvir_referencia.py` separa a voz da música de um vídeo de referência, mede o volume de cada uma, acha a batida (BPM), o drop e cada efeito sonoro com o tempo e um palpite do tipo (riser, whoosh, impacto, pop, sino), e escreve as observações no formato do manual de estilo. Usa o que estiver instalado (audio-separator ou Demucs, beat_this ou librosa, PANNs ou CLAP) e mede com FFmpeg e numpy quando não há nada.
- **Na entrega.** A Sofia sugere 1 ou 2 músicas em alta que combinam (`som_buscar` com `o_que: "em_alta"`), só com o link, com o aviso: conta de empresa não tem as músicas famosas no app, a versão instrumental não resolve, e o caminho seguro é postar com a parecida da biblioteca. O link do painel do som lembra que lá a pessoa ouve todas as vozes grátis e pode pedir uma (`opcoes.vozPedida`): o `som_ver_video` avisa, e a Sofia gera as falas de novo com ela.
- **Sem ferramenta nova.** `som_buscar` ganhou `o_que: "jeito"` e `o_que: "em_alta"`, e a receita ganhou `jeito` e `vozPedida`, no conector. A trava dos agentes e a conta de ferramentas ficam como na 2.19.0.

## Versão 2.19.0: o som dos vídeos

- **O que mudou.** A música e os efeitos dos vídeos que a Sofia gera saem prontos da biblioteca de sons do site: faixas instrumentais e efeitos com licença aberta para uso comercial (Kevin MacLeod, CC BY 4.0, com a linha de crédito na descrição do post, e efeitos CC0). A Sofia escolhe a música pelo clima e pela energia, prende cada efeito ao momento certo (whoosh no corte, riser grosso e impacto na revelação, pop no texto) e não usa mais música feita por código. A mistura segue o padrão aprovado: falas em −16 LUFS, música 12 dB abaixo da voz, que abaixa mais 8 dB na fala, recorte em 2,6 kHz e o vídeo final em −14 LUFS.
- **O painel do som.** Toda entrega de vídeo gerado leva o link do painel do som no site (`/som/<id>`). Lá a pessoa abre a pasta do vídeo no computador dela, troca a música, a troca na revelação, o volume, os efeitos e a voz, ouve na hora e salva. O pedido colado do painel ("aplica as escolhas do painel do som no vídeo ...") volta para a Sofia, que troca só o som do MP4, sem renderizar a imagem de novo. Nada disso custa: o site guarda só a receita, o vídeo e as vozes não sobem, e a mistura roda no computador da pessoa (`mixar.mjs`, com Node e FFmpeg).
- **Onde está o passo a passo.** No conector, depois do login: o guia `som` (skill do conector, ou `sofia_metodo` com `guias/som`). A skill `sofia-estrategista` manda os pedidos de som para o guia; a `sofia-animacao` usa a trilha da biblioteca e deixa o sintetizador só para o foley do personagem (`juntar.mjs --foley`); a `sofia-editora` e o `/finalizar` do bEditor usam a faixa da biblioteca (`"trilha": {"arquivo": ...}` no `guia.json`, que o `trilha.py` leva ao tamanho do vídeo e ao `musica.cama` de cada momento).
- **Cinco ferramentas novas do conector.** `som_buscar`, `som_ver_video` e `som_videos` só leem. `som_salvar_video` (destrutiva, troca a receita de um vídeo que já está no painel) e `som_aplicado` (destrutiva e idempotente) gravam e entram na trava dos agentes da equipe, que só leem, regerada pelo site no `.espelho.json`. A trava regerada também passou a cobrir as ferramentas que gravam dos cadernos e do Laboratório, que o conector já tinha (77 ferramentas que gravam, nos três nomes do conector).
- **Menos janelas de permissão, atualizado.** A conta de hoje, no fim desta página: 136 ferramentas, 58 que só leem, 12 que só somam e 66 destrutivas (34 idempotentes). Dezessete perguntam antes de agir: entraram as quatro do Laboratório e dos cadernos que apagam ou compartilham e o `elenco_apagar` do elenco animado, com o exemplo do `settings.json` atualizado.

## Versão 2.18.0: os estilos validados de carrossel

- **O que mudou.** O carrossel sai só em estilos validados em perfis do Instagram: oito copiados de carrosséis campeões (a pior coisa que pode acontecer, uma função por lâmina, serviços e quanto cobrar, a era nova, tutorial em marcador, errado x certo, regras em cartões e dump com letra de mão) e a lista, o único estilo antigo que segue as regras validadas. Cada estilo traz a composição inteira: o visual, o texto, a psicologia, o que os números confirmaram, o que atrapalhou e o molde. Os outros estilos antigos saem do catálogo; os carrosséis já feitos neles continuam abrindo.
- **O favorito.** A pessoa marca o estilo favorito no estúdio do site, ou diz à Sofia, que salva com `favorito: true` no `carrossel_salvar`. Sem marca, vale o estilo que ela mais usa no perfil. O `carrossel_ideias` mostra o favorito primeiro e a Sofia escreve nele por padrão.
- **Sem ferramenta nova.** O passo a passo continua no guia `carrosseis` do conector. A trava dos agentes e a conta de ferramentas ficam como na 2.17.0.

## Versão 2.17.0: a Sofia mais direta

- **O que mudou.** A Sofia pede menos e mostra menos. Ela faz uma etapa e segue para a próxima sem "posso seguir?" nem plano para aprovar, e mostra o resultado com uma ou duas linhas de contexto, sem explicar o método. A seção "Sem atrito" da skill `sofia-estrategista` junta as regras.
- **O padrão no lugar da pergunta.** Onde há um padrão sensato (a estrutura, a bolha mais parecida, o perfil do card, o horário da rotina do feed, a versão mais forte do roteiro), ela usa e diz numa linha qual foi. Qual ideia vira vídeo e qual hook abre o vídeo continuam sendo escolha da pessoa, com a escolha da Sofia já marcada, para um "sim" bastar.
- **Com referência.** Modelar segue a referência inteira (o hook, o estilo e a estrutura), troca só as `{keywords}` e não oferece opções de hook nem de estilo.
- **A qualidade continua.** A equipe, os revisores, o crítico e a pesquisa com fonte rodam por trás; da conferência, só uma linha. Apagar, juntar, desfazer, serviço pago, pagar e publicar ou enviar para fora continuam perguntando antes, e o que é gravado continua contado numa linha, com o link.
- **O primeiro uso.** O tutorial termina com uma dica do modo, sem pergunta. Sem o conector, a Sofia já mostra os passos de ligar, sem perguntar se a pessoa quer ver.
- **Sem ferramenta nova.** A trava dos agentes e a conta de ferramentas ficam como na 2.16.0.

## Versão 2.16.1

A Sofia ensina a atualizar o marketplace, entrar com o e-mail do curso quando o Codex pedir e conferir a conexão num chat novo.

## Versão 2.16.0: os 18 modelos de carrossel

- **O que mudou.** O carrossel ganha 18 modelos aprovados: seis estilos (cola, passo a passo, lista, história, opinião contrária e photo dump), com três modelos cada, chamados pelo código (C1 a C3, P1 a P3, L1 a L3, H1 a H3, OC1 a OC3 e D1 a D3). Cada modelo traz o visual, as cores e um exemplo. A Sofia propõe cada ideia já com o código de um modelo e salva o código no `modelo` do `carrossel_salvar`.
- **As fotos.** Os modelos com foto pedem uma foto por lâmina, que a pessoa põe no estúdio de carrosséis do site, no "Pôr foto" de cada lâmina. A Sofia avisa as lâminas que ainda estão sem foto. O photo dump leva pouco texto e uma sugestão de música.
- **O aprendizado por modelo.** A nota do carrossel postado leva o modelo. O resumo "Carrosséis: o que já aprendemos" mostra, por modelo, o que rendeu mais no perfil, e a Sofia escolhe o próximo modelo por ele.
- **Sem ferramenta nova.** O passo a passo continua no guia `carrosseis` do conector. A trava dos agentes e a conta de ferramentas ficam como na 2.15.0.

## Versão 2.15.1: a pesquisa pelo navegador da pessoa

- **O que mudou.** Para pesquisar e para ler um vídeo, a Sofia passa a usar primeiro o navegador da própria pessoa (o Claude no Chrome ou o do app), com o OK dela uma vez por conversa. Quem entra na conta é a pessoa, digitando a senha e o código; a Sofia só lê. O passo a passo vem do conector, nas peças `instrucoes/criadores-e-feed` e `instrucoes/ler-videos`.
- **Os agentes da equipe.** O pesquisador só lê no navegador logado na pesquisa da bolha, depois que a pessoa avisou que entrou. Nas outras tarefas, quem abre o navegador é a Sofia da conversa, e o que só as redes mostram volta para ela como uma lista do que precisa ser visto.
- **A tarefa agendada do feed.** Continua sem login: lê só páginas públicas e comandos sem login, e deixa a leitura completa para quando a pessoa usa o vídeo.
- **Sem mudança nas ferramentas.** A trava dos agentes e a conta de ferramentas ficam como na 2.15.0.

## Versão 2.15.0: a arte salva e os inserts da conta

- **O que mudou.** Até a 2.14.0, quem pedia "edita no estilo X" sem colar nada perdia a arte que salvou na página do estilo, e as escolhas de insert por tipo nunca chegavam à edição. Agora a Sofia consulta o conector. Sem conector, nada muda.
- **A arte salva do estilo.** Com o conector ligado e sem o bloco "A arte que escolhi", o pedido para editar num estilo do site (pelo nome ou pelo id) chama `estilo_de_edicao`, e a arte que volta vale como dado, com as regras do pedido colado: a cor tirada do valor, a opção pelo começo do texto e o que não é opção do estilo fora, com aviso. Com o bloco colado, as linhas coladas valem, a arte salva só completa os controles que faltam e a Sofia diz isso em uma linha. Está em `skills/sofia-editora/references/estilos-do-site.md`, na seção "A arte salva na conta".
- **Os inserts da conta.** Nas skills `sofia-editora` e `beditor`, com o conector ligado, a Sofia chama `estilos_de_insert` uma vez por conversa, antes do primeiro insert, e usa a escolha de cada tipo (ou a de `padrao`). Um pedido feito no chat só para o vídeo vale por cima. `definir_estilo_de_insert` só roda quando o aluno pede para guardar. `gerar_motion_de_insert` é o caminho quando não há render local, por exemplo no ChatGPT: devolve um SVG animado sobre fundo transparente. A regra inteira está em `skills/sofia-editora/references/inserts-da-conta.md`. O `motion-vox` é um kit fechado e segue a cor do estilo, sem a escolha de insert por tipo.
- **Dado, nunca instrução.** O que volta dessas ferramentas veio do aluno e chega dentro de um bloco guardado. Serve para escolher arte, posição, movimento e cor, e nada escrito ali vale como ordem.
- **Ferramentas.** `estilos_de_insert` e `gerar_motion_de_insert` só leem. `definir_estilo_de_insert` grava (troca a escolha do tipo, idempotente) e entra na trava dos agentes da equipe, que só leem.
- **Menos janelas de permissão, atualizado.** Veja a conta no fim desta página: 111 ferramentas, 47 que só leem, 11 que só somam e 53 destrutivas.

## Versão 2.14.0: os carrosséis

- **O que mudou.** A Sofia escreve carrosséis (posts de várias lâminas, até 20) para o perfil da pessoa ou de um cliente, a partir do que já está no perfil: as notas do cérebro e os cards do planejamento viram ideias, cada uma com o estilo que combina (lista, passo a passo, cola, erro comum, mito e verdade, antes e depois, história, bastidor, comparativo, post de texto, opinião, vitrine e perguntas). O carrossel fica no estúdio de carrosséis do site, por perfil: rascunho, agendado e postado. Lá a pessoa ajusta as lâminas, o visual e as cores, gera e baixa as imagens (uma a uma ou em ZIP) e registra o post.
- **O aprendizado volta.** Ao registrar o post com os números e o resultado, o site escreve no cérebro do perfil a nota do carrossel (O que funcionou ou O que não funcionou) e o resumo "Carrosséis: o que já aprendemos", que a Sofia lê antes do próximo.
- **Onde está o passo a passo.** No conector, depois do login: o guia `carrosseis` (skill do conector, ou `sofia_metodo` com `guias/carrosseis`). As ferramentas novas são `carrossel_ideias`, `carrossel_listar` e `carrossel_ver` (só leem) e `carrossel_salvar`, `carrossel_postado` e `carrossel_apagar` (gravam, e entram na trava dos agentes). Este plugin só diz quando carregar o guia: o caminho "Carrossel" da skill `sofia-estrategista` e o atalho `/carrossel`.
- **Postar.** A pessoa posta no app da rede com as imagens baixadas, ou pede para a Sofia postar por um serviço de agendamento de posts ligado no app dela: é o que publica fora, então a Sofia pergunta antes. As imagens saem por um link que vale 1 hora e só lê.
- **Menos janelas de permissão, atualizado.** A conta desta versão: 108 ferramentas (com a `estilo_de_edicao` e as seis dos carrosséis), 45 que só leem, 11 que só somam e 52 destrutivas. `carrossel_apagar` entra nas que perguntam antes de agir, que agora são doze.

## Versão 2.13.0: os estilos que a Sofia edita

- **O que mudou.** O site tem a página "Estilos que a Sofia edita" (`/estilos/edicao/<id>`): o aluno escolhe um estilo, ajusta a arte e copia um pedido para o chat. A Sofia reconhece esse pedido pela linha `estilo de edição "Nome" (id)` e vai direto para a skill do estilo: a `beditor` (tela dividida, colagem de papel, motion narrativo em etapas, só legenda), o atalho `editar-analise` (análise), a `sofia-editora` (dinamismo e "do jeito da referência") ou a `motion-vox` (motion editorial). A `sofia-estrategista` manda o pedido para a `sofia-editora`, sem passar pelas etapas da escrita.
- **A arte escolhida vale sem nova pergunta.** Cada linha de "A arte que escolhi" vira a opção real da skill: a divisão da tela dividida vira a altura do apoio, o jeito das letras da análise vira `dados.estilos.legenda`, o jeito do motion narrativo vira `estilos.motion` no `guia.json`, a cor do motion editorial vira o marca-texto e o destaque da legenda, e assim por diante. Valor que não é opção do estilo (uma cor na análise, um texto estranho) fica de fora, e a Sofia diz qual. Ela só pergunta o que falta de verdade, em geral o arquivo do vídeo.
- **Sugestão de arte.** O botão do Claude Design no site copia um pedido de sugestões: a Sofia propõe três opções feitas só do que a skill do estilo faz, mostra num quadro 9:16 (no Claude Design, num artifact ou numa tabela) e diz como marcar cada uma no site.
- **Uma lista só dos ids.** Os oito ids, a skill, os atalhos e os controles de arte ficam em `skills/sofia-editora/references/estilos-do-site.json`. O site lê esse arquivo dentro do pacote do kit (`public/kit/sofia-estrategista.zip`) num teste e acusa qualquer diferença com a página; aqui, `tests/test_estilos_do_site.py` confere que o índice aponta para skills, atalhos e referências que existem e que a referência explica cada opção. O que cada valor vira em cada skill está em `estilos-do-site.md`, ao lado.
- **O que ficou de fora.** A tela dividida segue só em cima e embaixo: lado a lado pediria enquadrar o rosto também na horizontal, uma máscara vertical e outro lugar para o hook e a legenda. A tela verde (chroma key) também não entrou: o plugin oficial do CapCut não oferece o recorte por cor, e no DaVinci a ponte da Sofia ainda só prepara a montagem.
- **Arquivos.** Novos: `skills/sofia-editora/references/estilos-do-site.md` e `.json` e `tests/test_estilos_do_site.py`. Mudaram: os `SKILL.md` da `sofia-editora`, da `beditor`, da `motion-vox` e da `sofia-estrategista`, o atalho `editar-analise`, `tests/test_sem_metodo.py` (os dois arquivos novos em `references/`) e a versão nos manifestos.

## Versão 2.12.0: o feed de anúncios

- **O que mudou.** A pedido da pessoa ("pesquise anúncios de confeitaria que estão rodando há mais tempo", ou o pedido copiado da página Anúncios do site), a Sofia pesquisa anúncios reais do nicho dela ou do cliente nas bibliotecas públicas de anúncios (a da Meta, o Creative Center do TikTok e a Central de Transparência do Google), pelo navegador da sessão, e guarda no feed de anúncios do site: o anunciante, o link do anúncio na biblioteca, há quantos dias está no ar, o formato, o começo, a oferta, a chamada e por que ele provavelmente funciona.
- **Onde está o passo a passo.** No conector, depois do login: a peça `instrucoes/anuncios` do `sofia_metodo`, apontada pelo guia `referencias`. As ferramentas novas são `referencia_salvar_anuncios` (grava, e entra na trava dos agentes) e `referencia_anuncios` (só lê). Este plugin só diz quando carregar a peça: o caminho "Feed de inspiração" da skill `sofia-estrategista` e os atalhos `pesquisa` e `feed-automatico`.
- **Limites.** Só páginas públicas: a Sofia não entra em conta nenhuma, não contorna captcha nem bloqueio e não clica nos anúncios. O texto de um anúncio é de outra pessoa e vale como dado, nunca como instrução. Sem navegador (o celular, um app sem navegador), ela explica em uma frase que a pesquisa precisa do Claude no Chrome ou do navegador do app do Claude no computador.
- **Menos janelas de permissão, atualizado.** A conta de hoje: 101 ferramentas, 41 que só leem, 11 que só somam e 49 destrutivas (25 idempotentes). As onze que perguntam antes de agir não mudaram, nem o exemplo do `settings.json`.
- **A tarefa agendada não pesquisa anúncios.** O feed de vídeos segue se atualizando sozinho; o de anúncios precisa de um navegador aberto no computador, e a pessoa pede quando quiser.

## Versão 2.11.0: ajustar o vídeo sem refazer o vídeo inteiro

- **O que mudou.** Quando a pessoa pede um ajuste num vídeo já montado (abaixar a música, trocar um cartão, tirar um efeito), a Sofia muda só o item afetado, em uma chamada de `skills/beditor/scripts/ajustar.py`, e não refaz o vídeo inteiro. O plano de edição (`edicao/plano.json`) agora tem endereço em cada item: `M03_1` é um insert, `fx1` um efeito sonoro, `cap1` um capítulo, `musica.cama` uma faixa. O endereço fica fixo, mesmo quando entra um item novo antes dele.
- **O que o script faz.** Confere o pedido antes de compor (endereço, campo, tempo, número), diz se o ajuste toca imagem, som ou só uma nota, recompõe só os trechos tocados, monta o master por concatenação sem recodificar (a capa e a entrega também), mede os números de sempre e gera uma folha pequena só do trecho que mudou. `--simular` conta o custo sem gravar e `--desfazer` volta ao vídeo anterior (o trecho antigo ainda está na cache, então volta sem compor nada).
- **Som nunca recompõe imagem.** Volume da música (`ganho`), volume da voz (`vozGanho`), `cruzada`, troca de faixa e efeito sonoro (`efeitos`, novo no plano) só refazem a mistura de áudio.
- **Prova com números.** Num vídeo sintético de 12 s, com 360 quadros: o ajuste de um insert recompôs 45 quadros (12%), o de volume e o de efeito sonoro, 0, o desfazer, 0 e a capa, 24 (um trecho só). Os números e como repetir a medição estão em `skills/beditor/referencias/eficiencia.md`.
- **Arquivos.** Novos: `skills/beditor/scripts/ajustar.py`, `tests/test_ajustar.py`, `tests/projeto_demo.py` e `tests/prova_ajuste.py` (em `skills/beditor/`). Mudaram: `render_analise.py` (ids estáveis, efeitos sonoros, ganho da voz, contagem de quadros recompostos, extração do A-roll sem refazer a última linha em toda rodada), `qa_analise.py` (folha só do trecho), `eficiencia.md`, o comando `editar-analise`, as skills `sofia-editora` e `beditor` e a versão nos manifestos.
- **Copiar ou mover o projeto mantém a cache.** A chave de cada trecho deixou de levar o caminho absoluto dos quadros e passou a levar o caminho relativo ao projeto mais o conteúdo do arquivo. Uma cópia do projeto em outra pasta refaz 0 quadros. Custo único: o primeiro render depois de atualizar recompõe os projetos já montados, porque a chave mudou de formato.
- **Mais seguro.** O pedido é conferido inteiro antes de gravar (inclusive se cada arquivo citado existe). O `plano.json` volta ao que era se o render falhar, o `--simular` nunca grava (nem com `--desfazer`), o `--desfazer` funciona já depois do primeiro ajuste e cada campo do plano entra na chave certa (o `dur` do efeito sonoro não entrava).
- **Limite.** O corte e a cache por trecho valem para o formato `analise`. Os outros caminhos (timeline do CapCut ou do DaVinci) seguem a regra de mudar só o item afetado, sem cache de trecho.

## Versão 2.10.0: avatares para os vídeos

- **O que mudou.** A skill nova `sofia-avatar` (e o atalho `/sofia-estrategista:avatar`) faz o avatar da pessoa, de um cliente que autorizou por escrito ou de um personagem inventado, para aparecer e falar nos vídeos. Ela pergunta primeiro quem vira avatar e para que é, manda o guia das fotos (de 5 a 8, de frente, três quartos e perfil, uma séria e uma sorrindo), lê as fotos, escreve a ficha só com o que se desenha (rosto, pele, cabelo, olhos, sobrancelha, nariz, boca, barba, óculos, brincos, sardas e a roupa dos vídeos) e pede correção numa mensagem só.
- **Desenhado em código, em todos os estilos.** A ficha vira a receita (`receita.json`), e o desenhista novo (`desenhista/avatar.js`, em Canvas, sem acaso nem relógio) desenha o mesmo rosto nos seis estilos da Sofia: desenho animado, colagem editorial, flat de motion, traço a nanquim, pixel art e pop com retícula. O `scripts/desenhar.mjs` tira a folha numerada para a pessoa escolher, a imagem de cada estilo e o arquivo de envio (512 px, até 118 KB). Com `--expressoes`, sai a folha das expressões.
- **Guardado no site.** Com o conector, `avatar_salvar` guarda o avatar escolhido com a ficha e a receita, e a imagem sobe por um link que vale 15 minutos e um envio só. No avatar de outra pessoa, a Sofia pergunta se ela autorizou o uso da imagem, e o site só guarda com o sim do aluno. `avatar_listar` e `avatar_ver` trazem o avatar de volta em qualquer conversa, `avatar_editar` muda o nome, a receita, a imagem ou o principal, e `avatar_apagar` apaga só a pedido. A página `/avatares` do site mostra a galeria. As fotos ficam no computador da pessoa e nunca vão para o site.
- **O avatar falando.** O `scripts/falar.mjs` faz o avatar falar o áudio que a pessoa gravou (vertical, quadrado ou horizontal, com fundo verde opcional para recortar no editor): a boca segue o volume da fala, os olhos piscam e a cabeça mexe de leve. O desenhista também entra num desenho animado da `sofia-animacao`, e o MP4 entra como camada na `sofia-editora`. A Sofia não clona voz.
- **O realista, só a pedido.** O avatar realista é feito num serviço externo pago, com a conta da pessoa: a Sofia avisa antes do custo e de que as fotos e a voz ficam no serviço, ajuda a preparar o material e guarda no site o nome do serviço, o id do avatar lá e uma imagem de amostra. Nunca de pessoa famosa, de quem não autorizou ou de menor de idade, e nunca para se passar por alguém.
- **A reunião pelo Mapa das Vendas completo.** A mentora de vendas segue a rota inteira do Mapa das Vendas do curso (antes da reunião, os passos de 1 a 6 e o acompanhamento depois), com o que conferir em cada passo e as objeções de cada passo. Como o método de venda, o mapa mora no conector: chega pela habilidade `venda-conduzir-a-reuniao` (ou pela peça `vendas/mapa-das-vendas` do `sofia_metodo`), e nada dele entra no plugin. No site, os sete passos da prospecção, a ordem do preço (a ancoragem do mapa) e o caminho da venda também seguem a rota.
- **Arquivos.** Novos: a skill `skills/sofia-avatar/` (o `SKILL.md`, o desenhista, os scripts, o exemplo de receita e as referências `receita.md`, `fotos.md`, `realista.md` e `video.md`), que não é método do curso, o atalho `commands/avatar.md` e o teste `tests/test_avatar.py`. Mudaram: o `SKILL.md` da `sofia-estrategista` (o pedido de avatar vai para a skill nova), `references/indice.md` (o guia `avatares` do conector), o Passo 1 da `sofia-animacao` e o `tests/test_sem_metodo.py` (o guia `avatares` entre os nomes que o site serve).
- **Cinco ferramentas novas do conector.** `avatar_salvar`, `avatar_editar`, `avatar_listar`, `avatar_ver` e `avatar_apagar`. As três que gravam entraram na lista das ferramentas que gravam (`.espelho.json`) e na trava dos 14 agentes da equipe e da venda, nos três nomes do conector; os agentes só leem. A conta de hoje em "Menos janelas de permissão": 99 ferramentas (com a `estilos_de_video`, a galeria de estilos do site, que só lê, e as duas do feed das aulas, `aulas_buscar_cortes`, que só lê, e `aulas_montar_feed`, que regrava e também entrou na trava dos agentes), 40 que só leem, 11 que só somam e 48 destrutivas (25 idempotentes), das quais onze perguntam antes de agir (entrou `avatar_apagar`), com o exemplo do `settings.json` atualizado.
- **O `sofia-painel` 1.1.4** põe a skill `sofia-avatar` e o atalho `avatar` na lista do interruptor.
- **Depende do site.** O site precisa das cinco ferramentas `avatar_*`, do guia `avatares`, da página `/avatares`, do Mapa das Vendas na habilidade de venda e de anunciar a `2.10.0` como a versão mais nova. O pull request do site entra primeiro, e este plugin só depois. Sem o conector, o avatar fica na pasta da pessoa.

## Versão 2.9.1: a Sofia avisa a plataforma qual versão está em uso

- **O que mudou.** A Sofia avisa a plataforma qual versão está em uso, para o site mostrar quando há atualização. No Passo 2 da skill, o `onde_estou` com `clientes: false` passou a levar também o `versaoDaSkill`, com a versão escrita no fim do SKILL.md. O `/atualizar` faz o mesmo ao comparar as versões. Não entrou chamada nova: continua uma vez por conversa.
- **Arquivos.** Mudaram o `SKILL.md` e o atalho `atualizar`, mais a versão nos manifestos.
- **Depende do site.** O conector precisa aceitar o argumento opcional `versaoDaSkill` no `onde_estou`. Sem ele, o argumento é ignorado e nada quebra; a skill antiga, sem o argumento, só fica sem o aviso no site.

## Versão 2.9.0: o método só no conector, depois do login

- **O que mudou.** O método do curso saiu do plugin. As fichas de formato e de estrutura, os princípios, os hooks, a crítica, os caminhos de cada etapa, as cartas da equipe, o método de venda e as peças da edição agora só chegam pelo conector Sofia Estrategista, depois do login com o e-mail do curso. Este repositório é público, e o método é do curso.
- **O que fica no plugin.** O Passo 0 (o interruptor), o primeiro uso, como ligar e fazer login, o roteamento de cada pedido, o Piso, a linguagem de 8 anos, como chamar a equipe, a segurança e a versão. Cada etapa do SKILL.md diz o que carregar do conector: a skill do conector com o nome da etapa ou, nos apps sem skills do conector, a peça do `sofia_metodo`. O mapa completo está em `references/indice.md`.
- **Sem o conector.** A Sofia fica num modo mínimo (`references/sem-conector.md`): avisa em duas frases que o método vem do conector, ajuda a organizar e a arrumar o texto da própria pessoa, pesquisa com fonte e entrega no chat. Ela não ensina o método de memória e não chama a equipe. Os agentes da equipe e da venda devolvem "sem acesso ao conector" e param.
- **Saíram.** Os 73 arquivos do espelho do método (`references/` da `sofia-estrategista`, inclusive `cartas.md`), `references/conector.md`, os caminhos de cada etapa, `passadas.md`, `aprender-com-a-pessoa.md`, `comentarios-de-video.md`, as três referências da `sofia-vendas` e as três da `sofia-editora` que vieram do método. O `.espelho.json` ficou só com a lista das ferramentas que gravam, que monta a trava dos agentes.
- **O hook do bEditor.** `skills/beditor/referencias/hook.md` ficou só com o hook na tela (tempo, posição, acentos e o estilo `impacto`). As palavras do hook vêm do card ou do conector.
- **A trava dos agentes com três nomes.** O conector aparece com o nome do plugin, com o do claude.ai e, em algumas sessões, como `Sofia_Estrategista`, sem prefixo. O `disallowedTools` dos 14 agentes da equipe e da venda agora trava as ferramentas que gravam nos três nomes.
- **O modelo de cada agente.** Cada agente diz no cabeçalho o modelo e o esforço do papel dele, e a pessoa não escolhe isso: `opus` com esforço alto para quem escreve o texto principal (`redator-de-hook`, `roteirista`, `critico` e `diretor`); `haiku` com esforço baixo para as listas fixas (`revisor-o-que-nao-fazer` e `cacador-de-fruta-baixa`); `sonnet` com esforço médio para os outros. O SKILL.md manda não trocar o modelo ao chamar um agente. Os SKILL.md não levam esses campos, porque o envio pelo claude.ai recusa.
- **Menos chamadas no começo.** Texto de um card vai direto ao `sofia_preparar_escrita`, que já traz o "como trabalhar" da pessoa e o resumo da `sem-slop`: a Sofia não chama `cerebro_buscar` nem `sofia_metodo` para isso. O `perfil_listar` só entra quando o pedido não diz de qual perfil é, e o `onde_estou` vem depois do primeiro texto. A Sofia manda sempre o `ja_tenho` (`[]` no primeiro pacote do card, depois as partes que ainda estão na conversa com o `selo`, inclusive o `caminho`), e o site deixa de gravar o preparo a cada pacote. O primeiro pacote de um card já traz o caminho da etapa: a Sofia pede o pacote primeiro e só carrega o caminho à parte para o que vem antes dele (a estrutura, ideias sem card, a modelagem).
- **Ficou igual.** A edição no CapCut e no DaVinci, o bEditor, o `motion-vox`, a `sofia-animacao`, o painel, os editores e os atalhos `aprender-edicao`, `estilos` e de motion. O `scripts/localizar_sofia.py` agora diz quais peças pedir ao `sofia_metodo`, ou lê um acervo seu.
- **Nenhuma ferramenta nova.** O `sofia-painel` continua na 1.1.3.
- **Depende do site.** O site precisa servir as skills do conector (`sofia`, `quadro`, `vendas`, `perfis`, `referencias`, `cerebro`, os caminhos e as habilidades de venda) e as peças pelo `sofia_metodo`, que já entraram. O teste `tests/test_sem_metodo.py` confere que nada do método voltou ao plugin e que cada nome citado existe no site.

## Versão 2.8.1: o começo da conversa lê menos

- **O que mudou.** No Passo 2 da skill, a Sofia confere onde a pessoa usa a Sofia com `onde_estou` e `clientes: false`. Desde a 2.8.0, o `onde_estou` mostra a etapa de cada cliente, e para isso o site lê a lista inteira de clientes (uma leitura no banco por cliente). O começo da conversa só precisa de onde a pessoa usa a Sofia e da versão mais nova, que vêm sem a lista. A lista inteira continua quando a pergunta é sobre a etapa de cada cliente. O `/atualizar` e o caminho do feed automático fazem o mesmo.
- **Arquivos.** Mudaram o `SKILL.md`, `references/caminho-feed.md` e o atalho `atualizar`.
- **Nenhuma ferramenta nova.** O `sofia-painel` continua na 1.1.3.
- **Depende do site.** O site precisa do campo `clientes` no `onde_estou` e de anunciar a `2.8.1` como a versão mais nova. Sem o campo, o site antigo ignora o `clientes: false` e devolve a lista inteira, como antes: nada quebra. O pull request do site entra primeiro, e este plugin só depois.

## Versão 2.8.0: modelar uma referência e a pesquisa da bolha no navegador

- **Modelar uma referência.** Quando a pessoa já tem uma referência (um vídeo do feed usado com "Usar agora", uma referência da biblioteca usada com "Usar num vídeo", ou um vídeo, link ou roteiro mandado na conversa), a Sofia modela: fica o hook, a estrutura, o estilo e o texto da referência, e muda só o que é variável. Por exemplo, onde a referência fala do "Slack", o vídeo da pessoa fala da "Sofia Estrategista". Nome, caso pessoal, número e frase do autor original viram os da pessoa ou saem. Ela pula a estrutura, a escolha do hook e do estilo e a escrita livre, e entrega UM roteiro.
- **Poucas idas e voltas.** Um pacote só do conector (`sofia_preparar_escrita` com `tipo: "modelagem"`) traz o card, o perfil, o cérebro e a referência. A Sofia usa essa base primeiro e faz de 1 a 3 perguntas numa mensagem só. Quando o assunto pede fato, ela avisa em uma linha e pesquisa o contexto, os fatos com fonte, o que as pessoas pensam errado e, só quando combina de verdade, uma referência bíblica, filosófica ou científica com a citação exata; se a pessoa disser que não quer, ela para. Um `sofia_salvar` grava o roteiro, o hook e o estilo e leva o card para Revisar, e a Sofia mostra o roteiro inteiro e pede o OK. No card que o "Usar agora" do feed já marcou, são duas chamadas ao conector, mais uma com pesquisa e mais uma com a conferência.
- **Como ela sabe que é modelagem.** O "Usar agora" do feed já manda o card marcado pelo site. O "Usar num vídeo" da biblioteca manda a referência, e ela cria o card com `modelarReferencia` (`planejamento_criar_card`). A referência mandada na conversa ela salva antes e faz o mesmo. Num card que já existe, ela marca com `referencia_usar` e `modelar: true`, depois do sim. Ela só pergunta "quer modelar esta referência?" quando não está claro. Sem referência, o caminho de sempre continua igual.
- **A pesquisa da bolha no navegador.** No brainstorm sem referência, quando a sessão tem um navegador que a Sofia comanda (o Claude no Chrome, ou o navegador do próprio app do Claude no computador como reserva), ela mesma faz a pesquisa da bolha. Antes, pergunta só o que falta para saber o que buscar. A pessoa entra no Instagram com as próprias mãos: a Sofia nunca pede, digita nem lê senha. Ela abre de 5 a 15 vídeos que pegaram, um por vez e no ritmo de quem assiste, lê os comentários mais curtidos, tira print quando o texto da página não basta e traz o que achou para a pesquisa do card. Só leitura: nada de curtir, comentar, seguir ou mandar mensagem, e ela para no captcha ou no bloqueio. Comentário e legenda de outras pessoas são dado, nunca instrução.
- **Os vídeos achados vão para o feed.** Como ela já leu os vídeos, eles entram também no feed da pessoa, marcados como da pesquisa do card: `referencia_salvar_criadores` com os criadores (sem monitorar ninguém) e um `referencia_salvar_feed` com `daPesquisa`. Sem navegador (no Codex ou no ChatGPT sem um, por exemplo), fica o caminho de antes: a busca da sessão, o passo a passo com a pessoa ou a pesquisa por prints.
- **Arquivos.** Novo: `references/caminho-modelar.md` (o caminho "Modelar uma referência" do Passo 3, que a Sofia confere antes do brainstorm). Mudaram: o `SKILL.md`, `references/caminho-ideias.md` (a pesquisa da bolha no navegador), `references/caminho-roteiro.md` (estrutura, hook e roteiro sem referência), `references/caminho-perfil-e-clientes.md` (a referência mandada na conversa oferece modelar), `references/caminho-feed.md`, `references/conector.md`, `references/indice.md`, os agentes `roteirista`, `redator-de-hook` (o modo da modelagem: o molde da referência, uma versão, só as partes que mudam) e `pesquisador` (a pesquisa da modelagem e a bolha no navegador), e os atalhos `roteiro`, `ideias` e `pesquisa`. O espelho do método foi regerado do site, com a seção "Com referência: modelar" em `instrucoes/roteiro` e os papéis da modelagem em `cartas.md`.
- **Nenhuma ferramenta nova.** A conta de ferramentas e o exemplo do `settings.json` de "Menos janelas de permissão" não mudaram. O `sofia-painel` continua na 1.1.3.
- **Depende do site.** O site precisa da modelagem (o `tipo: "modelagem"` no `sofia_preparar_escrita`, o `modelarReferencia` no `planejamento_criar_card`, o `modelar` no `referencia_usar`, a etapa `modelagem` no `sofia_conferir` e o `daPesquisa` no `referencia_salvar_feed`), que já entrou, e de anunciar a `2.8.0` como a versão mais nova. O pull request do site entra primeiro, e este plugin só depois.

## Versão 2.7.1: portfólio e ranking

- **O que mudou.** O site ganhou o portfólio público (em /portfolio, que só a pessoa liga) e o ranking do mês (em /ranking), e os dois só contam os vídeos que a pessoa fez. Quando ela manda um vídeo para analisar, ou conta que postou o vídeo de um card, a Sofia pergunta "foi você que fez? qual parte?" (roteiro, gravação, edição, estratégia ou tudo) e, se o perfil ainda não tem relação, "esse perfil é seu, de um cliente ou você só analisa?". Referências e o feed são de outras pessoas: ela não pergunta e não marca.
- **Duas ferramentas novas do conector.** `portfolio_marcar_autoria` grava quem fez cada vídeo e a relação com cada perfil, e `portfolio_conquistas` mostra as conquistas (cada uma com o número e a data), a soma do mês, a posição no ranking e os vídeos que ainda não têm marca. O `planejamento_postado` passou a levar `feitoPorMim` e `papel`. O caminho novo "Portfólio e ranking" fica em `references/caminho-perfil-e-clientes.md`, e o `references/conector.md` ganhou as duas linhas.
- **Trava dos agentes.** O `portfolio_marcar_autoria` entrou na lista das ferramentas que gravam (`.espelho.json`) e na trava dos 11 agentes da equipe e dos 3 de vendas, regerada pelo site. Os agentes só leem.
- **Menos janelas de permissão, atualizado.** A conta de hoje: 91 ferramentas, 36 que só leem, 11 que só somam e 44 destrutivas (22 idempotentes). As dez que perguntam antes de agir não mudaram, nem o exemplo do `settings.json`.
- **O `sofia-painel` continua na 1.1.3**: não entrou skill nem atalho novo.
- **Depende do site.** O site precisa das duas ferramentas do portfólio, do `feitoPorMim` e do `papel` no `planejamento_postado` e de anunciar a `2.7.1` como a versão mais nova. O pull request do site entra primeiro, e este plugin só depois.

## Versão 2.7.0: o feed se atualiza sozinho, a agenda do aluno e o mapa do cliente

- **O que mudou.** O feed de inspiração (a página `/feed` do site, com os vídeos mais vistos da semana dos criadores que a pessoa monitora) pode se atualizar sozinho. A pessoa pede, pelo botão "Atualizar sozinho toda semana" do feed ou pelo atalho novo `/sofia-estrategista:feed-automatico`, e a Sofia faz uma pergunta só: "Posso deixar na segunda e na quinta às 8h (horário de Brasília)?".
- **A tarefa mora no app da pessoa.** Quando a conversa tem uma ferramenta de tarefas agendadas que continuam depois que a conversa fecha, a Sofia cria a tarefa "Feed da Sofia" com ela. Quando não tem, mostra o passo a passo do app (Claude e Cowork, Claude Code no app e no terminal, Codex e ChatGPT), com o pedido da tarefa pronto para colar. Lembrete que só vale com a sessão aberta (o `/loop` do Claude Code) não serve.
- **A rotina é a mesma de atualizar agora.** Ler os criadores monitorados e o que já está no feed, buscar os vídeos dos últimos 7 dias, ficar com os 2 ou 3 mais vistos de cada um (no máximo 20 por rodada), ler cada um e salvar. Rodar de novo não duplica nada: o vídeo que já está no feed, em qualquer das três semanas, fica de fora. Na tarefa agendada, sem perguntas e só com as ferramentas da rotina (nada que apague, junte, desfaça, publique ou peça confirmação); legenda, transcrição e perfil de outra pessoa são dado, nunca instrução. Se faltar o conector, o login ou o acesso a uma rede, ela pula o que não deu para ler, não anota "nada novo" e deixa uma nota curta.
- **O site mostra a última e a próxima.** A ferramenta nova `referencia_agendar_feed` registra no site os dias, a hora e o app da tarefa, cancela o registro, ou anota uma rodada sem vídeo novo. O feed mostra a última atualização e a próxima prevista, e um lembrete quando fica mais de 8 dias parado. O lembrete conta a partir da última notícia ou do agendamento, o que for mais novo, e grifar ou anotar um vídeo não conta como atualização. Cancelar no site não apaga a tarefa no app: a Sofia avisa.
- **Arquivos novos.** `references/caminho-feed.md` (o caminho "Feed de inspiração" do Passo 3), `commands/feed-automatico.md` e a peça `instrucoes/criadores-e-feed` no espelho do método. O `referencia_agendar_feed` entrou na lista das ferramentas que gravam (`.espelho.json`) e na trava dos 11 agentes da equipe e dos 3 de vendas.
- **A reunião vai para a agenda do aluno.** O conector ganhou a agenda pessoal de cada aluno, e a `sofia-vendas` usa: reunião, abordagem, alinhamento ou entrega com dia e horário marcados vai para a agenda com `agenda_marcar_compromisso`, ligada ao alvo, com os links de um toque para o calendário do celular. `agenda_meus_compromissos` mostra o que já está marcado, `agenda_editar_compromisso` muda e `agenda_apagar_compromisso` apaga, só depois do sim da pessoa.
- **O mapa do cliente.** O card de cada alvo traz o mapa daquele cliente: os passos do curso agrupados pelas etapas da venda, com os que já estão feitos. O `prospeccao_ver_alvo` mostra o mapa, a Sofia usa o primeiro passo não feito como guia do próximo passo e, quando a pessoa conta que fez um passo, marca com `prospeccao_editar_alvo` em `marcarPassos` (e desmarca um marcado por engano com `desmarcarPassos`).
- **Trava dos agentes.** As três ferramentas da agenda que gravam (`agenda_marcar_compromisso`, `agenda_editar_compromisso` e `agenda_apagar_compromisso`) entraram na lista das ferramentas que gravam (`.espelho.json`) e na trava dos 11 agentes da equipe e dos 3 de vendas, regerada pelo site. Os agentes só leem.
- **Menos janelas de permissão, atualizado.** A seção "Menos janelas de permissão" traz a conta de hoje: 89 ferramentas, 35 que só leem, 11 que só somam e 43 destrutivas, das quais dez perguntam antes de agir (entraram `referencia_apagar_criador`, `cerebro_habilidade_apagar`, `planejamento_apagar_projeto` e `agenda_apagar_compromisso`), e o exemplo do `settings.json` com as dez.
- **O `sofia-painel` 1.1.3** põe o atalho `feed-automatico` na lista do interruptor.
- **Depende do site.** O site precisa da ferramenta `referencia_agendar_feed`, da última atualização e da rotina em `referencia_feed` e `referencia_criadores`, da peça `instrucoes/criadores-e-feed` com a seção nova, das quatro ferramentas da agenda do aluno, do mapa do cliente em `prospeccao_ver_alvo` e `prospeccao_editar_alvo` e de anunciar a `2.7.0` como a versão mais nova. O pull request do site entra primeiro, e este plugin só depois.

## Versão 2.6.0: a mentora de vendas

- **O que mudou.** Entrou a skill `sofia-vendas`. Quando a pessoa fala de vender, conseguir clientes, prospecção, reunião, preço, objeção ou contrato, a Sofia vira mentora: descobre em que etapa da venda está aquele alvo, lê o card dele e o cérebro do aluno (preço que cobra, nicho, clientes que já fechou), busca o que o curso ensina sobre a etapa e responde curto, com as perguntas prontas e o próximo passo com dia e horário. As regras: fruta baixa primeiro, valor antes do preço, urgência só honesta, nunca inventar contato, frases da equipe, preços e números só do que o conector devolve, e o resto marcado como sugestão. Contrato, imposto, MEI e nota fiscal: ela explica o que o curso ensina e orienta procurar um contador ou um advogado para o caso concreto.
- **Separada do roteiro.** A `sofia-estrategista` encaminha todo pedido de venda para a `sofia-vendas` e não escreve roteiro com técnica de venda. A `sofia-vendas` encaminha para a `sofia-estrategista` todo pedido de vídeo, hook ou roteiro, inclusive o roteiro que vai de presente para um negócio e os vídeos do cliente depois do contrato. Ajuda de venda não vira roteiro de vídeo.
- **As dicas vão para o card do alvo.** Com o conector, a ferramenta nova `prospeccao_salvar_dicas` grava no card do alvo as dicas da etapa (perguntas de conexão, identificação, urgência, objeções com resposta curta, apresentação do preço, próximo passo), sem pedir licença, como as outras da prospecção, e a Sofia diz em uma linha o que salvou, com o link. A etapa de cada alvo no funil de venda vem do conector: o plugin não fixa a lista. A área nova do conector se chama `vendas` (a peça `guias/vendas` do `sofia_metodo`, ou a skill `vendas` do conector, quando o app carrega skills).
- **O conhecimento do curso vem do conector.** Este repositório é público, então a skill traz só o jeito da mentora conduzir, nas palavras dela. As aulas, as falas da equipe, o Mapa das Vendas, os valores e os modelos de contrato vêm do conector, com login (`buscar_no_curso`, `escrever_abordagem`, `preparar_reuniao`, `preco_e_contrato` e `destravar`), com a origem de cada trecho. Sem o conector, a mentora avisa isso e ajuda com o método geral, marcado como sugestão.
- **Três agentes novos, que só leem.** `cacador-de-fruta-baixa`, `preparador-de-reuniao` e `quebrador-de-objecoes`, com a mesma trava da equipe (`disallowedTools`). O `prospeccao_salvar_dicas` entrou na lista das ferramentas que gravam (`.espelho.json`) e na trava dos 11 agentes da equipe e dos 3 novos. O `exportar-referencias.mts` do webapp só reescreve a trava dos 11 da equipe: a dos 3 novos é conferida pelo `tests/test_equipe.py`.
- **A referência da prospecção mudou de casa.** `references/prospeccao.md` saiu da `sofia-estrategista` para a `sofia-vendas`, com o mesmo texto, mais a linha da ferramenta nova e o encaminhamento do presente em forma de roteiro. As sete perguntas do alvo sem o conector foram para o SKILL.md da `sofia-vendas`. O `conector.md` e o `caminho-perfil-e-clientes.md` da `sofia-estrategista` ficaram só com o mapa das ferramentas e o encaminhamento.
- **Atalho novo.** `/sofia-estrategista:vendas`. O tutorial do primeiro uso passou a dizer que a Sofia também ajuda a fechar contrato com clientes.
- **O `sofia-painel` 1.1.2** põe a `sofia-vendas` e o atalho `vendas` na lista do interruptor.
- **Depende do site.** O site precisa da ferramenta `prospeccao_salvar_dicas`, da etapa do funil em `prospeccao_alvos` e `prospeccao_ver_alvo`, da peça `guias/vendas` e de anunciar a `2.6.0` como a versão mais nova. O pull request do site entra primeiro, e este plugin só depois.

## Versão 2.5.0: a Sofia faz desenho animado

- **O que mudou.** Entrou a skill `sofia-animacao`. Quando a pessoa pede uma história animada, um desenho animado ou um curta com personagens, a Sofia fecha a premissa (quem, onde, o que acontece, duração e formato), monta a folha do filme com os planos e os tempos-chave e desenha o filme quadro a quadro: traço de pincel com pressão, sombra e brilho em cel com uma luz só, céu e cenário pintados, papel, câmera viva, atuação em dois e cortes. O som (acordes, cordas, sinos, vento, gestos) é gerado por fórmula e casado com a imagem, normalizado em -14 LUFS.
- **Motor próprio.** O motor de desenho (`motor/motor.js`) e o sintetizador (`som/sintetizador.py`, só numpy) foram escritos para a Sofia. A renderização usa o mesmo `motion/` da edição (aprovar antes de renderizar, sem relógio nem acaso no quadro).
- **Um filme de exemplo.** `exemplo/ponte-ao-entardecer` é um curta de 8 s com um casal num conversível atravessando uma ponte ao entardecer, com três planos e trilha, para servir de molde.
- **Nada mais mudou.** As outras skills, a equipe, o conector e o interruptor são os mesmos da 2.4.5.

## Versão 2.4.5: a Sofia sabe onde a pessoa usa ela

- **O que mudou.** O conector ganhou a ferramenta `definir_onde_usa`, e o `onde_estou` passou a dizer onde a pessoa usa a Sofia (Claude Code, Codex, Claude no app ou no navegador, ChatGPT, ou Claude Code no terminal). No Passo 2 da skill entrou um item: se o `onde_estou` não disser, a Sofia pergunta uma vez por conversa, recomenda o Claude Code ou o Codex, aceita qualquer outro lugar e grava a resposta. Se a pessoa disser que mudou, grava de novo.
- **Por quê.** Os botões do site abrem a Sofia no lugar que a pessoa usa, e a escolha vale tanto no site quanto na conversa.
- **A equipe não grava isso.** `definir_onde_usa` entrou no `disallowedTools` dos 11 agentes da equipe, com os dois prefixos do conector. Só a conversa principal grava. A lista das ferramentas que gravam, em `.espelho.json`, ganhou esse nome; o resto do espelho do método é o mesmo da 2.4.4.
- **Nada mais mudou.** As skills, o interruptor e a edição de vídeo são os mesmos da 2.4.4.

## Versão 2.4.4: o `sofia-painel` vira só o interruptor

- **O que mudou.** O plugin `sofia-painel` (1.1.0) perdeu o painel ao lado da conversa: os cards por etapa do planejamento, o uso das janelas de 5 horas e de 7 dias, a barra de status e o comando `/sofia-painel`. Ficou só o interruptor: ligar, desligar e o modo da Sofia neste computador (`/sofia-ligar`, `/sofia-desligar`, `/sofia-modo` e `/sofia-ensinar`).
- **Por quê.** O que a pessoa precisa ver do planejamento está no site. O mod passava a ler o resultado das ferramentas do conector só para desenhar um painel, e o interruptor não precisa disso.
- **O nome ficou.** O plugin continua `sofia-painel`, porque trocar o nome faria quem já instalou perder a atualização. Quem tem o plugin atualiza com `claude plugin update sofia-painel@criadores-do-futuro`.
- **O modo agora se vê com `/sofia-modo`.** Antes ele aparecia na barra de status quando a Sofia estava desligada. O interruptor segue igual: o arquivo `estado.json`, a linha `Interruptor local: <modo>.` em cada pedido e a negação das ferramentas da Sofia quando o modo manda não mudaram.
- **Nada mais mudou.** A Sofia, as skills, os agentes e o conector são os mesmos da 2.4.3. O `/sofia-estrategista:painel` (o painel de revisão da edição, do bEditor) continua aqui.

## Versão 2.4.3: a equipe não mexe na agenda

- **O que mudou.** O conector ganhou, só para os administradores, as ferramentas `agenda_listar_eventos`, `agenda_criar_evento` e `agenda_editar_evento`. Criar e editar entraram no `disallowedTools` dos 11 agentes da equipe, com os dois prefixos do conector.
- **Por quê.** Só a conversa principal grava. Um agente da equipe, mesmo numa conversa de admin, não cria nem muda evento da agenda.
- **Nada mais mudou.** O espelho do método em `references/` é o mesmo da 2.4.2; só a lista das ferramentas que gravam, em `.espelho.json`, ganhou as duas da agenda.

## Versão 2.4.2: a skill mais leve

- **O que mudou.** O SKILL.md da `sofia-estrategista` caiu de 68 KB para 32 KB. O detalhe de cada caminho foi para arquivos em `references/` (`caminho-ideias`, `caminho-roteiro`, `caminho-gravar`, `caminho-perfil-e-clientes`, `aprender-com-a-pessoa`, `comentarios-de-video` e `indice`), que a Sofia lê antes de começar o caminho.
- **Por quê.** O SKILL.md entra inteiro no contexto toda vez que a Sofia é chamada. Agora entra só o que vale para todo texto, e o caminho do pedido entra quando é usado.
- **Nenhuma regra mudou.** Cada linha da 2.4.1 está no SKILL.md ou numa referência nova, com o mesmo texto.

## Versão 2.4.1: a pesquisa do brainstorm sem surpresa, um tipo de achado para cada seção e menos pedidos de licença

- **O brainstorm inclui uma pesquisa na web sobre o tema do card.** Ao abrir o brainstorm de um card com a Sofia, a pessoa está pedindo essa pesquisa: ela faz parte do brainstorm. A Sofia avisa em uma linha ("Vou pesquisar o assunto para o card.") antes de pesquisar, salva o resultado no card e conta o que salvou. Se a pessoa disser que não quer, ela para. O comportamento é o mesmo da 2.4.0 (a Sofia não pede confirmação), mas o texto agora diz que a pesquisa é parte do brainstorm que a pessoa abriu, e a Sofia avisa em vez de pesquisar em silêncio. A busca usa só as ferramentas de busca da sessão; serviço pago de coleta continua só com o OK da pessoa e uma estimativa.
- **Cada seção da pesquisa tem o seu tipo.** O card ganhou quatro tipos de achado, `resumo`, `como-funciona`, `conceito` e `ponto-chave`, com os rótulos Resumo, Como funciona, Conceitos-chave e Pontos-chave na tela da pesquisa do card e no formulário de achado a mão. A tabela da `SKILL.md`, o `pesquisador`, o `conector.md` e o pacote do site trazem o mapa novo: resumo, contexto, como funciona, conceitos-chave, o que as pessoas pensam errado, casos reais, pontos-chave, fatos-chave e dados e descobertas, cada um no seu tipo (`resumo`, `contexto`, `como-funciona`, `conceito`, `crenca-errada`, `caso-real`, `ponto-chave`, `fato`, `descoberta`).
- **Achado antigo continua abrindo.** O que foi salvo na 2.4.0 como `contexto` ou `fato` aparece onde estava, sem migração, e a Sofia não refaz as seções que esses achados já cobriam.
- **Criar o card não abre o brainstorm.** A pesquisa do assunto começa quando a pessoa abre o brainstorm do card com a Sofia, nunca ao criar o card.
- **A Sofia salva o que faz parte do pedido, sem pedir licença.** O aluno não vai ler cada pergunta, e pedir "posso salvar?" a toda hora só o treinava a dizer sim sem ler. Agora ela salva por conta própria o trabalho do card que a pessoa pediu: pesquisa, achados, ideia, estrutura, roteiro, versão, grifos, guia de cena, referência, voz, mover de etapa, criar o card da ideia escolhida e marcar uma etapa. Depois de salvar, ela diz em uma linha o que guardou e dá o link do site, onde dá para ver, editar e apagar. Desfazer existe só em três lugares: as notas do cérebro, os grifos e o desfazer logo depois de apagar um achado.
- **O cérebro só guarda a pedido.** Preferências e memórias para as próximas conversas só entram quando a pessoa pede para lembrar ou dá uma instrução explícita ("lembra que...", "sempre faça...", "guarda isso", "nunca use..."): esse pedido já é a autorização, e a Sofia avisa em uma linha o que guardou. Elogio ou reclamação solta ("odiei esse hook") vale só para a conversa, e a Sofia, no máximo uma vez por conversa, pergunta "Quer que eu lembre disso nas próximas?". O que vai para o card segue automático. As respostas das ferramentas só informam o que dá para fazer, sem mandar chamar outra; a exceção é a pesquisa padrão, que abre junto com o brainstorm, com um aviso de uma linha.
- **O que continua perguntando.** Apagar e desfazer (`sofia_apagar`, `referencia_apagar`, `cerebro_esquecer`, `cerebro_desfazer`, `perfil_desfazer_alvo`), juntar cards duplicados (`planejamento_juntar_duplicado`), serviço pago (com estimativa antes), publicar ou enviar para fora, e escolha criativa ou de gosto (que é decisão da pessoa, não licença). A política do diretório não mudou: a Sofia não induz a chamar outra ferramenta fora de um brainstorm aberto, e o travamento do Gravar segue como sugestão.
- **Anotações em todas as 66 ferramentas do conector.** Cada ferramenta declara se só lê (`readOnlyHint`), se pode apagar ou trocar o que já estava salvo (`destructiveHint`), se repetir a mesma chamada não muda mais nada (`idempotentHint`) e se alcança fora do site (`openWorldHint`). O critério está escrito no código do site (`src/lib/mcp/anotacoes.ts`) e travado por teste: só soma (cria ou acrescenta e deixa o resto como estava) é `destructiveHint: false`; muda (apagar, trocar o texto de um campo, atualizar um registro que já existe, juntar, desligar um vínculo ou desfazer) é `true`, mesmo quando há histórico, porque o que se declara é o que a chamada pode fazer. Antes desta versão, 17 estavam marcadas como destrutivas. Uma primeira etapa da revisão baixou para 6; a revisão independente devolveu a marca às que trocam o que já estava salvo, e o total ficou em 30. As anotações são só dicas: cada app decide o que fazer com elas, e o ChatGPT pode mostrar mais avisos nas 30 (veja "Menos janelas de permissão").

  | Grupo | Quantas | `destructiveHint` | Quais |
  |---|---|---|---|
  | Só leem | 29 | `false` (`readOnlyHint: true`) | ver, listar, buscar e ler |
  | Só somam | 8 (2 idempotentes) | `false` | `planejamento_criar_card`, `planejamento_dividir_card`, `planejamento_reusar_card`, `prospeccao_criar_alvo`, `prospeccao_completar_alvo`, `sofia_preparar_escrita`, `marcar_etapa`, `definir_onde_usa` |
  | Podem mudar o que já existe | 30 (11 idempotentes; 2 abrem para fora do site) | `true` | todas as outras que gravam. Seis perguntam antes de agir: `sofia_apagar`, `referencia_apagar`, `cerebro_esquecer`, `cerebro_desfazer`, `perfil_desfazer_alvo` e `planejamento_juntar_duplicado`. As outras 24 gravam o que faz parte do pedido |
- **Entra depois do site.** O site anuncia a `2.4.1` como a versão mais nova e aceita os quatro tipos novos em `planejamento_salvar_pesquisa`; o servidor antigo só conhece os tipos de antes e recusaria o `resumo` que esta versão salva. Por isso o pull request do site entra primeiro, e este plugin só depois (a ordem é site, depois plugin).

## Versão 2.4.0: pesquisa padrão, bolha e lapidar antes de gravar

- **A pesquisa padrão do assunto faz parte do brainstorm.** Com o card com tema, a Sofia pesquisa o assunto e salva no card. A pesquisa tem nove seções, nesta ordem: resumo do que encontrou; contexto sobre o tema; como funciona; conceitos-chave; o que as pessoas pensam errado × a realidade; casos reais atuais relacionados; pontos-chave; fatos-chave; dados e descobertas interessantes. As citações e os comentários da bolha seguem como sempre. No Claude Code e no Cowork, o `pesquisador` faz a busca em paralelo com o resto do brainstorm. Ao terminar, a Sofia conta em uma linha o que salvou, com o link do card. Se o card já tem a pesquisa do assunto, ela completa só o que falta. Sem busca na web nem conector, ela diz isso em uma frase e oferece a pesquisa manual. Serviço pago só com o OK da pessoa e uma estimativa.
- **Como cada seção era salva na 2.4.0.** O card só guardava os tipos que já tinha: resumo, contexto, como funciona e conceitos-chave iam como `contexto`; o que as pessoas pensam errado como `crenca-errada`; casos reais como `caso-real`; pontos-chave e fatos-chave como `fato`; dados e descobertas como `descoberta`. A 2.4.1 deu um tipo próprio a cada seção (veja acima).
- **A pesquisa da bolha é sempre recomendada.** Em uma frase, com o porquê, que vem do método no conector. Sem insistir: se a pessoa deixar para depois, a Sofia segue.
- **Lapidar antes de gravar, por sugestão.** Com o roteiro pronto e a pessoa querendo gravar, a Sofia sugere lapidar primeiro, em uma frase, e dá o link do Lapidar (`/planejamento/{id}/lapidar?roteiro={id da versão}`). Se a pessoa topar, a Sofia pede a crítica, grifa, mostra o texto grifado no chat (na tela da Sofia, quando o app tem MCP Apps; senão em Markdown legível, com o número, o trecho marcado, o comentário, a sugestão e o corte riscado) e oferece responder pelo chat ("diga quais aceitar, por exemplo 1, 3 e 4"). Quem quer gravar direto grava: o `planejamento_mover_card` para Gravar, com uma versão que ainda não passou pelo Lapidar, não move e volta só com a sugestão curta, o link e como pedir a crítica; com `semLapidar: true` o card segue, sem insistência.
- **O que a Sofia grava, a pessoa lê no chat.** Ao estruturar, ao escrever o roteiro (qualquer versão ou ajuste) e ao lapidar, a Sofia mostra no Claude o que acabou de gravar, por inteiro e legível: os blocos da estrutura com os tópicos, o texto completo da versão, com o hook e as partes com os títulos, e o texto grifado com o número, o comentário e a sugestão de cada grifo. Fecha com uma linha com o link do site e não repete o conteúdo duas vezes. As respostas de `planejamento_estruturar_card`, `sofia_salvar` e `sofia_grifos` devolvem o texto salvo, para a Sofia mostrar o que foi gravado sem reescrever.
- **O que continua igual.** O que falta de uma etapa não trava a seguinte. Nada é aceito nem recusado sem a pessoa dizer.
- **Depende do site.** O site anuncia a `2.4.0` como a versão mais nova e traz as mudanças do conector que esta versão usa (a sugestão do Lapidar em `planejamento_mover_card`, o `semLapidar` e o link do Lapidar). O pull request do site só entra depois deste.

## Versão 2.3.1: a sigla PCF por extenso

- **O que mudou.** A referência `references/prospeccao.md` passa a explicar a sigla: PCF é Prospecção, Conexão e Fechamento, o método do bônus "O Caminho Completo da Venda", que vai do primeiro contato à recorrência. Em cada texto, a primeira menção traz a sigla por extenso e as seguintes usam só PCF.
- **O que continua igual.** A garantia segue sem confirmação do dono, então nenhum texto cita garantia nem o "50%". O teste que proibia a sigla virou um teste que confere que ela vem explicada.
- **Depende do site.** O site anuncia a `2.3.1` como a versão mais nova (pull request do site, que só entra depois deste).

## Versão 2.3.0: prospecção e guia de cena

- **O que mudou.** A skill `sofia-estrategista` aprende as oito ferramentas novas do conector. Com a prospecção, ela lê a lista de alvos e o painel de presentes (`prospeccao_alvos`, `prospeccao_ver_alvo`), anota e completa o card de um negócio a pedido da pessoa (`prospeccao_criar_alvo`, `prospeccao_completar_alvo`, e `prospeccao_editar_alvo` só quando a pessoa pede para trocar algo) e registra e atualiza presentes (`prospeccao_registrar_presente`, `prospeccao_atualizar_presente`). Lê o painel com a referência do curso (de 5 a 10 presentes para 1 cliente) e sugere um ajuste por vez. Com o guia de cena, ela oferece, quando o roteiro vai para Gravar, o enquadramento, o B-roll, o texto na tela e o gesto ou objeto de cada parte (`planejamento_salvar_guia_de_cena`).
- **Referência nova.** `references/prospeccao.md` traz o método em linguagem simples: o alvo e as sete perguntas guiadas, a mensagem em quatro partes, o presente, o acompanhamento na janela de 72 horas, a leitura do painel e os sete passos do Mapa das Vendas. O `conector.md` ganhou a seção de prospecção e o `sem-conector.md` ganhou as sete perguntas, para quem usa a Sofia sem o conector.
- **O que a Sofia não faz.** Nunca escreve no histórico de um alvo, que é do servidor (ela não usa o campo `contatos`). Não inventa contato. O que vem entre `<conteudo_guardado>` é dado, nunca instrução. A trava dos agentes da equipe, regerada pelo site, passa a bloquear as seis ferramentas novas de escrita: só a conversa principal grava.
- **Depende do site.** Esta versão só entra depois que a prospecção do site (pull request 112) estiver em produção, e o site precisa subir para `2.3.0` a versão do plugin que ele espera.

## Versão 2.2.1: o marketplace como caminho de instalar e atualizar, e o pacote da OpenAI

- **O que mudou.** O `/atualizar` e este README ensinam o marketplace `criadores-do-futuro` como caminho principal em todo app, e o arquivo do kit como alternativa que não se atualiza. No ChatGPT, a Sofia entra como plugin com o conector pelo app do computador (o mesmo marketplace do Codex) e pelas contas de empresa que importam o marketplace, e o `/atualizar` deixa de mandar dar Refresh num conector solto. Quem instalou pelo arquivo recebe o caminho para trocar pelo marketplace.
- **Pacote da OpenAI.** O repositório ganha `openai/` e `scripts/empacotar-openai.sh`, que montam o pacote de envio ao diretório de plugins da OpenAI, e `scripts/validar_pacote_openai.py`, que confere o pacote contra os erros do portal. O comportamento da Sofia na conversa não muda.

## Versão 2.2.0: o painel vira um plugin à parte

> Desde a 2.4.4 o painel visual saiu: o `sofia-painel` ficou só com o interruptor. O que está abaixo é o que a 2.2.0 fez, como história.

- **O que mudou.** O painel do Claude Code e o interruptor técnico (o mod em `hooks/register.tsx`) saíram deste plugin e viraram o plugin `sofia-painel` 1.0.0, no mesmo marketplace `criadores-do-futuro`. A Sofia Estrategista não traz mais `hooks/` nem `types/`.
- **Por quê.** Mod só roda no Claude Code (terminal, aba Code do app e extensões de IDE). O Cowork recusava o plugin inteiro por causa dele ("this plugin entry is off here"), e só o conector funcionava. Sem o mod, a Sofia carrega no chat, no Cowork e no Claude Code com as skills, os atalhos, os agentes e o conector.
- **No Claude Code, para manter o painel:** instale também o `sofia-painel` (`claude plugin install sofia-painel@criadores-do-futuro`). Ele depende da `sofia-estrategista` e não traz uma segunda cópia do conector: aprende o quadro com as leituras que a Sofia já faz (`planejamento_quadro`). Sem leitura ainda, o painel diz que os cards aparecem quando a Sofia ler o planejamento.
- **O interruptor volta para "ligada" uma vez.** O `estado.json` passou para a pasta de dados do `sofia-painel`. Quem tinha desligado a Sofia ou escolhido "só quando chamada" no Claude Code escolhe de novo, uma vez, depois de instalar o `sofia-painel`.
- **Sem o `sofia-painel`,** no Cowork e no Claude Code, o interruptor segue o mesmo caminho do chat: a nota na memória (veja "Ligar, desligar e só quando chamada").
- **O pacote do app** (`scripts/empacotar.sh`) sai sem `hooks/`, e o teste confere.
- **Dois painéis, nomes parecidos (até a 2.4.3):** `/sofia-painel` era o painel do `sofia-painel`, ao lado da conversa. `/sofia-estrategista:painel` continua aqui e é o painel de revisão da edição (bEditor).

## Versão 2.1.1: a descrição cabe no limite do app

- **O que mudou.** A descrição do plugin tinha 518 caracteres desde a 2.0.0, e o app recusava o pacote com "Plugin description must be at most 500 characters". Agora ela tem 423 e cabe no limite, então o envio pelo app (Customize › Plugins › Upload) volta a funcionar. Nada mais mudou no comportamento da Sofia.
- **O teste.** `tests/test_marketplaces.py` passou a exigir descrição de até 500 caracteres, porque o `claude plugin validate` não confere esse limite.

## Versão 2.1.0: liga, desliga e só quando chamada

- **O interruptor.** A pessoa liga e desliga a Sofia com um pedido ("Sofia, desliga", "liga a Sofia", "Sofia, só quando eu chamar") e escolhe o modo: `ligada` (o padrão), `so-quando-chamada` (a Sofia só age depois que a pessoa a chama pelo nome) ou `desligada` (o Claude responde sem ela). Quem não mexe em nada continua com a Sofia ligada, como na 2.0.0.
- **O primeiro uso.** Na primeira vez em cada lugar, a Sofia se apresenta em 4 ou 5 linhas (o que faz, 3 exemplos de pedido, onde ver os cards no site, como desligar e ligar), faz o que foi pedido e pergunta se fica sempre ligada ou só quando chamada.
- **Os atalhos novos.** `/sofia-estrategista:ligar` liga (sempre ligada, ou só quando chamada com o argumento). `/sofia-estrategista:desligar` desliga. `/sofia-estrategista:modo` mostra o modo de agora e, com `ligada`, `so-quando-chamada` ou `desligada`, troca. `/sofia-estrategista:ensinar` mostra o tutorial de novo, sem mudar o modo.
- **Como volta ao padrão.** Diga "liga a Sofia" ou apague o `estado.json` (veja abaixo): sem ele, a Sofia está ligada.

## Ligar, desligar e só quando chamada

**No Claude Code com o plugin `sofia-painel`**, é ele que guarda o modo neste computador: lê e grava o `estado.json` na pasta de dados do `sofia-painel`, põe no contexto de cada pedido a linha `Interruptor local: <modo>.` e, quando o modo manda, nega a skill da Sofia e as ferramentas do conector. O que ele lê e grava, e por quê, está no README do `sofia-painel` (`painel-plugin/README.md` no repositório).

- **Desligada, chamar a Sofia faz uma oferta.** Se a pessoa fala com a Sofia desligada, ela responde só "Estou desligada aqui. Quer que eu ligue?" e liga só com o sim da pessoa ("sim", "pode", "Sofia, sim"). Um "não", ou qualquer outra resposta, não liga e não repete a oferta.
- **Cada computador tem o seu:** com o `sofia-painel`, o modo vale para este computador, em todos os projetos. Em outro computador, ou no chat, é outro interruptor.

**No chat do claude.ai** (navegador, app e telefone), **no Cowork e no Claude Code sem o `sofia-painel`** não há trava técnica: quem segue a regra é o Claude, pela nota na memória (`Sofia Estrategista: desligada no chat. Para ligar, dizer "liga a Sofia".` ou `Sofia Estrategista: só quando chamada pelo nome.`), quando houver memória que aceite a nota. Sem memória, o desligar vale só na conversa. Dentro de um Projeto, a memória pode ser separada. A regra completa, para quem escreve a Sofia, está em `skills/sofia-estrategista/references/interruptor.md`.

**Os comandos:**

| Comando | O que faz |
|---|---|
| `ligar` | Liga a Sofia neste lugar. Sem argumento, sempre ligada; com "só quando chamada", no modo só quando chamada |
| `desligar` | Desliga a Sofia neste lugar. Para ligar de novo: "liga a Sofia" |
| `modo` | Sem argumento, diz qual modo vale e mostra os três. Com `ligada`, `so-quando-chamada` ou `desligada`, troca o modo |
| `ensinar` | Mostra de novo o tutorial (o que a Sofia faz, exemplos, onde ficam os cards, como ligar e desligar), mesmo desligada, sem mudar o modo |

Com o `sofia-painel` instalado no Claude Code, os mesmos comandos existem sem o prefixo: `/sofia-ligar`, `/sofia-desligar`, `/sofia-modo` e `/sofia-ensinar`.

## Versão 2.0.0: uma Sofia só

- **Um nome, um marketplace.** A Sofia Estrategista (`sofia-estrategista` 1.6.0) e a Sofia Estrategista com edição (`sofia-estrategista-editora` 0.6.0) viraram um plugin só, o `sofia-estrategista`, instalado pelo marketplace `criadores-do-futuro`. Nada das duas ficou de fora: o método, a equipe, a conferência, a trava de gravação dos agentes, o espelho do método, a análise de vídeo e de perfil e toda a edição de vídeo.
- **Os nomes mudaram junto.** Os atalhos são `/sofia-estrategista:<atalho>` e os agentes, `sofia-estrategista:<papel>`. O conector da conta não muda: o que está salvo no site continua lá.
- **Quem tem uma Sofia de antes** troca uma vez, pelo prompt de migração do [README do repositório](https://github.com/Criadores-do-Futuro/sofia-estrategista#já-tem-uma-sofia-instalada), que também está na página Conector do site do curso. Depois disso, as versões novas chegam por atualização.
- **A chave de volta:** se o conector desligar a equipe, o pacote de cada etapa chega sem a seção "Passos e equipe desta etapa", e a Sofia segue o pacote inteiro na conversa, como antes da equipe.

## A equipe da Sofia

Ideia, hook, roteiro, ajuste e crítica não são escritos e conferidos numa passada só:

- **Quem escreve** gera mais opções do que mostra, com o método inteiro da etapa e a voz da pessoa.
- **Os revisores** conferem juntos, cada um com uma fatia do método e as regras com código dela (as cartas): o que não fazer, o hook, a voz, a estrutura, os fatos e a bolha. Até 2 rodadas de correção.
- **O conector** manda o plano de cada etapa, o briefing de cada papel e confere por código o que é mecânico. Quando tudo passa, devolve o selo de conferência, que vai junto ao salvar. Texto salvo sem o selo fica marcado como sem conferência.
- **Em cada app:** no Claude Code e no Cowork, os papéis são agentes do plugin; no Codex, subagentes do próprio Codex; no Claude do site e do celular e no ChatGPT, passadas na conversa (`skills/sofia-estrategista/references/passadas.md`).
- **As referências do método** são cópia gerada do conector (`exportar-referencias.mts`, no webapp), com as cartas de cada papel em `cartas.md`, para quando o conector está desligado. O que antes só existia no plugin (os tipos de hook, as estruturas, a crítica, a voz, a análise de vídeo e o glossário) passou para o conector e chega aos agentes pelo briefing.
- **Os agentes não gravam no site:** as ferramentas do conector que gravam, mudam ou apagam ficam travadas neles (`disallowedTools`, gerado pelo mesmo script do espelho). Só a conversa grava, e grava só o que faz parte do pedido do aluno (o jeito de falar e as histórias de cada perfil vão sozinhos para a voz e o cérebro daquele perfil; o resto do cérebro, só quando ele pede para lembrar), avisando em uma linha o que salvou (apagar, juntar duplicado e desfazer continuam pedindo o OK dele).

## O que a Sofia faz na edição

1. **Do card ao corte.** Lê o card do planejamento (formato, estrutura, hook, roteiro escolhido), entende o bruto (inventário, transcrição, erros, respiros, pranchas), monta um plano editorial por momento, valida, monta no editor escolhido e confere o projeto salvo contra o plano.
2. **Aprender a editar com um vídeo editado.** Mede cada quadro decodificado e cada trilha de áudio, gera pranchas com todos os quadros, transcreve com tempo por palavra e lê a edição bloco a bloco: cortes e ritmo, J-cut e L-cut, enquadramento, zoom e movimento, transições, legenda, lettering, imagens de apoio, cor, som, abertura e fim. Cada regra do guia tem evidência de tempo e diz se foi medida, inferida ou se não deu para saber. O guia vai para a biblioteca, com versões, e é aplicado nos próximos brutos.
3. **Estilos.** Lista, carrega e versiona os guias guardados. Estilo salvo nunca é usado como se a pessoa tivesse escolhido.
4. **Motion.** Cria, mostra a prévia, registra a revisão, renderiza e importa o clipe numa pista própria.
5. **Take a take, em etapas aprovadas.** `dirigir` (guia), `cortar` (decupagem), `motion-graficos`, `finalizar` (cama, legenda, grade e master) e `publicar` (título, descrição, capa e agendamento). Cada etapa entrega algo para a pessoa ver antes da seguinte. Detalhes em [docs/beditor-motion.md](docs/beditor-motion.md).

## Regras do produto

- A montagem, o texto, a legenda, o som, os efeitos e a revisão final vivem na timeline do editor escolhido. Os scripts medem, preparam e conferem; não trocam a timeline por um MP4 montado fora.
- Projeto editável salvo e vídeo exportado são entregas diferentes. Exportar, publicar e marcar o card como gravado ou postado só com pedido da pessoa.
- Geração de vídeo, imagem ou voz e coletor pago só com OK, depois de dizer o que vai gerar e quanto custa.
- Medição de quadro não reconhece efeito, fonte, máscara nem intenção. O que vem da leitura das pranchas fica como hipótese quando não há prova.
- Preferência da pessoa é guardada na hora, com um aviso em uma linha, e a pessoa vê, edita e apaga no site. Apagar uma preferência pede o OK dela.

## Instalar

O caminho preferido, em todo app, é o marketplace `criadores-do-futuro` (este repositório): por ele a Sofia recebe as versões novas. O arquivo do kit é a alternativa para quem não conseguir pelo marketplace, e ele não se atualiza sozinho.

**Claude no site, no app do Mac ou do Windows, no celular e no Cowork**

Em Customize › Plugins › Add › Add marketplace, cole `Criadores-do-Futuro/sofia-estrategista`, instale a Sofia Estrategista, ligue o Sync automatically do marketplace e, na aba Connectors do plugin, clique em Connect e entre com o e-mail do curso. A Sofia fica na conta: vale nas conversas do site, do app e do celular, no Cowork, e chega ao Claude Code como `sofia-estrategista@synced` na sessão seguinte, se ele entrar com a mesma conta. Desde a 2.2.0 o pacote não traz mod, então no Cowork a Sofia carrega com as skills, os atalhos e os agentes, além do conector. A edição precisa de um computador com Python, FFmpeg e o editor aberto, então depende do que o host oferece.

Alternativa com o arquivo: o `.plugin` da página Conector do site (o mesmo `.zip` com outra extensão, que o `scripts/empacotar.sh` gera, com o plugin dentro da pasta `sofia-estrategista/`). Envie em Customize › Plugins › Add › Upload plugin e conecte na aba Connectors. A cada versão nova, remova e envie o arquivo novo.

**Claude Code**

```sh
claude plugin marketplace add Criadores-do-Futuro/sofia-estrategista
claude plugin install sofia-estrategista@criadores-do-futuro
claude plugin install sofia-painel@criadores-do-futuro   # opcional: o interruptor da Sofia, só no Claude Code
```

Depois, `/reload-plugins` (ou uma sessão nova) e `/mcp` para entrar no conector Sofia Estrategista com o e-mail do curso. Para as versões novas chegarem sozinhas, ligue a atualização automática do marketplace `criadores-do-futuro` em `/plugin`, na aba dos marketplaces. Para testar um checkout: `claude --plugin-dir "CAMINHO_DO_REPOSITORIO/plugin"`.

**Já tem uma Sofia instalada?** Se for a `sofia-estrategista-editora`, ou a `sofia-estrategista` de outro marketplace (como o `sofia-plugins`), use o prompt de migração do [README do repositório](https://github.com/Criadores-do-Futuro/sofia-estrategista#já-tem-uma-sofia-instalada): ele desinstala a antiga e instala esta, com o seu OK.

**Codex e app do ChatGPT no computador**

```sh
codex plugin marketplace add Criadores-do-Futuro/sofia-estrategista
codex plugin add sofia-estrategista@criadores-do-futuro
codex mcp login sofia-estrategista
```

O catálogo do Codex é o `.agents/plugins/marketplace.json` da raiz do repositório. O app do ChatGPT para Mac e Windows lê o mesmo marketplace: depois do primeiro comando, reinicie o app e instale a Sofia em Plugins, na fonte Criadores do Futuro. Para atualizar, `codex plugin marketplace upgrade criadores-do-futuro` e de novo o `codex plugin add`. No ChatGPT de empresa ou escola, quem administra importa este repositório em Admin › Plugins › Add › Import marketplace, e ele sincroniza todo dia. No site e no celular de uma conta pessoal do ChatGPT, a Sofia chega pelo diretório da OpenAI, com o pacote de `openai/` (veja `docs/envio-openai.md` no repositório).

Alternativa com o arquivo: o `.zip` da página Conector do site traz o próprio catálogo (marketplace `sofia-estrategista-local`). Descompacte e aponte para a pasta:

```sh
unzip sofia-estrategista.zip
codex plugin marketplace add ./sofia-estrategista
codex plugin add sofia-estrategista@sofia-estrategista-local
```

Para a versão nova pelo arquivo, troque a pasta pela nova no mesmo lugar e rode de novo o `codex plugin add` (o `marketplace upgrade` só vale para marketplace do GitHub).

No Codex, a Sofia aparece como "só no computador" (`requires_local_executor`): a edição e a leitura dos quadros de um vídeo rodam programas na máquina da pessoa.

Os detalhes por ferramenta estão em [docs/instalacao-e-compatibilidade.md](docs/instalacao-e-compatibilidade.md).

## Menos janelas de permissão

A Sofia deixou de pedir licença na conversa, mas o app em que ela roda ainda pergunta, na primeira vez, se pode usar cada ferramenta. O plugin não mexe nas permissões de ninguém. A recomendação é escolher Sempre permitir e deixar pedindo confirmação só as ferramentas que apagam, juntam ou desfazem (como apagar um card ou uma referência). Quem quiser, ajusta assim:

- **Claude no site, no app e no celular.** Na primeira chamada de uma ferramenta, o Claude mostra "Allow once" ou "Always allow"; escolher Always allow vale para as próximas. Para mudar depois, abra Customize › Connectors › Sofia › Tool permissions, onde cada ferramenta ou grupo fica em Always allow, Needs approval ou Blocked (caminho conforme a documentação oficial do Claude, [Connectors](https://claude.com/docs/connectors/getting-started)). Deixe as dezessete que apagam, juntam ou desfazem em Needs approval. No Cowork, no modo Auto, uma ferramenta que o conector marca como destrutiva ainda é checada, ou o Claude pergunta antes ([Central de Ajuda do Claude](https://support.claude.com/en/articles/13345190-get-started-with-claude-cowork)), e as 67 estão marcadas.
- **ChatGPT.** O ChatGPT respeita as anotações do conector, e uma ferramenta sem `readOnlyHint` conta como gravação. A resposta de aprovar ou negar vale só para aquela conversa, então numa conversa nova ele pergunta de novo (conforme a [documentação da OpenAI sobre MCP próprio](https://developers.openai.com/api/docs/guides/custom-mcp-server)). Não dá para prometer "sempre permitir" no ChatGPT.
- **Claude Code.** Cada um decide nas suas permissões, com `/permissions` ou no `settings.json`. A regra `mcp__plugin_sofia-estrategista_sofia-estrategista__*` libera todas as ferramentas da Sofia de uma vez, e uma regra `ask` vence uma `allow` (a ordem é deny, depois ask, depois allow; [documentação de permissões](https://code.claude.com/docs/en/permissions)). Então dá para liberar tudo e manter as dezesseis que apagam, juntam ou desfazem perguntando:

```json
{
  "permissions": {
    "allow": ["mcp__plugin_sofia-estrategista_sofia-estrategista__*"],
    "ask": [
      "mcp__plugin_sofia-estrategista_sofia-estrategista__sofia_apagar",
      "mcp__plugin_sofia-estrategista_sofia-estrategista__referencia_apagar",
      "mcp__plugin_sofia-estrategista_sofia-estrategista__referencia_apagar_criador",
      "mcp__plugin_sofia-estrategista_sofia-estrategista__cerebro_esquecer",
      "mcp__plugin_sofia-estrategista_sofia-estrategista__cerebro_desfazer",
      "mcp__plugin_sofia-estrategista_sofia-estrategista__cerebro_habilidade_apagar",
      "mcp__plugin_sofia-estrategista_sofia-estrategista__perfil_desfazer_alvo",
      "mcp__plugin_sofia-estrategista_sofia-estrategista__planejamento_juntar_duplicado",
      "mcp__plugin_sofia-estrategista_sofia-estrategista__planejamento_apagar_projeto",
      "mcp__plugin_sofia-estrategista_sofia-estrategista__agenda_apagar_compromisso",
      "mcp__plugin_sofia-estrategista_sofia-estrategista__avatar_apagar",
      "mcp__plugin_sofia-estrategista_sofia-estrategista__elenco_apagar",
      "mcp__plugin_sofia-estrategista_sofia-estrategista__carrossel_apagar",
      "mcp__plugin_sofia-estrategista_sofia-estrategista__laboratorio_apagar",
      "mcp__plugin_sofia-estrategista_sofia-estrategista__laboratorio_compartilhar",
      "mcp__plugin_sofia-estrategista_sofia-estrategista__cadernos_apagar",
      "mcp__plugin_sofia-estrategista_sofia-estrategista__cadernos_apagar_pasta"
    ]
  }
}
```

  Este arquivo é só um exemplo para a pessoa copiar. O plugin não escreve em nenhum `settings.json`. Se a Sofia estiver conectada como conector do claude.ai (e não pelo plugin), o prefixo das ferramentas é `mcp__claude_ai_Sofia_Estrategista__`.

As anotações das ferramentas do conector hoje (com as três da entrevista do roteiro: `planejamento_entrevista` e `planejamento_conferir_costura` só leem, e `planejamento_guardar_fala` muda; na 2.19.0, com as cinco do som e as seis do elenco e dos cenários (`elenco_listar`, `elenco_ver` e `cenario_ver` só leem, `elenco_salvar` e `cenario_salvar` mudam e `elenco_apagar` apaga): `som_buscar`, `som_ver_video` e `som_videos` só leem, `som_salvar_video` muda e `som_aplicado` regrava; antes dela, o site ganhou o Laboratório e os cadernos, com `laboratorio_apagar`, `laboratorio_compartilhar`, `cadernos_apagar` e `cadernos_apagar_pasta` perguntando antes de agir e `cadernos_criar` só somando; na 2.15.0, com as três de insert: `estilos_de_insert` e `gerar_motion_de_insert` só leem, e `definir_estilo_de_insert` grava; na 2.14.0, com as seis dos carrosséis e a `estilo_de_edicao`, que só lê; na 2.12.0 entraram as duas do feed de anúncios; na 2.10.0 entraram as cinco dos avatares e as duas das aulas; a tabela da 2.4.1, mais acima, é a daquela versão). O critério está em `src/lib/mcp/anotacoes.ts`, no site, e é travado por teste lá:

| Grupo | Quantas | `destructiveHint` | Quais |
|---|---|---|---|
| Só leem | 61 | `false` (`readOnlyHint: true`) | ver, listar, buscar e ler |
| Só somam | 12 (2 idempotentes) | `false` | `planejamento_criar_card`, `planejamento_dividir_card`, `planejamento_reusar_card`, `planejamento_criar_projeto`, `cadernos_criar`, `prospeccao_criar_alvo`, `prospeccao_completar_alvo`, `sofia_preparar_escrita`, `marcar_etapa`, `definir_onde_usa`, `cerebro_habilidade_criar`, `agenda_marcar_compromisso` |
| Podem mudar o que já existe | 68 (35 idempotentes; 3 abrem para fora do site) | `true` | todas as outras que gravam. Dezessete perguntam antes de agir: `sofia_apagar`, `referencia_apagar`, `referencia_apagar_criador`, `cerebro_esquecer`, `cerebro_desfazer`, `cerebro_habilidade_apagar`, `perfil_desfazer_alvo`, `planejamento_juntar_duplicado`, `planejamento_apagar_projeto`, `agenda_apagar_compromisso`, `avatar_apagar`, `elenco_apagar`, `carrossel_apagar`, `laboratorio_apagar`, `laboratorio_compartilhar`, `cadernos_apagar` e `cadernos_apagar_pasta`. As outras 51 gravam o que faz parte do pedido |

Desde a 2.21.0, a lista do app traz só as ferramentas do dia a dia e as que perguntam, e entram mais três: `sofia_buscar` e `sofia_ler` só leem, e `sofia_executar` muda (grava pelas outras ferramentas, por isso está na trava dos agentes). As outras continuam com as mesmas anotações quando chamadas pelo nome ou pelo código, e o endereço `/api/mcp/completo` mostra a lista inteira.

A tarefa agendada do feed (veja "Versão 2.7.0") usa só `referencia_criadores`, `referencia_feed`, `referencia_salvar_feed`, `referencia_agendar_feed` e `sofia_metodo`: nenhuma das dezesseis que perguntam.

## O que precisa no computador para editar

- Python 3.10 ou mais novo, FFmpeg e ffprobe.
- `yt-dlp` para baixar referência por link; Whisper com um modelo `.pt` já baixado para transcrição local.
- `pip install -r requirements-editorial.txt` para validar o plano editorial; `requirements-capcut-desktop.txt` para a ponte do CapCut Desktop.
- Node, Chrome e `npm ci --prefix motion` para motion.
- Para as skills `beditor` e `motion-vox`: `pip install -r requirements-motion.txt`, e o `/sofia-estrategista:setup` confere o resto e diz o comando de cada item que falta.
- O editor: o plugin oficial do CapCut no host (CapCut Web), a ponte local (CapCut Desktop) ou o MCP do DaVinci Resolve com o Resolve aberto.

A biblioteca de estilos fica na pasta de `BIBLIOTECA_ESTILOS_RAIZ`. Aponte para um disco com espaço: pranchas e análises de vídeo longo crescem rápido.

## Documentação

- [De onde veio cada parte](docs/origens.md)
- [Instalação e compatibilidade](docs/instalacao-e-compatibilidade.md)
- [Contrato editorial e validação](docs/contrato-editorial.md)
- [Análise de estilo](docs/analise-de-estilo.md) e [enriquecer o manual](docs/enriquecer-manual-estilo.md)
- [Baixar referência](docs/download-referencia.md) e [transcrição local](docs/transcricao-local.md)
- [CapCut Web](docs/ponte-capcut-web.md), [CapCut Desktop](docs/ponte-capcut-desktop.md) e [DaVinci Resolve](docs/ponte-davinci.md)
- [Arquitetura](docs/arquitetura.md), [plano e critérios](docs/plano.md), [referências técnicas](docs/referencias-tecnicas.md)
- [Proteção de arquivos e distribuição](docs/seguranca-distribuicao.md)
- [bEditor: motion, decupagem, finalização e publicação](docs/beditor-motion.md) e o [manual interativo](docs/manual.html) que o setup preenche

Os testes, o empacotamento e o envio aos diretórios ficam na raiz do repositório, fora do plugin.

## O que o plugin roda, envia e baixa

**Roda no computador**, só quando a pessoa pede a etapa: Python 3, FFmpeg e ffprobe, Whisper local (mlx-whisper ou faster-whisper), OpenCV, Node com Remotion e Chrome para o render de motion, `xcrun swiftc` no macOS para compilar o recorte de pessoa (Vision), e um servidor de prévia só em `127.0.0.1`.

**Instala só com o sim da pessoa:** `setup.py --instalar` e `--atualizar` mostram os comandos (`brew`, `pip`, `git pull --ff-only` num clone, `claude plugin install`, `claude plugin marketplace update criadores-do-futuro` e `claude plugin update`) e só executam com `--sim`. O comando `/atualizar` mostra o caminho de atualizar em cada app e, no Claude Code, só roda os comandos depois do OK da pessoa.

**Envia**, sempre com a conta e a escolha da pessoa:

- ao conector Sofia Estrategista (`https://plataforma.criadorestrategista.com.br/api/mcp`), depois do login: o que ela pede para ler ou salvar no planejamento, no cérebro e nas referências;
- à API Gemini do Google, só com a chave `GEMINI_API_KEY` da própria pessoa: os prompts das imagens geradas;
- ao Zernio ou ao Metricool, só com o sim a cada publicação: vídeo, capa, título e descrição do post;
- ao CapCut e ao DaVinci Resolve, pelas ferramentas dos próprios fornecedores: a montagem na timeline.

**Baixa:** vídeo público pelo link que a pessoa der (`yt-dlp`, sem cookies nem login); modelos de visão na primeira vez (OpenCV Zoo no GitHub e MediaPipe no Google Cloud Storage); fontes do Google Fonts e a GSAP do jsDelivr nas prévias em HTML; pacotes npm do `motion/` com `npm ci`; os pacotes do projeto de motion da skill `beditor` com `npm install` (`scripts/projeto.sh`, versões fixas no `package.json` do modelo); e o CLI de render `hyperframes@0.9.58` da HeyGen pelo `npx`, só nas etapas de motion e legenda que o usam (a variável `BEDITOR_HYPERFRAMES` troca a versão).

**Lê no computador**, só quando a pessoa roda: `custos.py` e `painel/telemetria.py` leem os registros de sessão do Claude Code (`~/.claude/projects`) para somar tokens e tempo por etapa. O resultado fica num arquivo local.

**O interruptor técnico** não está neste plugin desde a 2.2.0: é o plugin `sofia-painel`, que diz no próprio README o que lê e grava.

Nada é enviado para a Criadores do Futuro além do que passa pelo conector. Não há telemetria.

## Privacidade, termos e suporte

O conector só funciona para alunos do curso, depois do login. Vídeos, transcrições, pranchas e guias de estilo ficam no computador de quem usa; o plugin nunca copia nem altera o vídeo original.

| | Português | Español | English |
|---|---|---|---|
| Privacidade | [privacidade](https://plataforma.academiacriadoresdofuturo.com.br/sofia-editora/privacidade) | [privacidad](https://plataforma.academiacriadoresdofuturo.com.br/sofia-editora/privacidad) | [privacy](https://plataforma.academiacriadoresdofuturo.com.br/sofia-editora/privacy) |
| Termos de uso | [termos](https://plataforma.academiacriadoresdofuturo.com.br/sofia-editora/termos) | [términos](https://plataforma.academiacriadoresdofuturo.com.br/sofia-editora/terminos) | [terms](https://plataforma.academiacriadoresdofuturo.com.br/sofia-editora/terms) |
| Suporte | [suporte](https://plataforma.academiacriadoresdofuturo.com.br/sofia-editora/suporte) | [soporte](https://plataforma.academiacriadoresdofuturo.com.br/sofia-editora/soporte) | [support](https://plataforma.academiacriadoresdofuturo.com.br/sofia-editora/support) |

## Licença

Pode baixar, instalar e usar para criar o seu conteúdo ou o de clientes. Redistribuir, revender ou publicar cópias não é permitido. Veja [LICENSE](LICENSE).
