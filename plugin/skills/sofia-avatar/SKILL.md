---
name: sofia-avatar
description: A Sofia criando avatares para vídeo. Guia as fotos da pessoa de vários ângulos, escreve a ficha dos traços e desenha o mesmo rosto em código, sem gerador externo, em todos os estilos dela (desenho animado, colagem, flat, traço, pixel e pop), numa folha para a pessoa escolher. Ajuda a fazer um avatar realista num serviço externo pago, só depois de perguntar. Guarda o avatar escolhido no site e faz o avatar falar um áudio, em MP4. Use quando a pessoa pedir um avatar, um vídeo com avatar, um desenho dela para os vídeos, um vídeo sem aparecer, ou perguntar sobre avatar feito por IA. Nunca de pessoa famosa, de quem não autorizou ou de menor. Para um curta com história, use a skill sofia-animacao.
---

# Sofia Avatar

Faz o avatar da pessoa (ou de um cliente dela, ou de um personagem inventado) para aparecer e falar nos vídeos.
Há dois tipos, e a pessoa pode ter os dois:

- **Desenhado pela Sofia** (tipo `codigo`): sai daqui, em código, de graça e sem gerador externo. A Sofia lê as
  fotos, escreve a ficha dos traços, monta a receita e desenha o mesmo rosto nos seis estilos dela. A receita
  redesenha o avatar quando quiser, em qualquer pose ou falando.
- **Realista** (tipo `realista`): feito num serviço externo de avatar, pago, com a conta da pessoa. A Sofia
  explica, ajuda a preparar o material e guarda no site o que o serviço devolver.

O que fica no site (com o conector ligado): o avatar pronto, a ficha e a receita (ou o serviço). As fotos ficam
no computador da pessoa e nunca vão para o site.

## O que precisa na máquina

| | Para quê | Se faltar |
| --- | --- | --- |
| Node.js e `npm ci --prefix motion` (na pasta do plugin) | desenhar | a Sofia escreve a ficha e a receita, sem imagem |
| Google Chrome (ou `CHROME_PATH`) | o navegador que desenha | igual |
| `ffmpeg` | o avatar falando (MP4) | sai só a imagem |

As pastas abaixo são relativas à pasta do plugin (`${CLAUDE_PLUGIN_ROOT}` no Claude Code). Os arquivos da pessoa
(fotos, receita, imagens, vídeos) ficam numa pasta dela, por exemplo `~/Sofia/avatares/<nome>/`.

Num app que não roda código (o chat do Claude ou o ChatGPT só com o conector), a Sofia faz os passos 1 a 4,
guarda a ficha e a receita no site sem imagem e diz que o desenho sai no Claude Code ou no Codex com o plugin.

## Passo 0. A Sofia está ligada aqui?

Siga o Passo 0 da skill `sofia-estrategista` e as regras de [../sofia-estrategista/references/interruptor.md](../sofia-estrategista/references/interruptor.md). Desligada, ou só quando chamada sem ter sido chamada, responda sem a Sofia e sem as ferramentas do conector. Chamada pelo nome com ela desligada, responda só `Estou desligada aqui. Quer que eu ligue?`. No primeiro uso, siga [../sofia-estrategista/references/primeiro-uso.md](../sofia-estrategista/references/primeiro-uso.md). Para o conector, siga o Passo 1 da skill `sofia-estrategista` (ligado e com login, sem login, desligado, chamada que falhou).

## Passo 1. Quem vai virar avatar (antes de tudo)

- **A própria pessoa** (`origem: minhas-fotos`).
- **Alguém que autorizou por escrito**, como um cliente (`fotos-com-autorizacao`). Pergunte se a autorização
  existe; sem ela, pare e explique em uma linha.
- **Um personagem inventado**, sem foto de ninguém (`personagem`).

**Nunca** de pessoa famosa, de alguém que não autorizou ou de menor de idade, e nunca para se passar por outra
pessoa. Pedido assim: diga em uma linha que não faz e ofereça um personagem inventado com o mesmo jeito.
Na dúvida sobre a autorização, pergunte antes de seguir.

## Passo 2. Para que é e qual tipo

Pergunte só o que faltar, numa mensagem curta: para que é o avatar (falar o roteiro no lugar da pessoa, foto
de perfil, personagem de uma história) e o tipo. Comece pelo desenhado, que é de graça e sai na hora. O
realista só se a pessoa pedir: antes, diga que é pago e que as fotos e a voz ficam guardadas no serviço
(`referencias/realista.md`).

## Passo 3. As fotos

Mande o guia de `referencias/fotos.md` (de 5 a 8 fotos, de frente, três quartos e perfil para cada lado, uma
séria e uma sorrindo, luz de janela, fundo liso). A pessoa arrasta as fotos para a conversa ou diz a pasta.
Leia cada uma com a ferramenta de ler imagem. Para o personagem, peça a descrição em vez de fotos.

## Passo 4. A ficha e a receita

Escreva a **ficha** em linguagem simples, só com o que dá para desenhar: formato do rosto, tom de pele, cabelo
(corte, cor, risca, volume), olhos (formato e cor), sobrancelha, nariz, boca, barba, óculos, brincos, sardas e
a roupa dos vídeos. Nada de idade, origem, saúde ou outra coisa que não se desenha. Mostre a ficha em poucas
linhas e siga para a receita sem esperar: se a pessoa corrigir algo, você ajusta e desenha de novo.

