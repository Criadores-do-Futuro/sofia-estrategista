# Enviar aos diretórios da Anthropic e da OpenAI

O que o repositório já cumpre e o que só o dono da conta pode fazer. Conferido em 16/11/2026 contra a documentação oficial (links no fim) e atualizado para a Sofia 2.2.0 em 26/11/2026: o mod do interruptor saiu do plugin e virou o plugin `sofia-painel` (`painel-plugin/`), que não vai a diretório nenhum. A 2.1.1 fez a descrição caber nos 500 caracteres do envio pelo app; a 2.1.0 trouxe o interruptor. O plugin é a pasta `plugin/`; os caminhos abaixo são relativos a ela, menos os de `tests/` e `scripts/`, que ficam na raiz do repositório.

## Diretório de plugins da Anthropic

### Já cumprido no repositório

| Exigência | Como está |
|---|---|
| `plugin.json` válido, nome em minúsculas com hífen | `sofia-estrategista`, versão `2.14.0`; `claude plugin validate --strict --profile directory` passa na pasta do `.zip` |
| Cabeçalhos de skills, comandos e agentes | YAML válido; skills e comandos só com os campos aceitos no envio, e agentes só com os campos que o Claude Code lê (`tests/test_pacote.py`) |
| Agentes da equipe da Sofia | sem `tools`, com `disallowedTools` (as ferramentas que gravam ficam fora), para alcançar o conector com qualquer prefixo de nome. Nenhum relato de regra "Verified only" sobre esses campos até 23/11 (issue 7024); o plugin já não é elegível ao Verified pelos scripts. Desde a 2.2.0 o mod do interruptor mora no `sofia-painel`, que não vai a diretório |
| Método do curso | desde a 2.9.0 fica só no conector, depois do login; o `.espelho.json` guarda só a trava dos agentes, e `tests/test_sem_metodo.py` confere que nenhuma peça voltou ao plugin |
| Ícone | `assets/icon.png` e `.claude-plugin/icon.png`, 512 × 512, em `icon` (Claude) e em `composerIcon` e `logo` (Codex) |
| README com 40 palavras ou mais, fora de bloco de código | `plugin/README.md` |
| Licença | `LICENSE` e `"license": "LicenseRef-Proprietary"` |
| Política de privacidade e termos | `privacyPolicyUrl` e `termsOfServiceUrl` no `plugin.json`; páginas em português, espanhol e inglês (tabela no README) |
| Contato e suporte | `author.email` e `author.url` |
| Conector só em https | `https://plataforma.criadorestrategista.com.br/api/mcp` |
| Nada de `npx`/`uvx` sem versão | o CLI do HyperFrames roda como `hyperframes@0.9.58`; o Remotion vem do `package.json` do modelo, com versões fixas |
| Sem `.DS_Store`, links simbólicos, caminhos que saem do plugin e segredos | conferido nos arquivos rastreados |
| Caminhos só com letra sem acento, número, ponto, hífen e sublinhado (o envio recusa `[`, `,`, espaço e acento com "Zip file contains path with invalid characters") | `scripts/empacotar.sh` para antes de fechar o `.zip`, e `tests/test_pacote.py` confere os arquivos rastreados |
| README diz o que o plugin roda, envia e baixa | seção "O que o plugin roda, envia e baixa" |
| Instalar programa só com o sim da pessoa | `setup.py --instalar` e `--atualizar` só executam com `--sim` |
| Até 512 arquivos | o pacote fica abaixo disso (`scripts/empacotar.sh` mostra a conta) |

### Vai para revisão manual (não bloqueia)

- **Fontes acima de 256 KiB.** São 10 arquivos de fonte livre (OFL), alguns repetidos entre `skills/beditor/public/fontes/` e `skills/motion-vox/fontes/`. Ficaram porque o render de motion depende deles nos dois lugares.
- **Instalação de pacotes.** O `setup` sugere `brew`, `pip` e `npm`, e o projeto de motion roda `npm install`. Tudo isso está no README.

### O que só o dono faz

1. Em claude.ai, conectar a conta do GitHub que pode dar push em `Criadores-do-Futuro/sofia-estrategista`.
2. Instalar o Claude GitHub App no repositório.
3. No portal do diretório, validar e enviar o plugin (a pasta `plugin/`). O conector Sofia Estrategista é enviado à parte, como conector, se ainda não estiver no diretório.
4. Para publicar, o repositório precisa estar público; depois, **Check for new commits** na página do plugin.
5. Conferir que o plano e o papel na organização permitem enviar.

## Diretório de plugins da OpenAI (ChatGPT e Codex)

Desde 27/11/2026 o envio à OpenAI tem pacote próprio, no formato Agent Plugins: `scripts/empacotar-openai.sh` monta `dist/sofia-estrategista-openai.zip` a partir de `openai/plugin.json`, `openai/mcp.json` e das pastas de `plugin/`, e o `scripts/validar_pacote_openai.py` confere cada regra da página de erros do portal. O passo a passo, o que já está no pacote e o que só o dono faz estão em [envio-openai.md](envio-openai.md).

O `.codex-plugin/plugin.json` continua sendo o manifesto do Codex para quem instala pelo marketplace `criadores-do-futuro` ou pelo `.zip` do kit. Os casos de revisão e as notas da versão saíram dele e moram só em `openai/plugin.json`, para não haver duas cópias.

## Antes de cada envio

Na raiz do repositório:

```sh
python3 -m unittest discover -s tests -v
(cd plugin/skills/beditor && python3 -m unittest discover -s tests)
claude plugin validate plugin
claude plugin validate .
node scripts/conferir-ferramentas.mjs CAMINHO_DO_WEBAPP
scripts/empacotar.sh
scripts/empacotar-openai.sh --webapp CAMINHO_DO_WEBAPP --links
```

Suba a versão nos três manifestos (`plugin/.claude-plugin`, `plugin/.codex-plugin` e `openai/plugin.json`) e na entrada do `.claude-plugin/marketplace.json`, e atualize as notas da versão em `openai/plugin.json`.

## Fontes

- [Anthropic: checklist antes de enviar um plugin](https://claude.com/docs/plugins/pre-submission-checklist)
- [Anthropic: enviar um plugin](https://claude.com/docs/plugins/submit)
- [OpenAI: enviar plugins do Codex](https://developers.openai.com/codex/submit-plugins)
- [OpenAI: diretrizes de plugins](https://developers.openai.com/plugins/plugin-guidelines)
- [OpenAI: plugins só para desktop](https://developers.openai.com/plugins/deploy/desktop-only)
