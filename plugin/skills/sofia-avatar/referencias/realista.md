# O avatar realista

O avatar realista parece uma pessoa filmada: é feito num serviço externo de avatar com IA, pago, com a conta da
pessoa. A Sofia não gera imagem realista de ninguém e não finge que o desenhado é foto.

## Antes de começar (sempre)

Diga, em poucas linhas, e espere o sim:

1. É um serviço pago, de outra empresa, com plano e preço dela.
2. As fotos, o vídeo e a voz ficam guardados no serviço, pelas regras dele.
3. Quem cria o avatar lá é a pessoa, com a conta dela. Se o conector do serviço estiver ligado nesta conversa e
   a pessoa pedir, a Sofia pode fazer pelo conector, mostrando antes o que vai mandar.
4. A escolha do serviço é dela. Exemplos conhecidos de serviço de avatar: HeyGen, Synthesia e D-ID. A Sofia não
   recomenda um como melhor e não promete preço nem resultado: o que vale é a página do serviço.

As regras do Passo 1 da skill valem aqui também, com mais peso: avatar realista só da própria pessoa ou de quem
autorizou por escrito, nunca de famoso ou de menor, e nunca para se passar por alguém.

## Preparar o material

- As fotos de `fotos.md`.
- O vídeo de treino, se o serviço pedir: de 1 a 3 minutos, olhando para a câmera, falando natural, com pausas,
  luz de frente, fundo liso, celular parado na altura dos olhos, sem música.
- A frase de consentimento que o serviço pedir, falada pela própria pessoa do avatar.
- A voz: a do vídeo de treino, ou outra que o serviço oferece. Clonar a voz de outra pessoa, não.

## Guardar no site

Quando o avatar estiver pronto no serviço, peça à pessoa (ou pegue pelo conector do serviço):

- o nome do serviço;
- o id do avatar lá (para gerar vídeos com ele de novo) e o link na conta dela;
- uma imagem de amostra (a miniatura do avatar), salva como jpeg, png ou webp até 120 KB.

Chame `avatar_salvar` com `tipo: "realista"`, `estilo: "realista"`, a `origem`, a `ficha`, o `servico` (`nome`,
`idNoServico`, `link` em https) e `enviarImagem: true`; mande a amostra pelo comando que a resposta trouxer.
A receita não existe no realista: quem desenha é o serviço.

## Usar

O vídeo do realista sai no próprio serviço: a Sofia ajuda com o roteiro (skill `sofia-estrategista`) e com o
que colar lá. Apagar o avatar no site não apaga no serviço: para tirar de lá, é na conta da pessoa no serviço.
