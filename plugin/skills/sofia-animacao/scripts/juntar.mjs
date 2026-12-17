#!/usr/bin/env node
// Junta o MP4 mudo do motion com o som do filme e normaliza a altura para redes sociais (-14 LUFS).
// uso: node juntar.mjs --video <render.mp4> --som <trilha.wav> [--foley <foley.wav>] [--volume-do-foley -12] --saida <final.mp4>
//
// --som é a trilha da biblioteca (som/trilha.wav, do mixar.mjs: música, efeitos e falas já misturados). --foley é o
// som do personagem e do lugar feito pelo sintetizador (som/foley.wav: roupa, respiração, passos, vento), que entra por
// baixo da trilha: ele sai do som.py no pico, então desce --volume-do-foley dB (o padrão, -12) antes de somar.
import { spawnSync } from 'node:child_process';
import { existsSync } from 'node:fs';

const args = process.argv.slice(2);
const valor = n => { const i = args.indexOf('--' + n); return i < 0 ? undefined : args[i + 1]; };
const opt = n => { const v = valor(n); if (!v) throw Error(`Informe --${n}`); return v; };
const video = opt('video'), som = opt('som'), saida = opt('saida');
const foley = valor('foley');
const volumeDoFoley = Number(valor('volume-do-foley') ?? -12);
if (!Number.isFinite(volumeDoFoley) || volumeDoFoley > 0 || volumeDoFoley < -40) throw Error('--volume-do-foley vai de -40 a 0 (dB)');
for (const f of [video, som, ...(foley ? [foley] : [])]) if (!existsSync(f)) throw Error(`Arquivo não encontrado: ${f}`);
if (existsSync(saida)) throw Error(`A saída já existe: ${saida}`);
const altura = 'loudnorm=I=-14:TP=-1.5:LRA=11';
const audio = foley
  ? ['-i', foley, '-filter_complex', `[2:a]volume=${volumeDoFoley}dB[f];[1:a][f]amix=inputs=2:duration=first:dropout_transition=0,${altura}[a]`, '-map', '0:v:0', '-map', '[a]']
  : ['-map', '0:v:0', '-map', '1:a:0', '-af', altura];
const r = spawnSync('ffmpeg', ['-v', 'error', '-i', video, '-i', som, ...audio, '-c:v', 'copy',
  '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-shortest', '-movflags', '+faststart', saida], { encoding: 'utf8' });
if (r.status !== 0) throw Error('ffmpeg falhou: ' + r.stderr);
console.log(JSON.stringify({ arquivo: saida, video, som, ...(foley ? { foley, volumeDoFoley } : {}) }, null, 2));
