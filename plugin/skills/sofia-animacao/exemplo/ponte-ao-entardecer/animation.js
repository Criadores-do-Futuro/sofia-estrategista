// ================= "Ponte ao Entardecer" (8 s, 1920x1080) =================
// Um casal atravessa de conversível uma ponte estaiada ao pôr do sol. Ela acena para o vento, se inclina e pousa a mão
// no ombro dele; ele vira o rosto e sorri. O sol fica sempre atrás do carro (uma luz só no filme inteiro).
// Personagens, carro e cenário são design original. Exemplo de referência da skill sofia-animacao.
const { TAU, lim, mistura, faixa, suaviza, acel, chave, emDois, hashInt, sorteio, ruido, rgba, misturaCor, variar, escala,
  polar, Mat, curva, tubo, fita, cotovelos, caminho, preencher, pincelada, vinco, cel,
  toque, cerdas, ceu, regiao, nuvem, estrato, nevoa, placa, colar, camera, plano, filme, estilo } = Motor;

const DUR = 8;
const TINTA = '#2b1d24';
const LUZ = [-0.55, -0.83]; // sol baixo atrás deles, à esquerda: contorno quente em cabelo e ombros
estilo({ tinta: TINTA, luz: LUZ });
const CUE = { cut1: 3.2, wave: 3.55, waveEnd: 4.55, look: 4.85, reach: 5.0, cut2: 5.6, touch: 5.78, turn: 6.05, smile: 6.4 };

// ================= o casal =================
// Ela: cabelo castanho-avermelhado ondulado até os ombros, blusa coral, lenço creme no pescoço.
// Ele: cabelo escuro curto, camisa clara de colarinho, mangas dobradas.
// Unidade local: altura da cabeça = 100 (do alto do crânio ao queixo). Origem = centro da cabeça.
const C = {
  skinA: '#f2c4a0', skinAsh: '#cf8e7c', rim: '#ffd296',
  hairA: '#7c3b27', hairAsh: '#4c2219', hairAlt: '#9a4a2e',
  topA: '#e27a5c', topAsh: '#a94c4c', scarf: '#f4dfa6', scarfSh: '#cf9f74',
  skinB: '#d9a07c', skinBsh: '#a86d5c',
  hairB: '#2b1e1f', hairBsh: '#140d10',
  shirtB: '#dfe4e0', shirtBsh: '#a0a6ba',
  iris: '#4a2617', irisB: '#2a1a10', white: '#fff6ea', mouth: '#7c2f2c', tongue: '#d4685c', blush: '#f2867a',
};
const BODY = { // proporções num lugar só, para não variar entre planos
  ela: { neck: 62, shY: 86, shX: 50, up: 66, fore: 62, torsoW: 56, neckW: 21, face: 0.95, hand: 58 },
  ele: { neck: 64, shY: 88, shX: 58, up: 68, fore: 64, torsoW: 61, neckW: 25, face: 1.0, hand: 62 },
};
const tf = m => q => Mat.aplica(m, q);
// o vento do carro em movimento: tudo que balança (cabelo, lenço) lê esta função
const windAt = t => 0.8 + 0.08 * ruido(t * 0.9, 5) + 0.1 * Math.sin(t * 1.9);
function blinkAt(t, times) { for (const b of times) { if (t >= b && t < b + 0.09) return 0; if (t >= b + 0.09 && t < b + 0.17) return 0.45; } return 1; }

// ---------- rosto ----------
function olho(g, T, u, cx, cy, rx, ry, o) {
  const lw = (o.cilio ? 3.2 : 2.7) * u;
  if (o.feliz > 0.5) { pincelada(g, T(curva([[cx - rx * 1.05, cy + ry * 0.25], [cx, cy - ry * 0.5], [cx + rx * 1.05, cy + ry * 0.25]], false, 6)), lw, { semente: o.semente }); return; }
  if (o.aberto < 0.18) { pincelada(g, T(curva([[cx - rx * 1.05, cy + ry * 0.1], [cx, cy + ry * 0.42], [cx + rx * 1.05, cy + ry * 0.1]], false, 6)), lw * 0.9, { semente: o.semente }); return; }
  const top = ry * mistura(0.2, 1, o.aberto), up = [], lo = [];
  for (let i = 0; i <= 12; i++) { const a = Math.PI + Math.PI * i / 12; up.push([cx + Math.cos(a) * rx, cy + ry * 0.15 + Math.sin(a) * top]); }
  for (let i = 1; i < 12; i++) { const a = Math.PI * i / 12; lo.push([cx + Math.cos(a) * rx, cy + ry * 0.15 + Math.sin(a) * ry * 0.78]); }
  const S = T(up.concat(lo));
  preencher(g, S, C.white);
  g.save(); caminho(g, S); g.clip();
  const lx = cx + (o.olhar || 0) * rx * 0.38, ic = T([[lx, cy + ry * 0.14]])[0];
  g.fillStyle = rgba(o.iris); g.beginPath(); g.ellipse(ic[0], ic[1], rx * 0.66 * u, ry * 0.84 * u, 0, 0, TAU); g.fill();
  g.fillStyle = rgba(TINTA, 0.9); g.beginPath(); g.ellipse(ic[0], ic[1] + ry * 0.08 * u, rx * 0.34 * u, ry * 0.46 * u, 0, 0, TAU); g.fill();
  preencher(g, T(up.map(([x, y]) => [x, y + ry * 0.34]).concat(up.slice().reverse())), '#8a4a40', 0.3); // sombra da pálpebra
  const hl = T([[lx - rx * 0.28, cy - ry * 0.16]])[0];
  g.fillStyle = '#fffaf0'; g.beginPath(); g.ellipse(hl[0], hl[1], rx * 0.17 * u, ry * 0.19 * u, 0, 0, TAU); g.fill();
  g.restore();
  pincelada(g, T(up), lw, { semente: o.semente });
  if (o.cilio) { const oc = o.lado < 0 ? up[0] : up[12]; pincelada(g, T([oc, [oc[0] + o.lado * rx * 0.45, oc[1] - ry * 0.32]]), lw * 0.75, { semente: o.semente + 3 }); }
  vinco(g, T(lo.slice(2, 10)), 1.0 * u, TINTA, o.semente + 5, 0.45);
}
function boca(g, T, u, mx, my, mw, forma) {
  if (forma === 'n') { pincelada(g, T(curva([[mx - mw * 0.42, my], [mx, my + 1.3], [mx + mw * 0.42, my - 0.4]], false, 5)), 2.0 * u, { semente: 141 }); return; }
  if (forma === 's') { pincelada(g, T(curva([[mx - mw * 0.62, my - 3.2], [mx - mw * 0.22, my + 2.4], [mx + mw * 0.22, my + 2.4], [mx + mw * 0.62, my - 3.2]], false, 5)), 2.2 * u, { semente: 142 }); return; }
  const open = forma === 'o' ? 12 : 6.5;
  const mp = curva([[mx - mw * 0.64, my - 3.2], [mx, my - 1.4], [mx + mw * 0.64, my - 3.2], [mx + mw * 0.38, my + open * 0.72], [mx, my + open], [mx - mw * 0.38, my + open * 0.72]], true, 5);
  cel(g, T(mp), {
    cor: C.mouth, peso: 1.8 * u, semente: 143,
    depois: gg => {
      const tc = T([[mx + mw * 0.05, my + open * 0.95]])[0];
      gg.fillStyle = rgba(C.tongue); gg.beginPath(); gg.ellipse(tc[0], tc[1], mw * 0.36 * u, open * 0.38 * u, 0, 0, TAU); gg.fill();
      if (forma === 'S') preencher(gg, T([[mx - mw * 0.6, my - 3.4], [mx + mw * 0.6, my - 3.4], [mx + mw * 0.44, my + 1.4], [mx - mw * 0.44, my + 1.4]]), '#fffaf0');
    },
  });
}

