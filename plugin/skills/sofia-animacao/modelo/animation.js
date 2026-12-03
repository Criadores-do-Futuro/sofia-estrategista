// Filme: <título>. Premissa em uma frase: <quem, onde, o que acontece, o que muda>.
// Um quadro depende só de t. Atuação em dois (emDois), câmera em todos os quadros. Uma luz só no filme inteiro.
const { TAU, lim, mistura, faixa, acel, chave, emDois, piscar, sorteio, ruido, rgba, misturaCor, escala, polar,
  Mat, curva, elipse, tubo, fita, cotovelos, cel, pincelada, vinco, ceu, regiao, nuvem, estrato, nevoa,
  placa, colar, camera, plano, filme, estilo } = Motor;

const CFG = { largura: 1080, altura: 1920, duracao: 10 };   // igual ao motion.json
estilo({ tinta: '#2b1d24', luz: [-0.5, -0.86] });           // luz vem do alto, à esquerda
const T = { inicio: 0, virada: 4, fim: CFG.duracao };       // os tempos da história, num lugar só

// paleta do filme: base, sombra e brilho de cada material
const PAL = { ceu: [[0, '#4a4a86'], [900, '#d98a7c'], [1500, '#ffd8a0']], pele: '#f2c4a0', peleS: '#c98e74', luzQuente: '#ffd296' };

// ---------- plano 1: um exemplo mínimo para trocar pela sua história ----------
plano('abertura', T.inicio, T.fim,
  () => ({ fundo: placa(-60, -60, CFG.largura + 120, CFG.altura + 120, 1, g => {
    ceu(g, -60, -60, CFG.largura + 120, CFG.altura + 120, PAL.ceu, 1);
    nuvem(g, 300, 700, 420, 200, { corpo: '#e7a49a', luz: '#ffe0b8', sombra: '#9a6a86', base: '#7e5a7e' }, 2);
  }) }),
  (g, t, tl, S) => {
    const k = acel.suave(faixa(t, 0, CFG.duracao));
    g.save(); camera(g, CFG.largura / 2, mistura(980, 940, k), mistura(1, 1.05, k));
    colar(g, S.fundo);
    const tt = emDois(t), y = 1100 + Math.sin(tt * 2.4) * 30;
    cel(g, elipse(540, y, 120, 120, 48), { cor: PAL.pele, sombra: PAL.peleS, d: 26, brilho: PAL.luzQuente, b: 8, peso: 4, semente: 7 });
    g.restore();
  });

filme({ ...CFG, abre: 0.6, fecha: 1.0 });
