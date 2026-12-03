#!/usr/bin/env node
// Cria um projeto de desenho animado que o motion da Sofia (plugin/motion) sabe prever, aprovar e renderizar.
// uso: node novo.mjs --projeto <pasta-nova> [--formato vertical|horizontal|quadrado] [--duracao 12] [--fps 24] [--exemplo ponte-ao-entardecer]
import { promises as fs } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const aqui = path.dirname(fileURLToPath(import.meta.url));
const skill = path.resolve(aqui, '..'), plugin = path.resolve(skill, '../..');
const args = process.argv.slice(2);
const opt = (n, padrao) => { const i = args.indexOf('--' + n); return i < 0 ? padrao : args[i + 1]; };
const FORMATOS = { vertical: [1080, 1920], horizontal: [1920, 1080], quadrado: [1080, 1080] };

const destino = opt('projeto'); if (!destino) throw Error('Informe --projeto <pasta-nova>.');
const alvo = path.resolve(destino);
if (await fs.access(alvo).then(() => true, () => false)) throw Error(`A pasta já existe: ${alvo}`);
const exemplo = opt('exemplo');
const origem = exemplo ? path.join(skill, 'exemplo', exemplo) : path.join(skill, 'modelo');
if (!(await fs.access(origem).then(() => true, () => false))) throw Error(`Exemplo não encontrado: ${exemplo}`);

// 1. a base do motion (index.html com a prévia, o contrato drawMotion/setMotionTime)
await fs.cp(path.join(plugin, 'motion', 'template'), alvo, { recursive: true, errorOnExist: true });
// 2. o motor entra antes do animation.js
let html = await fs.readFile(path.join(alvo, 'index.html'), 'utf8');
if (!html.includes('<script src="animation.js"></script>')) throw Error('O index.html do motion mudou: não achei a linha do animation.js.');
html = html.replace('<script src="animation.js"></script>', '<script src="motor.js"></script><script src="animation.js"></script>');
await fs.writeFile(path.join(alvo, 'index.html'), html);
await fs.copyFile(path.join(skill, 'motor', 'motor.js'), path.join(alvo, 'motor.js'));
// 3. o filme: modelo vazio ou um exemplo inteiro (animation.js, som.py, motion.json)
for (const f of await fs.readdir(origem)) await fs.copyFile(path.join(origem, f), path.join(alvo, f));
// 4. formato e duração, quando pedidos (o exemplo já traz os dele)
const cfgPath = path.join(alvo, 'motion.json'), cfg = JSON.parse(await fs.readFile(cfgPath, 'utf8'));
const formato = opt('formato'); if (formato) { if (!FORMATOS[formato]) throw Error('Formato: vertical, horizontal ou quadrado.'); [cfg.width, cfg.height] = FORMATOS[formato]; }
if (opt('duracao')) cfg.duration = Number(opt('duracao'));
if (opt('fps')) cfg.fps = Number(opt('fps'));
await fs.writeFile(cfgPath, JSON.stringify(cfg) + '\n');
console.log(JSON.stringify({ projeto: alvo, ...cfg, base: exemplo || 'modelo' }, null, 2));
