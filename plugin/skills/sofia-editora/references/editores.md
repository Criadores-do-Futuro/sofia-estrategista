# Execução por editor

## CapCut

Use o plugin oficial disponível no host: upload, sessão e draft colaborativo;
AI Lab apenas para cortar, reestruturar ou montar; reconhecimento de legendas no
fluxo próprio; materiais pelo builder; confira versão antes de salvar e faça
read-back. A interface Web pode conter mudanças mais recentes do usuário.
Geração usa o fluxo de parâmetros e aprovação de créditos do próprio plugin.
Para traduzir um plano suportado em draft inicial vazio, consulte
`docs/ponte-capcut-web.md` na raiz do plugin; confira as restrições e use o
builder oficial do host. A montagem local não salva no CapCut.
Não suponha que máscaras, tracking, keyframes ou exportação sejam suportados.
O volume no builder é um número fixo por clipe: o ducking da música chega
pronto no WAV de `skills/beditor/scripts/ducking.py --saida`, importado com
volume 1,0. Keyframes de volume (`--keyframes`) só no CapCut Desktop, à mão,
ou numa integração que mostre a operação.

## DaVinci Resolve

Use o MCP conectado ao Resolve instalado, com a API e o modo de scripting
compatíveis. Descubra operações e estado do projeto antes de editar; execute
no projeto e timeline identificados e confira resultado e persistência. O MCP
registrado sem Resolve ou sem biblioteca de scripting não prova conexão.
A API de scripts não mexe em volume, EQ nem automação de áudio: a música
entra já abaixada sob a fala (o WAV do `ducking.py --saida`) e a voz já limpa
(`limpar_voz.py`), e o que mais o som pedir fica como passo manual no Fairlight.

## Seleção e limitações

Compare operações necessárias com capacidades disponíveis, inclusive edição
posterior dos elementos, geração, legendas, som, máscaras e exportação. Fontes
geradas ou pesquisadas entram como material na timeline; a montagem final ocorre
no editor escolhido. A geração pode depender de serviços externos e aprovação de
custos: não afirme que ela roda dentro do editor sem evidência. Se um efeito não
for representável, apresente a limitação e uma alternativa ou etapa manual.
