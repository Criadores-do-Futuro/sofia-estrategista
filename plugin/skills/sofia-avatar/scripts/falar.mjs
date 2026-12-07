#!/usr/bin/env node
// O avatar falando: lê um áudio (a voz da pessoa, um áudio gravado ou uma narração), mexe a boca pelo volume da
// fala, pisca de tempos em tempos, balança de leve a cabeça e entrega um MP4 com o som.
// uso: node falar.mjs --receita <receita.json> --estilo <estilo> --audio <fala.wav|mp3|m4a> --saida <video.mp4>
//        [--formato vertical|quadrado|horizontal] [--fps 30] [--posicao centro|esquerda|direita] [--fundo-cor '#hex']
//        [--sem-fundo]   (fundo verde #00b140 para recortar no editor)
// Precisa do Chrome (ou CHROME_PATH), do `npm ci --prefix motion` na pasta do plugin e do ffmpeg.
import { promises as fs } from 'node:fs';
import { spawn, spawnSync } from 'node:child_process';
import path from 'node:path';
import { abrirDesenhista, argumentos, deDataUrl } from './navegador.mjs';

const { opt, tem } = argumentos();
const arquivo = opt('receita'), estilo = opt('estilo', 'desenho-animado'), audio = opt('audio'), saida = opt('saida');
if (!arquivo || !audio || !saida) throw Error('Informe --receita, --audio e --saida (e --estilo).');
const receita = JSON.parse(await fs.readFile(path.resolve(arquivo), 'utf8'));
const fps = Math.max(12, Math.min(60, Number(opt('fps', 30)) || 30));
const FORMATOS = { vertical: [1080, 1920], quadrado: [1080, 1080], horizontal: [1920, 1080] };
const formato = opt('formato', 'vertical'); if (!FORMATOS[formato]) throw Error('Formato: vertical, quadrado ou horizontal.');
const [W, H] = FORMATOS[formato];
const MAXIMO_S = 180;

