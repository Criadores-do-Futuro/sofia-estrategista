#!/usr/bin/env node
// Tira quadros de teste de um projeto (sem aprovação, sem MP4): para conferir desenho e atuação antes do render.
// uso: node quadros.mjs --projeto <pasta> --saida <pasta-fora-do-projeto> [--tempos 1,3.5,6] [--folha]
//   --tempos  instantes em segundos (padrão: um quadro por segundo)
//   --folha   junta os quadros numa folha de contato (folha.jpg), 4 por linha
// Precisa do Chrome (ou CHROME_PATH) e do `npm ci --prefix motion` feito na pasta do plugin.
import { promises as fs } from 'node:fs';
import { createServer } from 'node:http';
import { createRequire } from 'node:module';
import { spawnSync } from 'node:child_process';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const aqui = path.dirname(fileURLToPath(import.meta.url));
const plugin = path.resolve(aqui, '../../..');
const { chromium } = createRequire(path.join(plugin, 'motion', 'package.json'))('playwright-core');
const args = process.argv.slice(2);
const opt = (n, padrao) => { const i = args.indexOf('--' + n); return i < 0 ? padrao : args[i + 1]; };

const base = await fs.realpath(path.resolve(opt('projeto') ?? '.'));
const saida = path.resolve(opt('saida') ?? ''); if (!opt('saida')) throw Error('Informe --saida <pasta> (fora do projeto, para não mudar o hash da revisão).');
if (saida === base || saida.startsWith(base + path.sep)) throw Error('A saída precisa ficar fora do projeto.');
const cfg = JSON.parse(await fs.readFile(path.join(base, 'motion.json'), 'utf8'));
const tempos = opt('tempos') ? opt('tempos').split(',').map(Number) : Array.from({ length: Math.ceil(cfg.duration) }, (_, i) => Math.min(i + 0.5, cfg.duration - 0.05));
await fs.mkdir(saida, { recursive: true });

const TIPOS = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.json': 'application/json', '.png': 'image/png', '.jpg': 'image/jpeg' };
const server = createServer(async (req, res) => {
  try {
    if (req.url.startsWith('/favicon')) { res.writeHead(204); res.end(); return; }
    const pedido = path.resolve(base, '.' + decodeURIComponent(new URL(req.url, 'http://x').pathname));
    if (!pedido.startsWith(base + path.sep)) throw Error('fora');
    const corpo = await fs.readFile(pedido); // lê antes de responder: arquivo que falta vira 404, não erro do servidor
    res.writeHead(200, { 'Content-Type': TIPOS[path.extname(pedido)] || 'application/octet-stream' }); res.end(corpo);
  } catch { res.writeHead(404); res.end(); }
});
await new Promise(r => server.listen(0, '127.0.0.1', r));
const chrome = opt('chrome') || process.env.CHROME_PATH || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const browser = await chromium.launch({ headless: true, executablePath: chrome });
const arquivos = [];
try {
  const page = await browser.newPage({ viewport: { width: cfg.width, height: cfg.height }, deviceScaleFactor: 1 });
  const erros = []; page.on('pageerror', e => erros.push(String(e))); page.on('console', m => { if (m.type() === 'error' || m.type() === 'warning') erros.push(m.text()); });
  await page.goto(`http://127.0.0.1:${server.address().port}/index.html?render=1`);
  await page.waitForFunction(() => window.motionReady || window.motionError, { timeout: 30000 });
  const err = await page.evaluate(() => window.motionError); if (err) throw Error(err);
  for (const t of tempos) {
    await page.evaluate(x => window.setMotionTime(x), t);
    const f = path.join(saida, `q_${String(t.toFixed(2)).padStart(6, '0')}s.png`);
    await page.locator('canvas').screenshot({ path: f }); arquivos.push(f);
  }
  if (erros.length) console.error('Avisos da página:\n' + [...new Set(erros)].join('\n'));
} finally { await browser.close(); server.close(); }

if (args.includes('--folha') && arquivos.length) {
  const col = Math.min(4, arquivos.length), w = cfg.width >= cfg.height ? 640 : 300;
  const entradas = arquivos.flatMap(f => ['-i', f]);
  const linhas = Math.ceil(arquivos.length / col), filtros = arquivos.map((_, i) => `[${i}]scale=${w}:-2[s${i}]`);
  const cel = arquivos.map((_, i) => `[s${i}]`).join(''), h = Math.round(w * cfg.height / cfg.width / 2) * 2;
  const layout = arquivos.map((_, i) => `${(i % col) * w}_${Math.floor(i / col) * h}`).join('|');
  const r = spawnSync('ffmpeg', ['-v', 'error', '-y', ...entradas, '-filter_complex', `${filtros.join(';')};${cel}xstack=inputs=${arquivos.length}:layout=${layout}:fill=white`, '-frames:v', '1', path.join(saida, 'folha.jpg')], { encoding: 'utf8' });
  if (r.status !== 0) throw Error('ffmpeg falhou na folha: ' + r.stderr);
  void linhas;
}
console.log(JSON.stringify({ quadros: arquivos.length, pasta: saida, folha: args.includes('--folha') ? path.join(saida, 'folha.jpg') : null }, null, 2));
