#!/usr/bin/env node
// Junta o MP4 mudo do motion com o som do filme (WAV) e normaliza a altura para redes sociais (-14 LUFS).
// uso: node juntar.mjs --video <render.mp4> --som <som.wav> --saida <final.mp4>
import { spawnSync } from 'node:child_process';
import { existsSync } from 'node:fs';

const args = process.argv.slice(2);
const opt = n => { const i = args.indexOf('--' + n); if (i < 0 || !args[i + 1]) throw Error(`Informe --${n}`); return args[i + 1]; };
const video = opt('video'), som = opt('som'), saida = opt('saida');
for (const f of [video, som]) if (!existsSync(f)) throw Error(`Arquivo não encontrado: ${f}`);
if (existsSync(saida)) throw Error(`A saída já existe: ${saida}`);
const r = spawnSync('ffmpeg', ['-v', 'error', '-i', video, '-i', som, '-map', '0:v:0', '-map', '1:a:0', '-c:v', 'copy',
  '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-shortest', '-movflags', '+faststart', saida], { encoding: 'utf8' });
if (r.status !== 0) throw Error('ffmpeg falhou: ' + r.stderr);
console.log(JSON.stringify({ arquivo: saida, video, som }, null, 2));