// ---------- cabelo ----------
function cabeloAtrasA(g, T, u, t, wind) { // a massa atrás da cabeça e as mechas que o vento joga para trás
  for (let k = 0; k < 5; k++) {
    const sd = k % 2 ? 1 : -1, root = [sd * (44 + k), 6 + k * 14], ang = sd > 0 ? 0.25 + k * 0.12 : Math.PI - 0.25 - k * 0.12;
    const len = 34 + hashInt(k, 9) * 22, c = [];
    for (let i = 0; i <= 10; i++) {
      const v = i / 10, onda = Math.sin(v * 4 - t * 10 - k * 1.7) * 6 * v * wind;
      c.push([root[0] + Math.cos(ang) * len * v * (0.6 + 0.4 * wind) - Math.sin(ang) * onda, root[1] + Math.sin(ang) * len * v + Math.cos(ang) * onda - v * v * 10 * wind]);
    }
    cel(g, T(fita(c, 30, 0.25, 0.45)), { cor: k % 3 ? C.hairA : C.hairAlt, sombra: C.hairAsh, d: 5 * u, brilho: C.rim, b: 2 * u, brilhoAlfa: 0.8, peso: 1.9 * u, semente: 90 + k });
  }
  const pts = [], flare = 1 + 0.2 * wind;
  for (let i = 0; i <= 14; i++) { const a = Math.PI + Math.PI * i / 14; pts.push([Math.cos(a) * 51, -6 + Math.sin(a) * 59]); }
  const lado = sd => { const q = []; for (let i = 1; i <= 8; i++) { const v = i / 8; q.push([sd * (51 + v * 20 * flare + Math.sin(v * 4 - t * 7 + sd) * 4 * v * wind), -6 + v * 104]); } return q; };
  pts.push(...lado(1));
  for (let i = 1; i < 10; i++) { const v = i / 10; pts.push([mistura(71 * flare, -71 * flare, v), 98 + Math.sin(v * 9 + t * 6) * 5 * wind + (i % 2 ? 7 : -3)]); }
  pts.push(...lado(-1).reverse());
  cel(g, T(curva(pts, true, 3)), { cor: C.hairA, sombra: C.hairAsh, d: 10 * u, brilho: C.rim, b: 3 * u, brilhoAlfa: 0.75, peso: 2.2 * u, semente: 81 });
}
function cabeloFrenteA(g, T, u, t, wind, sy) {
  const cap = [];
  for (let i = 0; i <= 16; i++) { const a = Math.PI + 0.12 + (Math.PI - 0.24) * i / 16; cap.push([Math.cos(a) * 48, -4 + Math.sin(a) * 58]); }
  const fr = [[45, -8], [38, -20], [30, -13], [22, -26], [12, -19], [2, -31], [-10, -23], [-20, -34], [-32, -25], [-40, -30], [-46, -6]];
  fr.forEach(([x, y], i) => cap.push([x + sy * 16 * (1 - Math.abs(x) / 60), y + Math.sin(t * 13 + i * 1.9) * 1.6 * wind]));
  cel(g, T(curva(cap, true, 4)), {
    cor: C.hairA, sombra: C.hairAsh, d: 7 * u, brilho: C.rim, b: 3 * u, brilhoAlfa: 0.85, peso: 2.2 * u, semente: 151,
    depois: gg => { for (let k = 0; k < 4; k++) vinco(gg, T(curva([[-30 + k * 18, -54], [-26 + k * 17 + sy * 8, -40], [-24 + k * 15 + sy * 14, -27]], false, 4)), 1.1 * u, C.hairAsh, 160 + k, 0.6); },
  });
  for (const sd of [-1, 1]) { // duas mechas emoldurando o rosto, erguidas pelo vento
    const c = [];
    for (let i = 0; i <= 9; i++) { const v = i / 9; c.push([sd * (44 - v * 3) + sy * 10 * (1 - v) + sd * v * v * 16 * wind + Math.sin(v * 4 - t * 10 + sd) * 3 * v * wind, -18 + v * 60 - v * v * 12 * wind]); }
    cel(g, T(fita(c, 12, 0.15, 0.7)), { cor: C.hairA, sombra: C.hairAsh, d: 4 * u, brilho: C.rim, b: 2 * u, peso: 1.8 * u, semente: 170 + sd });
  }
}
function cabeloAtrasB(g, T, u, sy) {
  const back = [];
  for (let i = 0; i <= 18; i++) { const a = Math.PI - 0.04 + (Math.PI + 0.08) * i / 18; back.push([Math.cos(a) * 47 - sy * 4, -8 + Math.sin(a) * 58]); }
  cel(g, T(curva(back, true, 3)), { cor: C.hairB, sombra: C.hairBsh, d: 6 * u, brilho: C.rim, b: 2.5 * u, brilhoAlfa: 0.55, peso: 2.2 * u, semente: 175 });
}
function cabeloFrenteB(g, T, u, t, wind, sy) {
  const cap = [];
  for (let i = 0; i <= 16; i++) { const a = Math.PI + 0.1 + (Math.PI - 0.2) * i / 16; cap.push([Math.cos(a) * 49, -5 + Math.sin(a) * 60]); }
  const fr = [[46, -12], [40, -26], [32, -19], [24, -34], [14, -24], [4, -38], [-8, -28], [-18, -40], [-28, -30], [-38, -36], [-44, -20], [-48, -8]];
  fr.forEach(([x, y], i) => cap.push([x + sy * 15 * (1 - Math.abs(x) / 60), y + Math.sin(t * 14 + i * 2.3) * 1.2 * wind]));
  cel(g, T(curva(cap, true, 4)), {
    cor: C.hairB, sombra: C.hairBsh, d: 6 * u, brilho: C.rim, b: 2.5 * u, brilhoAlfa: 0.6, peso: 2.3 * u, semente: 181,
    depois: gg => { for (let k = 0; k < 4; k++) vinco(gg, T(curva([[-28 + k * 17, -58], [-24 + k * 16 + sy * 8, -44], [-26 + k * 15 + sy * 13, -32]], false, 4)), 1.1 * u, '#5a4040', 185 + k, 0.5); },
  });
}

// ---------- cabeça: gira (yaw), inclina (roll), troca expressões ----------
// p: { yaw -1..1 (+ = para a direita do quadro), roll, eye 0..1, happy 0..1, mouth 'n'|'s'|'S'|'o', brow, look, blush }
function cabeca(g, hx, hy, s, who, p, t, wind) {
  const A = who === 'ela', u = s / 100, T = tf(Mat.de(hx, hy, p.roll || 0, u));
  const ya = lim(p.yaw || 0, -1, 1) * 0.8, sy = Math.sin(ya), cyw = Math.cos(ya), LW = 2.3 * u;
  const skin = A ? C.skinA : C.skinB, skinSh = A ? C.skinAsh : C.skinBsh, F = BODY[who].face;
  const fx = (phi, R) => R * Math.sin(phi + ya), fw = phi => Math.max(0.15, Math.cos(phi + ya));
  if (!A) {
    cabeloAtrasB(g, T, u, sy);
    for (const sd of [-1, 1]) { // orelhas: a do lado que se afasta some atrás da cabeça
      const phi = sd * 1.5, v = Math.cos(phi + ya); if (v < -0.3) continue;
      const ex = 42 * Math.sin(phi + ya), o = Math.sign(ex) || sd, k = lim(v + 0.5, 0.3, 1);
      cel(g, T(curva([[ex - o * 3, -4], [ex + o * 8 * k, -9], [ex + o * 10 * k, 2], [ex + o * 6 * k, 12], [ex - o * 3, 14]], true, 4)), { cor: skin, sombra: skinSh, d: 3 * u, peso: LW * 0.8, semente: 70 + sd });
    }
  }
  const ctrl = [[0, -57], [25, -53], [39, -38], [43, -16], [42, 6], [37, 24], [27, 38], [13, 48], [0, 51], [-13, 48], [-27, 38], [-37, 24], [-42, 6], [-43, -16], [-39, -38], [-25, -53]];
  const fc = curva(ctrl.map(([px, py]) => { const w = lim((py + 4) / 55); return [px * F + sy * (24 * w * w + 4 * w), py]; }), true, 5);
  cel(g, T(fc), {
    cor: skin, sombra: skinSh, d: 9 * u, brilho: C.rim, b: 3 * u, brilhoAlfa: 0.8, peso: LW, semente: A ? 61 : 71,
    manchas: [{ pts: T(curva([[-46, -40], [0, -60], [46, -40], [44, -14], [20, -20], [0, -16], [-20, -20], [-44, -14]], true, 3)), cor: skinSh, alfa: 0.5 }], // sombra do cabelo na testa
  });
  const eo = lim(p.eye ?? 1), hp = p.happy || 0;
  for (const sd of [-1, 1]) {
    const phi = sd * 0.42, ex = fx(phi, 42), w = (A ? 8.6 : 7.6) * fw(phi), h = A ? 10.5 : 8.6;
    olho(g, T, u, ex, 4, w, h, { aberto: eo, feliz: hp, olhar: p.look || 0, cilio: A, lado: sd, iris: A ? C.iris : C.irisB, semente: 100 + sd + (A ? 0 : 10) });
    const bw = (A ? 11 : 12) * fw(phi), by = -13 - (p.brow || 0) * 4 - (hp > 0.5 ? 2 : 0);
    pincelada(g, T(curva([[ex - bw, by + 2 + (sd < 0 ? 1.2 : 0)], [ex, by - 2.5], [ex + bw, by + 2 + (sd > 0 ? 1.2 : 0)]], false, 5)), (A ? 2.3 : 3.4) * u, { cor: A ? C.hairAsh : C.hairBsh, semente: 120 + sd });
  }
  const nx = 47 * sy;
  pincelada(g, T([[nx + 1.5, 13], [nx + 3.5 - sy * 2, 20], [nx - 0.5, 22]]), 1.8 * u, { semente: 131 });
  boca(g, T, u, 40 * sy, 33, 15 * Math.max(0.5, cyw), p.mouth || 'n');
  if (p.blush) for (const sd of [-1, 1]) {
    const bx = fx(sd * 0.68, 42), c = T([[bx, 21]])[0];
    g.fillStyle = rgba(C.blush, 0.3 * p.blush); g.beginPath(); g.ellipse(c[0], c[1], 7.5 * fw(sd * 0.68) * u, 3.4 * u, 0, 0, TAU); g.fill();
  }
  if (A) cabeloFrenteA(g, T, u, t, wind, sy); else cabeloFrenteB(g, T, u, t, wind, sy);
}

