// Motor de desenho animado da Sofia Estrategista (Criadores do Futuro).
// Desenha em Canvas 2D um quadro por vez, só a partir do tempo t: o mesmo t sempre dá o mesmo quadro.
// Tudo o que é "à mão" (tremor do traço, pinceladas, nuvens) sai de sementes fixas, então nada ferve entre quadros.
// Uso: o projeto carrega este arquivo antes do animation.js, que pega as peças com `const { ... } = Motor;`.
(() => {
  'use strict';
  const TAU = Math.PI * 2;

  // ---------------------------------------------------------------- números e tempo
  const lim = (v, a = 0, b = 1) => (v < a ? a : v > b ? b : v);
  const mistura = (a, b, k) => a + (b - a) * k;
  const faixa = (t, a, b) => lim((t - a) / (b - a));
  const suaviza = k => k * k * (3 - 2 * k);
  // curvas de aceleração: "sai" freia no fim, "entra" acelera no começo, "volta" passa do ponto e volta
  const acel = {
    linear: k => k,
    entra2: k => k * k, entra3: k => k * k * k,
    sai2: k => 1 - (1 - k) * (1 - k), sai3: k => 1 - Math.pow(1 - k, 3),
    suave: k => (k < 0.5 ? 2 * k * k : 1 - 2 * (1 - k) * (1 - k)),
    suave3: k => (k < 0.5 ? 4 * k * k * k : 1 - 4 * Math.pow(1 - k, 3)),
    volta: k => { const c = 1.7; const m = k - 1; return 1 + (c + 1) * m * m * m + c * m * m; },
  };
  // chaves de animação: [[tempo, valor, aceleração da chegada?], ...]
  function chave(t, chaves, padrao = acel.suave) {
    if (t <= chaves[0][0]) return chaves[0][1];
    for (let i = 1; i < chaves.length; i++) {
      const [t1, v1, f] = chaves[i];
      if (t <= t1) { const [t0, v0] = chaves[i - 1]; return mistura(v0, v1, (f || padrao)(faixa(t, t0, t1))); }
    }
    return chaves[chaves.length - 1][1];
  }
  // atuação "em dois": a pose muda 12 vezes por segundo, enquanto a câmera anda nos 24 (ou 30)
  const emDois = (t, poses = 12) => Math.floor(t * poses + 1e-6) / poses;
  // piscar: devolve 1 (aberto) .. 0 (fechado) em volta de cada instante da lista
  function piscar(t, instantes, dur = 0.16) {
    for (const p of instantes) { const k = (t - p) / dur; if (k >= 0 && k < 1) return Math.abs(k * 2 - 1); }
    return 1;
  }

  // ---------------------------------------------------------------- acaso com semente
  function hashInt(i, s = 0) {
    let h = Math.imul((i | 0) ^ 0x2c1b3c6d, 0x297a2d39) ^ Math.imul((s | 0) + 0x632be5ab, 0x85ebca6b);
    h ^= h >>> 15; h = Math.imul(h, 0x2c1b3c6d); h ^= h >>> 12; h = Math.imul(h, 0x297a2d39); h ^= h >>> 15;
    return (h >>> 0) / 4294967296;
  }
  // gerador sequencial (xorshift) para preencher uma placa: sorteio(7)() -> 0..1
  function sorteio(semente) {
    let s = (Math.floor(hashInt(semente, 91) * 4294967295) >>> 0) || 0x9e3779b9;
    return () => { s ^= s << 13; s >>>= 0; s ^= s >>> 17; s ^= s << 5; s >>>= 0; return s / 4294967296; };
  }
  // ruído suave em -1..1 (uma e duas dimensões)
  function ruido(x, s = 0) { const i = Math.floor(x), f = suaviza(x - i); return mistura(hashInt(i, s), hashInt(i + 1, s), f) * 2 - 1; }
  function ruido2(x, y, s = 0) {
    const i = Math.floor(x), j = Math.floor(y), fx = suaviza(x - i), fy = suaviza(y - j);
    const a = hashInt(i + j * 7919, s), b = hashInt(i + 1 + j * 7919, s), c = hashInt(i + (j + 1) * 7919, s), d = hashInt(i + 1 + (j + 1) * 7919, s);
    return mistura(mistura(a, b, fx), mistura(c, d, fx), fy) * 2 - 1;
  }
  function camadas(x, y, s = 0, oitavas = 4) { let v = 0, amp = 0.5, f = 1; for (let o = 0; o < oitavas; o++) { v += amp * ruido2(x * f, y * f, s + o * 13); amp *= 0.5; f *= 2.03; } return v; }

  // ---------------------------------------------------------------- cor
  const _cores = new Map();
  function cor(c) {
    if (Array.isArray(c)) return c;
    let v = _cores.get(c); if (v) return v;
    const h = c.replace('#', ''), n = h.length === 3 ? h.split('').map(x => x + x).join('') : h;
    v = [parseInt(n.slice(0, 2), 16), parseInt(n.slice(2, 4), 16), parseInt(n.slice(4, 6), 16)];
    _cores.set(c, v); return v;
  }
  const rgba = (c, a = 1) => { const [r, g, b] = cor(c); return `rgba(${r | 0},${g | 0},${b | 0},${a})`; };
  const misturaCor = (a, b, k) => { const x = cor(a), y = cor(b); return [mistura(x[0], y[0], k), mistura(x[1], y[1], k), mistura(x[2], y[2], k)]; };
  // variação de pincel: puxa a cor um pouco para cima ou para baixo, com o acaso dado
  const variar = (c, r, quanto) => { const [a, b, d] = cor(c), k = (r() - 0.5) * quanto; return [a + k + (r() - 0.5) * quanto * 0.4, b + k + (r() - 0.5) * quanto * 0.4, d + k + (r() - 0.5) * quanto * 0.4]; };
  // cor numa escala vertical: [[y, cor], ...]
  function escala(paradas, y) {
    if (y <= paradas[0][0]) return cor(paradas[0][1]);
    for (let i = 1; i < paradas.length; i++) if (y <= paradas[i][0]) return misturaCor(paradas[i - 1][1], paradas[i][1], faixa(y, paradas[i - 1][0], paradas[i][0]));
    return cor(paradas[paradas.length - 1][1]);
  }
  // paleta inteira empurrada para uma cor (o "grade" de um plano)
  function tingir(paleta, alvo, k) { const o = {}; for (const n in paleta) o[n] = misturaCor(paleta[n], alvo, k); return o; }

  // ---------------------------------------------------------------- geometria
  const polar = (p, ang, d) => [p[0] + Math.cos(ang) * d, p[1] + Math.sin(ang) * d];
  const deslocar = (pts, dx, dy) => pts.map(p => [p[0] + dx, p[1] + dy]);
  function areaSinal(pts) { let a = 0; for (let i = 0, n = pts.length; i < n; i++) { const p = pts[i], q = pts[(i + 1) % n]; a += p[0] * q[1] - q[0] * p[1]; } return a / 2; }
  // matriz afim [a,b,c,d,e,f] (mesma ordem do setTransform)
  const Mat = {
    de: (x, y, ang = 0, sx = 1, sy = sx) => { const c = Math.cos(ang), s = Math.sin(ang); return [c * sx, s * sx, -s * sy, c * sy, x, y]; },
    vezes: (A, B) => [A[0] * B[0] + A[2] * B[1], A[1] * B[0] + A[3] * B[1], A[0] * B[2] + A[2] * B[3], A[1] * B[2] + A[3] * B[3], A[0] * B[4] + A[2] * B[5] + A[4], A[1] * B[4] + A[3] * B[5] + A[5]],
    aplica: (m, pts) => pts.map(([x, y]) => [m[0] * x + m[2] * y + m[4], m[1] * x + m[3] * y + m[5]]),
  };
  // curva suave que passa pelos pontos (Catmull-Rom uniforme)
  function curva(pts, fechada = false, passos = 6) {
    const n = pts.length; if (n < 3) return pts.slice();
    const P = i => (fechada ? pts[(i + n) % n] : pts[lim(i, 0, n - 1)]), out = [];
    const ult = fechada ? n : n - 1;
    for (let i = 0; i < ult; i++) {
      const p0 = P(i - 1), p1 = P(i), p2 = P(i + 1), p3 = P(i + 2);
      for (let k = 0; k < passos; k++) {
        const t = k / passos, t2 = t * t, t3 = t2 * t;
        out.push([0, 1].map(e => 0.5 * (2 * p1[e] + (p2[e] - p0[e]) * t + (2 * p0[e] - 5 * p1[e] + 4 * p2[e] - p3[e]) * t2 + (3 * p1[e] - p0[e] - 3 * p2[e] + p3[e]) * t3)));
      }
    }
    if (!fechada) out.push(pts[n - 1].slice());
    return out;
  }
  // reamostra uma linha com passo fixo (para traços que precisam de muitos pontos)
  function amostrar(pts, passo = 8) {
    const out = [pts[0].slice()];
    for (let i = 1; i < pts.length; i++) {
      const a = pts[i - 1], b = pts[i], d = Math.hypot(b[0] - a[0], b[1] - a[1]), k = Math.max(1, Math.ceil(d / passo));
      for (let j = 1; j <= k; j++) out.push([mistura(a[0], b[0], j / k), mistura(a[1], b[1], j / k)]);
    }
    return out;
  }
  function elipse(cx, cy, rx, ry, n = 36, a0 = 0, a1 = TAU) { const o = []; const fech = Math.abs(a1 - a0 - TAU) < 1e-6; const m = fech ? n : n + 1; for (let i = 0; i < m; i++) { const a = a0 + (a1 - a0) * i / n; o.push([cx + Math.cos(a) * rx, cy + Math.sin(a) * ry]); } return o; }
  // tubo entre duas juntas (braço, perna, dedo): larguras l0 e l1, pontas redondas
  function tubo(a, b, l0, l1, n = 8) {
    const dx = b[0] - a[0], dy = b[1] - a[1], L = Math.hypot(dx, dy) || 1e-6, ang = Math.atan2(dy, dx), out = [];
    const r0 = l0 / 2, r1 = l1 / 2;
    for (let i = 0; i <= n; i++) { const a2 = ang - Math.PI / 2 + Math.PI * i / n; out.push([b[0] + Math.cos(a2) * r1, b[1] + Math.sin(a2) * r1]); }
    for (let i = 0; i <= n; i++) { const a2 = ang + Math.PI / 2 + Math.PI * i / n; out.push([a[0] + Math.cos(a2) * r0, a[1] + Math.sin(a2) * r0]); }
    if (L < 1e-3) return elipse(a[0], a[1], r0, r0, 2 * n);
    return out;
  }
  // fita ao longo de uma linha central (mecha de cabelo, ponta de lenço, friso):
  // afina do zero nos primeiros `entra` e nos últimos `sai` do comprimento; `perfil(s)` substitui a afinação
  function fita(linha, largura, entra = 0.2, sai = 0.5, perfil) {
    const n = linha.length, esq = [], dir = [];
    for (let i = 0; i < n; i++) {
      const s = i / (n - 1), p = linha[Math.max(0, i - 1)], q = linha[Math.min(n - 1, i + 1)];
      let nx = p[1] - q[1], ny = q[0] - p[0]; const l = Math.hypot(nx, ny) || 1; nx /= l; ny /= l;
      const k = perfil ? perfil(s) : Math.sin(Math.PI / 2 * Math.min(entra > 0 ? s / entra : 1, sai > 0 ? (1 - s) / sai : 1, 1));
      const w = Math.max(0.35, k * largura / 2);
      esq.push([linha[i][0] + nx * w, linha[i][1] + ny * w]); dir.push([linha[i][0] - nx * w, linha[i][1] - ny * w]);
    }
    return esq.concat(dir.reverse());
  }
  // dois ossos: as duas posições possíveis do cotovelo (ou joelho) para a mão alcançar o alvo
  function cotovelos(ombro, alvo, L1, L2) {
    const dx = alvo[0] - ombro[0], dy = alvo[1] - ombro[1];
    const d = lim(Math.hypot(dx, dy), Math.abs(L1 - L2) + 0.5, L1 + L2 - 0.5), base = Math.atan2(dy, dx);
    const abre = Math.acos(lim((L1 * L1 + d * d - L2 * L2) / (2 * L1 * d), -1, 1));
    return [polar(ombro, base + abre, L1), polar(ombro, base - abre, L1)];
  }
  function caminho(g, pts, fechado = true) { g.beginPath(); g.moveTo(pts[0][0], pts[0][1]); for (let i = 1; i < pts.length; i++) g.lineTo(pts[i][0], pts[i][1]); if (fechado) g.closePath(); }
  function preencher(g, pts, c, a = 1) { caminho(g, pts); g.fillStyle = typeof c === 'string' && c.startsWith('rgba') ? c : rgba(c, a); g.fill(); }

  // ---------------------------------------------------------------- traço
  // pincelada aberta: o peso nasce fino, enche no meio e morre fino; a mão treme um pouco, sempre igual (semente).
  // o: { cor, alfa, entra, sai, fino, tremor, onda (px de comprimento por ondulação), semente, perfil(s) }
  function pincelada(g, pts, peso, o = {}) {
    if (pts.length < 2 || peso <= 0) return;
    const L = pts.length < 6 ? amostrar(pts, 5) : pts, n = L.length;
    const acum = [0]; for (let i = 1; i < n; i++) acum.push(acum[i - 1] + Math.hypot(L[i][0] - L[i - 1][0], L[i][1] - L[i - 1][1]));
    const tot = acum[n - 1] || 1, entra = o.entra ?? 0.3, sai = o.sai ?? 0.3, fino = o.fino ?? 0.12, tremor = o.tremor ?? 0.2, onda = o.onda ?? 55, sem = o.semente ?? 1;
    const A = [], Bv = [];
    for (let i = 0; i < n; i++) {
      const s = acum[i] / tot;
      const rampa = suaviza(Math.min(entra > 0 ? s / entra : 1, sai > 0 ? (1 - s) / sai : 1, 1));
      let w = peso / 2 * (fino + (1 - fino) * rampa) * (1 + tremor * ruido(acum[i] / onda, sem));
      if (o.perfil) w *= o.perfil(s);
      const p = L[Math.max(0, i - 1)], q = L[Math.min(n - 1, i + 1)];
      let nx = p[1] - q[1], ny = q[0] - p[0]; const l = Math.hypot(nx, ny) || 1; nx /= l; ny /= l;
      A.push([L[i][0] + nx * w, L[i][1] + ny * w]); Bv.push([L[i][0] - nx * w, L[i][1] - ny * w]);
    }
    caminho(g, A.concat(Bv.reverse())); g.fillStyle = rgba(o.cor || TINTA, o.alfa ?? 1); g.fill();
  }
  // linha interna fina (costura, dobra, vinco)
  const vinco = (g, pts, peso, c, semente = 5, alfa = 1) => pincelada(g, pts, peso, { cor: c, semente, entra: 0.25, sai: 0.25, fino: 0.06, alfa });

  // contorno fechado de uma forma: mais grosso do lado contrário à luz (como tinta de nanquim num cel).
  // luz = direção que aponta PARA a luz (unitária). o: { cor, alfa, peso, contraste, tremor, semente }
  function contorno(g, pts, peso, luz, o = {}) {
    const n = pts.length; if (n < 3 || peso <= 0) return;
    const giro = areaSinal(pts) > 0 ? 1 : -1, contraste = o.contraste ?? 0.6, tremor = o.tremor ?? 0.22, sem = o.semente ?? 3;
    const fora = [], dentro = []; let acum = 0;
    for (let i = 0; i < n; i++) {
      const p = pts[(i - 1 + n) % n], q = pts[(i + 1) % n];
      if (i) acum += Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]);
      let nx = (q[1] - p[1]) * giro, ny = (p[0] - q[0]) * giro; const l = Math.hypot(nx, ny) || 1; nx /= l; ny /= l; // normal para fora
      const deCostas = (1 - (nx * luz[0] + ny * luz[1])) / 2; // 0 de frente para a luz, 1 de costas
      const w = peso * (1 - contraste * 0.5 + contraste * deCostas) * (1 + tremor * ruido(acum / 48, sem));
      fora.push([pts[i][0] + nx * w * 0.3, pts[i][1] + ny * w * 0.3]); dentro.push([pts[i][0] - nx * w * 0.7, pts[i][1] - ny * w * 0.7]);
    }
    g.beginPath(); caminhoSub(g, fora); caminhoSub(g, dentro.reverse());
    g.fillStyle = rgba(o.cor || TINTA, o.alfa ?? 1); g.fill('evenodd');
  }
  function caminhoSub(g, pts) { g.moveTo(pts[0][0], pts[0][1]); for (let i = 1; i < pts.length; i++) g.lineTo(pts[i][0], pts[i][1]); g.closePath(); }

  // ---------------------------------------------------------------- cel (forma pintada à mão)
  // Uma forma chapada com a sombra própria do lado oposto à luz, uma borda de luz do lado da luz,
  // manchas desenhadas (sombra de cabelo, reflexo) e o contorno.
  // o: { cor, sombra, d (largura da sombra), brilho, b (largura do brilho), brilhoAlfa, luz [x,y],
  //      manchas: [{ pts, cor, alfa }], depois(g) (desenho extra recortado pela forma), linha, peso, semente, contraste }
  function cel(g, pts, o) {
    const luz = o.luz || LUZ;
    caminho(g, pts); g.fillStyle = rgba(o.cor); g.fill();
    const temSombra = o.sombra && o.d, temBrilho = o.brilho && o.b;
    if (temSombra || temBrilho || o.manchas || o.depois) {
      g.save(); caminho(g, pts); g.clip();
      // a parte da forma que a cópia deslocada para a luz não cobre fica do lado escuro
      if (temSombra) { g.beginPath(); caminhoSub(g, pts); caminhoSub(g, deslocar(pts, luz[0] * o.d, luz[1] * o.d)); g.fillStyle = rgba(o.sombra, o.sombraAlfa ?? 1); g.fill('evenodd'); }
      if (o.manchas) for (const m of o.manchas) { caminho(g, m.pts); g.fillStyle = rgba(m.cor, m.alfa ?? 1); g.fill(); }
      if (temBrilho) { g.beginPath(); caminhoSub(g, pts); caminhoSub(g, deslocar(pts, -luz[0] * o.b, -luz[1] * o.b)); g.fillStyle = rgba(o.brilho, o.brilhoAlfa ?? 1); g.fill('evenodd'); }
      if (o.depois) o.depois(g);
      g.restore();
    }
    if (o.peso !== 0) contorno(g, pts, o.peso ?? 2.5, luz, { cor: o.linha, semente: o.semente, contraste: o.contraste, alfa: o.linhaAlfa });
  }

  // ---------------------------------------------------------------- pintura (fundos)
  function tela(w, h) { const c = document.createElement('canvas'); c.width = Math.max(1, Math.ceil(w)); c.height = Math.max(1, Math.ceil(h)); return c; }
  // uma pincelada de tinta: elipse alongada, girada, com transparência
  function toque(g, x, y, comp, larg, ang, c, alfa) {
    g.save(); g.translate(x, y); g.rotate(ang); g.globalAlpha = alfa; g.fillStyle = rgba(c);
    g.beginPath(); g.ellipse(0, 0, comp / 2, larg / 2, 0, 0, TAU); g.fill(); g.restore();
  }
  // pincel de cerdas: vários toques finos lado a lado, para textura de guache
  function cerdas(g, x, y, comp, larg, ang, c, alfa, r, n = 6) {
    const nx = -Math.sin(ang), ny = Math.cos(ang);
    for (let i = 0; i < n; i++) { const o = (i / (n - 1) - 0.5) * larg; toque(g, x + nx * o + (r() - 0.5) * 3, y + ny * o + (r() - 0.5) * 3, comp * (0.7 + 0.5 * r()), larg / n * 1.6, ang + (r() - 0.5) * 0.06, variar(c, r, 10), alfa * (0.6 + 0.4 * r())); }
  }
  // céu: degradê pela escala e depois toques horizontais que quebram a faixa lisa
  function ceu(g, x0, y0, w, h, paradas, semente, o = {}) {
    const r = sorteio(semente), gr = g.createLinearGradient(0, y0, 0, y0 + h);
    for (const [y, c] of paradas) gr.addColorStop(lim((y - y0) / h), rgba(c));
    g.fillStyle = gr; g.fillRect(x0, y0, w, h);
    const n = o.toques ?? Math.round(w * h / 900);
    for (let i = 0; i < n; i++) { const x = x0 + r() * w, y = y0 + r() * h; toque(g, x, y, 40 + r() * 140, 6 + r() * 14, (r() - 0.5) * 0.05, variar(escala(paradas, y), r, 12), 0.18 + 0.2 * r()); }
  }
  // região pintada: enche um polígono com toques cuja cor vem de corEm(x, y)
  function regiao(g, pts, corEm, semente, o = {}) {
    const r = sorteio(semente); let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
    for (const [x, y] of pts) { x0 = Math.min(x0, x); y0 = Math.min(y0, y); x1 = Math.max(x1, x); y1 = Math.max(y1, y); }
    g.save(); caminho(g, pts); g.fillStyle = rgba(corEm((x0 + x1) / 2, (y0 + y1) / 2)); g.fill(); g.clip();
    const n = o.toques ?? Math.round((x1 - x0) * (y1 - y0) / 500), ang = o.ang ?? 0;
    for (let i = 0; i < n; i++) { const x = x0 + r() * (x1 - x0), y = y0 + r() * (y1 - y0); toque(g, x, y, (o.comp ?? 50) * (0.5 + r()), (o.larg ?? 12) * (0.5 + r()), ang + (r() - 0.5) * (o.giro ?? 0.2), variar(corEm(x, y), r, o.variacao ?? 14), (o.alfa ?? 0.35) * (0.6 + 0.6 * r())); }
    g.restore();
  }
  // nuvem de tempo bom: montes arredondados, topo aceso pela luz, base reta e mais escura
  // pal: { corpo, luz, sombra, base }
  function nuvem(g, cx, cy, larg, alt, pal, semente, o = {}) {
    const r = sorteio(semente), luz = o.luz || LUZ, montes = [], q = 6 + Math.floor(r() * 5); // montes: [x, y, raio]
    for (let i = 0; i < q; i++) { const u = (i + 0.5) / q * 2 - 1, rr = alt * (0.35 + 0.35 * r()) * (1 - 0.45 * u * u); montes.push([cx + u * larg * 0.5, cy - rr * (0.6 + 0.5 * r()) + alt * 0.1, rr]); }
    montes.push([cx + (r() - 0.5) * larg * 0.2, cy - alt * 0.75, alt * 0.45]);
    const forma = [];
    g.save();
    for (const [x, y, rr] of montes) { g.beginPath(); g.arc(x, y, rr, 0, TAU); g.fillStyle = rgba(pal.sombra); g.fill(); }
    g.fillStyle = rgba(pal.base); g.fillRect(cx - larg * 0.55, cy - alt * 0.05, larg * 1.1, alt * 0.12);
    for (const [x, y, rr] of montes) { g.beginPath(); g.arc(x + luz[0] * rr * 0.18, y + luz[1] * rr * 0.18, rr * 0.86, 0, TAU); g.fillStyle = rgba(pal.corpo); g.fill(); }
    for (const [x, y, rr] of montes) { g.beginPath(); g.arc(x + luz[0] * rr * 0.36, y + luz[1] * rr * 0.36, rr * 0.6, 0, TAU); g.fillStyle = rgba(pal.luz, 0.85); g.fill(); }
    // textura de pincel por cima
    for (const [x, y, rr] of montes) for (let j = 0; j < 26; j++) { const a = r() * TAU, d = Math.sqrt(r()) * rr * 0.9; const px = x + Math.cos(a) * d, py = y + Math.sin(a) * d; const lado = ((px - x) * luz[0] + (py - y) * luz[1]) / rr; toque(g, px, py, 18 + r() * 40, 8 + r() * 12, a + Math.PI / 2, variar(lado > 0.2 ? pal.luz : lado < -0.3 ? pal.sombra : pal.corpo, r, 10), 0.35); }
    g.restore();
    void forma;
  }
  // faixa de nuvem alta e fina (estrato), acesa por baixo no pôr do sol
  function estrato(g, cx, cy, comp, esp, c, cLuz, semente) {
    const r = sorteio(semente);
    for (let i = 0; i < 46; i++) { const u = r() * 2 - 1, x = cx + u * comp / 2, w = esp * (1 - u * u * 0.8); toque(g, x, cy + (r() - 0.5) * w * 0.6, 60 + r() * 120, w * (0.5 + 0.5 * r()), (r() - 0.5) * 0.03, variar(c, r, 10), 0.35 + 0.3 * r()); }
    for (let i = 0; i < 26; i++) { const u = r() * 2 - 1, x = cx + u * comp / 2 * 0.9, w = esp * (1 - u * u); toque(g, x, cy + w * 0.3, 40 + r() * 90, Math.max(2, w * 0.3), (r() - 0.5) * 0.03, variar(cLuz, r, 8), 0.4 + 0.3 * r()); }
  }
  // névoa: faixa horizontal de toques claros e transparentes
  function nevoa(g, x0, x1, y, alt, c, alfa, semente) {
    const r = sorteio(semente);
    for (let i = 0; i < 70; i++) toque(g, mistura(x0, x1, r()), y + (r() - 0.5) * alt, 90 + r() * 200, alt * (0.3 + 0.4 * r()), (r() - 0.5) * 0.02, variar(c, r, 8), alfa * (0.4 + 0.6 * r()));
  }
  // papel: grão fixo (nunca muda entre quadros) gerado uma vez
  let _papel = null;
  function papel() {
    if (_papel) return _papel;
    const T = 256, c = tela(T, T), g = c.getContext('2d'), img = g.createImageData(T, T);
    for (let y = 0; y < T; y++) for (let x = 0; x < T; x++) {
      const v = 128 + 38 * camadas(x / 9, y / 9, 41, 3) + 16 * (hashInt(x + y * T, 77) - 0.5) + 10 * ruido2(x / 2.2, y / 40, 5);
      const i = (y * T + x) * 4; img.data[i] = img.data[i + 1] = img.data[i + 2] = lim(v, 0, 255); img.data[i + 3] = 255;
    }
    g.putImageData(img, 0, 0); _papel = c; return c;
  }

  // ---------------------------------------------------------------- planos, câmera e acabamento
  // placa: fundo caro desenhado uma vez numa tela própria (na escala S) e só colado nos quadros
  function placa(x0, y0, w, h, S, desenhar) {
    const c = tela(w * S, h * S), g = c.getContext('2d'); g.scale(S, S); g.translate(-x0, -y0); desenhar(g);
    return { c, x0, y0, w, h };
  }
  const colar = (g, pl) => g.drawImage(pl.c, pl.x0, pl.y0, pl.w, pl.h);
  // câmera: centro do quadro em (cx, cy) do mundo, com zoom
  let _W = 1920, _H = 1080;
  function camera(g, cx, cy, zoom = 1) { g.translate(_W / 2, _H / 2); g.scale(zoom, zoom); g.translate(-cx, -cy); }

  const _planos = [];
  // plano(nome, de, ate, preparar() -> estado, desenhar(g, t, tLocal, estado), { entrada: { tipo: 'fusao'|'preto', dur } })
  function plano(nome, de, ate, preparar, desenhar, o = {}) { _planos.push({ nome, de, ate, preparar, desenhar, entrada: o.entrada, pronto: false, estado: null }); }
  function _desenhaPlano(g, p, t) {
    if (!p.pronto) { p.estado = p.preparar ? p.preparar() : {}; p.pronto = true; }
    g.save(); p.desenhar(g, t, t - p.de, p.estado); g.restore();
  }
  let _rascunho = null;
  // filme({ largura, altura, duracao, abre, fecha, papel, vinheta, sobre(g, t) }): liga o window.drawMotion
  function filme(cfg) {
    _W = cfg.largura; _H = cfg.altura;
    const abre = cfg.abre ?? 0.6, fecha = cfg.fecha ?? 1.0, grao = cfg.papel ?? 0.15, vin = cfg.vinheta ?? 0.3;
    window.drawMotion = (ctx, t, w, h) => {
      const sx = w / _W, sy = h / _H;
      ctx.setTransform(sx, 0, 0, sy, 0, 0); ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over';
      ctx.fillStyle = '#000'; ctx.fillRect(0, 0, _W, _H);
      let i = _planos.findIndex(p => t >= p.de && t < p.ate); if (i < 0) i = _planos.length - 1;
      const p = _planos[i]; if (!p) return;
      _desenhaPlano(ctx, p, t);
      const ant = _planos[i - 1], en = p.entrada;
      if (en && ant && t < p.de + en.dur) {
        const k = acel.suave(faixa(t, p.de, p.de + en.dur));
        if (en.tipo === 'preto') { if (k < 0.5) _desenhaPlano(ctx, ant, t); ctx.fillStyle = `rgba(0,0,0,${1 - Math.abs(k * 2 - 1)})`; ctx.fillRect(0, 0, _W, _H); }
        else {
          if (!_rascunho) _rascunho = tela(w, h);
          const rg = _rascunho.getContext('2d'); rg.setTransform(1, 0, 0, 1, 0, 0); rg.clearRect(0, 0, w, h); rg.setTransform(sx, 0, 0, sy, 0, 0);
          _desenhaPlano(rg, ant, t);
          ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1 - k; ctx.drawImage(_rascunho, 0, 0); ctx.globalAlpha = 1; ctx.setTransform(sx, 0, 0, sy, 0, 0);
        }
      }
      if (cfg.sobre) { ctx.save(); cfg.sobre(ctx, t); ctx.restore(); }
      // acabamento: grão do papel (parado), queda de luz nas bordas, entrada e saída do preto
      if (grao > 0) { ctx.save(); ctx.globalCompositeOperation = 'overlay'; ctx.globalAlpha = grao; ctx.fillStyle = ctx.createPattern(papel(), 'repeat'); ctx.fillRect(0, 0, _W, _H); ctx.restore(); }
      if (vin > 0) { const R = Math.max(_W, _H), v = ctx.createRadialGradient(_W / 2, _H / 2, R * 0.3, _W / 2, _H / 2, R * 0.75); v.addColorStop(0, 'rgba(8,8,16,0)'); v.addColorStop(1, `rgba(8,8,16,${vin})`); ctx.fillStyle = v; ctx.fillRect(0, 0, _W, _H); }
      const vis = Math.min(faixa(t, 0, abre), 1 - faixa(t, cfg.duracao - fecha, cfg.duracao - 0.05));
      if (vis < 1) { ctx.fillStyle = `rgba(0,0,0,${1 - vis})`; ctx.fillRect(0, 0, _W, _H); }
    };
    // aviso quando os planos não cobrem o filme inteiro
    const fim = _planos.length ? _planos[_planos.length - 1].ate : 0;
    if (Math.abs(fim - cfg.duracao) > 1e-3) console.warn(`Os planos terminam em ${fim} s e o filme dura ${cfg.duracao} s.`);
  }

  // ---------------------------------------------------------------- constantes de estilo (o projeto pode trocar)
  let TINTA = '#2b1d24';           // tinta do contorno: marrom quase preto, nunca preto puro
  let LUZ = [-0.55, -0.83];        // direção PARA a luz: uma luz só no filme inteiro
  function estilo({ tinta, luz } = {}) { if (tinta) TINTA = tinta; if (luz) { const l = Math.hypot(luz[0], luz[1]) || 1; LUZ = [luz[0] / l, luz[1] / l]; } }

  window.Motor = {
    TAU, lim, mistura, faixa, suaviza, acel, chave, emDois, piscar,
    hashInt, sorteio, ruido, ruido2, camadas,
    cor, rgba, misturaCor, variar, escala, tingir,
    polar, deslocar, areaSinal, Mat, curva, amostrar, elipse, tubo, fita, cotovelos, caminho, preencher,
    pincelada, vinco, contorno, cel,
    tela, toque, cerdas, ceu, regiao, nuvem, estrato, nevoa, papel,
    placa, colar, camera, plano, filme, estilo,
    get tinta() { return TINTA; }, get luz() { return LUZ; },
  };
})();
