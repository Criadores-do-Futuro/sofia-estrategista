# Caminho: gravar, depois de postar, consolidar e reaproveitar

> Passo a passo dos caminhos "Gravar", "Depois de postar", "Consolidar o card no cérebro" e "Reaproveitar" do Passo 3 do SKILL.md. Leia esta página inteira antes de levar um card para Gravar, de oferecer o guia de cena, de registrar um vídeo postado, de guardar no cérebro o que um card ensinou e de reaproveitar um card. Os links apontam para arquivos desta pasta.

### Gravar
1. Leia o estado atual antes de mexer (`sofia_video`). A pessoa pode ter aceitado grifos ou trocado a versão direto no site.
2. Confira se o hook do card, o roteiro e a versão escolhida batem entre si. Se não baterem, mostre a diferença e pergunte.
3. Se precisar, marque a versão certa: `planejamento_editar_card` com `roteiroEscolhido`.
4. **Antes de gravar, sugira o Lapidar.** Se a versão escolhida ainda não passou (nem ela nem a que a originou tem grifos), sugira lapidar primeiro, em uma frase, e dê o link do Lapidar. Se a pessoa topar, faça "Lapidar (grifos)" agora, mostre o texto grifado e ofereça responder pelo número. Se ela quiser gravar direto, siga, sem insistir: `planejamento_mover_card` com `semLapidar: true`.
5. Mova para Gravar (`planejamento_mover_card`). Os grifos precisam estar todos respondidos. Mostre o roteiro pronto para gravar (`planejamento_gravar`).
6. Ofereça o guia de cena, em uma frase: ele diz como ilustrar cada parte (enquadramento, B-roll, texto na tela, gesto ou objeto). Se a pessoa aceitar, leia as partes com `planejamento_gravar`, preencha os quatro campos de cada parte com o trecho copiado literal do roteiro, salve com `planejamento_salvar_guia_de_cena` e mostre o guia na conversa, com o link do card; se ela quiser mudar uma parte, refaça. O guia novo substitui o de antes, inteiro: ao refazer, mande todas as partes. Detalhes em [references/conector.md](conector.md).
7. Nunca marque como gravado nem como postado sem a pessoa pedir.
8. Quando a pessoa mandar a gravação para editar, siga a skill `sofia-editora`. O card, o formato, a estrutura e o roteiro escolhido viram o mapa da edição.

### Depois de postar
Só quando a pessoa pedir: `planejamento_postado` com o link e os números. Pergunte "foi você que fez? qual parte?" e mande `feitoPorMim` e `papel`: só o que ela fez conta no portfólio e no ranking (veja "Portfólio e ranking" em [caminho-perfil-e-clientes](caminho-perfil-e-clientes.md)). Os números vêm de uma ferramenta de métricas que ela mesma ligou ou do que ela mandar. Coletor pago só se ela já tiver um ligado, e só com o OK dela, depois de dizer quantos itens vai buscar e quanto custa. Quando o vídeo funcionou, a ferramenta também guarda o resultado no cérebro do perfil: diga isso ao contar que salvou. Fale do resultado contra o normal do perfil ("2 vezes o normal do perfil", "perto do normal").

### Consolidar o card no cérebro
O card é a memória curta; o cérebro guarda o que já se provou, e só entra nele o que a pessoa pedir para guardar. Elogio ao card, vídeo que virou post e post que funcionou não mandam guardar nada. Quando ela pedir para guardar o que o card ensinou:
1. `planejamento_consolidar_card` sem `itens`. A resposta é só a proposta, nada é gravado.
2. Leia a proposta, que já separa o que vale guardar em dois lados: **Sobre o perfil** (o que vale a longo prazo sobre o perfil) e **Para reaproveitar** (hooks, trechos, estilos, achados e citações que servem a outros vídeos).
3. Chame de novo com os `itens` que a regra de onde guardar indica (o pedido dela já é a autorização) e diga em uma linha o que foi guardado e onde, com o link para ver, editar e apagar.

Sem o pedido, nada sobe para o cérebro. Se o card tiver algo que valha guardar, você pode dizer isso uma vez, em uma frase, e ela decide.

### Reaproveitar
Card bom para repetir: `planejamento_guardar_card`. Novo vídeo a partir de um antigo: `planejamento_reusar_card`, dizendo o que vai trocar e por quê. Uma estrutura que rende dois vídeos: `planejamento_dividir_card`.
