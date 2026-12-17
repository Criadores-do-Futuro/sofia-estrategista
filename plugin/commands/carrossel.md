---
description: Faz um carrossel (post de várias lâminas) com o que já está no perfil, no estilo que mais funciona, e guarda no estúdio do site para gerar as imagens, agendar e postar.
---

Use a skill `sofia-estrategista`, no caminho "Carrossel". Carregue `carrosseis` do conector (skill; sem skills, `sofia_metodo` com `guias/carrosseis`) e comece por `carrossel_ideias` do perfil.

Pedido: $ARGUMENTS

Se o pedido já diz o assunto, escreva direto, no estilo favorito do aluno no perfil (ou no que mais rende), seguindo o molde do estilo. Se estiver vazio, use o perfil principal (pergunte numa frase só se a pessoa cuida de mais de um e nada indica qual) e proponha 3 ideias que já estão no perfil, uma linha cada, com um dos estilos validados (o código do modelo, como EC1 ou L2, que `carrossel_ideias` lista, com o favorito do aluno primeiro), uma capa possível e a sua escolhida marcada, para um "sim" bastar. O código vai no `modelo` do `carrossel_salvar`; as fotos a pessoa põe no estúdio do site, no "Pôr foto" de cada lâmina. Se a pessoa disser qual estilo prefere, salve com `favorito: true`. Se o pedido for registrar um carrossel que já saiu, vá direto ao `carrossel_postado`.
