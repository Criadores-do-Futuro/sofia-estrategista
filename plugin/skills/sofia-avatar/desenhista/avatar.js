// Desenhista de avatar da Sofia Estrategista (Criadores do Futuro).
// Desenha em Canvas 2D o busto de uma pessoa a partir de uma receita (os traços e as cores da ficha), em seis
// estilos: desenho-animado, colagem, flat, traco, pixel e pop. O mesmo rosto sai igual em todos, só muda o jeito.
// Nada aqui é sorteado na hora: o que parece feito à mão sai de sementes fixas, então a mesma receita e os mesmos
// parâmetros sempre dão o mesmo quadro (dá para animar: boca, piscar, olhar e giro da cabeça).
//
// Uso numa página:   Avatar.cena(g, receita, 'flat', { largura, altura, x, y, tamanho })   // com o fundo do estilo
// Uso numa animação: Avatar.desenhar(g, receita, 'desenho-animado', { x, y, tamanho, boca: 0.4, piscar: 1 })
// A caixa do avatar é um quadrado (x, y, tamanho): a cabeça fica no alto e o tronco encosta na borda de baixo.
(() => {
  'use strict';
  const TAU = Math.PI * 2;
  const lim = (v, a = 0, b = 1) => (v < a ? a : v > b ? b : v);
  const mix = (a, b, k) => a + (b - a) * k;
  const num = (v, padrao, a, b) => (typeof v === 'number' && Number.isFinite(v) ? lim(v, a, b) : padrao);

  // ---------------------------------------------------------------- acaso com semente
  function hash(i, s = 0) {
    let h = Math.imul((i | 0) ^ 0x2c1b3c6d, 0x297a2d39) ^ Math.imul((s | 0) + 0x632be5ab, 0x85ebca6b);
    h ^= h >>> 15; h = Math.imul(h, 0x2c1b3c6d); h ^= h >>> 12; h = Math.imul(h, 0x297a2d39); h ^= h >>> 15;
    return (h >>> 0) / 4294967296;
  }
  function sorteio(semente) {
    let s = (Math.floor(hash(semente, 91) * 4294967295) >>> 0) || 0x9e3779b9;
    return () => { s ^= s << 13; s >>>= 0; s ^= s >>> 17; s ^= s << 5; s >>>= 0; return s / 4294967296; };
  }
  const suave = k => k * k * (3 - 2 * k);
  function ruido(x, s = 0) { const i = Math.floor(x), f = suave(x - i); return mix(hash(i, s), hash(i + 1, s), f) * 2 - 1; }

  // ---------------------------------------------------------------- cor
  function rgb(c) {
    if (Array.isArray(c)) return c;
    let h = String(c || '#888888').trim().replace('#', '');
    if (h.length === 3) h = h.split('').map(x => x + x).join('');
    if (!/^[0-9a-fA-F]{6}$/.test(h)) h = '888888';
    return [parseInt(h.slice(0, 2), 16), parseInt(h.slice(2, 4), 16), parseInt(h.slice(4, 6), 16)];
  }
  const hex = c => '#' + rgb(c).map(v => Math.round(lim(v, 0, 255)).toString(16).padStart(2, '0')).join('');
  const rgba = (c, a) => { const [r, g, b] = rgb(c); return `rgba(${r | 0},${g | 0},${b | 0},${a})`; };
  const misturar = (a, b, k) => { const x = rgb(a), y = rgb(b); return hex([0, 1, 2].map(i => mix(x[i], y[i], k))); };
  function paraHsl(c) {
    const [r, g, b] = rgb(c).map(v => v / 255), M = Math.max(r, g, b), m = Math.min(r, g, b), l = (M + m) / 2;
    if (M === m) return [0, 0, l];
    const d = M - m, s = l > 0.5 ? d / (2 - M - m) : d / (M + m);
    const h = M === r ? (g - b) / d + (g < b ? 6 : 0) : M === g ? (b - r) / d + 2 : (r - g) / d + 4;
    return [h / 6, s, l];
  }
  function deHsl([h, s, l]) {
    h = ((h % 1) + 1) % 1; s = lim(s); l = lim(l);
    if (s === 0) return hex([l * 255, l * 255, l * 255]);
    const q = l < 0.5 ? l * (1 + s) : l + s - l * s, p = 2 * l - q;
    const f = t => { t = ((t % 1) + 1) % 1; return t < 1 / 6 ? p + (q - p) * 6 * t : t < 1 / 2 ? q : t < 2 / 3 ? p + (q - p) * (2 / 3 - t) * 6 : p; };
    return hex([f(h + 1 / 3) * 255, f(h) * 255, f(h - 1 / 3) * 255]);
  }
  const ajustar = (c, { h = 0, s = 1, l = 0, lx = 1 } = {}) => { const [H, S, L] = paraHsl(c); return deHsl([H + h, S * s, L * lx + l]); };
  const luminancia = c => { const [r, g, b] = rgb(c); return (0.299 * r + 0.587 * g + 0.114 * b) / 255; };
  const sombraDe = (c, k = 0.3, giro = -0.012) => ajustar(c, { lx: 1 - k, s: 1.12, h: giro });
  const luzDe = (c, k = 0.25) => misturar(c, '#fff4e2', k);

  // ---------------------------------------------------------------- caminhos
  // Curva suave pelos pontos (quadráticas pelos pontos médios), fechada ou aberta.
  function caminho(pts, fechado = true, p = new Path2D()) {
    const n = pts.length; if (n < 2) return p;
    if (!fechado) {
      p.moveTo(pts[0][0], pts[0][1]);
      for (let i = 1; i < n - 1; i++) { const a = pts[i], b = pts[i + 1]; p.quadraticCurveTo(a[0], a[1], (a[0] + b[0]) / 2, (a[1] + b[1]) / 2); }
      p.lineTo(pts[n - 1][0], pts[n - 1][1]); return p;
    }
    const m = (a, b) => [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2];
    const ini = m(pts[n - 1], pts[0]); p.moveTo(ini[0], ini[1]);
    for (let i = 0; i < n; i++) { const a = pts[i], b = m(pts[i], pts[(i + 1) % n]); p.quadraticCurveTo(a[0], a[1], b[0], b[1]); }
    p.closePath(); return p;
  }
  const poligono = (pts, p = new Path2D()) => { pts.forEach((q, i) => (i ? p.lineTo(q[0], q[1]) : p.moveTo(q[0], q[1]))); p.closePath(); return p; };
  function deslocar(path, dx, dy) { const p = new Path2D(); p.addPath(path, new DOMMatrix().translateSelf(dx, dy)); return p; }
  function unir(...ps) { const p = new Path2D(); for (const q of ps) if (q) p.addPath(q); return p; }
  function elipse(cx, cy, rx, ry, giro = 0, p = new Path2D()) { p.ellipse(cx, cy, Math.max(0.01, rx), Math.max(0.01, ry), giro, 0, TAU); return p; }
  const FORA = (() => { const p = new Path2D(); p.rect(-6000, -6000, 13000, 13000); return p; })();
  // tudo menos a forma (para recortar com evenodd)
  const foraDe = path => { const p = new Path2D(FORA); p.addPath(path); return p; };
  // pontos com tremor de mão (sempre o mesmo para a mesma semente)
  const tremer = (pts, amp, semente) => (amp ? pts.map(([x, y], i) => [x + ruido(i * 0.7, semente) * amp, y + ruido(i * 0.7 + 50, semente) * amp]) : pts);
  function reamostrar(pts, passo, fechado = true) {
    const saida = []; const n = pts.length, lados = fechado ? n : n - 1;
    for (let i = 0; i < lados; i++) {
      const a = pts[i], b = pts[(i + 1) % n], d = Math.hypot(b[0] - a[0], b[1] - a[1]), k = Math.max(1, Math.round(d / passo));
      for (let j = 0; j < k; j++) saida.push([mix(a[0], b[0], j / k), mix(a[1], b[1], j / k)]);
    }
    if (!fechado) saida.push(pts[n - 1]);
    return saida;
  }
  // contorno em caracóis: cada trecho vira um calombo para fora do centro
  function cachos(pts, passo, amp, centro, semente) {
    const q = reamostrar(pts, passo, true), p = new Path2D(), n = q.length;
    p.moveTo(q[0][0], q[0][1]);
    for (let i = 0; i < n; i++) {
      const a = q[i], b = q[(i + 1) % n], mx = (a[0] + b[0]) / 2, my = (a[1] + b[1]) / 2;
      let nx = mx - centro[0], ny = my - centro[1]; const d = Math.hypot(nx, ny) || 1; nx /= d; ny /= d;
      const k = amp * (0.75 + 0.5 * hash(i, semente));
      p.quadraticCurveTo(mx + nx * k * 1.6, my + ny * k * 1.6, b[0], b[1]);
    }
    p.closePath(); return p;
  }

  // ---------------------------------------------------------------- a receita
  const PADRAO = {
    rosto: { formato: 'oval', largura: 1, queixo: 0.5 },
    pele: { tom: '#d9a27f' },
    cabelo: { estilo: 'curto', cor: '#3b2a20', volume: 1, risca: 'esquerda', comprimento: 'medio' },
    olhos: { formato: 'amendoa', cor: '#5a3a26', tamanho: 1, distancia: 1, cilios: false },
    sobrancelhas: { espessura: 1, arco: 0.5 },
    nariz: { formato: 'reto', tamanho: 1 },
    boca: { largura: 1, espessura: 1 },
    orelhas: { tamanho: 1 },
    barba: { estilo: 'nenhuma' },
    oculos: { estilo: 'nenhum', cor: '#2a2522' },
    brincos: 'nenhum',
    sardas: false,
    pinta: null,
    roupa: { estilo: 'camiseta', cor: '#2f5d8a', detalhe: '#f2efe8' },
    fundo: '#f1e4d3',
    expressao: 'sorriso',
    semente: 7,
  };
  const FORMATOS_DE_ROSTO = ['oval', 'redondo', 'quadrado', 'coracao', 'longo'];
  const CABELOS = ['careca', 'raspado', 'curto', 'franja', 'medio', 'longo', 'cacheado', 'crespo', 'coque', 'rabo', 'trancas'];
  const ROUPAS = ['camiseta', 'gola-v', 'camisa', 'blazer', 'moletom', 'regata', 'gola-alta'];
  const BARBAS = ['nenhuma', 'rala', 'curta', 'cheia', 'cavanhaque', 'bigode'];
  const OCULOS = ['nenhum', 'redondo', 'quadrado', 'gatinho'];
  const umDe = (v, lista, padrao) => (lista.includes(v) ? v : padrao);
  const cor = (v, padrao) => (typeof v === 'string' && /^#?[0-9a-fA-F]{3}([0-9a-fA-F]{3})?$/.test(v.trim()) ? hex(v) : padrao);

  function normalizar(r = {}) {
    const o = (k) => (r[k] && typeof r[k] === 'object' ? r[k] : {});
    const ro = o('rosto'), pe = o('pele'), ca = o('cabelo'), ol = o('olhos'), so = o('sobrancelhas'), na = o('nariz'),
      bo = o('boca'), orl = o('orelhas'), ba = o('barba'), oc = o('oculos'), rp = o('roupa');
    const pele = cor(pe.tom, PADRAO.pele.tom), cabelo = cor(ca.cor, PADRAO.cabelo.cor);
    const brincos = r.brincos === true ? 'ponto' : umDe(r.brincos, ['nenhum', 'ponto', 'argola'], 'nenhum');
    return {
      rosto: { formato: umDe(ro.formato, FORMATOS_DE_ROSTO, 'oval'), largura: num(ro.largura, 1, 0.85, 1.15), queixo: num(ro.queixo, 0.5, 0, 1) },
      pele: { tom: pele, sombra: cor(pe.sombra, null), bochecha: cor(pe.bochecha, null) },
      cabelo: {
        estilo: umDe(ca.estilo, CABELOS, 'curto'), cor: cabelo, volume: num(ca.volume, 1, 0.6, 1.6),
        risca: umDe(ca.risca, ['esquerda', 'direita', 'meio', 'nenhuma'], 'esquerda'), comprimento: umDe(ca.comprimento, ['curto', 'medio', 'longo'], 'medio'),
        mechas: cor(ca.mechas, null),
      },
      olhos: { formato: umDe(ol.formato, ['amendoa', 'redondo', 'puxado', 'caido'], 'amendoa'), cor: cor(ol.cor, PADRAO.olhos.cor), tamanho: num(ol.tamanho, 1, 0.8, 1.25), distancia: num(ol.distancia, 1, 0.85, 1.15), cilios: ol.cilios === true },
      sobrancelhas: { espessura: num(so.espessura, 1, 0.5, 1.8), arco: num(so.arco, 0.5, 0, 1), cor: cor(so.cor, null) },
      nariz: { formato: umDe(na.formato, ['reto', 'arredondado', 'largo', 'fino'], 'reto'), tamanho: num(na.tamanho, 1, 0.8, 1.25) },
      boca: { largura: num(bo.largura, 1, 0.8, 1.25), espessura: num(bo.espessura, 1, 0.6, 1.5), labios: cor(bo.labios, null) },
      orelhas: { tamanho: num(orl.tamanho, 1, 0.8, 1.25) },
      barba: { estilo: umDe(ba.estilo, BARBAS, 'nenhuma'), cor: cor(ba.cor, null) },
      oculos: { estilo: umDe(oc.estilo, OCULOS, 'nenhum'), cor: cor(oc.cor, PADRAO.oculos.cor) },
      brincos,
      sardas: r.sardas === true,
      pinta: r.pinta && typeof r.pinta === 'object' ? { x: num(r.pinta.x, 0.3, -0.6, 0.6), y: num(r.pinta.y, 0.4, -0.5, 0.9) } : null,
      roupa: { estilo: umDe(rp.estilo, ROUPAS, 'camiseta'), cor: cor(rp.cor, PADRAO.roupa.cor), detalhe: cor(rp.detalhe, PADRAO.roupa.detalhe) },
      fundo: cor(r.fundo, PADRAO.fundo),
      expressao: umDe(r.expressao, ['neutro', 'sorriso', 'sorriso-aberto', 'serio'], 'sorriso'),
      semente: Number.isInteger(r.semente) ? r.semente : 7,
    };
  }

  // ---------------------------------------------------------------- paleta (base, sombra, luz e linha de cada material)
  const TINTA = '#2b1d24';
  function paleta(R, E) {
    const sat = E.saturar || 0;
    const ajuste = c => (sat ? ajustar(c, { s: 1 + sat, lx: 1 + sat * 0.08 }) : c);
    const material = (base, k = 0.3, giro = -0.012) => {
      const b = ajuste(base), s = sombraDe(b, k, giro);
      return { base: b, sombra: s, luz: luzDe(b, 0.28), linha: misturar(sombraDe(b, 0.6), E.tinta || TINTA, 0.55) };
    };
    const pele = material(R.pele.tom, 0.2, -0.018);
    if (R.pele.sombra) pele.sombra = ajuste(R.pele.sombra);
    const escuro = luminancia(R.cabelo.cor) < 0.22;
    const cabelo = material(R.cabelo.cor, escuro ? 0.45 : 0.32);
    cabelo.luz = escuro ? misturar(ajuste(R.cabelo.cor), '#9db0d0', 0.32) : luzDe(ajuste(R.cabelo.cor), 0.35);
    if (R.cabelo.mechas) cabelo.mechas = ajuste(R.cabelo.mechas);
    const barba = material(R.barba.cor || R.cabelo.cor, 0.35);
    const sobrancelha = ajuste(R.sobrancelhas.cor || sombraDe(R.cabelo.cor, escuro ? 0.1 : 0.25));
    const labios = material(R.boca.labios || misturar(R.pele.tom, '#b04f58', luminancia(R.pele.tom) > 0.5 ? 0.42 : 0.3), 0.25);
    return {
      pele, cabelo, barba, sobrancelha, labios,
      bochecha: ajuste(R.pele.bochecha || misturar(R.pele.tom, '#e8606e', 0.45)),
      roupa: material(R.roupa.cor, 0.3), detalhe: material(R.roupa.detalhe, 0.22),
      iris: ajuste(R.olhos.cor), oculos: R.oculos.cor, brinco: '#d9b35b',
      fundo: ajuste(R.fundo), tinta: E.tinta || TINTA,
    };
  }

  // ---------------------------------------------------------------- a geometria do busto (caixa de 1000 x 1000)
  function perfilDoRosto(formato, queixo) {
    const P = { oval: [2.4, 2.3, 0.2], redondo: [2.1, 2.05, 0.07], quadrado: [2.6, 3.5, 0.13], coracao: [2.9, 1.9, 0.36], longo: [2.4, 2.4, 0.22] }[formato];
    const m = P[0], n = P[1] + (queixo - 0.5) * 0.8, k = P[2] - (queixo - 0.5) * 0.12;
    return v => (v < 0 ? Math.pow(1 - Math.pow(-v, m), 1 / m) : Math.pow(Math.max(0, 1 - Math.pow(v, n)), 1 / n) * (1 - k * Math.pow(v, 1.5)));
  }

  function montar(R, op, tremor) {
    const sem = R.semente;
    const longo = R.rosto.formato === 'longo';
    const cx = 500, cy = 425, hw = 182 * R.rosto.largura * (longo ? 0.94 : 1), hh = 222 * (longo ? 1.07 : 1);
    const f = perfilDoRosto(R.rosto.formato, R.rosto.queixo);
    const X = v => cx + hw * f(v), Y = v => cy + hh * v;
    const N = 44, vs = Array.from({ length: N + 1 }, (_, i) => -Math.cos(Math.PI * i / N));
    const lado = vs.map(v => [X(v), Y(v)]);
    const rostoPts = [...lado, ...lado.slice(1, -1).reverse().map(([x, y]) => [2 * cx - x, y])];
    const G = { cx, cy, hw, hh, f, X, Y };
    G.cabeca = caminho(tremer(rostoPts, tremor, sem + 1));
    G.queixoY = cy + hh;

    // traços do rosto
    const ey = cy + 0.06 * hh, ny = cy + 0.42 * hh, my = cy + 0.63 * hh;
    const ew = 0.36 * hw * R.olhos.tamanho, ex = 0.4 * hw * R.olhos.distancia;
    G.olhos = { y: ey, ex, ew, eh: ew * { amendoa: 0.5, redondo: 0.66, puxado: 0.4, caido: 0.5 }[R.olhos.formato] };
    G.nariz = { y: ny, w: 0.24 * hw * { reto: 1, arredondado: 1.1, largo: 1.3, fino: 0.82 }[R.nariz.formato] * R.nariz.tamanho };
    G.boca = { y: my, w: 0.5 * hw * R.boca.largura };
    G.sobr = { y: ey - 0.2 * hh };

    // orelhas
    const oy = (ey + ny) / 2 - 0.03 * hh, ox = X(0.2) + 0.02 * hw, orx = 0.14 * hw * R.orelhas.tamanho, ory = 0.24 * hh * R.orelhas.tamanho;
    G.orelhas = [-1, 1].map(s => {
      const x = s > 0 ? ox : 2 * cx - ox;
      const pts = [[x - s * orx * 0.7, oy - ory * 0.9], [x + s * orx * 0.55, oy - ory * 1.02], [x + s * orx * 1.05, oy - ory * 0.5], [x + s * orx * 0.85, oy + ory * 0.35], [x + s * orx * 0.25, oy + ory * 0.95], [x - s * orx * 0.6, oy + ory * 0.75]];
      return { forma: caminho(tremer(pts, tremor, sem + 3 + s)), x, y: oy, rx: orx, ry: ory, s, dentro: [[x + s * orx * 0.15, oy - ory * 0.55], [x + s * orx * 0.6, oy - ory * 0.35], [x + s * orx * 0.55, oy + ory * 0.25], [x + s * orx * 0.1, oy + ory * 0.45]] };
    });

    // pescoço e peito, roupa
    const ys = cy + 1.22 * hh;
    G.ys = ys;
    G.pescoco = caminho([[cx - 0.4 * hw, cy + 0.5 * hh], [cx - 0.44 * hw, ys - 0.06 * hh], [cx - 0.62 * hw, ys + 0.06 * hh], [cx - 1.0 * hw, ys + 0.3 * hh], [cx - 1.05 * hw, ys + 0.75 * hh], [cx + 1.05 * hw, ys + 0.75 * hh], [cx + 1.0 * hw, ys + 0.3 * hh], [cx + 0.62 * hw, ys + 0.06 * hh], [cx + 0.44 * hw, ys - 0.06 * hh], [cx + 0.4 * hw, cy + 0.5 * hh]].map((p, i, a) => (i === 0 || i === a.length - 1 ? p : p)), true);
    montarRoupa(G, R, tremor);

    // cabelo
    montarCabelo(G, R, tremor);
    // barba
    montarBarba(G, R, tremor);
    return G;
  }

  function ombros(G, decote) {
    const { cx, hw, hh, ys } = G;
    const esq = [[cx - 0.5 * hw, ys - 0.06 * hh], [cx - 1.15 * hw, ys + 0.02 * hh], [cx - 1.85 * hw, ys + 0.16 * hh], [cx - 2.1 * hw, ys + 0.6 * hh], [cx - 2.22 * hw, 1040]];
    const dir = esq.map(([x, y]) => [2 * cx - x, y]);
    return [...decote, ...dir.slice(1, -1), [cx + 2.22 * hw, 1040], [cx - 2.22 * hw, 1040], ...esq.slice(1, -1).reverse()];
  }

  function montarRoupa(G, R, tremor) {
    const { cx, cy, hw, hh, ys } = G, sem = R.semente, est = R.roupa.estilo;
    const pts = q => caminho(tremer(q, tremor, sem + 20));
    const U = (fundo) => [[cx - 0.5 * hw, ys - 0.06 * hh], [cx - 0.3 * hw, ys + fundo * 0.75], [cx, ys + fundo], [cx + 0.3 * hw, ys + fundo * 0.75], [cx + 0.5 * hw, ys - 0.06 * hh]];
    const V = (fundo) => [[cx - 0.5 * hw, ys - 0.06 * hh], [cx - 0.25 * hw, ys + fundo * 0.5], [cx, ys + fundo], [cx + 0.25 * hw, ys + fundo * 0.5], [cx + 0.5 * hw, ys - 0.06 * hh]];
    G.roupa = { estilo: est, partes: [] };
    const parte = (forma, mat, extra = {}) => G.roupa.partes.push({ forma, mat, ...extra });
    if (est === 'regata') {
      // ombros de pele e a regata por cima
      G.roupa.pele = pts(ombros(G, U(0.1 * hh)));
      const t = [[cx - 0.92 * hw, ys - 0.02 * hh], [cx - 0.66 * hw, ys - 0.02 * hh], [cx - 0.42 * hw, ys + 0.35 * hh], [cx, ys + 0.5 * hh], [cx + 0.42 * hw, ys + 0.35 * hh], [cx + 0.66 * hw, ys - 0.02 * hh], [cx + 0.92 * hw, ys - 0.02 * hh], [cx + 1.15 * hw, ys + 0.5 * hh], [cx + 1.3 * hw, ys + 0.8 * hh], [cx + 1.45 * hw, 1040], [cx - 1.45 * hw, 1040], [cx - 1.3 * hw, ys + 0.8 * hh], [cx - 1.15 * hw, ys + 0.5 * hh]];
      parte(pts(t), 'roupa', { braco: false });
      return;
    }
    if (est === 'gola-alta') {
      parte(pts(ombros(G, [[cx - 0.5 * hw, ys - 0.06 * hh], [cx, ys + 0.04 * hh], [cx + 0.5 * hw, ys - 0.06 * hh]])), 'roupa');
      parte(pts([[cx - 0.5 * hw, cy + 0.8 * hh], [cx, cy + 0.86 * hh], [cx + 0.5 * hw, cy + 0.8 * hh], [cx + 0.56 * hw, ys + 0.1 * hh], [cx, ys + 0.2 * hh], [cx - 0.56 * hw, ys + 0.1 * hh]]), 'roupa', { braco: false, dobras: [[[cx - 0.48 * hw, cy + 0.98 * hh], [cx, cy + 1.04 * hh], [cx + 0.48 * hw, cy + 0.98 * hh]], [[cx - 0.52 * hw, ys - 0.04 * hh], [cx, ys + 0.04 * hh], [cx + 0.52 * hw, ys - 0.04 * hh]]] });
      return;
    }
    if (est === 'moletom') {
      G.roupa.capuz = pts([[cx - 0.62 * hw, ys - 0.1 * hh], [cx - 1.05 * hw, ys - 0.02 * hh], [cx - 1.1 * hw, ys + 0.2 * hh], [cx, ys + 0.42 * hh], [cx + 1.1 * hw, ys + 0.2 * hh], [cx + 1.05 * hw, ys - 0.02 * hh], [cx + 0.62 * hw, ys - 0.1 * hh]]);
      parte(pts(ombros(G, U(0.26 * hh))), 'roupa', { gola: U(0.26 * hh), cordoes: [[[cx - 0.2 * hw, ys + 0.22 * hh], [cx - 0.24 * hw, ys + 0.62 * hh]], [[cx + 0.2 * hw, ys + 0.22 * hh], [cx + 0.22 * hw, ys + 0.66 * hh]]] });
      return;
    }
    if (est === 'camisa' || est === 'blazer') {
      const d = 0.46 * hh;
      if (est === 'blazer') {
        parte(pts(ombros(G, V(0.42 * hh))), 'detalhe');
        // o paletó: os dois lados, deixando a camisa à mostra no meio
        const lado = s => [[cx + s * 0.5 * hw, ys - 0.06 * hh], [cx + s * 1.15 * hw, ys + 0.02 * hh], [cx + s * 1.85 * hw, ys + 0.16 * hh], [cx + s * 2.1 * hw, ys + 0.6 * hh], [cx + s * 2.22 * hw, 1040], [cx + s * 0.18 * hw, 1040], [cx + s * 0.22 * hw, ys + 0.62 * hh], [cx + s * 0.3 * hw, ys + 0.2 * hh]];
        parte(pts(lado(-1)), 'roupa', { braco: false }); parte(pts(lado(1)), 'roupa');
        const lapela = s => [[cx + s * 0.5 * hw, ys - 0.08 * hh], [cx + s * 0.3 * hw, ys + 0.2 * hh], [cx + s * 0.22 * hw, ys + 0.62 * hh], [cx + s * 0.62 * hw, ys + 0.3 * hh], [cx + s * 0.78 * hw, ys + 0.24 * hh], [cx + s * 0.64 * hw, ys + 0.08 * hh]];
        parte(pts(lapela(-1)), 'roupa', { tom: 'sombra' }); parte(pts(lapela(1)), 'roupa', { tom: 'sombra' });
        G.roupa.colarinho = { mat: 'detalhe', abas: [-1, 1].map(s => [[cx + s * 0.47 * hw, ys - 0.12 * hh], [cx + s * 0.1 * hw, ys + 0.26 * hh], [cx + s * 0.42 * hw, ys + 0.2 * hh]]) };
        return;
      }
      parte(pts(ombros(G, V(d))), 'roupa', { botoes: [ys + 0.62 * hh, ys + 1.0 * hh, ys + 1.38 * hh], vista: [[cx, ys + d], [cx, 1040]] });
      G.roupa.colarinho = { mat: 'roupa', abas: [-1, 1].map(s => [[cx + s * 0.5 * hw, ys - 0.14 * hh], [cx + s * 0.05 * hw, ys + d * 0.9], [cx + s * 0.6 * hw, ys + 0.24 * hh]]) };
      return;
    }
    const decote = est === 'gola-v' ? V(0.5 * hh) : U(0.24 * hh);
    parte(pts(ombros(G, decote)), 'roupa', { gola: decote });
  }

  function montarCabelo(G, R, tremor) {
    const { cx, cy, hw, hh, f, X, Y } = G, sem = R.semente, est = R.cabelo.estilo, vol = R.cabelo.volume;
    G.cabelo = null; G.janela = null; G.rabo = null; G.coque = null; G.estiloDoCabelo = est;
    if (est === 'careca') return;
    // contorno da cabeça empurrado para fora (mais no topo)
    const sR = R.cabelo.risca === 'esquerda' ? -1 : R.cabelo.risca === 'direita' ? 1 : 0;
    // lado: +1 é a direita de quem olha. O topo ganha volume do lado contrário à risca (o cabelo penteado para lá).
    const fora = (v, k, lado) => {
      const x = cx + lado * (X(v) - cx), y = Y(v), dx = x - cx, dy = y - (cy + 0.1 * hh), d = Math.hypot(dx, dy) || 1;
      const topo = Math.max(0, -v), varrido = sR ? (lado === -sR ? 1.35 : 0.8) : 1;
      const e = hw * k * (0.5 + 0.5 * topo * mix(1, varrido, topo));
      return [x + dx / d * e, y + dy / d * e];
    };
    const vsTopo = (ate, n = 26) => Array.from({ length: n + 1 }, (_, i) => mix(-1, ate, i / n));
    const capa = (k, ate) => ({ dir: vsTopo(ate).map(v => fora(v, k, 1)), esq: vsTopo(ate).map(v => fora(v, k, -1)) });
    // linha do cabelo na testa (com a risca) e a janela do rosto
    const yh = cy - 0.64 * hh, vT = -0.3;
    const s = R.cabelo.risca === 'esquerda' ? -1 : R.cabelo.risca === 'direita' ? 1 : 0;
    const TL = [2 * cx - X(vT) * 1 + (X(vT) - cx) * 0.06, Y(vT)], TR = [X(vT) - (X(vT) - cx) * 0.06, Y(vT)];
    let testa;
    if (est === 'franja') {
      const yb = G.sobr.y - 0.1 * hh; testa = [];
      for (let i = 0; i <= 12; i++) { const k = i / 12; testa.push([mix(cx - 0.86 * hw, cx + 0.86 * hw, k), yb + (i % 2 ? 0.035 * hh : 0) + Math.sin(k * Math.PI) * 0.02 * hh]); }
      testa = [[TL[0], Y(-0.05)], ...testa, [TR[0], Y(-0.05)]];
    } else if (s === 0 && R.cabelo.risca === 'meio') {
      testa = [TL, [cx - 0.62 * hw, yh + 0.2 * hh], [cx - 0.28 * hw, yh + 0.04 * hh], [cx, yh - 0.03 * hh], [cx + 0.28 * hw, yh + 0.04 * hh], [cx + 0.62 * hw, yh + 0.2 * hh], TR];
    } else if (s === 0) {
      testa = [TL, [cx - 0.55 * hw, yh + 0.08 * hh], [cx, yh], [cx + 0.55 * hw, yh + 0.08 * hh], TR];
    } else {
      const px = cx + s * 0.38 * hw;
      const lados = [[px, yh - 0.04 * hh], [cx - s * 0.05 * hw, yh + 0.1 * hh], [cx - s * 0.48 * hw, yh + 0.2 * hh], [cx - s * 0.72 * hw, yh + 0.2 * hh]];
      testa = s < 0 ? [TL, [cx - 0.62 * hw, yh + 0.06 * hh], ...lados.slice(0, 1), ...lados.slice(1).map(([x, y]) => [x, y]), TR] : [TL, ...lados.slice(1).reverse(), lados[0], [cx + 0.62 * hw, yh + 0.06 * hh], TR];
      if (s < 0) testa = [TL, [px - 0.12 * hw, yh + 0.02 * hh], [px, yh - 0.04 * hh], [cx + 0.1 * hw, yh + 0.1 * hh], [cx + 0.45 * hw, yh + 0.18 * hh], [cx + 0.7 * hw, yh + 0.2 * hh], TR];
      else testa = [TL, [cx - 0.7 * hw, yh + 0.2 * hh], [cx - 0.45 * hw, yh + 0.18 * hh], [cx - 0.1 * hw, yh + 0.1 * hh], [px, yh - 0.04 * hh], [px + 0.12 * hw, yh + 0.02 * hh], TR];
    }
    G.risca = s === 0 ? [cx, yh - 0.02 * hh] : [cx + s * 0.38 * hw, yh - 0.04 * hh];
    const comprido = est === 'longo' || est === 'trancas' || (est === 'cacheado' && R.cabelo.comprimento === 'longo');
    const medio = est === 'medio' || est === 'franja' || (est === 'cacheado' && R.cabelo.comprimento === 'medio');
    const janelaLado = comprido || medio ? 0.86 : 0.9;
    const ladoDir = []; for (let v = vT; v <= 0.9; v += 0.08) ladoDir.push([cx + (X(v) - cx) * janelaLado, Y(v)]);
    const baixo = [[cx + 0.52 * hw, cy + 1.0 * hh], [cx + 0.6 * hw, 1040], [cx - 0.6 * hw, 1040], [cx - 0.52 * hw, cy + 1.0 * hh]];
    const janela = [...testa.slice(0, -1), ...ladoDir, ...baixo, ...ladoDir.map(([x, y]) => [2 * cx - x, y]).reverse()];
    G.janela = caminho(tremer(janela, tremor, sem + 31));
    G.linhaDaTesta = testa;

    let S;
    const k = (base) => base * vol;
    if (est === 'raspado') {
      const c = capa(0.015, 0.06); S = caminho(tremer([...c.dir, ...c.esq.reverse()], tremor * 0.5, sem + 32)); G.raspado = true;
    } else if (est === 'curto' || est === 'coque' || est === 'rabo') {
      const c = capa(est === 'curto' ? k(0.12) : k(0.05), 0.08);
      S = caminho(tremer([...c.dir, ...c.esq.reverse()], tremor, sem + 32));
      if (est === 'coque') { G.coque = elipse(cx, cy - 1.12 * hh - 0.08 * hw * vol, 0.44 * hw * vol, 0.38 * hw * vol); G.prendedor = [[cx - 0.32 * hw, cy - 0.96 * hh], [cx, cy - 0.92 * hh], [cx + 0.32 * hw, cy - 0.96 * hh]]; }
      if (est === 'rabo') G.rabo = caminho(tremer([[cx + 0.5 * hw, cy - 0.78 * hh], [cx + 1.15 * hw, cy - 0.45 * hh], [cx + 1.32 * hw, cy + 0.2 * hh], [cx + 1.18 * hw, cy + 0.95 * hh], [cx + 1.02 * hw, cy + 1.25 * hh], [cx + 0.92 * hw, cy + 0.7 * hh], [cx + 0.85 * hw, cy + 0.1 * hh], [cx + 0.6 * hw, cy - 0.4 * hh]], tremor, sem + 33));
    } else if (est === 'crespo') {
      const pts = []; const rx = 1.5 * hw * vol, ry = 1.2 * hh * vol, ccy = cy - 0.28 * hh;
      for (let i = 0; i < 64; i++) { const a = i / 64 * TAU, c = Math.cos(a), sn = Math.sin(a); let x = cx + rx * Math.sign(c) * Math.pow(Math.abs(c), 0.85), y = ccy + ry * Math.sign(sn) * Math.pow(Math.abs(sn), 0.9); y = Math.min(y, cy + 0.62 * hh - (1 - Math.abs(c)) * 0.5 * hh); pts.push([x, y]); }
      S = cachos(pts, 42 * vol, 9 * vol, [cx, ccy], sem + 34);
      G.textura = 'crespo';
    } else {
      // médio, franja, longo, cacheado e tranças: a capa desce pelos lados
      const kk = est === 'cacheado' ? k(0.24) : est === 'trancas' ? k(0.1) : k(0.14);
      const c = capa(kk, 0.2);
      let desce;
      if (comprido) {
        const fim = est === 'trancas' ? cy + 1.95 * hh : cy + 1.72 * hh, lx = (est === 'cacheado' ? 1.42 : 1.3) * hw * Math.max(1, vol * 0.95);
        desce = [[cx + lx * 0.98, cy + 0.6 * hh], [cx + lx * 1.04, cy + 1.15 * hh], [cx + lx * 0.95, fim - 0.18 * hh], [cx + lx * 0.82, fim], [cx + lx * 0.6, fim - 0.08 * hh], [cx + lx * 0.45, fim + 0.02 * hh], [cx + 0.2 * hw, fim - 0.1 * hh]];
        if (est !== 'trancas') desce = desce.map(([x, y], i) => [x + Math.sin(i * 1.7 + sem) * 0.04 * hw, y]);
      } else if (medio) {
        const fim = cy + (est === 'franja' ? 0.72 : 0.95) * hh, lx = (est === 'cacheado' ? 1.32 : 1.18) * hw * Math.max(1, vol * 0.95);
        desce = [[cx + lx * 0.98, cy + 0.45 * hh], [cx + lx, fim - 0.12 * hh], [cx + lx * 0.9, fim], [cx + lx * 0.72, fim + 0.02 * hh], [cx + 0.5 * hw, fim - 0.05 * hh], [cx + 0.2 * hw, fim - 0.25 * hh]];
      } else {
        desce = [[cx + (X(0.25) - cx) * 1.12, Y(0.25)]];
      }
      const dir = [...c.dir, ...desce], esq = [...c.esq, ...desce.map(([x, y]) => [2 * cx - x, y])];
      const contorno = tremer([...dir, ...esq.reverse()], tremor, sem + 35);
      S = est === 'cacheado' ? cachos(contorno, 34 * vol, 8 * vol, [cx, cy], sem + 36) : caminho(contorno);
      if (est === 'cacheado') G.textura = 'cachos';
      if (est === 'trancas') G.textura = 'trancas';
    }
    G.cabelo = G.coque ? unir(S, G.coque) : S;
    G.cabeloSemCoque = S;
  }

  function montarBarba(G, R, tremor) {
    const { cx, cy, hw, hh, X, Y } = G, est = R.barba.estilo, sem = R.semente, my = G.boca.y;
    G.barba = null; if (est === 'nenhuma') return;
    const bigode = [[cx - 0.4 * hw, my - 0.0 * hh], [cx - 0.3 * hw, my - 0.1 * hh], [cx - 0.12 * hw, my - 0.14 * hh], [cx, my - 0.11 * hh], [cx + 0.12 * hw, my - 0.14 * hh], [cx + 0.3 * hw, my - 0.1 * hh], [cx + 0.4 * hw, my - 0.0 * hh], [cx + 0.2 * hw, my - 0.05 * hh], [cx, my - 0.055 * hh], [cx - 0.2 * hw, my - 0.05 * hh]];
    if (est === 'bigode') { G.barba = caminho(tremer(bigode, tremor * 0.5, sem + 40)); G.estiloDaBarba = est; return; }
    if (est === 'cavanhaque') {
      const ch = [[cx - 0.3 * hw, my + 0.09 * hh], [cx, my + 0.07 * hh], [cx + 0.3 * hw, my + 0.09 * hh], [cx + 0.26 * hw, cy + 0.9 * hh], [cx + 0.14 * hw, cy + 1.03 * hh], [cx - 0.14 * hw, cy + 1.03 * hh], [cx - 0.26 * hw, cy + 0.9 * hh]];
      G.barba = unir(caminho(tremer(bigode, tremor * 0.5, sem + 40)), caminho(tremer(ch, tremor * 0.5, sem + 41))); G.estiloDaBarba = est; return;
    }
    const ext = est === 'cheia' ? 0.1 : est === 'curta' ? 0.025 : 0;
    const fora = []; for (let v = 0.0; v <= 1.0001; v += 0.05) { const x = X(v), y = Y(v), dx = x - cx, dy = y - cy, d = Math.hypot(dx, dy) || 1; fora.push([x + dx / d * hw * ext * v, y + dy / d * hw * ext * v * 1.4]); }
    const dir = fora, esq = fora.map(([x, y]) => [2 * cx - x, y]).reverse();
    const dentro = [[cx - (X(0.0) - cx) * 0.84, Y(0.02)], [cx - 0.66 * hw, cy + 0.36 * hh], [cx - 0.44 * hw, my - 0.02 * hh], [cx - 0.16 * hw, my - 0.14 * hh], [cx, my - 0.12 * hh], [cx + 0.16 * hw, my - 0.14 * hh], [cx + 0.44 * hw, my - 0.02 * hh], [cx + 0.66 * hw, cy + 0.36 * hh], [cx + (X(0.0) - cx) * 0.84, Y(0.02)]];
    G.barba = caminho(tremer([...dir, ...esq, ...dentro], tremor * 0.6, sem + 42));
    G.estiloDaBarba = est;
  }

  // ---------------------------------------------------------------- os estilos
  const ESTILOS = {
    'desenho-animado': { nome: 'Desenho animado', linha: 'pincel', peso: 6.5, sombra: 'cel', brilho: true, olhos: 'completos', fundo: 'pintado', tremor: 1.4 },
    colagem: { nome: 'Colagem editorial', linha: 'fina', peso: 2.6, sombra: 'cel', brilho: false, olhos: 'completos', fundo: 'colagem', tremor: 0.8, recorte: true },
    flat: { nome: 'Flat de motion', linha: null, peso: 0, sombra: 'chapada', brilho: false, olhos: 'simples', fundo: 'geometrico', tremor: 0 },
    traco: { nome: 'Traço a nanquim', linha: 'nanquim', peso: 5, sombra: 'hachura', brilho: false, olhos: 'completos', fundo: 'papel', tremor: 1.8, aguada: true, tinta: '#1f1a17' },
    pixel: { nome: 'Pixel art', linha: 'pixel', peso: 12, sombra: 'chapada', brilho: false, olhos: 'simples', fundo: 'pixel', tremor: 0, pixel: 88 },
    pop: { nome: 'Pop com retícula', linha: 'grossa', peso: 11, sombra: 'reticula', brilho: 'branco', olhos: 'completos', fundo: 'pop', tremor: 0.6, saturar: 0.3, tinta: '#141012' },
  };
  const NOMES = Object.keys(ESTILOS);

  // direção PARA a luz (do alto, à esquerda): a sombra própria fica embaixo, à direita
  const LUZ = [-0.55, -0.83];

  function contornar(g, path, E, cor, peso = E.peso) {
    if (!E.linha || peso <= 0) return;
    g.save(); g.lineJoin = 'round'; g.lineCap = 'round'; g.strokeStyle = cor;
    if (E.linha === 'pincel' || E.linha === 'grossa') {
      g.lineWidth = peso; g.stroke(path);
      g.lineWidth = peso * 0.62; g.stroke(deslocar(path, -LUZ[0] * peso * 0.42, -LUZ[1] * peso * 0.42));
    } else if (E.linha === 'nanquim') {
      g.lineWidth = peso * 0.7; g.stroke(path);
      g.globalAlpha = 0.55; g.lineWidth = peso * 0.45; g.stroke(deslocar(path, -LUZ[0] * peso * 0.5, -LUZ[1] * peso * 0.5));
    } else { g.lineWidth = peso; g.stroke(path); }
    g.restore();
  }

  function hachura(g, regiao, cor, passo = 11, ang = -0.85, peso = 1.6, semente = 1) {
    g.save(); g.clip(regiao); g.strokeStyle = cor; g.lineWidth = peso; g.lineCap = 'round';
    const c = Math.cos(ang), s = Math.sin(ang);
    for (let i = -110, k = 0; i <= 110; i++, k++) {
      const d = i * passo, x0 = 500 + -s * d, y0 = 500 + c * d, j = (hash(k, semente) - 0.5) * passo * 0.5;
      g.beginPath(); g.moveTo(x0 - c * 1400 + j, y0 - s * 1400); g.lineTo(x0 + c * 1400 + j, y0 + s * 1400); g.stroke();
    }
    g.restore();
  }

  function reticula(g, regiao, cor, passo = 13, raio = 0.36, gradiente = null) {
    g.save(); g.clip(regiao); g.fillStyle = cor;
    const c = Math.cos(0.785), s = Math.sin(0.785);
    g.beginPath();
    for (let i = -90; i <= 90; i++) for (let j = -90; j <= 90; j++) {
      const u = i * passo, v = j * passo, x = 500 + u * c - v * s, y = 500 + u * s + v * c;
      if (x < -40 || x > 1040 || y < -40 || y > 1040) continue;
      const r = passo * raio * (gradiente ? gradiente(x, y) : 1); if (r < 0.4) continue;
      g.moveTo(x + r, y); g.arc(x, y, r, 0, TAU);
    }
    g.fill(); g.restore();
  }

  // A forma pintada: base, sombra própria (do jeito do estilo), brilho e contorno.
  function pintar(g, path, m, E, P, op = {}) {
    const d = op.d ?? 30, base = op.base ?? m.base, sombra = op.sombra ?? m.sombra;
    g.save();
    if (E.aguada) { const l = luminancia(base); g.fillStyle = '#fbf7ef'; g.fill(path); g.globalAlpha = op.alfaAguada ?? (l < 0.3 ? 0.92 : l < 0.5 ? 0.72 : 0.55); }
    g.fillStyle = base; g.fill(path);
    g.restore();
    if (op.semSombra !== true && E.sombra) {
      const deslocada = deslocar(path, LUZ[0] * d, LUZ[1] * d);
      const regiao = unir(path); // recorte: dentro da forma e fora da forma deslocada
      g.save(); g.clip(regiao); g.clip(foraDe(deslocada), 'evenodd');
      if (E.sombra === 'cel' || E.sombra === 'chapada') { g.fillStyle = sombra; if (E.aguada) g.globalAlpha = 0.5; g.fillRect(-100, -100, 1300, 1300); }
      else if (E.sombra === 'hachura') hachura(g, path, P.tinta, 10, -0.85, 1.5, op.semente || 3);
      else if (E.sombra === 'reticula') { g.fillStyle = base; g.fillRect(-100, -100, 1300, 1300); reticula(g, path, sombra, 12, 0.42); }
      g.restore();
    }
    if (E.brilho && op.semBrilho !== true) {
      const b = op.b ?? 7;
      g.save(); g.clip(path); g.clip(deslocar(path, LUZ[0] * d, LUZ[1] * d));
      g.clip(foraDe(deslocar(path, -LUZ[0] * b, -LUZ[1] * b)), 'evenodd');
      g.fillStyle = E.brilho === 'branco' ? 'rgba(255,255,255,0.85)' : m.luz; g.fillRect(-100, -100, 1300, 1300);
      g.restore();
    }
    if (op.semLinha !== true) contornar(g, path, E, op.linha ?? (E.linha === 'nanquim' || E.linha === 'grossa' || E.linha === 'pixel' ? P.tinta : m.linha), op.peso ?? E.peso);
  }

  // traço aberto que nasce fino, enche e morre fino (feito de pedaços)
  function pincelada(g, pts, peso, cor, alfa = 1) {
    const q = reamostrar(pts, 4, false);
    g.save(); g.strokeStyle = cor; g.lineCap = 'round'; g.globalAlpha = alfa;
    for (let i = 1; i < q.length; i++) { const k = i / (q.length - 1); g.lineWidth = Math.max(0.6, peso * Math.sin(Math.PI * Math.min(1, k * 1.1)) ** 0.7); g.beginPath(); g.moveTo(q[i - 1][0], q[i - 1][1]); g.lineTo(q[i][0], q[i][1]); g.stroke(); }
    g.restore();
  }
  const linhaDe = (E, P, m) => (E.linha === 'pincel' ? m.linha : E.linha ? P.tinta : m.linha);
  const pesoDe = (E, k) => (E.linha === 'grossa' ? E.peso * 0.55 : E.linha === 'pixel' ? E.peso : E.linha === 'fina' ? 2.4 : 5) * k;

  // ---------------------------------------------------------------- partes
  function desenharOlho(g, G, R, E, P, s, op) {
    const { y, ex, ew } = G.olhos; let { eh } = G.olhos;
    const x = G.cx + s * ex, piscar = lim(op.piscar ?? 1, 0, 1), feliz = op.sorriso ?? 0.4;
    const incl = { amendoa: 0, redondo: 0, puxado: -0.22, caido: 0.16 }[R.olhos.formato] * eh;
    const aberto = Math.max(0.06, piscar) * (1 - Math.max(0, feliz - 0.75) * 0.6);
    const ini = [x - s * ew * 0.5, y], fim = [x + s * ew * 0.5, y + incl];
    const cima = eh * 1.05 * aberto, baixo = eh * 0.7 * aberto * (1 - feliz * 0.35);
    const olho = new Path2D(); olho.moveTo(ini[0], ini[1]);
    olho.bezierCurveTo(x - s * ew * 0.3, y - cima, x + s * ew * 0.22, y - cima * 1.04 + incl * 0.5, fim[0], fim[1]);
    olho.bezierCurveTo(x + s * ew * 0.25, y + baixo + incl * 0.5, x - s * ew * 0.25, y + baixo, ini[0], ini[1]); olho.closePath();
    const tinta = linhaDe(E, P, P.pele), olhar = op.olhar || [0, 0];
    const ix = x + olhar[0] * ew * 0.22, iy = y - eh * 0.06 + olhar[1] * eh * 0.25 + incl * 0.3, ir = Math.min(ew * 0.27, eh * 0.95);
    if (E.olhos === 'simples') {
      if (piscar < 0.25) { g.save(); g.strokeStyle = P.tinta; g.lineWidth = Math.max(5, pesoDe(E, 1)); g.lineCap = 'round'; g.beginPath(); g.moveTo(ini[0], ini[1]); g.quadraticCurveTo(x, y + eh * 0.25, fim[0], fim[1]); g.stroke(); g.restore(); return; }
      const r = ir * 1.05;
      g.save(); g.fillStyle = misturar(P.iris, '#120c0a', 0.6); g.beginPath(); g.ellipse(ix, iy + eh * 0.05, r, r * 1.12 * Math.max(0.2, aberto), 0, 0, TAU); g.fill();
      g.fillStyle = '#ffffff'; g.beginPath(); g.arc(ix - r * 0.32, iy - r * 0.3, r * 0.3, 0, TAU); g.fill(); g.restore();
      return;
    }
    g.save();
    g.fillStyle = E.aguada ? '#fffdf8' : '#fdfaf4'; g.fill(olho);
    g.clip(olho);
    if (piscar > 0.2) {
      g.fillStyle = P.iris; g.beginPath(); g.arc(ix, iy, ir, 0, TAU); g.fill();
      if (E.sombra === 'hachura') { hachura(g, elipse(ix, iy, ir, ir), P.tinta, 4, -0.85, 1.3, 9); }
      g.strokeStyle = misturar(P.iris, '#120c0a', 0.55); g.lineWidth = 2.2; g.stroke();
      g.fillStyle = '#140d0b'; g.beginPath(); g.arc(ix, iy, ir * 0.48, 0, TAU); g.fill();
      g.fillStyle = 'rgba(255,255,255,0.95)'; g.beginPath(); g.arc(ix - ir * 0.36, iy - ir * 0.38, ir * 0.3, 0, TAU); g.fill();
      g.beginPath(); g.arc(ix + ir * 0.38, iy + ir * 0.34, ir * 0.12, 0, TAU); g.fill();
      // sombra da pálpebra em cima
      g.fillStyle = rgba(P.pele.sombra, 0.45); g.beginPath(); g.moveTo(ini[0], ini[1] - eh * 2); g.lineTo(ini[0], ini[1]);
      g.bezierCurveTo(x - s * ew * 0.3, y - cima + eh * 0.32, x + s * ew * 0.22, y - cima + incl * 0.5 + eh * 0.32, fim[0], fim[1]); g.lineTo(fim[0], fim[1] - eh * 2); g.fill();
    }
    g.restore();
    // pálpebra de cima (mais grossa) e de baixo (fina)
    g.save(); g.lineCap = 'round'; g.lineJoin = 'round'; g.strokeStyle = E.linha === 'pincel' ? misturar(P.tinta, P.pele.linha, 0.3) : P.tinta;
    g.lineWidth = Math.max(3.5, pesoDe(E, 1.05));
    g.beginPath(); g.moveTo(ini[0], ini[1]); g.bezierCurveTo(x - s * ew * 0.3, y - cima, x + s * ew * 0.22, y - cima * 1.04 + incl * 0.5, fim[0], fim[1]); g.stroke();
    if (R.olhos.cilios) { g.beginPath(); g.moveTo(fim[0], fim[1]); g.lineTo(fim[0] + s * ew * 0.12, fim[1] - eh * 0.32); g.stroke(); }
    g.lineWidth = Math.max(1.5, pesoDe(E, 0.4)); g.globalAlpha = 0.6;
    g.beginPath(); g.moveTo(x - s * ew * 0.38, y + baixo * 0.55); g.bezierCurveTo(x - s * ew * 0.1, y + baixo * 1.05, x + s * ew * 0.22, y + baixo + incl * 0.5, fim[0] - s * ew * 0.04, fim[1] + baixo * 0.3); g.stroke();
    g.restore();
    void tinta;
  }

  function desenharSobrancelha(g, G, R, E, P, s, op) {
    const { ex, ew } = G.olhos, y0 = G.sobr.y - (op.sobe || 0) * G.hh * 0.06, esp = 0.05 * G.hh * R.sobrancelhas.espessura, arco = (0.025 + 0.05 * R.sobrancelhas.arco) * G.hh;
    const xi = G.cx + s * (ex - ew * 0.6), xf = G.cx + s * (ex + ew * 0.68);
    const pts = [], baixo = [];
    for (let i = 0; i <= 10; i++) {
      const k = i / 10, x = mix(xi, xf, k), y = y0 - Math.sin(Math.min(1, k / 0.65) * Math.PI / 2) * arco + Math.max(0, k - 0.65) * arco * 1.2 + (k < 0.2 ? (0.2 - k) * esp * 0.8 : 0);
      const e = esp * (k < 0.15 ? 0.85 : k < 0.6 ? 1 : mix(1, 0.25, (k - 0.6) / 0.4));
      pts.push([x, y - e / 2]); baixo.push([x, y + e / 2]);
    }
    const path = caminho([...pts, ...baixo.reverse()]);
    g.save(); g.fillStyle = P.sobrancelha; g.fill(path);
    if (E.linha === 'grossa' || E.linha === 'pixel') { g.strokeStyle = P.tinta; g.lineWidth = E.linha === 'pixel' ? E.peso * 0.6 : 3; g.stroke(path); }
    g.restore();
  }

  function desenharNariz(g, G, R, E, P) {
    const { cx } = G, y = G.nariz.y, w = G.nariz.w, h = G.hh;
    if (E.olhos === 'simples') {
      const p = caminho([[cx + w * 0.02, y - 0.14 * h], [cx + w * 0.36, y - 0.02 * h], [cx + w * 0.3, y + 0.045 * h], [cx - w * 0.05, y + 0.06 * h], [cx - w * 0.32, y + 0.035 * h], [cx - w * 0.12, y - 0.02 * h]]);
      g.save(); g.fillStyle = rgba(P.pele.sombra, 0.85); g.fill(p); if (E.linha === 'pixel') { g.strokeStyle = P.tinta; g.lineWidth = E.peso * 0.5; g.stroke(p); } g.restore(); return;
    }
    // sombra da ponta do nariz, do lado contrário à luz
    if (E.sombra === 'cel' || E.sombra === 'reticula') {
      const p = caminho([[cx + w * 0.05, y - 0.22 * h], [cx + w * 0.42, y - 0.02 * h], [cx + w * 0.3, y + 0.05 * h], [cx - w * 0.2, y + 0.06 * h], [cx + w * 0.12, y + 0.0 * h], [cx + w * 0.18, y - 0.12 * h]]);
      g.save(); if (E.sombra === 'reticula') reticula(g, p, P.pele.sombra, 9, 0.45); else { g.fillStyle = P.pele.sombra; g.fill(p); } g.restore();
    }
    const tinta = linhaDe(E, P, P.pele), peso = pesoDe(E, 0.7);
    if (E.linha === 'nanquim' || E.linha === 'fina') pincelada(g, [[cx + w * 0.02, y - 0.32 * h], [cx + w * 0.16, y - 0.12 * h], [cx + w * 0.3, y - 0.01 * h], [cx + w * 0.12, y + 0.05 * h]], peso * 1.2, tinta, 0.9);
    pincelada(g, [[cx - w * 0.48, y - 0.02 * h], [cx - w * 0.34, y + 0.045 * h], [cx - w * 0.14, y + 0.03 * h]], peso, tinta, 0.85);
    pincelada(g, [[cx + w * 0.14, y + 0.03 * h], [cx + w * 0.34, y + 0.045 * h], [cx + w * 0.48, y - 0.02 * h]], peso, tinta, 0.85);
    if (E.brilho) pincelada(g, [[cx - w * 0.06, y - 0.3 * h], [cx - w * 0.1, y - 0.12 * h]], 4, 'rgba(255,255,255,0.6)');
  }

  function desenharBoca(g, G, R, E, P, op) {
    const { cx, hh } = G, my = G.boca.y;
    const a = lim(op.boca ?? 0), forma = lim(op.forma ?? 0.6), sorriso = lim(op.sorriso ?? 0.4);
    const esp = R.boca.espessura;
    const w = G.boca.w * (a > 0.04 ? mix(0.62, 1.04, forma) : 1) * (1 + sorriso * 0.12);
    const sobe = sorriso * 0.06 * hh - (op.triste || 0) * 0.04 * hh;
    const L = [cx - w / 2, my - sobe], Rr = [cx + w / 2, my - sobe];
    const abre = a * 0.24 * hh * mix(1.15, 0.85, forma);
    const meioCima = my - abre * 0.22 + sorriso * 0.02 * hh, meioBaixo = my + abre + sorriso * 0.05 * hh;
    const linhaDaBoca = new Path2D(); linhaDaBoca.moveTo(L[0], L[1]); linhaDaBoca.quadraticCurveTo(cx, meioCima + sorriso * 0.05 * hh, Rr[0], Rr[1]);
    const tinta = linhaDe(E, P, P.labios), simples = E.olhos === 'simples';
    // lábios (cor) nos estilos com detalhe
    if (!simples) {
      const lc = new Path2D(); lc.moveTo(L[0], L[1]);
      lc.bezierCurveTo(cx - w * 0.3, my - 0.06 * hh * esp - sobe * 0.6, cx - w * 0.12, my - 0.075 * hh * esp - abre * 0.2, cx, my - 0.05 * hh * esp - abre * 0.22);
      lc.bezierCurveTo(cx + w * 0.12, my - 0.075 * hh * esp - abre * 0.2, cx + w * 0.3, my - 0.06 * hh * esp - sobe * 0.6, Rr[0], Rr[1]);
      lc.quadraticCurveTo(cx, meioCima + sorriso * 0.05 * hh, L[0], L[1]); lc.closePath();
      const lb = new Path2D(); lb.moveTo(L[0], L[1]); lb.quadraticCurveTo(cx, meioBaixo + (a > 0.04 ? 0 : sorriso * 0.05 * hh), Rr[0], Rr[1]);
      lb.bezierCurveTo(cx + w * 0.3, meioBaixo + 0.1 * hh * esp, cx - w * 0.3, meioBaixo + 0.1 * hh * esp, L[0], L[1]); lb.closePath();
      g.save(); g.globalAlpha = E.aguada ? 0.5 : 0.9; g.fillStyle = P.labios.base; g.fill(lc); g.fill(lb);
      g.globalAlpha = 1; if (E.sombra === 'reticula') reticula(g, lc, P.labios.sombra, 7, 0.4); else { g.fillStyle = rgba(P.labios.sombra, E.aguada ? 0.4 : 0.8); g.fill(lc); }
      if (E.brilho) { g.fillStyle = 'rgba(255,255,255,0.35)'; g.beginPath(); g.ellipse(cx - w * 0.08, meioBaixo + 0.045 * hh * esp, w * 0.14, 0.014 * hh, -0.1, 0, TAU); g.fill(); }
      g.restore();
    }
    if (a > 0.04) {
      const dentro = new Path2D(); dentro.moveTo(L[0], L[1]); dentro.quadraticCurveTo(cx, meioCima - abre * 0.1, Rr[0], Rr[1]); dentro.quadraticCurveTo(cx, meioBaixo + abre * 0.25, L[0], L[1]); dentro.closePath();
      g.save(); g.fillStyle = '#4a1f22'; g.fill(dentro); g.clip(dentro);
      g.fillStyle = '#f8f3ea'; g.beginPath(); g.ellipse(cx, meioCima - abre * 0.05, w * 0.42, Math.min(0.05 * hh, abre * 0.45 + 2), 0, 0, TAU); g.fill();
      g.fillStyle = '#c4545c'; g.beginPath(); g.ellipse(cx + w * 0.04, meioBaixo + abre * 0.15, w * 0.3, abre * 0.45, 0, 0, TAU); g.fill();
      g.restore();
      g.save(); g.strokeStyle = simples ? P.tinta : tinta; g.lineWidth = simples ? Math.max(4, pesoDe(E, 0.8)) : pesoDe(E, 0.65); g.lineJoin = 'round'; g.stroke(dentro); g.restore();
    } else {
      g.save(); g.strokeStyle = simples ? misturar(P.tinta, P.labios.sombra, 0.3) : tinta; g.lineCap = 'round';
      g.lineWidth = simples ? Math.max(5, pesoDe(E, 1)) : pesoDe(E, 0.85); g.stroke(linhaDaBoca); g.restore();
    }
    // covinhas do sorriso
    if (sorriso > 0.45 && !simples && E.linha) for (const s of [-1, 1]) pincelada(g, [[cx + s * (w / 2 + 2), my - sobe - 0.03 * hh], [cx + s * (w / 2 + 7), my - sobe + 0.005 * hh], [cx + s * (w / 2 + 3), my - sobe + 0.03 * hh]], pesoDe(E, 0.5), tinta, 0.7);
  }

  function desenharOculos(g, G, R, E, P) {
    const est = R.oculos.estilo; if (est === 'nenhum') return;
    const { cx, hw, hh } = G, { y, ex, ew, eh } = G.olhos;
    const lentes = [-1, 1].map(s => {
      const x = cx + s * ex, p = new Path2D();
      if (est === 'redondo') p.arc(x, y + eh * 0.05, ew * 0.66, 0, TAU);
      else if (est === 'quadrado') p.roundRect(x - ew * 0.74, y - eh * 1.15, ew * 1.48, eh * 2.3, ew * 0.18);
      else { // gatinho
        const pts = [[x - s * ew * 0.72, y - eh * 0.75], [x + s * ew * 0.1, y - eh * 1.05], [x + s * ew * 0.82, y - eh * 1.35], [x + s * ew * 0.68, y + eh * 0.6], [x + s * ew * 0.1, y + eh * 1.15], [x - s * ew * 0.6, y + eh * 0.85]];
        caminho(pts, true, p);
      }
      return { p, x, s };
    });
    const peso = Math.max(4, 0.022 * hh) * (E.linha === 'grossa' ? 1.5 : 1);
    g.save(); g.lineJoin = 'round'; g.lineCap = 'round';
    for (const l of lentes) {
      g.fillStyle = 'rgba(255,255,255,0.14)'; g.fill(l.p);
      if (E.brilho || E.olhos === 'completos') { g.save(); g.clip(l.p); g.strokeStyle = 'rgba(255,255,255,0.45)'; g.lineWidth = 5; g.beginPath(); g.moveTo(l.x - ew * 0.5, y + eh * 0.2); g.lineTo(l.x - ew * 0.05, y - eh * 0.9); g.stroke(); g.restore(); }
    }
    g.strokeStyle = E.linha === 'nanquim' || E.linha === 'grossa' || E.linha === 'pixel' ? P.tinta : P.oculos; g.lineWidth = E.linha === 'pixel' ? E.peso : peso;
    for (const l of lentes) g.stroke(l.p);
    const ponte = new Path2D(); ponte.moveTo(cx - ex + (est === 'redondo' ? ew * 0.66 : ew * 0.72), y - eh * 0.2); ponte.quadraticCurveTo(cx, y - eh * 0.6, cx + ex - (est === 'redondo' ? ew * 0.66 : ew * 0.72), y - eh * 0.2); g.stroke(ponte);
    for (const s of [-1, 1]) { const x0 = cx + s * (ex + ew * 0.7); g.beginPath(); g.moveTo(x0, y - eh * 0.5); g.lineTo(cx + s * (G.X(0.05) - cx) * 0.99, y - eh * 0.4); g.stroke(); }
    g.restore();
    void hw;
  }

  function texturaDoCabelo(g, G, R, E, P) {
    const { cx, cy, hw, hh } = G, tipo = G.textura, sem = R.semente, linha = linhaDe(E, P, P.cabelo);
    if (E.olhos === 'simples' && tipo !== 'trancas') return;
    g.save();
    if (tipo === 'crespo' || tipo === 'cachos') {
      const rnd = sorteio(sem + 50), n = tipo === 'crespo' ? 70 : 46;
      for (let i = 0; i < n; i++) {
        const a = rnd() * TAU, r = Math.sqrt(rnd()) * 1.4 * hw, x = cx + Math.cos(a) * r, y = cy - 0.3 * hh + Math.sin(a) * r * 0.9;
        const rr = 9 + rnd() * 9;
        g.strokeStyle = rnd() < 0.5 ? P.cabelo.sombra : rgba(P.cabelo.luz, 0.7); g.lineWidth = E.linha === 'nanquim' ? 1.6 : 2.6; g.lineCap = 'round';
        g.beginPath(); g.arc(x, y, rr, a, a + 3.6); g.stroke();
      }
    } else if (tipo === 'trancas') {
      const n = 13;
      for (let i = 0; i < n; i++) {
        const x0 = cx + mix(-1.25, 1.25, i / (n - 1)) * hw;
        g.strokeStyle = E.olhos === 'simples' ? P.cabelo.sombra : linha; g.lineWidth = E.olhos === 'simples' ? 3 : 1.8;
        for (let y = cy - 0.6 * hh; y < cy + 1.95 * hh; y += 16) { g.beginPath(); g.moveTo(x0 - 7, y); g.quadraticCurveTo(x0, y + 4, x0 + 7, y + 10); g.stroke(); }
      }
    } else {
      // mechas saindo da risca
      const [px, py] = G.risca || [cx, cy - 0.7 * hh];
      for (let i = 0; i < 7; i++) {
        const lado = i % 2 ? 1 : -1, k = (i + 1) / 8, alvoX = cx + lado * (0.55 + k * 0.6) * hw * 1.1, alvoY = cy - (0.5 - k * 0.7) * hh;
        pincelada(g, [[px + lado * 8, py + 6], [mix(px, alvoX, 0.5), cy - 0.95 * hh + k * 0.2 * hh], [alvoX, alvoY]], E.linha === 'nanquim' ? 2.2 : 3, linha, 0.55);
      }
    }
    g.restore();
  }

  function brilhoDoCabelo(g, G, E, P) {
    if (!(E.sombra === 'cel' || E.brilho) || E.aguada) return;
    const { cx, cy, hw, hh } = G;
    const pop = E.brilho === 'branco';
    g.save(); g.strokeStyle = pop ? 'rgba(255,255,255,0.7)' : rgba(P.cabelo.luz, 0.7); g.lineCap = 'round'; g.lineWidth = (pop ? 0.035 : 0.06) * hh;
    g.beginPath(); g.arc(cx - 0.05 * hw, cy - 0.15 * hh, 0.8 * hh, -2.45, pop ? -2.0 : -1.85); g.stroke(); g.restore();
  }

  // ---------------------------------------------------------------- o avatar inteiro, sem fundo, na caixa de 1000
  function avatarEmUnidades(g, R, E, P, op) {
    const G = montar(R, op, E.tremor || 0);
    const { cx, cy, hh } = G;
    const giro = num(op.giro, 0, -0.25, 0.25), piv = [cx, cy + 0.95 * hh];
    const naCabeca = fn => { g.save(); if (giro) { g.translate(piv[0], piv[1]); g.rotate(giro); g.translate(-piv[0], -piv[1]); } fn(); g.restore(); };
    const sem = R.semente;

    // 1. cabelo de trás (inteiro, atrás de tudo)
    naCabeca(() => {
      if (G.rabo) pintar(g, G.rabo, P.cabelo, E, P, { d: 22 });
      if (G.cabelo && !G.raspado) pintar(g, G.cabelo, P.cabelo, E, P, { d: 26, base: P.cabelo.sombra, sombra: sombraDe(P.cabelo.sombra, 0.2), semBrilho: true });
    });
    // 2. capuz, pescoço (com a sombra do queixo) e roupa
    if (G.roupa.capuz) pintar(g, G.roupa.capuz, P.roupa, E, P, { base: P.roupa.sombra, sombra: sombraDe(P.roupa.sombra, 0.2), d: 20 });
    if (G.roupa.pele) pintar(g, G.roupa.pele, P.pele, E, P, { d: 34 });
    pintar(g, G.pescoco, P.pele, E, P, { d: 22, semBrilho: true });
    naCabeca(() => { g.save(); g.clip(G.pescoco); if (E.sombra === 'hachura') hachura(g, deslocar(G.cabeca, 4, 0.12 * hh), P.tinta, 9, -0.85, 1.4, 4); else if (E.sombra === 'reticula') reticula(g, deslocar(G.cabeca, 4, 0.12 * hh), P.pele.sombra, 11, 0.44); else if (E.sombra) { g.fillStyle = P.pele.sombra; if (E.aguada) g.globalAlpha = 0.5; g.fill(deslocar(G.cabeca, 6, 0.13 * hh)); } g.restore(); });
    for (const r of G.roupa.partes) {
      const m = r.mat === 'detalhe' ? P.detalhe : P.roupa;
      pintar(g, r.forma, m, E, P, { d: 40, base: r.tom === 'sombra' ? m.sombra : m.base, sombra: r.tom === 'sombra' ? sombraDe(m.sombra, 0.18) : m.sombra, semente: sem + 7 });
      const lin = linhaDe(E, P, m), pf = pesoDe(E, 0.55);
      if (r.gola) { g.save(); g.strokeStyle = m.sombra; g.lineWidth = 0.05 * hh; g.lineCap = 'round'; g.stroke(caminho(r.gola, false)); g.restore(); if (E.linha) pincelada(g, r.gola, pf, lin, 0.8); }
      if (r.dobras) for (const d of r.dobras) pincelada(g, d, pf * 1.2, E.linha ? lin : m.sombra, 0.8);
      if (r.vista) pincelada(g, r.vista, pf, E.linha ? lin : m.sombra, 0.7);
      if (r.botoes) for (const y of r.botoes) { g.save(); g.fillStyle = E.linha ? lin : m.sombra; g.beginPath(); g.arc(cx + 0.06 * G.hw, y, 6, 0, TAU); g.fill(); g.restore(); }
      if (r.braco !== false && r.mat === 'roupa' && r.tom !== 'sombra') for (const s of [-1, 1]) pincelada(g, [[cx + s * 1.5 * G.hw, G.ys + 0.42 * hh], [cx + s * 1.6 * G.hw, G.ys + 0.8 * hh], [cx + s * 1.66 * G.hw, 1000]], pf * 1.1, E.linha ? lin : m.sombra, E.linha ? 0.6 : 0.9);
      if (r.cordoes) for (const c of r.cordoes) { pincelada(g, c, 7, P.detalhe.base); if (E.linha) pincelada(g, c, 2, lin, 0.6); }
    }
    if (G.roupa.colarinho) for (const a of G.roupa.colarinho.abas) { const m = G.roupa.colarinho.mat === 'detalhe' ? P.detalhe : P.roupa; pintar(g, poligono(a), m, E, P, { d: 10, base: m.luz, sombra: m.base, b: 4 }); }

    naCabeca(() => {
      // 3. orelhas e cabeça
      for (const o of G.orelhas) {
        pintar(g, o.forma, P.pele, E, P, { d: 14, semBrilho: true });
        if (E.linha || E.sombra) pincelada(g, o.dentro.map(([x, y]) => [x, y]), pesoDe(E, 0.55), E.linha ? linhaDe(E, P, P.pele) : P.pele.sombra, 0.8);
      }
      pintar(g, G.cabeca, P.pele, E, P, { d: 34, b: 8, semente: sem + 5 });
      // a sombra que o cabelo faz na testa
      if (G.cabelo && !G.raspado && E.sombra) {
        g.save(); g.clip(G.cabeca); g.translate(7, 0.06 * hh); g.clip(G.cabeloSemCoque); g.clip(foraDe(G.janela), 'evenodd');
        if (E.sombra === 'hachura') hachura(g, FORA, P.tinta, 8, -0.85, 1.4, 11); else if (E.sombra === 'reticula') reticula(g, FORA, P.pele.sombra, 10, 0.44); else { g.fillStyle = P.pele.sombra; if (E.aguada) g.globalAlpha = 0.5; g.fillRect(-100, -100, 1300, 1300); }
        g.restore();
      }
      // rubor, sardas e pinta
      const yb = G.nariz.y - 0.02 * hh;
      for (const s of [-1, 1]) {
        const x = cx + s * 0.56 * G.hw;
        g.save();
        if (E.sombra === 'reticula') reticula(g, elipse(x, yb, 0.22 * G.hw, 0.1 * hh), P.bochecha, 8, 0.45);
        else if (E.olhos === 'simples') { g.fillStyle = rgba(P.bochecha, 0.5); g.beginPath(); g.ellipse(x, yb, 0.16 * G.hw, 0.07 * hh, 0, 0, TAU); g.fill(); }
        else { const gr = g.createRadialGradient(x, yb, 2, x, yb, 0.24 * G.hw); gr.addColorStop(0, rgba(P.bochecha, E.aguada ? 0.35 : 0.42)); gr.addColorStop(1, rgba(P.bochecha, 0)); g.fillStyle = gr; g.beginPath(); g.ellipse(x, yb, 0.26 * G.hw, 0.13 * hh, 0, 0, TAU); g.fill(); }
        g.restore();
      }
      if (R.sardas) { const rnd = sorteio(sem + 60); g.save(); g.fillStyle = rgba(P.pele.sombra, 0.9); for (let i = 0; i < 34; i++) { const s = rnd() < 0.5 ? -1 : 1, x = cx + s * (0.12 + rnd() * 0.55) * G.hw, y = G.nariz.y - 0.16 * hh + rnd() * 0.16 * hh; g.beginPath(); g.arc(x, y, 2.2 + rnd() * 2, 0, TAU); g.fill(); } g.restore(); }
      if (R.pinta) { g.save(); g.fillStyle = sombraDe(P.pele.base, 0.55); g.beginPath(); g.arc(cx + R.pinta.x * G.hw, cy + R.pinta.y * hh, 5, 0, TAU); g.fill(); g.restore(); }
      // 4. barba
      if (G.barba) {
        const rala = G.estiloDaBarba === 'rala';
        g.save(); g.clip(unir(G.cabeca, deslocar(G.cabeca, 0, 0.06 * hh), elipse(cx, G.queixoY, 0.6 * G.hw, 0.16 * hh)));
        if (rala) {
          g.globalAlpha = 0.32; g.fillStyle = P.barba.base; g.fill(G.barba); g.globalAlpha = 1;
          const rnd = sorteio(sem + 70); g.fillStyle = rgba(P.barba.sombra, 0.55); g.clip(G.barba);
          for (let i = 0; i < 420; i++) { const x = cx + (rnd() * 2 - 1) * 1.05 * G.hw, y = cy + rnd() * 1.15 * hh; g.fillRect(x, y, 2.4, 2.4); }
        } else pintar(g, G.barba, P.barba, E, P, { d: 16, semBrilho: true, peso: E.peso * 0.7 });
        g.restore();
        if (!rala) { g.save(); g.clip(G.barba); for (let i = 0; i < 9; i++) pincelada(g, [[cx + (i - 4) * 0.2 * G.hw, cy + 0.72 * hh], [cx + (i - 4) * 0.22 * G.hw, cy + 0.86 * hh]], 2.2, P.barba.sombra, 0.5); g.restore(); }
      }
      // 5. olhos, sobrancelhas, nariz e boca
      const expr = EXPRESSOES[op.expressao || R.expressao] || EXPRESSOES.sorriso;
      const oo = { ...expr, ...op, sorriso: op.sorriso ?? expr.sorriso, boca: op.boca ?? expr.boca, forma: op.forma ?? expr.forma };
      for (const s of [-1, 1]) desenharOlho(g, G, R, E, P, s, oo);
      for (const s of [-1, 1]) desenharSobrancelha(g, G, R, E, P, s, oo);
      desenharNariz(g, G, R, E, P);
      desenharBoca(g, G, R, E, P, oo);
      // 6. brincos
      if (R.brincos !== 'nenhum') for (const o of G.orelhas) {
        const x = o.x + o.s * o.rx * 0.2, y = o.y + o.ry * 0.92;
        g.save(); g.lineWidth = 4; g.strokeStyle = P.brinco; g.fillStyle = P.brinco;
        if (R.brincos === 'argola') { g.beginPath(); g.arc(x, y + 14, 14, 0, TAU); g.stroke(); } else { g.beginPath(); g.arc(x, y, 6, 0, TAU); g.fill(); }
        if (E.linha === 'grossa' || E.linha === 'pixel') { g.strokeStyle = P.tinta; g.lineWidth = 2; g.stroke(); }
        g.restore();
      }
      // 7. cabelo da frente (o que não está na janela do rosto)
      if (G.cabelo) {
        g.save(); g.clip(foraDe(G.janela), 'evenodd');
        if (G.raspado) { g.globalAlpha = 0.55; g.fillStyle = misturar(P.cabelo.base, P.pele.base, 0.25); g.fill(G.cabelo); g.globalAlpha = 1; const rnd = sorteio(sem + 80); g.clip(G.cabelo); g.fillStyle = rgba(P.cabelo.sombra, 0.5); for (let i = 0; i < 500; i++) g.fillRect(cx + (rnd() * 2 - 1) * 1.1 * G.hw, cy - hh * 1.05 + rnd() * 1.1 * hh, 2.2, 2.2); }
        else {
          pintar(g, G.cabelo, P.cabelo, E, P, { d: 30, b: 8, semente: sem + 9 });
          g.save(); g.clip(G.cabelo); texturaDoCabelo(g, G, R, E, P); brilhoDoCabelo(g, G, E, P); g.restore();
          if (P.cabelo.mechas) {
            // luzes no cabelo: faixas largas e suaves que saem da risca e descem pelos lados
            const [px, py] = G.risca || [cx, cy - 0.7 * hh];
            g.save(); g.clip(G.cabelo);
            for (let i = 0; i < 6; i++) { const lado = i % 2 ? 1 : -1, k = 0.35 + Math.floor(i / 2) * 0.28; pincelada(g, [[px + lado * 10, py + 4], [cx + lado * k * 1.05 * G.hw, cy - 0.85 * hh], [cx + lado * (k + 0.35) * G.hw, cy + 0.1 * hh], [cx + lado * (k + 0.45) * G.hw, cy + 1.2 * hh]], 13, P.cabelo.mechas, 0.42); }
            g.restore();
          }
        }
        g.restore();
        // a borda do cabelo contra o rosto (linha da testa e lados), só onde há cabelo
        if (!G.raspado && E.linha) { g.save(); g.clip(G.cabeloSemCoque); contornar(g, G.janela, E, linhaDe(E, P, P.cabelo), E.peso * 0.8); g.restore(); }
        if (G.prendedor) pincelada(g, G.prendedor, 9, P.roupa.base);
      }
      // 8. óculos
      desenharOculos(g, G, R, E, P);
    });
    return G;
  }

  const EXPRESSOES = {
    neutro: { sorriso: 0.12, boca: 0, forma: 0.6 },
    sorriso: { sorriso: 0.5, boca: 0, forma: 0.6 },
    'sorriso-aberto': { sorriso: 0.85, boca: 0.32, forma: 1 },
    serio: { sorriso: 0, boca: 0, forma: 0.5 },
    surpresa: { sorriso: 0.1, boca: 0.6, forma: 0.15, sobe: 1 },
    falando: { sorriso: 0.3, boca: 0.45, forma: 0.6 },
  };

  // ---------------------------------------------------------------- fundos (em pixels da tela, no retângulo pedido)
  function fundo(g, E, P, R, area, caixa) {
    const { x, y, w, h } = area, u = caixa.tamanho / 1000, hx = caixa.x + 500 * u, hy = caixa.y + 430 * u, sem = R.semente;
    g.save(); g.beginPath(); g.rect(x, y, w, h); g.clip();
    const f = P.fundo;
    if (E.fundo === 'pintado') {
      const gr = g.createLinearGradient(0, y, 0, y + h); gr.addColorStop(0, luzDe(f, 0.35)); gr.addColorStop(1, sombraDe(f, 0.18)); g.fillStyle = gr; g.fillRect(x, y, w, h);
      const rnd = sorteio(sem + 100);
      for (let i = 0; i < 26; i++) {
        const px = x + rnd() * w, py = y + rnd() * h, c = rnd() < 0.5 ? luzDe(f, 0.5) : sombraDe(f, 0.12);
        g.save(); g.translate(px, py); g.rotate(-0.3 + rnd() * 0.25); g.fillStyle = rgba(c, 0.18 + rnd() * 0.12); g.beginPath(); g.ellipse(0, 0, (90 + rnd() * 180) * u, (18 + rnd() * 26) * u, 0, 0, TAU); g.fill(); g.restore();
      }
      const lz = g.createRadialGradient(hx - 60 * u, hy - 40 * u, 10 * u, hx, hy, 520 * u); lz.addColorStop(0, rgba('#fff3dc', 0.55)); lz.addColorStop(1, rgba('#fff3dc', 0)); g.fillStyle = lz; g.fillRect(x, y, w, h);
    } else if (E.fundo === 'geometrico') {
      g.fillStyle = f; g.fillRect(x, y, w, h);
      const [H, S, L] = paraHsl(f), claro = deHsl([H, S, Math.min(0.95, L + 0.12)]), acento = deHsl([H + 0.5, Math.max(0.35, S), lim(L, 0.45, 0.7)]);
      g.fillStyle = claro; g.beginPath(); g.arc(hx, hy + 60 * u, 360 * u, 0, TAU); g.fill();
      g.fillStyle = rgba(acento, 0.9); g.beginPath(); g.arc(hx - 330 * u, hy - 250 * u, 26 * u, 0, TAU); g.fill();
      g.strokeStyle = acento; g.lineWidth = 12 * u; g.beginPath(); g.arc(hx + 350 * u, hy - 180 * u, 40 * u, 0, TAU); g.stroke();
      g.fillStyle = rgba(sombraDe(f, 0.15), 0.9); for (let i = 0; i < 4; i++) for (let j = 0; j < 3; j++) { g.beginPath(); g.arc(hx + (280 + i * 26) * u, hy + (180 + j * 26) * u, 5 * u, 0, TAU); g.fill(); }
    } else if (E.fundo === 'papel') {
      g.fillStyle = '#f6f0e4'; g.fillRect(x, y, w, h);
      const rnd = sorteio(sem + 110); g.fillStyle = 'rgba(120,100,70,0.06)';
      for (let i = 0; i < 1400; i++) g.fillRect(x + rnd() * w, y + rnd() * h, 1.5 * u + 0.5, 1.5 * u + 0.5);
      const pts = []; for (let i = 0; i < 40; i++) { const a = i / 40 * TAU, r = (330 + ruido(i * 0.5, sem) * 40) * u; pts.push([hx + Math.cos(a) * r * 1.1, hy + 40 * u + Math.sin(a) * r]); }
      const mancha = caminho(pts); g.fillStyle = rgba(f, 0.55); g.fill(mancha); g.strokeStyle = rgba(sombraDe(f, 0.25), 0.35); g.lineWidth = 5 * u; g.stroke(mancha);
    } else if (E.fundo === 'pop') {
      const [H] = paraHsl(f), vivo = deHsl([H, 0.85, 0.62]), escuro = deHsl([H, 0.85, 0.5]);
      g.fillStyle = vivo; g.fillRect(x, y, w, h);
      g.fillStyle = rgba(escuro, 0.55); const n = 22; g.beginPath();
      for (let i = 0; i < n; i++) { const a0 = i / n * TAU, a1 = (i + 0.5) / n * TAU, R2 = Math.max(w, h) * 1.5; g.moveTo(hx, hy); g.lineTo(hx + Math.cos(a0) * R2, hy + Math.sin(a0) * R2); g.lineTo(hx + Math.cos(a1) * R2, hy + Math.sin(a1) * R2); g.closePath(); }
      g.fill();
      g.fillStyle = rgba(deHsl([H + 0.08, 0.9, 0.35]), 0.35); const passo = 22 * u; g.beginPath();
      for (let py = y; py < y + h + passo; py += passo) for (let px = x; px < x + w + passo; px += passo) { const k = lim((py - y) / h), r = passo * 0.45 * k; if (r < 0.5) continue; const ox = (Math.round((py - y) / passo) % 2) * passo / 2; g.moveTo(px + ox + r, py); g.arc(px + ox, py, r, 0, TAU); }
      g.fill();
    } else if (E.fundo === 'pixel') {
      g.fillStyle = f; g.fillRect(x, y, w, h);
      g.fillStyle = sombraDe(f, 0.12); const p = 1000 / E.pixel * u;
      for (let py = y + h * 0.78; py < y + h; py += p) for (let px = x; px < x + w; px += p) if ((Math.round(px / p) + Math.round(py / p)) % 2 === 0 || py > y + h * 0.9) g.fillRect(px, py, p, p);
      g.fillStyle = luzDe(f, 0.35); for (let i = 0; i < 6; i++) { const rnd = sorteio(sem + 120 + i); g.fillRect(x + Math.floor(rnd() * w / p) * p, y + Math.floor(rnd() * h * 0.5 / p) * p, p, p); }
    } else if (E.fundo === 'colagem') {
      g.fillStyle = '#ece3d1'; g.fillRect(x, y, w, h);
      const rnd = sorteio(sem + 130);
      // retícula num bloco de papel
      g.save(); g.translate(hx + 240 * u, hy - 300 * u); g.rotate(0.08); g.fillStyle = '#d8cdb8'; g.fillRect(-150 * u, -110 * u, 320 * u, 260 * u);
      g.fillStyle = 'rgba(40,34,30,0.55)'; for (let i = 0; i < 16; i++) for (let j = 0; j < 13; j++) { const r = (1 + j * 0.42) * u * 2.2; g.beginPath(); g.arc(-140 * u + i * 20 * u, -100 * u + j * 20 * u, r, 0, TAU); g.fill(); }
      g.restore();
      // papel colorido rasgado atrás da cabeça
      const pts = []; for (let i = 0; i < 70; i++) { const a = i / 70 * TAU, r = (300 + (rnd() - 0.5) * 22) * u; pts.push([hx - 10 * u + Math.cos(a) * r, hy + 10 * u + Math.sin(a) * r * 0.98]); }
      const [H, S] = paraHsl(f), papel = deHsl([H, Math.max(0.45, S), 0.58]);
      g.fillStyle = '#fbf8f1'; g.fill(poligono(pts.map(([px, py]) => [px + (px - hx) * 0.03, py + (py - hy) * 0.03])));
      g.fillStyle = papel; g.fill(poligono(pts));
      // faixa de papel escuro embaixo
      g.save(); g.translate(hx, y + h - 120 * u); g.rotate(-0.04); g.fillStyle = '#2d2a28'; g.fillRect(-700 * u, -30 * u, 1400 * u, 300 * u); g.restore();
      // grão
      g.fillStyle = 'rgba(60,50,40,0.07)'; for (let i = 0; i < 1600; i++) g.fillRect(x + rnd() * w, y + rnd() * h, 1.6 * u + 0.4, 1.6 * u + 0.4);
    } else { g.fillStyle = f; g.fillRect(x, y, w, h); }
    g.restore();
  }

  // ---------------------------------------------------------------- cena e desenho na tela
  function telaNova(w, h) {
    if (typeof OffscreenCanvas !== 'undefined') return new OffscreenCanvas(Math.max(1, Math.ceil(w)), Math.max(1, Math.ceil(h)));
    const c = document.createElement('canvas'); c.width = Math.max(1, Math.ceil(w)); c.height = Math.max(1, Math.ceil(h)); return c;
  }

  // o avatar na caixa (x, y, tamanho), num contexto qualquer
  function avatarNaCaixa(g, R, E, P, op) {
    g.save(); g.translate(op.x, op.y); g.scale(op.tamanho / 1000, op.tamanho / 1000);
    avatarEmUnidades(g, R, E, P, op);
    g.restore();
  }

  function corMaisPerto(lista, r, gg, b) {
    let melhor = lista[0], d0 = Infinity;
    for (const c of lista) { const d = (c[0] - r) ** 2 * 0.3 + (c[1] - gg) ** 2 * 0.59 + (c[2] - b) ** 2 * 0.11; if (d < d0) { d0 = d; melhor = c; } }
    return melhor;
  }
  function coresDaPaleta(P) {
    const s = new Set([P.tinta, '#ffffff', '#fdfaf4', P.fundo, sombraDe(P.fundo, 0.12), luzDe(P.fundo, 0.35), P.bochecha, P.iris, misturar(P.iris, '#120c0a', 0.6), P.sobrancelha, P.brinco, P.oculos, '#4a1f22', '#c4545c', '#f8f3ea']);
    for (const m of [P.pele, P.cabelo, P.barba, P.roupa, P.detalhe, P.labios]) { s.add(m.base); s.add(m.sombra); s.add(m.luz); }
    s.add(misturar(P.pele.base, P.bochecha, 0.5)); s.add(misturar(P.cabelo.base, P.pele.base, 0.25));
    return [...s].map(rgb);
  }
  // pixel art: desenha pequeno, prende cada ponto à paleta e amplia sem suavizar
  function pixelizar(g, area, desenhar, P, colunas, tamanhoDaCaixa) {
    const px = tamanhoDaCaixa / colunas, w = Math.ceil(area.w / px), h = Math.ceil(area.h / px);
    const t = telaNova(w, h), c = t.getContext('2d');
    c.save(); c.scale(1 / px, 1 / px); c.translate(-area.x, -area.y); desenhar(c); c.restore();
    const img = c.getImageData(0, 0, w, h), d = img.data, lista = coresDaPaleta(P);
    for (let i = 0; i < d.length; i += 4) {
      if (d[i + 3] < 110) { d[i + 3] = 0; continue; }
      const k = corMaisPerto(lista, d[i], d[i + 1], d[i + 2]); d[i] = k[0]; d[i + 1] = k[1]; d[i + 2] = k[2]; d[i + 3] = 255;
    }
    c.putImageData(img, 0, 0);
    g.save(); g.imageSmoothingEnabled = false; g.drawImage(t, area.x, area.y, w * px, h * px); g.restore();
  }
  // colagem: o avatar recortado em papel, com borda branca, meio dessaturado e com retícula de impressão
  function recortar(g, R, E, P, op) {
    const pad = op.tamanho * 0.06, W = op.tamanho + pad * 2;
    const t = telaNova(W, W), c = t.getContext('2d');
    avatarNaCaixa(c, R, E, P, { ...op, x: pad, y: pad });
    // retícula de impressão por cima (só onde há desenho)
    c.save(); c.globalCompositeOperation = 'source-atop'; c.fillStyle = 'rgba(30,24,20,0.1)'; const passo = Math.max(3, op.tamanho / 150);
    c.beginPath(); for (let yy = 0; yy < W; yy += passo) for (let xx = (Math.round(yy / passo) % 2) * passo / 2; xx < W; xx += passo) { c.moveTo(xx + passo * 0.28, yy); c.arc(xx, yy, passo * 0.28, 0, TAU); } c.fill(); c.restore();
    const borda = telaNova(W, W), b = borda.getContext('2d'), r = op.tamanho * 0.016;
    for (let i = 0; i < 24; i++) { const a = i / 24 * TAU; b.drawImage(t, Math.cos(a) * r, Math.sin(a) * r); }
    b.globalCompositeOperation = 'source-in'; b.fillStyle = '#fbf8f1'; b.fillRect(0, 0, W, W);
    g.save();
    g.translate(op.x + op.tamanho / 2, op.y + op.tamanho / 2); g.rotate(-0.035); g.translate(-op.x - op.tamanho / 2, -op.y - op.tamanho / 2);
    g.shadowColor = 'rgba(30,20,10,0.32)'; g.shadowBlur = op.tamanho * 0.02; g.shadowOffsetX = op.tamanho * 0.006; g.shadowOffsetY = op.tamanho * 0.012;
    g.drawImage(borda, op.x - pad, op.y - pad);
    g.shadowColor = 'transparent';
    g.filter = 'saturate(0.55) contrast(1.12)'; g.drawImage(t, op.x - pad, op.y - pad); g.filter = 'none';
    // fitas adesivas
    const fita = (fx, fy, ang, comp) => { g.save(); g.translate(fx, fy); g.rotate(ang); g.fillStyle = 'rgba(236,226,196,0.78)'; g.fillRect(-comp / 2, -op.tamanho * 0.022, comp, op.tamanho * 0.044); g.restore(); };
    const u = op.tamanho / 1000;
    fita(op.x + 175 * u, op.y + 735 * u, -0.6, 150 * u); fita(op.x + 830 * u, op.y + 735 * u, 0.55, 150 * u);
    g.restore();
  }

  function opcoesDaCaixa(op, w, h) {
    const tamanho = op.tamanho ?? Math.min(w, h);
    return { ...op, tamanho, x: op.x ?? (w - tamanho) / 2, y: op.y ?? h - tamanho };
  }

  /** Só o avatar (sem fundo), na caixa x, y, tamanho. Para usar dentro de uma animação. */
  function desenhar(g, receita, estilo = 'desenho-animado', op = {}) {
    const R = normalizar(receita), E = ESTILOS[estilo] || ESTILOS['desenho-animado'], P = paleta(R, E);
    const o = { x: 0, y: 0, tamanho: 1000, ...op };
    if (E.pixel) return pixelizar(g, { x: o.x, y: o.y, w: o.tamanho, h: o.tamanho }, c => avatarNaCaixa(c, R, E, P, o), P, E.pixel, o.tamanho);
    if (E.recorte) return recortar(g, R, E, P, o);
    avatarNaCaixa(g, R, E, P, o);
  }

  /** A cena: o fundo do estilo no retângulo inteiro (largura x altura) e o avatar na caixa. */
  function cena(g, receita, estilo = 'desenho-animado', op = {}) {
    const R = normalizar(receita), E = ESTILOS[estilo] || ESTILOS['desenho-animado'], P = paleta(R, E);
    const w = op.largura ?? g.canvas.width, h = op.altura ?? g.canvas.height, o = opcoesDaCaixa(op, w, h);
    if (op.fundoCor) P.fundo = hex(op.fundoCor);
    const area = { x: 0, y: 0, w, h };
    const tudo = c => { if (op.fundo !== false) fundo(c, E, P, R, area, o); if (E.recorte) recortar(c, R, E, P, o); else avatarNaCaixa(c, R, E, P, o); };
    if (E.pixel) return pixelizar(g, area, tudo, P, E.pixel, o.tamanho);
    tudo(g);
  }

  window.Avatar = { cena, desenhar, normalizar, ESTILOS: NOMES, NOMES_DOS_ESTILOS: Object.fromEntries(NOMES.map(n => [n, ESTILOS[n].nome])), EXPRESSOES: Object.keys(EXPRESSOES), PADRAO };
})();