// ---------- braços e mãos ----------
function membro(g, S, Eb, Wr, w0, w1, w2, pele, sombra, lw, semente) {
  cel(g, tubo(S, Eb, w0, w1, 8), { cor: pele, sombra, d: w1 * 0.16, peso: lw, semente });
  cel(g, tubo(Eb, Wr, w1 * 0.95, w2, 8), { cor: pele, sombra, d: w1 * 0.14, brilho: C.rim, b: w1 * 0.06, brilhoAlfa: 0.7, peso: lw, semente: semente + 1 });
}
// mão: comprimento len px, ang = direção do pulso para os dedos; lado espelha o polegar; curl 0 aberta .. 1 fechada
function mao(g, wr, ang, len, pele, sombra, o = {}) {
  const k = len / 100, lado = o.lado || 1, curl = o.curl || 0, spread = o.spread ?? 0.1, LW = o.lw || 2;
  const H = tf(Mat.de(wr[0], wr[1], ang, k, k * lado));
  [[-14, 36], [-4, 42], [6, 40], [15, 32]].forEach(([fy, fl], i) => {
    const a = (fy / 15) * spread + curl * 0.3, L = fl * (1 - 0.68 * curl);
    const b = [48, fy * 0.9], e = [48 + Math.cos(a) * L, fy * 0.9 + Math.sin(a) * L];
    cel(g, H(tubo(b, e, 12, 9.5, 5)), { cor: pele, sombra, d: len * 0.035, peso: LW * 0.85, semente: (o.semente || 0) + i });
  });
  cel(g, H(curva([[0, -15], [30, -19], [50, -17], [55, 0], [50, 17], [30, 19], [0, 14]], true, 4)), { cor: pele, sombra, d: len * 0.05, peso: LW, semente: (o.semente || 0) + 9 });
  const ta = 0.95 - curl * 0.55, tl = 32 * (1 - 0.3 * curl);
  cel(g, H(tubo([16, 14], [16 + Math.cos(ta) * tl, 14 + Math.sin(ta) * tl], 13, 10, 5)), { cor: pele, sombra, d: len * 0.035, peso: LW * 0.9, semente: (o.semente || 0) + 11 });
}

// ---------- ela ----------
// p: pose da cabeça + { dx (inclinação do corpo), breath, a1, a2, wave, reach 0..1 }; aim = borda do ombro dele
function ela(g, x, y, s, p, t, aim) {
  const Bd = BODY.ela, u = s / 100, wind = windAt(t), lw = 2.3 * u;
  const bx = x + (p.dx || 0), by = y + (p.breath || 0) * u;
  const T = tf(Mat.de(bx, by, 0, u));
  const roll = p.roll || 0, pv = [bx, by + 50 * u];
  const HT = tf(Mat.de(pv[0] + Math.sin(roll) * 50 * u, pv[1] - Math.cos(roll) * 50 * u, roll, u));
  cabeloAtrasA(g, HT, u, t, wind);
  for (let k = 0; k < 2; k++) { // pontas do lenço voando atrás dela
    const root = [-16, Bd.neck + 2], ang = -2.45 + k * 0.35, len = (78 - k * 14) * (0.7 + 0.3 * wind), c = [];
    for (let i = 0; i <= 10; i++) { const v = i / 10, wv = Math.sin(v * 5.5 - t * 12 - k * 1.4) * 9 * v * wind; c.push([root[0] + Math.cos(ang) * len * v - Math.sin(ang) * wv, root[1] + Math.sin(ang) * len * v + Math.cos(ang) * wv]); }
    cel(g, T(fita(c, 15, 0.08, 0.35)), { cor: k ? C.scarfSh : C.scarf, sombra: C.scarfSh, d: 3 * u, peso: lw * 0.8, semente: 220 + k });
  }
  const tw = Bd.torsoW, neckLine = [[-24, Bd.neck + 4], [-16, Bd.neck + 26], [0, Bd.neck + 32], [16, Bd.neck + 26], [24, Bd.neck + 4]];
  cel(g, T(curva([[-12, Bd.neck], [-30, Bd.neck + 8], [-tw + 8, Bd.shY - 6], [-tw, Bd.shY + 8], [-tw - 2, Bd.shY + 50], [-tw + 2, 235], [tw - 2, 235], [tw + 2, Bd.shY + 50], [tw, Bd.shY + 8], [tw - 8, Bd.shY - 6], [30, Bd.neck + 8], [12, Bd.neck]], true, 4)), {
    cor: C.topA, sombra: C.topAsh, d: 12 * u, brilho: C.rim, b: 3 * u, brilhoAlfa: 0.7, peso: lw, semente: 201,
    depois: gg => {
      preencher(gg, T(curva([...neckLine, [0, Bd.neck - 6]], true, 4)), C.skinA);
      vinco(gg, T([[-22, 150], [-15, 190], [-17, 228]]), 1.3 * u, C.topAsh, 205, 0.7); vinco(gg, T([[26, 160], [20, 200]]), 1.2 * u, C.topAsh, 206, 0.6);
    },
  });
  pincelada(g, T(curva(neckLine, false, 4)), 1.8 * u, { semente: 207 });
  const nw = Bd.neckW / 2, neck = [[-nw, 26], [nw, 26], [nw + 1.5, Bd.neck + 10], [-nw - 1.5, Bd.neck + 10]];
  cel(g, T(neck), { cor: C.skinA, peso: 0, manchas: [{ pts: T(curva([[-nw - 2, 38], [0, 54], [nw + 2, 38], [nw + 2, 30], [-nw - 2, 30]], true, 3)), cor: C.skinAsh, alfa: 0.9 }] });
  pincelada(g, T([[-nw, 40], [-nw - 1.5, Bd.neck + 2]]), 1.8 * u, { semente: 212 }); pincelada(g, T([[nw, 40], [nw + 1.5, Bd.neck + 2]]), 2.1 * u, { semente: 213 });
  cel(g, T(fita([[-14, Bd.neck - 4], [-7, Bd.neck + 3], [0, Bd.neck + 4.5], [7, Bd.neck + 3], [14, Bd.neck - 4]], 9, 0.2, 0.2)), { cor: C.scarf, sombra: C.scarfSh, d: 2 * u, peso: lw * 0.8, semente: 225 });
  cel(g, T(curva([[-21, Bd.neck - 2], [-12, Bd.neck - 4], [-9, Bd.neck + 6], [-15, Bd.neck + 11], [-22, Bd.neck + 7]], true, 4)), { cor: C.scarf, sombra: C.scarfSh, d: 2 * u, peso: lw * 0.8, semente: 226 }); // o nó
  // braço que acena (lado esquerdo do quadro): ângulos diretos, sobe por fora do corpo
  const SR = T([[-Bd.shX, Bd.shY]])[0], L1 = Bd.up * u, L2 = Bd.fore * u;
  const a1 = p.a1 ?? 1.85, a2 = (p.a2 ?? 1.1) + (p.wave || 0) * 0.5, ER = polar(SR, a1, L1), WR = polar(ER, a2, L2);
  membro(g, SR, ER, WR, 22 * u, 17 * u, 12.5 * u, C.skinA, C.skinAsh, lw, 230);
  cel(g, tubo(SR, polar(SR, a1, 20 * u), 30 * u, 26 * u, 6), { cor: C.topA, sombra: C.topAsh, d: 4 * u, peso: lw, semente: 233 }); // manga curta
  mao(g, WR, a2 + (p.wave || 0) * 0.9, Bd.hand * u, C.skinA, C.skinAsh, { lado: -1, spread: 0.26, curl: a1 > 3 ? 0 : 0.5, lw: 1.9 * u, semente: 240 });
  cabeca(g, pv[0] + Math.sin(roll) * 50 * u, pv[1] - Math.cos(roll) * 50 * u, s, 'ela', p, t, wind);
  // braço que alcança o ombro dele: o cotovelo começa para fora e termina dobrado PARA BAIXO (repousa, não soca)
  const SL = T([[Bd.shX, Bd.shY]])[0], rest = T([[14, 215]])[0], k = lim(p.reach || 0, -0.1, 1.05), kc = lim(k);
  const goal = aim ? [mistura(rest[0], aim[0], k), mistura(rest[1], aim[1], k) - Math.sin(Math.PI * kc) * 30 * u] : rest;
  const [Ea, Eb2] = cotovelos(SL, goal, L1, L2), low = Ea[1] > Eb2[1] ? Ea : Eb2, s2 = suaviza(kc);
  const EL = [mistura(Eb2[0], low[0], s2), mistura(Eb2[1], low[1], s2)];
  membro(g, SL, EL, goal, 22 * u, 17 * u, 12.5 * u, C.skinA, C.skinAsh, lw, 250);
  cel(g, tubo(SL, polar(SL, Math.atan2(EL[1] - SL[1], EL[0] - SL[0]), 22 * u), 31 * u, 27 * u, 6), { cor: C.topA, sombra: C.topAsh, d: 4 * u, peso: lw, semente: 253 });
  // a mão pousa espalmada: os dedos giram do eixo do antebraço para baixo, por cima do ombro dele
  const fa = Math.atan2(goal[1] - EL[1], goal[0] - EL[0]);
  mao(g, goal, mistura(fa, 0.85, s2), Bd.hand * u, C.skinA, C.skinAsh, { lado: 1, spread: 0.05, curl: 0.3, lw: 1.9 * u, semente: 260 });
}

