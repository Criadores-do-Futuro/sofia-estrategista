---
description: Etapa 3 — cama musical, legenda, grade e master. Entrega o vídeo pronto para o editor decidir se posta.
allowed-tools: Read, Write, Edit, Bash, Glob
---

Argumentos: `$ARGUMENTS` = caminho do take bruto. Pré-requisito: `edicao/aprovado/motion`
existe (etapa 2 aprovada).

1. `python3 ${CLAUDE_PLUGIN_ROOT}/skills/beditor/scripts/montar.py --etapa final --guia guia/guia.json --fatos guia/fatos.json --take <take> --falas <take>.whisper.json --projeto edicao/motion --edicao edicao`
   Isto acrescenta ao que já foi aprovado: cama por momento (`trilha.py`, volume calculado
   por LUFS), legenda, e a grade da identidade (bloom, aberração, vinheta, grão, curva).
   **A cama é uma faixa pronta da biblioteca de sons do site**: antes de rodar, com o conector,
   leia o guia `som` (e as peças `som/*` do `sofia_metodo` quando precisar do detalhe), escolha
   o jeito do som pelo tipo do vídeo (`som_buscar` com `o_que: "jeito"`), a música com
   `som_buscar` pelo clima, baixe a faixa para `guia/` e escreva
   `"trilha": {"arquivo": "<faixa>.mp3", "abaixoDaVozDb": <a cama do jeito>, "dropNoMomento": "<id>"}`
   no `guia.json`. `dropNoMomento` é o momento da revelação: o script mede o drop da faixa (o
   salto do grave) e corta o começo dela para o drop cair no começo desse momento; se o drop da
   faixa vem antes, ela entra do começo e o script avisa. O `musica.cama` de cada momento
   (`sobe`/`desce`/`mantem`/`some`) continua valendo sobre a faixa. Sem o conector, o `trilha.py` compõe a cama; diga que a faixa da biblioteca soa melhor
   e precisa do conector.
   **O som que o script faz sozinho:** a voz passa pela limpeza (`limpar_voz.py`: mede o take,
   só usa separação, eco ou ruído por IA quando o take pede e o programa está instalado, abaixa
   as respirações, põe o tom da sala nos buracos, suaviza cada emenda e recusa o que piorou a
   nota da fala; o relatório fica em `edicao/voz-limpeza.json`) e depois pela cadeia de sempre.
   A cama abaixa na fala e abre espaço só em volta de 2,6 kHz, sem low pass fixo. O vídeo final
   sai com a loudness do mix inteiro (voz, música e efeitos) em -14 LUFS, em duas passadas.
   Aviso de programa que falta: conte e pergunte antes de instalar.
2. O script termina medindo (`medir.py`: preto, cobertura, loudness, separação da cama) e
   fazendo o teste do celular e do mono: a mistura em mono e com o filtro de alto-falante de
   celular, gravada em `preview-celular.m4a` ao lado do preview. Se `FALHOU`, corrija a causa e
   rode de novo — nunca mostre preview reprovado como pronto. Cada `aviso:` (a fala some no
   celular, a mistura perde volume em mono) vai junto na entrega, com o número medido.
3. Entregue `edicao/motion/out/preview.mp4` com o resultado da medição e os avisos. Com o
   conector, sugira 1 ou 2 músicas em alta que combinam (`som_buscar` com `o_que: "em_alta"`),
   só com o link e o aviso que vem junto: conta de empresa não tem as músicas famosas no app,
   versão instrumental não resolve, e o caminho seguro é postar com a parecida da biblioteca.
   A música famosa nunca entra no arquivo.

   **Todo render que o editor vai assistir vai para o SSD**, não fica só na pasta de
   trabalho — `edicao/` guarda proxy, pedaços e passadas, que ninguém quer ver:
   `python3 ${CLAUDE_PLUGIN_ROOT}/skills/beditor/scripts/entregar.py --arquivo <render> --projeto "<nome da pasta do projeto>" --etapa corte|motion|preview|master`
   Vai para `<SSD>/Entregas/<projeto>/revisao/`, datado. Se o volume não estiver
   montado o script para e diz — nunca escreva num caminho de volume ausente, que
   cria uma pasta parecida no disco interno e o arquivo some da vista.
4. Ajustes desta etapa:
   - "a música está alta/baixa" → `musica.cama` do momento (`sobe`/`desce`/`mantem`/`some`);
     o volume base sai do LUFS medido, não do palpite.
   - "troca a música" → outra faixa do `som_buscar` em `trilha.arquivo` e rode de novo.
   - "a voz ficou estranha, metálica ou abafada" → leia `edicao/voz-limpeza.json` (passos, notas
     antes e depois) e rode de novo com `BEDITOR_SEM_LIMPEZA=1`, que volta à cadeia sem a limpeza.
   - "a fala some no celular" → mais `abaixoDaVozDb` em `trilha`, ou `desce` no momento.
   - "a legenda atrapalha aqui" → `legenda: false` no momento.
   - "quero mais/menos grão, menos vinheta" → a grade em `compor.py`, que é a mesma de
     `referencias/linguagem-visual.md`; mudar ali muda a identidade, avise antes.
5. Aprovado para postar, renderize o master em qualidade máxima.

   **Master 4K** (só quando o take chega em 2160×3840 — acima disso é ampliação):
   monte a cadeia na altura cheia antes, senão o A-roll de 1920 é reaproveitado e
   o "4K" é upscale disfarçado:
   `montar.py --etapa final --altura 3840 --sem-preview …`
   `legenda_hf.py --projeto edicao/motion --escala 0.5 --resolucao portrait-4k`
   `compor.py --projeto edicao/motion --escala 1.0 --crf 18 --out edicao/motion/out/master.mp4`

   Em 1080×1920 basta a última linha, com a legenda em `--escala 1.0`.

   Só depois do editor aprovar **o master**, e não o preview, ele vai para o espaço
   dos finais:
   `entregar.py --arquivo edicao/motion/out/master.mp4 --projeto "<projeto>" --etapa master --aprovado`
   → `<SSD>/Entregas/_APROVADOS/`. Sem `--aprovado` ele fica em `<projeto>/master/`,
   que é onde mora master ainda não julgado. **`_APROVADOS` é só do que foi aprovado
   em voz alta** — encher aquela pasta de candidato tira dela a única coisa que ela
   tem de útil, que é ser confiável.
   e entregue o arquivo. Se o editor disser que não posta, volte à etapa que ele apontar.

Sempre com vigia: processo sem progresso por 4 min é morto e investigado, nunca esperado.
