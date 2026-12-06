#!/usr/bin/env node
// Desenha o avatar de uma receita em todos os estilos (ou nos pedidos) e monta a folha para escolher.
// uso: node desenhar.mjs --receita <receita.json> --saida <pasta> [--estilos flat,pop] [--lado 1024] [--expressoes] [--sem-folha]
// Sai na pasta: <estilo>.png (lado x lado), <estilo>-envio.webp (512 px, até 118 KB, para guardar no site),
// folha.png (os estilos numerados, para a pessoa escolher) e, com --expressoes, expressoes-<estilo>.png.
// Precisa do Chrome (ou CHROME_PATH) e do `npm ci --prefix motion` feito na pasta do plugin.
import { promises as fs } from 'node:fs';
import path from 'node:path';
import { abrirDesenhista, argumentos, deDataUrl } from './navegador.mjs';

const { opt, tem } = argumentos();
const arquivo = opt('receita'); if (!arquivo) throw Error('Informe --receita <receita.json>.');
const saida = opt('saida'); if (!saida) throw Error('Informe --saida <pasta>.');
const receita = JSON.parse(await fs.readFile(path.resolve(arquivo), 'utf8'));
if (!receita || typeof receita !== 'object' || Array.isArray(receita)) throw Error('A receita precisa ser um objeto JSON.');
const tamanhoDaReceita = JSON.stringify(receita).length;
if (tamanhoDaReceita > 12000) throw Error(`A receita tem ${tamanhoDaReceita} caracteres: o site guarda até 12000. Tire o que não for traço.`);
const lado = Math.max(256, Math.min(2048, Number(opt('lado', 1024)) || 1024));
await fs.mkdir(path.resolve(saida), { recursive: true });

const { browser, page, erros } = await abrirDesenhista({ chrome: opt('chrome') });
const feito = { pasta: path.resolve(saida), estilos: [], folha: null, expressoes: [] };
try {
  const { estilos: todos } = await page.evaluate(() => window.Pagina.estilos());
  const pedidos = opt('estilos') ? opt('estilos').split(',').map(s => s.trim()).filter(Boolean) : todos;
  const errados = pedidos.filter(e => !todos.includes(e));
  if (errados.length) throw Error(`Estilo desconhecido: ${errados.join(', ')}. Os estilos: ${todos.join(', ')}.`);
  for (const estilo of pedidos) {
    await page.evaluate(a => window.Pagina.desenhar(a), { receita, estilo, lado });
    const png = path.join(saida, `${estilo}.png`);
    await fs.writeFile(png, deDataUrl(await page.evaluate(() => window.Pagina.imagem('image/png'))));
    const envio = await page.evaluate(() => window.Pagina.envio());
    let arquivoDeEnvio = null;
    if (envio) { const ext = envio.startsWith('data:image/webp') ? 'webp' : 'jpg'; arquivoDeEnvio = path.join(saida, `${estilo}-envio.${ext}`); await fs.writeFile(arquivoDeEnvio, deDataUrl(envio)); }
    feito.estilos.push({ estilo, imagem: path.resolve(png), envio: arquivoDeEnvio && path.resolve(arquivoDeEnvio), bytesDoEnvio: arquivoDeEnvio ? (await fs.stat(arquivoDeEnvio)).size : null });
    if (tem('expressoes')) {
      await page.evaluate(a => window.Pagina.expressoes(a), { receita, estilo });
      const f = path.join(saida, `expressoes-${estilo}.png`);
      await fs.writeFile(f, deDataUrl(await page.evaluate(() => window.Pagina.imagem('image/png'))));
      feito.expressoes.push(path.resolve(f));
    }
  }
  if (!tem('sem-folha') && pedidos.length > 1) {
    await page.evaluate(a => window.Pagina.folha(a), { receita, estilos: pedidos, titulo: opt('titulo', '') });
    const f = path.join(saida, 'folha.png');
    await fs.writeFile(f, deDataUrl(await page.evaluate(() => window.Pagina.imagem('image/png'))));
    feito.folha = path.resolve(f);
  }
} finally { await browser.close(); }
if (erros.length) console.error('Avisos da página:\n' + [...new Set(erros)].join('\n'));
console.log(JSON.stringify(feito, null, 2));