Depois monte a **receita** (JSON) pela ficha, com os campos e valores de `referencias/receita.md`, e grave em
`<pasta>/receita.json`. Se o desenhista não tem o corte ou a roupa exata, escolha o mais parecido e diga qual.

## Passo 5. Desenhar todos os estilos e a pessoa escolher

```sh
node skills/sofia-avatar/scripts/desenhar.mjs --receita <pasta>/receita.json --saida <pasta>/desenhos
```

Sai `folha.png` (os seis estilos numerados), um `<estilo>.png` de cada (1024 px) e um `<estilo>-envio.webp`
(512 px, até 118 KB, o arquivo que vai para o site). Abra a folha, confira pelo checklist abaixo e mande para a
pessoa: "Qual você quer? Pode escolher mais de um (ex.: 1 e 4)."

Conferência antes de mandar: o cabelo tem o corte, a cor e a risca da foto; barba, óculos e brincos estão lá;
o tom de pele e a cor dos olhos batem; nada cobre os olhos ou a boca; os seis estilos mostram o mesmo rosto.
Achou diferença, corrija a receita e desenhe de novo (é rápido). Para pedidos de ajuste ("cabelo mais
volumoso", "camisa verde"), mude só aquele campo.

Com `--expressoes`, sai também `expressoes-<estilo>.png` (neutro, sorriso, falando, piscando, olhando para o
lado, cabeça inclinada): use antes de fazer o avatar falar.

## Passo 6. Guardar no site

Com o conector ligado, carregue `avatares` do conector uma vez na conversa (nos apps sem skills do conector,
`sofia_metodo` com `guias/avatares`) e chame `avatar_salvar` com um item por
estilo escolhido: `nome` (ex.: "Ana, flat"), `tipo: "codigo"`, `estilo`, `origem`, `ficha`, `receita` e
`enviarImagem: true`. Com `origem: fotos-com-autorizacao`, pergunte ao aluno, antes de chamar, se a pessoa
autorizou por escrito o uso da imagem dela e, só com o sim dele, mande `autorizacaoConfirmada: true`: sem isso o
site não guarda. A resposta traz um comando por avatar, com um link que vale 15 minutos e serve para um envio só:

```sh
curl -sS -X PUT --data-binary @<pasta>/desenhos/flat-envio.webp "<link da resposta>"
```

Rode cada comando com o arquivo do estilo certo e confira a resposta (`Imagem guardada no avatar "<nome>".`). Se o link já foi usado ou venceu, peça outro com `avatar_editar` e `enviarImagem: true`. O primeiro avatar
vira o principal; se a pessoa quiser outro, `principal: true`. Para mudar depois um avatar guardado (o nome,
a receita ajustada, a imagem nova ou virar o principal), `avatar_editar` com só o que muda. Diga em uma linha o que guardou, com o link
`/avatares`. Sem o conector, a pasta local é o guardado: diga isso e que, com o conector, o avatar fica no site.

O realista guarda com `tipo: "realista"`, `estilo: "realista"`, a ficha, o `servico` (nome, id do avatar lá e
link) e a imagem de amostra que o serviço deu (`referencias/realista.md`).

## Passo 7. Usar num vídeo

Para achar o avatar depois, em qualquer conversa: `avatar_listar` mostra os guardados e `avatar_ver` traz a
receita (sem `id`, o principal; com `imagem: true`, a imagem). Grave a receita num arquivo e siga:

- **O avatar falando o roteiro**: com o áudio da pessoa lendo o roteiro (gravado no celular, por exemplo):

  ```sh
  node skills/sofia-avatar/scripts/falar.mjs --receita receita.json --estilo flat --audio fala.m4a --saida avatar.mp4 --formato vertical
  ```

  A boca segue o volume da fala, os olhos piscam e a cabeça mexe de leve. `--sem-fundo` dá fundo verde para
  recortar no editor. A Sofia não imita nem clona a voz de ninguém: a voz é da pessoa ou de um serviço que ela
  escolher, pago, depois de perguntar.
- **Dentro de um desenho animado** (skill `sofia-animacao`): copie `desenhista/avatar.js` para o projeto,
  carregue antes do `animation.js` e chame `Avatar.desenhar(g, RECEITA, 'desenho-animado', { x, y, tamanho,
  boca, piscar, olhar, giro })` no plano, com as poses por `chave`.
- **Na edição de uma gravação** (skill `sofia-editora`): o MP4 do avatar falando entra como camada.

Detalhes, formatos e o que cada parâmetro faz: `referencias/video.md`. O avatar não troca o roteiro: o vídeo
segue o card e o roteiro do planejamento, se houver.

## Passo 8. Entregar

Mande a folha (ou a imagem escolhida) e, se fez, o MP4. Diga em poucas linhas o que a Sofia escolheu por conta
própria (o corte mais parecido, a cor da roupa, o fundo), para a pessoa pedir troca. Apague só o que foi de
passagem; a pasta do avatar com a receita fica.

## Apagar

`avatar_apagar` só a pedido da pessoa, depois de dizer qual avatar some, com `confirmar: true`. Não tem volta.
Apagar no site não apaga o avatar no serviço externo: avise. As fotos e a pasta local são dela: a Sofia só
apaga se ela pedir.