// ---------- ele ----------
// p: pose da cabeça + { breath }; wheel = { x, y, rx, ry } do volante. Devolve a borda de fora do ombro direito dele.
function ele(g, x, y, s, p, t, wheel) {
  const Bd = BODY.ele, u = s / 100, wind = windAt(t), lw = 2.4 * u;
  const by = y + (p.breath || 0) * u, T = tf(Mat.de(x, by, 0, u));
  const roll = p.roll || 0, pv = [x, by + 50 * u], tw = Bd.torsoW;
  cel(g, T(curva([[-13, Bd.neck], [-32, Bd.neck + 8], [-tw + 8, Bd.shY - 7], [-tw, Bd.shY + 8], [-tw - 3, Bd.shY + 50], [-tw + 2, 240], [tw - 2, 240], [tw + 3, Bd.shY + 50], [tw, Bd.shY + 8], [tw - 8, Bd.shY - 7], [32, Bd.neck + 8], [13, Bd.neck]], true, 4)), {
    cor: C.shirtB, sombra: C.shirtBsh, d: 12 * u, brilho: C.rim, b: 3 * u, brilhoAlfa: 0.65, peso: lw, semente: 301,
    depois: gg => {
      preencher(gg, T([[-12, Bd.neck - 4], [12, Bd.neck - 4], [0, Bd.neck + 34]]), C.skinB);
      vinco(gg, T([[0, Bd.neck + 34], [1, 160], [0, 235]]), 1.4 * u, C.shirtBsh, 305, 0.8);
      for (const yy of [120, 165, 210]) { const c = T([[4, yy]])[0]; gg.fillStyle = '#f8f4ea'; gg.beginPath(); gg.arc(c[0], c[1], 2.2 * u, 0, TAU); gg.fill(); }
    },
  });
  const nw = Bd.neckW / 2;
  cel(g, T([[-nw, 26], [nw, 26], [nw + 2, Bd.neck + 8], [-nw - 2, Bd.neck + 8]]), { cor: C.skinB, peso: 0, manchas: [{ pts: T(curva([[-nw - 2, 38], [0, 55], [nw + 2, 38], [nw + 2, 30], [-nw - 2, 30]], true, 3)), cor: C.skinBsh, alfa: 0.9 }] });
  pincelada(g, T([[-nw, 40], [-nw - 2, Bd.neck + 2]]), 2 * u, { semente: 312 }); pincelada(g, T([[nw, 40], [nw + 2, Bd.neck + 2]]), 2.3 * u, { semente: 313 });
  for (const sd of [-1, 1]) cel(g, T([[sd * 6, Bd.neck - 6], [sd * 22, Bd.neck + 2], [sd * 16, Bd.neck + 24], [sd * 3, Bd.neck + 12]]), { cor: C.shirtB, sombra: C.shirtBsh, d: 3 * u, peso: lw * 0.85, semente: 320 + sd }); // colarinho
  cabeca(g, pv[0] + Math.sin(roll) * 50 * u, pv[1] - Math.cos(roll) * 50 * u, s, 'ele', p, t, wind);
  // volante: aro na frente do peito, as mãos por cima
  const wl = wheel;
  g.save(); g.lineCap = 'round';
  g.strokeStyle = rgba('#3a2723'); g.lineWidth = 15 * u / 1.76; g.beginPath(); g.ellipse(wl.x, wl.y, wl.rx, wl.ry, 0, Math.PI * 0.92, Math.PI * 2.08); g.stroke();
  g.strokeStyle = rgba('#a07a62', 0.8); g.lineWidth = 4 * u / 1.76; g.beginPath(); g.ellipse(wl.x, wl.y - 4, wl.rx, wl.ry, 0, Math.PI * 1.05, Math.PI * 1.6); g.stroke();
  g.restore();
  const wout = [], win = [];
  for (let i = 0; i <= 24; i++) { const a = Math.PI * 0.92 + Math.PI * 1.16 * i / 24; wout.push([wl.x + Math.cos(a) * (wl.rx + 7), wl.y + Math.sin(a) * (wl.ry + 7)]); win.push([wl.x + Math.cos(a) * (wl.rx - 7), wl.y + Math.sin(a) * (wl.ry - 7)]); }
  pincelada(g, wout, 2.4, { semente: 330 }); pincelada(g, win, 1.6, { semente: 331, alfa: 0.8 });
  // braços em escorço (vêm na direção da câmera): comprimentos projetados mais curtos
  const L1 = 0.62 * Bd.up * u, L2 = 0.58 * Bd.fore * u;
  for (const sd of [-1, 1]) {
    const S = T([[sd * Bd.shX, Bd.shY]])[0], Hd = [wl.x + sd * wl.rx * 0.84, wl.y - wl.ry * 0.55];
    const [e1, e2] = cotovelos(S, Hd, L1, L2), E2 = sd < 0 ? e1 : e2, ang = Math.atan2(Hd[1] - E2[1], Hd[0] - E2[0]);
    cel(g, tubo(S, E2, 22 * u, 19 * u, 8), { cor: C.shirtB, sombra: C.shirtBsh, d: 3.5 * u, peso: lw, semente: 340 + sd });
    cel(g, tubo(polar(E2, ang, 4 * u), Hd, 16 * u, 13 * u, 8), { cor: C.skinB, sombra: C.skinBsh, d: 3 * u, peso: lw, semente: 344 + sd });
    cel(g, tubo(E2, polar(E2, ang, 9 * u), 21 * u, 19 * u, 6), { cor: C.shirtB, sombra: C.shirtBsh, d: 3 * u, peso: lw, semente: 348 + sd }); // manga dobrada
    mao(g, Hd, Math.PI / 2 + sd * 0.5, Bd.hand * 0.85 * u, C.skinB, C.skinBsh, { lado: -sd, curl: 0.9, lw: 2 * u, semente: 350 + sd * 5 });
  }
  return T([[-Bd.shX - 2, Bd.shY - 10]])[0];
}

// ================= o conversível: roadster verde-água com cromados creme e bancos de couro claro =================
const CAR = { body: '#2e7d86', sh: '#1c5560', lt: '#8acbc2', chrome: '#efe4d2', chromeSh: '#9a8f94', seat: '#ecd8b6', seatSh: '#b9987a', glass: '#ffe6c4', tire: '#2a2228', warm: '#ffb98a' };
const cromado = (pts, semente) => ({ cor: CAR.chrome, sombra: CAR.chromeSh, d: 4, brilho: '#fffaf0', b: 2, peso: 2.2, semente });

