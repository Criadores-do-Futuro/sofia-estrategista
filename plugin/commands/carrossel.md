---
description: Faz um carrossel (post de várias lâminas) com o que já está no perfil, no estilo que mais funciona, e guarda no estúdio do site para gerar as imagens, agendar e postar.
---

Use a skill `sofia-estrategista`, no caminho "Carrossel". Carregue `carrosseis` do conector (skill; sem skills, `sofia_metodo` com `guias/carrosseis`) e comece por `carrossel_ideias` do perfil.

Pedido: $ARGUMENTS

Se o pedido estiver vazio, pergunte em uma frase de qual perfil é o carrossel e proponha de 3 a 5 ideias que já estão no perfil, cada uma com um dos 18 modelos aprovados (o código, como P1 ou OC2, que `carrossel_ideias` lista; o resumo "Por modelo" do cérebro diz qual rende mais no perfil) e uma capa possível. O código vai no `modelo` do `carrossel_salvar`; as fotos a pessoa põe no estúdio do site, no "Pôr foto" de cada lâmina. Se o pedido for registrar um carrossel que já saiu, vá direto ao `carrossel_postado`.