// 1. o áudio em números: mono, 16 kHz
const dec = spawnSync('ffmpeg', ['-v', 'error', '-i', path.resolve(audio), '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], { maxBuffer: 16000 * 4 * (MAXIMO_S + 5) });
if (dec.status !== 0) throw Error('O ffmpeg não leu o áudio: ' + String(dec.stderr || '').slice(0, 400));
const amostras = new Float32Array(dec.stdout.buffer, dec.stdout.byteOffset, Math.floor(dec.stdout.length / 4));
const duracao = amostras.length / 16000;
if (duracao < 0.3) throw Error('O áudio é curto demais.');
if (duracao > MAXIMO_S) throw Error(`O áudio tem ${duracao.toFixed(0)} s: o limite é ${MAXIMO_S} s. Corte em partes.`);
const quadros = Math.ceil(duracao * fps);

// 2. por quadro: volume (RMS) e quantas vezes o sinal cruza o zero (som de "s" e "i" cruza mais que "o" e "u")
const janela = Math.round(16000 / fps * 1.5), rms = new Float32Array(quadros), zcr = new Float32Array(quadros);
for (let q = 0; q < quadros; q++) {
  const meio = Math.round((q + 0.5) / fps * 16000), a = Math.max(0, meio - janela / 2), b = Math.min(amostras.length, meio + janela / 2);
  let s = 0, z = 0; for (let i = a; i < b; i++) { s += amostras[i] * amostras[i]; if (i > a && (amostras[i] >= 0) !== (amostras[i - 1] >= 0)) z++; }
  const n = Math.max(1, b - a); rms[q] = Math.sqrt(s / n); zcr[q] = z / n;
}
const ordenado = [...rms].sort((x, y) => x - y), pct = p => ordenado[Math.min(ordenado.length - 1, Math.floor(p * ordenado.length))];
const piso = pct(0.2), teto = Math.max(pct(0.95), piso + 1e-4);
const falas = [...zcr].filter((_, i) => rms[i] > piso * 1.5).sort((x, y) => x - y);
const zBaixo = falas.length ? falas[Math.floor(falas.length * 0.15)] : 0.02, zAlto = falas.length ? falas[Math.floor(falas.length * 0.85)] : 0.12;
const boca = new Float32Array(quadros), forma = new Float32Array(quadros);
let bAnt = 0, fAnt = 0.6;
for (let q = 0; q < quadros; q++) {
  const alvo = Math.pow(Math.max(0, Math.min(1, (rms[q] - piso) / (teto - piso))), 0.8);
  bAnt += (alvo - bAnt) * (alvo > bAnt ? 0.65 : 0.4); boca[q] = bAnt < 0.06 ? 0 : bAnt;
  const fa = Math.max(0, Math.min(1, (zcr[q] - zBaixo) / Math.max(1e-4, zAlto - zBaixo)));
  fAnt += (fa - fAnt) * 0.35; forma[q] = 0.15 + fAnt * 0.85;
}

// 3. piscadas e movimento: sempre os mesmos para o mesmo áudio (semente da receita)
const semente = Number.isInteger(receita.semente) ? receita.semente : 7;
let x = (semente * 2654435761) >>> 0 || 1; const rnd = () => { x ^= x << 13; x >>>= 0; x ^= x >>> 17; x ^= x << 5; x >>>= 0; return x / 4294967296; };
const piscadas = []; for (let t = 1 + rnd() * 1.5; t < duracao; t += 2.6 + rnd() * 2.8) piscadas.push(t);
const piscarEm = t => { for (const p of piscadas) { const k = (t - p) / 0.16; if (k >= 0 && k < 1) return Math.abs(k * 2 - 1); } return 1; };
const onda = (t, f, fase) => Math.sin(t * f + fase) * 0.6 + Math.sin(t * f * 2.3 + fase * 1.7) * 0.4;

// 4. a caixa do avatar no quadro
const posicao = opt('posicao', 'centro');
let caixa;
if (formato === 'vertical') { const t = Math.round(W * 1.45); caixa = { tamanho: t, x: Math.round((W - t) / 2), y: H - t }; }
else if (formato === 'quadrado') caixa = { tamanho: W, x: 0, y: 0 };
else { const t = H; caixa = { tamanho: t, x: posicao === 'esquerda' ? Math.round(W * 0.06) : posicao === 'direita' ? Math.round(W * 0.94 - t) : Math.round((W - t) / 2), y: 0 }; }
const fundoCor = tem('sem-fundo') ? '#00b140' : opt('fundo-cor');

// 5. desenhar quadro a quadro e mandar para o ffmpeg, junto com o som
await fs.mkdir(path.dirname(path.resolve(saida)), { recursive: true });
const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'mjpeg', '-i', '-', '-i', path.resolve(audio),
  '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', '-preset', 'medium', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', path.resolve(saida)], { stdio: ['pipe', 'inherit', 'pipe'] });
let erroDoFfmpeg = ''; ff.stderr.on('data', d => { erroDoFfmpeg += d; });
const fim = new Promise((ok, falha) => ff.on('close', c => (c === 0 ? ok() : falha(Error('O ffmpeg falhou: ' + erroDoFfmpeg.slice(0, 600))))));
const escrever = buf => new Promise((ok, falha) => (ff.stdin.write(buf, e => (e ? falha(e) : ok()))));

const { browser, page, erros } = await abrirDesenhista({ chrome: opt('chrome') });
try {
  for (let q = 0; q < quadros; q++) {
    const t = q / fps, falando = boca[q];
    const opcoes = {
      ...caixa, boca: falando, forma: forma[q], sorriso: falando > 0.05 ? 0.28 : undefined, piscar: piscarEm(t),
      olhar: [onda(t, 0.45, semente) * 0.18, onda(t, 0.33, semente + 3) * 0.12], giro: onda(t, 0.9, semente + 7) * 0.022 + falando * 0.012,
      fundo: tem('sem-fundo') ? false : true, ...(fundoCor ? { fundoCor } : {}),
    };
    const dados = await page.evaluate(a => { const tela = document.getElementById('tela'); if (a.verde) { const g = tela.getContext('2d'); window.Pagina.quadro(a); g.save(); g.globalCompositeOperation = 'destination-over'; g.fillStyle = '#00b140'; g.fillRect(0, 0, a.largura, a.altura); g.restore(); } else window.Pagina.quadro(a); return window.Pagina.imagem('image/jpeg', 0.92); },
      { receita, estilo, largura: W, altura: H, opcoes, verde: tem('sem-fundo') });
    await escrever(deDataUrl(dados));
    if (q % (fps * 5) === 0) process.stderr.write(`quadro ${q + 1} de ${quadros}\n`);
  }
} finally { ff.stdin.end(); await browser.close(); }
await fim;
if (erros.length) console.error('Avisos da página:\n' + [...new Set(erros)].join('\n'));
console.log(JSON.stringify({ video: path.resolve(saida), estilo, formato, largura: W, altura: H, fps, duracao: Number(duracao.toFixed(2)), quadros, piscadas: piscadas.length }, null, 2));