function encosto(g, x, y, w, h, semente) {
  const pts = curva([[x - w / 2, y + h], [x - w / 2, y + 34], [x - w / 2 + 26, y], [x + w / 2 - 26, y], [x + w / 2, y + 34], [x + w / 2, y + h]], true, 5);
  cel(g, pts, {
    cor: CAR.seat, sombra: CAR.seatSh, d: 12, brilho: '#fff3dc', b: 3, peso: 2.4, semente,
    depois: gg => { for (let i = -2; i <= 2; i++) vinco(gg, [[x + i * w * 0.16, y + 16], [x + i * w * 0.175, y + h]], 1.6, CAR.seatSh, semente + i + 3, 0.8); },
  });
}
// a frente do carro vista do capô: para-brisa baixo, cromados, laterais, capô e faróis. Vem por cima das pessoas.
function frenteDoCarro(g) {
  const vidro = [[500, 642], [735, 633], [970, 630], [1205, 633], [1440, 642], [1470, 768], [470, 768]];
  const gv = g.createLinearGradient(0, 630, 0, 770); gv.addColorStop(0, rgba('#fff1d6', 0.34)); gv.addColorStop(0.35, rgba(CAR.glass, 0.16)); gv.addColorStop(1, rgba(CAR.glass, 0.08));
  caminho(g, vidro); g.fillStyle = gv; g.fill();
  g.save(); caminho(g, vidro); g.clip();
  preencher(g, [[600, 630], [705, 630], [595, 770], [490, 770]], '#fff7e6', 0.24);
  preencher(g, [[728, 630], [758, 630], [648, 770], [618, 770]], '#fff7e6', 0.17);
  preencher(g, [[1196, 630], [1262, 630], [1162, 770], [1096, 770]], '#fff7e6', 0.2);
  preencher(g, [[1282, 630], [1296, 630], [1196, 770], [1182, 770]], '#fff7e6', 0.14);
  g.restore();
  pincelada(g, curva([[502, 650], [970, 636], [1438, 650]], false, 12), 5, { cor: '#2a1f25', semente: 419, entra: 0.05, sai: 0.05, fino: 0.6, alfa: 0.85 }); // borracha da moldura
  for (const sd of [-1, 1]) { // laterais: o alto das portas e os para-lamas
    const X = q => q.map(([x, y]) => [960 + sd * (x - 960), y]);
    cel(g, X([[480, 688], [180, 704], [-60, 760], [-60, 880], [300, 830], [470, 790]]), { cor: CAR.body, sombra: CAR.sh, d: 10, brilho: CAR.lt, b: 4, peso: 2.6, semente: 400 + sd });
    pincelada(g, X([[470, 694], [190, 709], [-40, 764]]), 3.2, { cor: '#f6ead4', semente: 404 + sd });
    cel(g, X([[300, 650], [352, 646], [360, 676], [306, 682]]), { cor: CAR.chrome, sombra: CAR.chromeSh, d: 4, peso: 2, semente: 410 + sd }); // retrovisor
    pincelada(g, X([[332, 680], [340, 708]]), 3, { semente: 412 + sd });
  }
  cel(g, fita(curva([[492, 642], [970, 626], [1448, 642]], false, 12), 22, 0, 0, () => 1), cromado(null, 420));
  pincelada(g, curva([[520, 636], [970, 621], [1420, 636]], false, 12), 2.6, { cor: '#fffaf0', semente: 425, entra: 0.2, sai: 0.35, fino: 0.1, alfa: 0.9 });
  cel(g, fita([[492, 638], [460, 776]], 20, 0, 0, () => 1), cromado(null, 421)); cel(g, fita([[1448, 638], [1480, 776]], 20, 0, 0, () => 1), cromado(null, 422));
  for (const [cx, sd] of [[492, 427], [1448, 428]]) { const anel = []; for (let i = 0; i < 20; i++) { const a = i / 20 * TAU; anel.push([cx + Math.cos(a) * 15, 642 + Math.sin(a) * 15]); } cel(g, anel, cromado(null, sd)); } // cantos redondos
  pincelada(g, [[970, 632], [970, 652]], 4, { semente: 423 });
  cel(g, curva([[918, 648], [1022, 648], [1026, 676], [914, 676]], true, 3), { cor: CAR.chrome, sombra: CAR.chromeSh, d: 3, peso: 2, semente: 424, manchas: [{ pts: [[926, 654], [1014, 654], [1016, 670], [924, 670]], cor: '#e9a37c', alfa: 0.7 }] });
  cel(g, [[440, 764], [1500, 764], [1530, 800], [410, 800]], { cor: CAR.sh, sombra: '#123f48', d: 4, peso: 2.4, semente: 430 });
  const capo = curva([[420, 796], [970, 790], [1520, 796], [1700, 900], [1990, 1150], [-70, 1150], [240, 900]], true, 6);
  cel(g, capo, {
    cor: CAR.body, sombra: CAR.sh, d: 26, brilho: CAR.lt, b: 5, peso: 2.8, semente: 431,
    manchas: [
      { pts: curva([[770, 796], [1170, 796], [1360, 1150], [580, 1150]], true, 4), cor: CAR.lt, alfa: 0.28 },
      { pts: [[440, 798], [1500, 798], [1520, 812], [420, 812]], cor: CAR.warm, alfa: 0.55 },
      { pts: curva([[300, 900], [520, 860], [560, 1150], [120, 1150]], true, 4), cor: CAR.sh, alfa: 0.35 },
      { pts: curva([[1640, 900], [1420, 860], [1380, 1150], [1820, 1150]], true, 4), cor: CAR.sh, alfa: 0.22 },
      { pts: curva([[560, 840], [970, 826], [1380, 840], [1440, 880], [970, 866], [500, 880]], true, 4), cor: '#ffc79a', alfa: 0.32 },
    ],
    depois: gg => {
      for (const sd of [-1, 1]) {
        vinco(gg, curva([[970 + sd * 330, 800], [970 + sd * 420, 900], [970 + sd * 560, 1060]], false, 8), 2.2, CAR.sh, 436 + sd, 0.9);
        vinco(gg, curva([[970 + sd * 336, 802], [970 + sd * 428, 900], [970 + sd * 568, 1058]], false, 8), 1.6, CAR.lt, 438 + sd, 0.7);
        for (let i = 0; i < 3; i++) { const y0 = 880 + i * 26; vinco(gg, [[970 + sd * 150, y0], [970 + sd * 190, y0 + 4], [970 + sd * 236, y0 + 10]], 4.2, '#123f48', 442 + i + sd * 3, 0.85); }
      }
    },
  });
  cel(g, curva([[958, 800], [982, 800], [990, 826], [970, 850], [950, 826]], true, 4), cromado(null, 446)); // ornamento
  cel(g, fita([[970, 852], [970, 1000], [970, 1150]], 18, 0, 0, s => 0.5 + 0.7 * s), cromado(null, 440));
  for (const sd of [-1, 1]) { // faróis redondos nas pontas dos para-lamas (cortados pelo quadro)
    const cx = 960 + sd * 700, cy = 1100, anel = [], lente = [];
    for (let i = 0; i < 36; i++) { const a = i / 36 * TAU; anel.push([cx + Math.cos(a) * 96, cy + Math.sin(a) * 70]); lente.push([cx + Math.cos(a) * 74, cy + Math.sin(a) * 54]); }
    cel(g, anel, { ...cromado(null, 450 + sd), d: 6, b: 3, peso: 2.6 });
    cel(g, lente, { cor: '#fff1cf', sombra: '#e7c79a', d: 10, peso: 2, semente: 452 + sd, manchas: [{ pts: lente.map(([x, y]) => [cx + (x - cx) * 0.4 - 18, cy + (y - cy) * 0.4 - 14]), cor: '#ffffff', alfa: 0.7 }] });
  }
}
// o carro pequeno, de lado, para o plano aberto (anda para a direita; vemos o lado dela)
function carroDeLado(g, x, y, s, t) {
  const k = s / 100, T = tf(Mat.de(x, y, 0, k)), LW = Math.max(1.1, 2.0 * k), w = windAt(t);
  cel(g, T(curva([[-4, -16], [-6, -24], [2, -26], [6, -18]], true, 3)), { cor: C.shirtB, sombra: C.shirtBsh, d: 1.2 * k, peso: LW * 0.7, semente: 470 });
  cel(g, T(curva([[-1, -33], [5, -35], [7, -29], [3, -24], [-2, -27]], true, 3)), { cor: C.skinB, sombra: C.skinBsh, d: 1 * k, peso: LW * 0.7, semente: 471, manchas: [{ pts: T([[-2, -36], [6, -36], [6, -32], [-2, -31]]), cor: C.hairB }] });
  const hr = []; for (let i = 0; i <= 8; i++) { const v = i / 8; hr.push([-9 - v * 16 * w, -30 + Math.sin(v * 5 - t * 12) * 1.6 * v + v * 2]); }
  cel(g, T(fita(hr, 6, 0.1, 0.6)), { cor: C.hairA, sombra: C.hairAsh, d: 1 * k, peso: LW * 0.7, semente: 472 });
  const sc = []; for (let i = 0; i <= 8; i++) { const v = i / 8; sc.push([-9 - v * 13 * w, -21 + Math.sin(v * 6 - t * 13) * 1.4 * v - v * 1.5]); }
  cel(g, T(fita(sc, 3, 0.1, 0.4)), { cor: C.scarf, sombra: C.scarfSh, d: 0.6 * k, peso: LW * 0.6, semente: 473 });
  cel(g, T(curva([[-12, -15], [-13, -22], [-6, -24], [-3, -16]], true, 3)), { cor: C.topA, sombra: C.topAsh, d: 1.2 * k, peso: LW * 0.7, semente: 474 });
  cel(g, T(curva([[-12, -31], [-6, -33], [-4, -27], [-8, -23], [-12, -26]], true, 3)), { cor: C.skinA, sombra: C.skinAsh, d: 1 * k, peso: LW * 0.7, semente: 475, manchas: [{ pts: T([[-13, -34], [-5, -34], [-5, -30], [-13, -29]]), cor: C.hairA }] });
  for (const wx of [-31, 32]) { // rodas girando
    const c = T([[wx, 1]])[0], R = 9 * k;
    g.fillStyle = rgba(CAR.tire); g.beginPath(); g.arc(c[0], c[1], R, 0, TAU); g.fill();
    g.fillStyle = rgba(CAR.chrome); g.beginPath(); g.arc(c[0], c[1], R * 0.55, 0, TAU); g.fill();
    g.strokeStyle = rgba(CAR.chromeSh); g.lineWidth = Math.max(1, k * 1.2);
    for (let i = 0; i < 3; i++) { const a = t * 14 + i * TAU / 3; g.beginPath(); g.moveTo(c[0], c[1]); g.lineTo(c[0] + Math.cos(a) * R * 0.55, c[1] + Math.sin(a) * R * 0.55); g.stroke(); }
  }
  const corpo = curva([[-50, -4], [-49, -12], [-40, -15], [-22, -16], [-15, -17], [-9, -15.5], [14, -15.5], [22, -17], [40, -15], [49, -11], [51, -4], [48, 2], [40, 2], [38, -5], [26, -5], [24, 2], [-25, 2], [-27, -5], [-38, -5], [-40, 2], [-47, 2]], true, 3);
  cel(g, T(corpo), {
    cor: CAR.body, sombra: CAR.sh, d: 3.5 * k, brilho: CAR.warm, b: 1.4 * k, brilhoAlfa: 0.8, peso: LW, semente: 480,
    depois: gg => { vinco(gg, T([[-46, -9], [0, -10], [47, -8]]), Math.max(1, 1.3 * k), '#f6ead4', 481, 0.9); vinco(gg, T([[2, -15], [3, 0]]), Math.max(0.8, k), CAR.sh, 482, 0.8); },
  });
  pincelada(g, T([[15, -15.5], [9, -26]]), LW * 1.2, { cor: CAR.chrome, semente: 483 });
  pincelada(g, T([[15, -15.5], [9, -26]]), LW * 0.6, { semente: 484, alfa: 0.7 });
  const hl = T([[49, -8]])[0]; g.fillStyle = rgba('#fff1cf'); g.beginPath(); g.arc(hl[0], hl[1], 2.6 * k, 0, TAU); g.fill();
}

