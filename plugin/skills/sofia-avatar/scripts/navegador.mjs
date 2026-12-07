// Abre a página do desenhista no Chrome sem janela (playwright-core do motion da Sofia) e devolve a página pronta.
// Usado por desenhar.mjs e falar.mjs. Nada vai para a internet: a página é um arquivo local.
import { createRequire } from 'node:module';
import { existsSync, readdirSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const aqui = path.dirname(fileURLToPath(import.meta.url));
export const skill = path.resolve(aqui, '..');
const plugin = path.resolve(skill, '../..');

function playwright() {
  const tentativas = [path.join(plugin, 'motion', 'package.json'), path.join(process.cwd(), 'package.json')];
  for (const t of tentativas) {
    try { return createRequire(t)('playwright-core'); } catch { /* tenta o próximo */ }
    try { return createRequire(t)('playwright'); } catch { /* tenta o próximo */ }
  }
  throw Error('Falta o playwright-core: rode `npm ci --prefix motion` na pasta do plugin.');
}

const CHROMES = [
  process.env.CHROME_PATH,
  '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  '/usr/bin/google-chrome', '/usr/bin/google-chrome-stable', '/usr/bin/chromium', '/usr/bin/chromium-browser',
  'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
  'C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe',
].filter(Boolean);

// O Chromium que o Playwright baixa (em /opt/pw-browsers nos ambientes em nuvem) muda de número a cada versão: acha o que houver.
function chromiumDoPlaywright() {
  const base = process.env.PLAYWRIGHT_BROWSERS_PATH || '/opt/pw-browsers';
  try {
    for (const pasta of readdirSync(base).filter(n => /^chromium-\d+$/.test(n)).sort().reverse()) {
      for (const sub of ['chrome-linux64', 'chrome-linux']) {
        const c = path.join(base, pasta, sub, 'chrome');
        if (existsSync(c)) return c;
      }
    }
  } catch { /* sem a pasta: segue sem ele */ }
  return undefined;
}

export function acharChrome(pedido) {
  if (pedido) return pedido;
  const achado = CHROMES.find(c => existsSync(c)) || chromiumDoPlaywright();
  if (!achado) throw Error('Não achei o Google Chrome. Instale o Chrome ou informe o caminho em CHROME_PATH.');
  return achado;
}

// O sandbox do Chrome só fica desligado onde ele não consegue ligar: no Linux rodando como root (contêiner, nuvem).
// Em qualquer outro caso ele fica ligado, porque a página que abrimos é local e o resto do computador do aluno
// não precisa ficar ao alcance dela.
export function argumentosDoChrome(plataforma = process.platform, uid = process.getuid?.()) {
  return plataforma === 'linux' && uid === 0 ? ['--no-sandbox'] : [];
}

export async function abrirDesenhista({ chrome } = {}) {
  const { chromium } = playwright();
  const browser = await chromium.launch({ headless: true, executablePath: acharChrome(chrome), args: argumentosDoChrome() });
  const page = await browser.newPage({ viewport: { width: 800, height: 800 }, deviceScaleFactor: 1 });
  const erros = [];
  page.on('pageerror', e => erros.push(String(e)));
  page.on('console', m => { if (m.type() === 'error') erros.push(m.text()); });
  await page.goto(pathToFileURL(path.join(skill, 'desenhista', 'pagina.html')).href);
  await page.waitForFunction(() => window.paginaPronta === true && window.Avatar, null, { timeout: 30000 });
  return { browser, page, erros };
}

export const deDataUrl = d => Buffer.from(String(d).slice(String(d).indexOf(',') + 1), 'base64');

export function argumentos(argv = process.argv.slice(2)) {
  const opt = (n, padrao) => { const i = argv.indexOf('--' + n); return i < 0 || argv[i + 1] === undefined || argv[i + 1].startsWith('--') ? padrao : argv[i + 1]; };
  const tem = n => argv.includes('--' + n);
  return { opt, tem };
}
