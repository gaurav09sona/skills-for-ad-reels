/*
 * Motion reel: motor de animação por tempo.
 *
 * Cada cena define window.CENA = { duracao, preparar(dados), quadro(t) }.
 * quadro(t) desenha a cena no segundo t, sempre do zero: o mesmo t dá sempre
 * o mesmo quadro. Isso permite renderizar quadro a quadro sem perder nada.
 *
 * Aberta direto no navegador, a cena toca em loop (pré-visualização).
 * Com ?render na URL, quem controla o tempo é o render.
 */
(function () {
  if (window.M) return;
  const M = {};

  M.limitar = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
  M.mix = (a, b, p) => a + (b - a) * p;

  M.curvas = {
    linear: (p) => p,
    suave: (p) => 1 - Math.pow(1 - p, 3),
    forte: (p) => 1 - Math.pow(1 - p, 5),
    vaivem: (p) => (p < 0.5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2),
    rebote: (p) => {
      const c1 = 1.70158, c3 = c1 + 1;
      return 1 + c3 * Math.pow(p - 1, 3) + c1 * Math.pow(p - 1, 2);
    },
    mola: (p) => (p === 0 || p === 1 ? p : Math.pow(2, -10 * p) * Math.sin((p * 10 - 0.75) * (2 * Math.PI) / 3) + 1),
  };

  /** Progresso de 0 a 1 entre ini e ini+dur, com curva. */
  M.prog = (t, ini, dur, curva = "suave") => M.curvas[curva](M.limitar((t - ini) / dur));

  /**
   * Entrada e saída de um elemento.
   * de: "baixo" | "cima" | "esquerda" | "direita" | "escala" | "nada"
   */
  M.entra = (el, t, ini, opc = {}) => {
    if (!el) return;
    const { dur = 0.5, de = "baixo", dist = 70, curva = "forte", sai = null, durSai = 0.35, escalaIni = 0.85 } = opc;
    let p = M.prog(t, ini, dur, de === "escala" ? "rebote" : curva);
    let op = M.limitar((t - ini) / (dur * 0.6));
    if (sai !== null) {
      const q = M.prog(t, sai, durSai, "vaivem");
      op *= 1 - q;
    }
    let tr = "";
    if (de === "baixo") tr = `translateY(${(1 - p) * dist}px)`;
    else if (de === "cima") tr = `translateY(${-(1 - p) * dist}px)`;
    else if (de === "esquerda") tr = `translateX(${-(1 - p) * dist}px)`;
    else if (de === "direita") tr = `translateX(${(1 - p) * dist}px)`;
    else if (de === "escala") tr = `scale(${M.mix(escalaIni, 1, p)})`;
    el.style.opacity = op;
    el.style.transform = tr;
  };

  /** Várias entradas em sequência, com intervalo. */
  M.cascata = (els, t, ini, passo = 0.12, opc = {}) => {
    Array.from(els).forEach((el, i) => M.entra(el, t, ini + i * passo, opc));
  };

  /** Texto sendo digitado. Devolve true quando terminou. */
  M.digitar = (el, texto, t, ini, porSegundo = 26, cursor = true) => {
    const n = Math.floor(M.limitar((t - ini) * porSegundo, 0, texto.length));
    const piscando = cursor && (n < texto.length || Math.floor(t * 2) % 2 === 0) && t >= ini;
    el.textContent = texto.slice(0, n) + (piscando ? "|" : "");
    return n >= texto.length;
  };

  /** Número subindo até o valor ("10h", "1.534", "R$ 2.500,50", "98%"). */
  M.contar = (el, valor, t, ini, dur = 1.1) => {
    const m = String(valor).match(/^(\D*?)(\d{1,3}(?:\.\d{3})+|\d+)(,\d+)?(.*)$/);
    if (!m || /\d/.test(m[4])) { el.textContent = valor; return; }
    const [, pre, inteiro, dec, suf] = m;
    const alvo = parseFloat(inteiro.replace(/\./g, "") + (dec ? "." + dec.slice(1) : ""));
    const casas = dec ? dec.length - 1 : 0;
    const p = M.prog(t, ini, dur, "forte");
    if (p >= 1) { el.textContent = valor; return; }
    const atual = alvo * p;
    let parte = casas ? Math.floor(atual) : Math.round(atual);
    let txt = String(parte);
    if (inteiro.includes(".")) txt = txt.replace(/\B(?=(\d{3})+(?!\d))/g, ".");
    if (casas) txt += "," + atual.toFixed(casas).split(".")[1];
    el.textContent = pre + txt + suf;
  };

  /** Divide o texto de um elemento em palavras (span.palavra). Use *assim* para destacar. */
  M.palavras = (el, texto) => {
    el.innerHTML = "";
    let marcando = false;
    texto.split(/\s+/).filter(Boolean).forEach((bruta) => {
      const abre = bruta.startsWith("*");
      const fecha = bruta.replace(/[.,;:!?]+$/, "").endsWith("*");
      const limpa = bruta.replace(/\*/g, "");
      const s = document.createElement("span");
      s.className = "palavra" + (marcando || abre ? " destaque" : "");
      s.textContent = limpa;
      el.appendChild(s);
      el.appendChild(document.createTextNode(" "));
      if (abre && !fecha) marcando = true;
      if (fecha) marcando = false;
    });
    return el.querySelectorAll(".palavra");
  };

  /** Diminui a fonte até o texto caber na largura do elemento e na altura máxima. */
  M.caber = (el, alturaMax = 9999, minimo = 48) => {
    let tam = parseFloat(getComputedStyle(el).fontSize);
    const palavras = el.querySelectorAll(".palavra");
    const largura = el.clientWidth;
    const estoura = () => {
      if (el.scrollHeight > alturaMax) return true;
      for (const p of palavras) if (p.offsetWidth > largura) return true;
      return el.scrollWidth > largura + 1;
    };
    while (estoura() && tam > minimo) {
      tam -= 4;
      el.style.fontSize = tam + "px";
    }
    return tam;
  };

  /** Números "aleatórios" que se repetem sempre iguais (mesma semente, mesma sequência). */
  M.aleatorio = (semente = 7) => {
    let a = semente >>> 0;
    return () => {
      a = (a + 0x6d2b79f5) >>> 0;
      let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  };

  /** Posição do centro de um elemento em pixels do palco (funciona na prévia em escala). */
  M.centro = (alvo, dx = 0, dy = 0) => {
    if (Array.isArray(alvo)) return [alvo[0] + dx, alvo[1] + dy];
    const el = typeof alvo === "string" ? M.$(alvo) : alvo;
    const palco = M.$(".palco");
    const rp = palco.getBoundingClientRect();
    const k = rp.width / 1080;
    const r = el.getBoundingClientRect();
    return [(r.left - rp.left + r.width / 2) / k + dx, (r.top - rp.top + r.height / 2) / k + dy];
  };

  /**
   * Cursor (seta) ou toque (dedo) que vai até elementos e clica.
   * passos: [{ t, alvo: elemento | seletor | [x, y], clique: true, dx, dy }]
   * opc: { tipo: "seta" | "toque", inicio: [x, y], some: segundos depois do último passo }
   * Chame no fim do quadro(t), depois de posicionar os elementos.
   */
  M.cursor = (t, passos, opc = {}) => {
    const tipo = opc.tipo || "seta";
    const id = "__cursor_" + tipo;
    let c = document.getElementById(id);
    if (!c) {
      c = document.createElement("div");
      c.id = id;
      c.style.cssText = "position:absolute;left:0;top:0;z-index:50;pointer-events:none;";
      c.innerHTML = tipo === "toque"
        ? '<div class="__onda" style="position:absolute;left:-60px;top:-60px;width:120px;height:120px;border-radius:50%;border:5px solid rgba(255,255,255,.9)"></div>' +
          '<div class="__ponta" style="position:absolute;left:-34px;top:-34px;width:68px;height:68px;border-radius:50%;background:rgba(255,255,255,.55);box-shadow:0 8px 24px rgba(0,0,0,.35)"></div>'
        : '<div class="__onda" style="position:absolute;left:-50px;top:-50px;width:100px;height:100px;border-radius:50%;background:rgba(223,172,22,.45)"></div>' +
          '<svg class="__ponta" width="66" height="66" viewBox="0 0 24 24" style="position:absolute;left:-6px;top:-4px;filter:drop-shadow(0 6px 10px rgba(0,0,0,.45))">' +
          '<path d="M4 2l15 11.5-6.6 1.1 4 7.2-3 1.6-4-7.3L4 21z" fill="#fff" stroke="#0a1513" stroke-width="1.4" stroke-linejoin="round"/></svg>';
      M.$(".palco").appendChild(c);
    }
    const pos = (p) => M.centro(p.alvo, p.dx || 0, p.dy || 0);
    const primeiro = passos[0];
    const inicio = opc.inicio || [1150, 1500];
    let ant = { t: primeiro.t - 1.0, xy: inicio }, prox = null;
    for (const p of passos) {
      if (p.t <= t) ant = { ...p, xy: pos(p) };
      else { prox = { ...p, xy: pos(p) }; break; }
    }
    let x = ant.xy[0], y = ant.xy[1];
    if (prox) {
      const mov = Math.min(0.75, Math.max(0.2, prox.t - ant.t - 0.15));
      const q = M.prog(t, prox.t - mov, mov, "vaivem");
      x = M.mix(ant.xy[0], prox.xy[0], q);
      y = M.mix(ant.xy[1], prox.xy[1], q);
    }
    const ultimo = passos[passos.length - 1];
    let op = M.limitar((t - (primeiro.t - 1.0)) / 0.3);
    if (t > ultimo.t + (opc.some ?? 0.8)) op *= 1 - M.limitar((t - ultimo.t - (opc.some ?? 0.8)) / 0.3);
    c.style.opacity = op;
    const dt = ant.clique ? t - ant.t : 9;
    const aperta = dt >= 0 && dt < 0.25 ? 1 - Math.sin((dt / 0.25) * Math.PI) * 0.18 : 1;
    c.style.transform = `translate(${x}px, ${y}px)`;
    c.querySelector(".__ponta").style.transform = `scale(${aperta})`;
    const onda = c.querySelector(".__onda");
    const r = dt >= 0 && dt < 0.5 ? dt / 0.5 : 1;
    onda.style.opacity = dt < 0.5 ? (1 - r) * 0.9 : 0;
    onda.style.transform = `scale(${0.3 + r * 1.2})`;
  };

  /** Registra o som de clique de cada passo do cursor (chame no preparar). */
  M.sonsDoCursor = (passos, som = "click", volume = 0.5) => passos.forEach((p) => p.clique && M.som(p.t, som, volume));

  /**
   * Faz um elemento "saltar" para a frente da tela, ampliado, e voltar.
   * opc: { escala, dur (tempo parado), destino: [x, y] do centro, escurecer }
   */
  M.saltar = (el, t, ini, opc = {}) => {
    if (!el) return;
    const { escala = 1.5, dur = 1.6, destino = [540, 900], escurecer = 0.6, chave = "x" } = opc;
    const palco = M.$(".palco");
    const idC = "__salto_" + chave, idF = "__fundo_" + chave;
    let clone = document.getElementById(idC), fundo = document.getElementById(idF);
    if (!clone) {
      fundo = document.createElement("div");
      fundo.id = idF;
      fundo.style.cssText = "position:absolute;inset:0;background:#000;z-index:40;opacity:0;pointer-events:none;";
      palco.appendChild(fundo);
      clone = el.cloneNode(true);
      clone.id = idC;
      clone.style.position = "absolute";
      clone.style.margin = "0";
      clone.style.zIndex = 41;
      clone.style.boxShadow = "0 40px 90px rgba(0,0,0,.55)";
      palco.appendChild(clone);
    }
    const ida = M.prog(t, ini, 0.55, "rebote");
    const volta = M.prog(t, ini + 0.55 + dur, 0.45, "vaivem");
    const p = ida * (1 - volta);
    const ativo = t >= ini && volta < 1;
    if (!ativo) {
      clone.style.opacity = 0;
      fundo.style.opacity = 0;
      el.style.visibility = "";
      return;
    }
    const rp = palco.getBoundingClientRect(), k = rp.width / 1080;
    const r = el.getBoundingClientRect();
    const w = r.width / k, h = r.height / k;
    const cx = (r.left - rp.left) / k + w / 2, cy = (r.top - rp.top) / k + h / 2;
    clone.style.width = w + "px";
    clone.style.left = M.mix(cx, destino[0], p) - w / 2 + "px";
    clone.style.top = M.mix(cy, destino[1], p) - h / 2 + "px";
    const esc = Math.max(1, Math.min(escala, 1000 / w));
    clone.style.transform = `scale(${M.mix(1, esc, p)})`;
    clone.style.opacity = 1;
    fundo.style.opacity = escurecer * M.limitar(p);
    el.style.visibility = "hidden";
  };

  /** Lista de sons da cena: { t, som, volume }. O render mistura no vídeo. */
  M.sons = [];
  M.som = (t, som, volume = 0.6) => M.sons.push({ t, som, volume });

  M.$ = (sel, raiz = document) => raiz.querySelector(sel);
  M.$$ = (sel, raiz = document) => raiz.querySelectorAll(sel);

  /** Aplica cores do estilo (dados.estilo) nas variáveis da página. */
  M.aplicarEstilo = (estilo = {}) => {
    const mapa = {
      fundo: "--fundo", fundo2: "--fundo-2", fundo3: "--fundo-3",
      texto: "--texto", destaque: "--destaque", destaque2: "--destaque-2",
      fonte_titulo: "--fonte-titulo", fonte_texto: "--fonte-texto",
    };
    for (const [k, v] of Object.entries(estilo)) {
      if (mapa[k]) document.documentElement.style.setProperty(mapa[k], k.startsWith("fonte") ? `"${v}", sans-serif` : v);
    }
  };

  window.M = M;

  // Pré-visualização: sem ?render, toca em loop.
  window.addEventListener("load", async () => {
    if (!window.CENA) return;
    if (document.fonts && document.fonts.ready) await document.fonts.ready;
    M.sons = [];
    M.aplicarEstilo((window.DADOS || {}).estilo || {});
    window.CENA.preparar && window.CENA.preparar(window.DADOS || {});
    window.__CENA_PRONTA__ = true;
    if (new URLSearchParams(location.search).has("render")) return;
    const ajustar = () => {
      const palco = document.querySelector(".palco");
      if (!palco) return;
      const k = Math.min(innerWidth / 1080, innerHeight / 1920);
      palco.style.transform = `scale(${k})`;
      palco.style.transformOrigin = "top left";
      document.body.style.width = `${1080 * k}px`;
      document.body.style.height = `${1920 * k}px`;
    };
    ajustar();
    addEventListener("resize", ajustar);
    const inicio = performance.now();
    const passo = () => {
      const dur = window.CENA.duracao || 5;
      const t = ((performance.now() - inicio) / 1000) % (dur + 0.8);
      window.CENA.quadro(Math.min(t, dur));
      requestAnimationFrame(passo);
    };
    requestAnimationFrame(passo);
  });
})();