// ================= cenário =================
const SKY = [[0, '#3f3b6c'], [230, '#7d5786'], [410, '#c8737c'], [560, '#ee9d6c'], [660, '#ffd49a'], [720, '#ffe2ae']];
const NUVEM = { corpo: '#c98a8f', luz: '#ffc69a', sombra: '#7b5a83', base: '#6e5079' };
const WATER = [[640, '#f6c08f'], [760, '#d48f88'], [900, '#a06c86'], [1140, '#5d4f7a']];
const HAZE = '#f3b58e';
const gauss = r => (r() + r() + r() - 1.5) / 1.5;

function sol(g, x, y, R, semente) {
  const r = sorteio(semente);
  for (let i = 0; i < 280; i++) { const a = r() * TAU, d = R * (1.1 + Math.pow(r(), 1.6) * 7); toque(g, x + Math.cos(a) * d, y + Math.sin(a) * d * 0.6, 30 + r() * 90, 8 + r() * 16, (r() - 0.5) * 0.1, variar('#ffd89e', r, 10), 0.05 + 0.12 * (1 - d / (R * 8))); }
  g.fillStyle = rgba('#fff1c8'); g.beginPath(); g.arc(x, y, R, 0, TAU); g.fill();
  g.fillStyle = rgba('#fffaea', 0.85); g.beginPath(); g.arc(x - R * 0.12, y - R * 0.12, R * 0.74, 0, TAU); g.fill();
}
// cidade distante: silhuetas variadas, mais enevoadas perto do sol, algumas janelas acesas
function cidade(g, x0, x1, base, semente, sunX, o = {}) {
  const r = sorteio(semente); let x = x0;
  while (x < x1) {
    const w = 16 + r() * 44, h = (o.h0 ?? 10) + Math.pow(r(), 2.2) * (o.h1 ?? 64);
    const perto = lim(1 - Math.abs(x - sunX) / 650), c = variar(misturaCor('#8e6383', '#f2b48e', perto * 0.6), r, 8);
    const teto = r() < 0.25 ? [[x + w * 0.5, base - h - 6 - r() * 10]] : [];
    preencher(g, [[x, base + 2], [x + (r() - 0.5), base - h], ...teto, [x + w + (r() - 0.5), base - h], [x + w, base + 2]], c);
    for (let k = 0; k < h * w / 380; k++) if (r() < 0.3) { g.fillStyle = rgba('#ffd890', 0.45 + r() * 0.35); g.fillRect(x + 3 + r() * (w - 6), base - h + 4 + r() * (h - 8), 2, 2.4); }
    x += w + (r() < 0.2 ? r() * 30 : -2);
  }
}
function gaivota(g, x, y, s, ph) {
  const f = Math.sin(ph) * s * 0.45;
  pincelada(g, [[x - s, y - f], [x - s * 0.45, y - s * 0.15 - f * 0.4], [x, y]], 2.2, { cor: '#4a3550', semente: 5 });
  pincelada(g, [[x, y], [x + s * 0.45, y - s * 0.15 - f * 0.4], [x + s, y - f]], 2.2, { cor: '#4a3550', semente: 6 });
}

// ================= plano 1: a ponte, aberto. O carro atravessa da esquerda para a direita, na frente do sol =================
const deckY = x => 612 - 22 * Math.sin(Math.PI * lim((x + 60) / 2040));
const TOWER_X = 1390;
function cabosDeLado(g, perto) {
  for (let k = 1; k <= 10; k++) for (const sd of [-1, 1]) {
    const dx = TOWER_X + sd * k * 74, top = [TOWER_X + sd * 4, 140 + k * 10], end = [dx, deckY(dx) - (perto ? 14 : 2)];
    g.strokeStyle = rgba(perto ? '#3e2b45' : '#8d6a86', perto ? 0.9 : 0.6); g.lineWidth = perto ? 1.8 : 1.2;
    g.beginPath(); g.moveTo(top[0], top[1]); g.lineTo(end[0], end[1]); g.stroke();
    if (perto) { g.strokeStyle = rgba('#ffc48e', 0.45); g.lineWidth = 0.9; g.beginPath(); g.moveTo(top[0], top[1] - 1); g.lineTo(end[0], end[1] - 1); g.stroke(); }
  }
}
plano('ponte-larga', 0, CUE.cut1, () => {
  const fundo = placa(-60, -60, 2040, 1200, 1.3, g => {
    ceu(g, -60, -60, 2040, 730, SKY, 11);
    estrato(g, 1250, 170, 1150, 46, '#875b86', '#f4a37a', 12);
    estrato(g, 420, 300, 900, 34, '#a8657e', '#ffbf8a', 13);
    estrato(g, 1550, 410, 760, 26, '#c07a84', '#ffd29e', 14);
    nuvem(g, 240, 470, 560, 130, NUVEM, 15);
    sol(g, 560, 612, 44, 16);
    cidade(g, -60, 1980, 652, 17, 560, { h1: 70 });
    nevoa(g, -60, 1980, 640, 30, HAZE, 0.3, 18);
    regiao(g, [[-60, 650], [1980, 650], [1980, 1140], [-60, 1140]], (x, y) => escala(WATER, y), 19, { comp: 90, larg: 14, alfa: 0.32, variacao: 10, giro: 0.04 });
    const r = sorteio(20);
    for (let i = 0; i < 420; i++) { const y = 652 + Math.pow(r(), 1.6) * 430, x = 560 + gauss(r) * (14 + (y - 650) * 0.3); toque(g, x, y, 16 + r() * 36, 2 + r() * 3, (r() - 0.5) * 0.04, variar('#ffe6b0', r, 8), 0.35 + r() * 0.3); } // trilha do sol
    for (let i = 0; i < 90; i++) { const y = 700 + r() * 260, x = TOWER_X + gauss(r) * 14; toque(g, x, y, 10 + r() * 30, 4 + r() * 6, Math.PI / 2 + (r() - 0.5) * 0.1, variar('#5c4466', r, 8), 0.25); } // reflexo da torre
    for (const px of [140, 560, 980, 1760]) regiao(g, [[px - 9, deckY(px) + 16], [px + 9, deckY(px) + 16], [px + 11, 700], [px - 11, 700]], () => '#6d5070', 21 + px, { comp: 14, larg: 5, alfa: 0.4, ang: Math.PI / 2 }); // pilares
    cabosDeLado(g, false);
    regiao(g, [[TOWER_X - 30, 720], [TOWER_X - 17, 300], [TOWER_X - 11, 120], [TOWER_X + 11, 120], [TOWER_X + 17, 300], [TOWER_X + 30, 720]], () => '#6f5070', 22, { comp: 26, larg: 7, alfa: 0.35, ang: Math.PI / 2 }); // torre
    regiao(g, [[TOWER_X - 30, 720], [TOWER_X - 17, 300], [TOWER_X - 11, 120], [TOWER_X - 5, 120], [TOWER_X - 10, 300], [TOWER_X - 21, 720]], () => '#e39a7c', 23, { comp: 24, larg: 5, alfa: 0.45, ang: Math.PI / 2 }); // lado do sol
    const top = [], bot = []; for (let x = -60; x <= 1980; x += 20) { top.push([x, deckY(x)]); bot.push([x, deckY(x) + 20]); }
    regiao(g, top.concat(bot.reverse()), () => '#4c3a55', 24, { comp: 44, larg: 6, alfa: 0.35 }); // tabuleiro
    for (let x = -60; x < 1980; x += 40) cerdas(g, x + 20, deckY(x + 20) + 1, 46, 3, Math.atan2(deckY(x + 40) - deckY(x), 40), '#f6b27e', 0.7, r, 4);
  });
  const frente = placa(-60, -60, 2040, 1200, 1.3, g => {
    cabosDeLado(g, true);
    g.strokeStyle = rgba('#3a2b44'); g.lineWidth = 2.4; g.beginPath();
    for (let x = -60; x <= 1980; x += 10) { const y = deckY(x) - 15; x === -60 ? g.moveTo(x, y) : g.lineTo(x, y); } g.stroke();
    g.strokeStyle = rgba('#ffc48e', 0.55); g.lineWidth = 1; g.beginPath();
    for (let x = -60; x <= 1980; x += 10) { const y = deckY(x) - 16.4; x === -60 ? g.moveTo(x, y) : g.lineTo(x, y); } g.stroke();
    g.strokeStyle = rgba('#3a2b44', 0.85); g.lineWidth = 1.4;
    for (let x = -50; x <= 1980; x += 21) { g.beginPath(); g.moveTo(x, deckY(x) - 15); g.lineTo(x, deckY(x) + 1); g.stroke(); }
  });
  return { fundo, frente };
}, (g, t, tl, S) => {
  const k = acel.suave(faixa(tl, 0, CUE.cut1));
  g.save(); camera(g, mistura(880, 1060, k), mistura(560, 535, k), mistura(1.0, 1.06, k));
  colar(g, S.fundo);
  for (let i = 0; i < 46; i++) { // brilhos na trilha do sol: cintilam devagar, sem tremer quadro a quadro
    const y = 660 + Math.pow(hashInt(i, 3), 1.5) * 380, x = 560 + (hashInt(i, 4) - 0.5) * (30 + (y - 650) * 0.7);
    const a = Math.max(0, Math.sin(t * 2.2 + hashInt(i, 5) * TAU)); g.fillStyle = rgba('#fff4d6', 0.75 * a * a);
    g.fillRect(x - 6, y - 1, 12 + hashInt(i, 6) * 10, 2);
  }
  const cx = mistura(250, 1130, faixa(t, 0, CUE.cut1)), tt = emDois(t);
  carroDeLado(g, cx, deckY(cx) - 3, 150, tt);
  colar(g, S.frente);
  for (let i = 0; i < 3; i++) gaivota(g, 300 + i * 70 + t * (24 + i * 6), 250 + i * 34 + Math.sin(t * 0.8 + i) * 6, 12 - i * 2, tt * 9 + i * 1.7);
  g.restore();
});

// ================= planos 2 e 3: dentro do carro, câmera no capô; a ponte foge para trás em perspectiva =================
const VP = [960, 578], FOC = 1150, CAMH = 1.35, SPD = 17;
const pj = (X, Y, z) => [VP[0] + FOC * X / z, VP[1] + FOC * (CAMH - Y) / z];
let FUNDO2 = null;
function fundoDoCarro() {
  if (FUNDO2) return FUNDO2;
  FUNDO2 = placa(-60, -60, 2040, 1200, 1.7, g => {
    ceu(g, -60, -60, 2040, 700, [[0, '#433d6e'], [220, '#7c5788'], [400, '#c77580'], [540, '#ee9e6d'], [620, '#ffd59b'], [700, '#ffe4b0']], 31);
    estrato(g, 600, 120, 1300, 50, '#875b86', '#f4a37a', 32);
    estrato(g, 1500, 280, 1000, 36, '#a8657e', '#ffbf8a', 33);
    estrato(g, 300, 420, 800, 24, '#c07a84', '#ffd29e', 34);
    nuvem(g, 1640, 450, 520, 120, NUVEM, 35);
    sol(g, 930, 566, 46, 36);
    cidade(g, -60, 1980, 580, 37, 930, { h0: 6, h1: 44 });
    nevoa(g, -60, 1980, 572, 26, HAZE, 0.32, 38);
    regiao(g, [[-60, 578], [1980, 578], [1980, 1140], [-60, 1140]], (x, y) => escala([[578, '#f6c08f'], [700, '#d48f88'], [900, '#a06c86'], [1140, '#5d4f7a']], y), 39, { comp: 90, larg: 14, alfa: 0.32, variacao: 10, giro: 0.04 });
    const r = sorteio(40);
    for (let i = 0; i < 260; i++) { const y = 580 + Math.pow(r(), 1.6) * 260, x = 930 + gauss(r) * (12 + (y - 578) * 0.28); toque(g, x, y, 14 + r() * 30, 2 + r() * 3, 0, variar('#ffe6b0', r, 8), 0.35 + r() * 0.3); }
    const sl = 6.2 / CAMH; // a pista entre as duas grades, até o ponto de fuga
    regiao(g, [[VP[0] - 2, VP[1]], [VP[0] + 2, VP[1]], [VP[0] + sl * 562, 1140], [VP[0] - sl * 562, 1140]], (x, y) => misturaCor('#6e5a68', HAZE, lim(1 - (y - 578) / 200) * 0.6), 41, { comp: 50, larg: 10, alfa: 0.3 });
  });
  return FUNDO2;
}
// segmento 3D afinado pela distância (grosso perto, fino longe), cortado no plano perto da câmera
function barra3d(g, a, b, rad, c, alfa = 1) {
  const zn = 1.25; let [X1, Y1, z1] = a, [X2, Y2, z2] = b;
  if (z1 < zn && z2 < zn) return;
  if (z1 < zn) { const k = (zn - z1) / (z2 - z1); X1 += (X2 - X1) * k; Y1 += (Y2 - Y1) * k; z1 = zn; }
  if (z2 < zn) { const k = (zn - z2) / (z1 - z2); X2 += (X1 - X2) * k; Y2 += (Y1 - Y2) * k; z2 = zn; }
  const p = pj(X1, Y1, z1), q = pj(X2, Y2, z2), w1 = FOC * rad / z1, w2 = FOC * rad / z2;
  const dx = q[0] - p[0], dy = q[1] - p[1], L = Math.hypot(dx, dy) || 1, nx = -dy / L, ny = dx / L;
  preencher(g, [[p[0] + nx * w1, p[1] + ny * w1], [q[0] + nx * w2, q[1] + ny * w2], [q[0] - nx * w2, q[1] - ny * w2], [p[0] - nx * w1, p[1] - ny * w1]], misturaCor(c, HAZE, lim((z1 + z2) / 340) * 0.8), alfa);
}
function pontePassando(g, t) {
  const zP = 55 + SPD * 0.9 * Math.max(0, t - CUE.cut1), escuro = misturaCor('#4e3a5a', HAZE, 0.35);
  for (const sd of [-1, 1]) { // a torre que já passou: contraluz escuro com borda quente
    const perna = [pj(sd * 8.5, -2, zP), pj(sd * 6, 64, zP), pj(sd * 4.6, 64, zP), pj(sd * 7, -2, zP)];
    preencher(g, perna, escuro);
    preencher(g, [perna[0], perna[1], pj(sd * 5.6, 64, zP), pj(sd * 8.0, -2, zP)], '#ffb889', 0.55);
  }
  for (const Y of [46, 30]) preencher(g, [pj(-6.4, Y, zP), pj(6.4, Y, zP), pj(6.4, Y + 1.6, zP), pj(-6.4, Y + 1.6, zP)], escuro);
  for (const sd of [-1, 1]) for (let k = 1; k <= 11; k++) { // estais nos dois vãos
    barra3d(g, [sd * 5.9, 0.5, zP - 8.5 * k], [sd * 5.6, 61 - k * 1.5, zP], 0.06, '#3e2b45', 0.85);
    barra3d(g, [sd * 5.9, 0.5, zP + 8.5 * k], [sd * 5.6, 61 - k * 1.5, zP], 0.06, '#3e2b45', 0.6);
  }
  for (let k = 0; k < 9; k++) { // postes acesos fugindo para o fundo
    const z = ((k * 24 + SPD * t) % 216) + 2;
    for (const sd of [-1, 1]) {
      barra3d(g, [sd * 6.8, 0, z], [sd * 6.8, 7.6, z], 0.09, '#3a2b44');
      barra3d(g, [sd * 6.8, 7.6, z], [sd * 5.6, 7.8, z], 0.06, '#3a2b44');
      const l = pj(sd * 5.6, 7.6, z), R = FOC * 0.22 / z;
      g.fillStyle = rgba('#ffe2a8', 0.22); g.beginPath(); g.arc(l[0], l[1], R * 3, 0, TAU); g.fill();
      g.fillStyle = rgba('#fff3cf', 0.95); g.beginPath(); g.arc(l[0], l[1], R, 0, TAU); g.fill();
    }
  }
  for (const sd of [-1, 1]) { // grades
    barra3d(g, [sd * 6.2, 1.1, 1.3], [sd * 6.2, 1.1, 260], 0.05, '#3a2b44');
    barra3d(g, [sd * 6.2, 0.55, 1.3], [sd * 6.2, 0.55, 260], 0.03, '#3a2b44', 0.8);
    for (let k = 0; k < 64; k++) { const z = ((k * 2.4 + SPD * t) % 154) + 1.3; barra3d(g, [sd * 6.2, 0, z], [sd * 6.2, 1.1, z], 0.035, '#3a2b44', 0.9); }
  }
  for (let k = 0; k < 20; k++) { // tracejado da pista
    const z = ((k * 9 + SPD * t) % 180) + 1.5;
    preencher(g, [pj(-0.08, 0, z), pj(0.08, 0, z), pj(0.08, 0, z + 3), pj(-0.08, 0, z + 3)], misturaCor('#fff1d6', HAZE, lim(z / 120)), 0.7);
  }
}

// ---------- atuação (em dois: recebe emDois(t)) ----------
function poseEla(tt) {
  const w0 = CUE.wave, w1 = CUE.waveEnd;
  const waveEnv = faixa(tt, w0 + 0.2, w0 + 0.35) * (1 - faixa(tt, w1 - 0.2, w1));
  const rindo = tt > w0 + 0.12 && tt < w1 - 0.05, apaixonada = tt > CUE.smile + 0.2;
  return {
    yaw: chave(tt, [[CUE.cut1, -0.15], [w0 - 0.05, -0.18], [w0 + 0.25, -0.38, acel.sai3], [w1, -0.3], [CUE.look, -0.26], [CUE.look + 0.25, 0.52, acel.sai3], [8, 0.58]]),
    roll: chave(tt, [[CUE.cut1, 0.04], [w0 + 0.2, -0.11, acel.sai3], [w1, -0.06], [CUE.reach + 0.45, 0.14], [8, 0.16]]),
    eye: rindo || apaixonada ? 1 : blinkAt(tt, [3.3, 4.7]), happy: rindo || apaixonada ? 1 : 0,
    mouth: rindo ? 'o' : 's', brow: rindo ? 0.6 : 0.2,
    look: tt > CUE.look + 0.1 ? 0.55 : -0.2, blush: apaixonada ? 1 : 0.55,
    dx: chave(tt, [[CUE.reach, 0], [CUE.touch, 42, acel.sai3], [8, 46]]), breath: 1.2 * Math.sin(tt * 2.6),
    a1: chave(tt, [[CUE.cut1, 1.85], [w0 - 0.1, 1.95], [w0 + 0.22, 4.25, acel.sai3], [w1 - 0.1, 4.2], [w1 + 0.3, 1.85]]),
    a2: chave(tt, [[CUE.cut1, 1.1], [w0 - 0.1, 1.3], [w0 + 0.26, 4.66, acel.sai3], [w1 - 0.1, 4.6], [w1 + 0.32, 1.1]]),
    wave: Math.sin((tt - w0 - 0.2) * TAU * 2.4) * 0.32 * waveEnv,
    reach: chave(tt, [[CUE.reach, 0], [CUE.reach + 0.1, -0.06, acel.sai2], [CUE.touch, 1, acel.sai3], [CUE.touch + 0.14, 0.96], [8, 1]]),
  };
}
function poseEle(tt) {
  const sorri = tt > CUE.smile;
  return {
    yaw: chave(tt, [[CUE.cut1, 0.06], [CUE.turn - 0.05, 0.12], [CUE.turn + 0.22, -0.72, acel.sai3], [CUE.turn + 0.42, -0.64], [8, -0.62]]),
    roll: chave(tt, [[CUE.cut1, 0], [CUE.turn + 0.3, -0.07, acel.sai3], [8, -0.1]]),
    eye: sorri ? (tt > CUE.smile + 0.25 ? 0.62 : 0.8) : blinkAt(tt, [4.25, CUE.turn - 0.2]), happy: 0,
    mouth: tt > CUE.smile + 0.15 ? 'S' : sorri ? 's' : 'n', brow: sorri ? 0.5 : 0, look: tt > CUE.turn ? -0.55 : 0, blush: sorri ? 0.5 : 0,
    breath: 1.0 * Math.sin(tt * 2.2 + 1),
  };
}
const VOLANTE = { x: 1185, y: 690, rx: 126, ry: 36 };
function cenaNoCarro(g, t, S) {
  colar(g, S.fundo);
  pontePassando(g, t);
  const sacode = 2.2 * Math.sin(t * 8.3) + 1.4 * ruido(t * 2.7, 4), tt = emDois(t);
  g.save(); g.translate(0, sacode);
  encosto(g, 760, 520, 270, 320, 501); encosto(g, 1185, 512, 280, 320, 511);
  const alvo = ele(g, 1185, 392, 176, poseEle(tt), tt, VOLANTE);
  ela(g, 760, 404, 168, poseEla(tt), tt, alvo);
  frenteDoCarro(g);
  g.restore();
}
plano('no-carro', CUE.cut1, CUE.cut2, () => ({ fundo: fundoDoCarro() }), (g, t, tl, S) => {
  const k = acel.suave(faixa(t, CUE.cut1, CUE.cut2));
  g.save(); camera(g, mistura(972, 978, k), mistura(474, 466, k), mistura(1.14, 1.19, k)); cenaNoCarro(g, t, S); g.restore();
});
plano('o-toque', CUE.cut2, DUR, () => ({ fundo: fundoDoCarro() }), (g, t, tl, S) => {
  const k = acel.suave(faixa(t, CUE.cut2, DUR));
  g.save(); camera(g, mistura(992, 1000, k), mistura(458, 448, k), mistura(1.52, 1.64, k)); cenaNoCarro(g, t, S); g.restore();
});

filme({ largura: 1920, altura: 1080, duracao: DUR, abre: 0.6, fecha: 1.1, papel: 0.16, vinheta: 0.32 });
