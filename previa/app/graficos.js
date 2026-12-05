/* PREVIA · gráficos en SVG, sin librerías */
(function () {
  "use strict";
  const tip = document.getElementById("tip");
  const mostrar = (e, h) => {
    tip.innerHTML = h; tip.hidden = false;
    const r = tip.getBoundingClientRect();
    tip.style.left = Math.max(6, Math.min(innerWidth - r.width - 6, e.clientX + 14)) + "px";
    tip.style.top = Math.max(6, e.clientY - r.height - 12) + "px";
  };
  const ocultar = () => { tip.hidden = true; };
  const ancho = el => Math.max(260, el.clientWidth);
  const redondear = v => { const e = Math.pow(10, Math.floor(Math.log10(v))), m = v / e; return (m <= 1 ? 1 : m <= 2 ? 2 : m <= 2.5 ? 2.5 : m <= 5 ? 5 : 10) * e; };
  const conTip = (el, txt) => el.querySelectorAll("[data-k]").forEach(n => {
    n.onpointermove = e => mostrar(e, txt(+n.dataset.k)); n.onpointerleave = ocultar;
  });

  /* Curva con dos series (PREVIA y azar), cada una con 201 puntos de 0 a 100 %.
     o: {a, b, corte, tope, optimo, fy, fp, elegir, tip, aria} */
  function curva(el, o) {
    const W = ancho(el), H = o.alto || 330, m = { l: 58, r: 18, t: 18, b: 34 }, w = W - m.l - m.r, h = H - m.t - m.b;
    const todo = o.a.concat(o.b);
    let mx = o.tope || Math.max(...todo), mn = Math.min(0, ...todo);
    const paso = o.tope ? o.tope / 4 : redondear(Math.max(1e-9, mx - mn) / 4.2);
    mn = Math.floor(mn / paso + 1e-9) * paso; mx = Math.max(mn + paso, Math.ceil(mx / paso - 1e-9) * paso);
    const X = q => m.l + w * q / 100, Y = v => m.t + h * (1 - (v - mn) / (mx - mn)), N = o.a.length - 1;
    const val = (s, q) => { const t = q / 100 * N, i = Math.min(N - 1, Math.floor(t)); return s[i] + (s[i + 1] - s[i]) * (t - i); };
    const linea = (s, fin) => {
      let d = "";
      for (let i = 0; i <= N && 100 * i / N <= fin + 1e-9; i++) d += (i ? "L" : "M") + X(100 * i / N).toFixed(1) + " " + Y(s[i]).toFixed(1);
      return d + "L" + X(fin).toFixed(1) + " " + Y(val(s, fin)).toFixed(1);
    };
    let g = "";
    for (let v = mn; v <= mx + paso / 2; v += paso) {
      const cero = Math.abs(v) < paso / 1e6;
      g += `<line x1="${m.l}" x2="${W - m.r}" y1="${Y(v)}" y2="${Y(v)}" stroke="${cero ? "#C9D3DC" : "#EDF1F4"}"/><text x="${m.l - 9}" y="${Y(v) + 4}" text-anchor="end">${o.fy(cero ? 0 : v)}</text>`;
    }
    for (const q of [0, 25, 50, 75, 100]) g += `<text x="${X(q)}" y="${H - 10}" text-anchor="${q === 100 ? "end" : "middle"}">${q} %</text>`;
    const c = o.corte, px = X(c), pa = Y(val(o.a, c)), pb = Y(val(o.b, c)), y0 = Y(0), der = c > 72, od = o.optimo > 78;
    el.innerHTML = `<svg class="graf" viewBox="0 0 ${W} ${H}" height="${H}" role="img" aria-label="${o.aria}">
      <defs><linearGradient id="gr" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#10B981" stop-opacity=".30"/><stop offset="1" stop-color="#10B981" stop-opacity=".02"/></linearGradient></defs>${g}
      <path d="${linea(o.a, 100)}" fill="none" stroke="#A7DCC8" stroke-width="2"/>
      <path d="${linea(o.b, 100)}" fill="none" stroke="#A3B0BF" stroke-width="2" stroke-dasharray="5 5"/>
      <path d="${linea(o.a, c)}L${px} ${y0}L${X(0)} ${y0}Z" fill="url(#gr)"/>
      <path d="${linea(o.a, c)}" fill="none" stroke="#059669" stroke-width="3.5" stroke-linejoin="round"/>
      ${o.optimo != null ? `<line x1="${X(o.optimo)}" x2="${X(o.optimo)}" y1="${m.t}" y2="${m.t + h}" stroke="#047857" stroke-dasharray="2 4"/><text class="f w" x="${X(o.optimo) + (od ? -7 : 7)}" y="${m.t + h - 9}" text-anchor="${od ? "end" : "start"}">Óptimo ${o.optimo} %</text>` : ""}
      <line x1="${px}" x2="${px}" y1="${pa}" y2="${pb}" stroke="#059669" stroke-width="1.5"/>
      <circle cx="${px}" cy="${pb}" r="5" fill="#8797A8" stroke="#fff" stroke-width="2"/><circle cx="${px}" cy="${pa}" r="8" fill="#059669" stroke="#fff" stroke-width="3"/>
      <text class="f w" x="${px + (der ? -12 : 14)}" y="${der ? Math.max(14, pa - 14) : pa + 18}" text-anchor="${der ? "end" : "start"}" style="font-size:15px">${o.fp(val(o.a, c))}</text></svg>`;
    const s = el.firstChild;
    const q = e => { const r = s.getBoundingClientRect(); return Math.max(0, Math.min(100, ((e.clientX - r.left) * W / r.width - m.l) / w * 100)); };
    s.onpointermove = e => { const k = q(e); if (e.buttons && e.pointerType === "mouse") o.elegir(k); mostrar(e, o.tip(k, val(o.a, k), val(o.b, k))); };
    s.onpointerleave = ocultar; s.onclick = e => o.elegir(q(e)); s.style.cursor = "pointer";
  }

  /* Barras verticales (admite negativos). o: {v:[{n, y, ref}], fy, base, tip, aria}; ref = marca horizontal por barra */
  function barras(el, o) {
    const W = ancho(el), H = o.alto || 250, m = { l: 8, r: 8, t: 26, b: 28 }, w = W - m.l - m.r, h = H - m.t - m.b, n = o.v.length;
    const ys = o.v.map(d => d.y), mn = Math.min(0, ...ys), mx0 = Math.max(0, o.base || 0, ...o.v.map(d => Math.max(d.y, d.ref || 0))), rg = (mx0 - mn) || 1;
    const mx = mx0 + rg * .02, c = w / n, a = Math.min(58, c * .64), Y = v => m.t + h * (mx - v) / (mx - mn), y0 = Y(0);
    let g = `<line x1="${m.l}" x2="${W - m.r}" y1="${y0}" y2="${y0}" stroke="#D5DDE4"/>`;
    o.v.forEach((d, i) => {
      const x = m.l + c * i + (c - a) / 2, y = Y(d.y), yr = d.ref != null ? Y(d.ref) : y, neg = d.y < 0, hb = Math.abs(y0 - y);
      const barra = neg ? `<rect x="${x}" y="${y0}" width="${a}" height="${hb}" rx="3" fill="#E2956B"/>`
        : hb > 4 ? `<path d="M${x} ${y0}V${y + 4}q0 -4 4 -4h${a - 8}q4 0 4 4V${y0}Z" fill="#059669"/>` : `<rect x="${x}" y="${y}" width="${a}" height="${hb}" fill="#059669"/>`;
      g += `<g data-k="${i}"><rect x="${m.l + c * i}" y="0" width="${c}" height="${H}" fill="transparent"/>${barra}
        ${d.ref != null ? `<line x1="${x - 4}" x2="${x + a + 4}" y1="${yr}" y2="${yr}" stroke="#fff" stroke-width="6"/><line x1="${x - 4}" x2="${x + a + 4}" y1="${yr}" y2="${yr}" stroke="#0F172A" stroke-width="2.5" stroke-linecap="round"/>` : ""}
        <text class="f" x="${x + a / 2}" y="${neg ? y + 16 : Math.min(y, yr) - 8}" text-anchor="middle">${o.fy(d.y, c)}</text><text x="${x + a / 2}" y="${H - 8}" text-anchor="middle">${d.n}</text></g>`;
    });
    if (o.base != null) g += `<line x1="${m.l}" x2="${W - m.r}" y1="${Y(o.base)}" y2="${Y(o.base)}" stroke="#fff" stroke-width="4" opacity=".7"/><line x1="${m.l}" x2="${W - m.r}" y1="${Y(o.base)}" y2="${Y(o.base)}" stroke="#475569" stroke-width="2" stroke-dasharray="5 5"/>`;
    el.innerHTML = `<svg class="graf" viewBox="0 0 ${W} ${H}" height="${H}" role="img" aria-label="${o.aria}">${g}</svg>`;
    conTip(el, o.tip);
  }

  /* Dona con leyenda a la derecha (nombre, valor y %). o: {v:[{n, y}], fy, tip, aria} */
  const TONOS = ["#047857", "#10B981", "#6EE7B7", "#64748B", "#A3B0BF", "#1E293B", "#D1FAE5"];
  function dona(el, o) {
    const W = ancho(el), H = o.alto || 250, R = Math.min(H / 2 - 10, W * .2), r0 = R * .6, cx = R + 12, cy = H / 2;
    const tot = o.v.reduce((s, d) => s + Math.max(0, d.y), 0) || 1, P = (an, r) => [cx + r * Math.sin(an), cy - r * Math.cos(an)];
    let a0 = 0, g = "";
    o.v.forEach((d, i) => {
      const f = Math.max(0, d.y) / tot, a1 = a0 + Math.min(f, .99999) * 2 * Math.PI, gr = a1 - a0 > Math.PI ? 1 : 0, [x0, y0] = P(a0, R), [x1, y1] = P(a1, R), [x2, y2] = P(a1, r0), [x3, y3] = P(a0, r0);
      if (f > 0) g += `<g data-k="${i}"><path d="M${x0} ${y0}A${R} ${R} 0 ${gr} 1 ${x1} ${y1}L${x2} ${y2}A${r0} ${r0} 0 ${gr} 0 ${x3} ${y3}Z" fill="${TONOS[i % TONOS.length]}" stroke="#fff" stroke-width="2"/></g>`;
      a0 += f * 2 * Math.PI;
    });
    const lx = cx + R + 26, fila = Math.min(30, (H - 20) / Math.max(1, o.v.length)), ly = cy - fila * o.v.length / 2 + fila / 2;
    g += o.v.map((d, i) => `<g data-k="${i}" transform="translate(${lx} ${ly + i * fila})"><rect x="0" y="-10" width="${Math.max(10, W - lx - 6)}" height="${fila}" fill="transparent"/><rect x="0" y="-6" width="12" height="12" rx="3" fill="${TONOS[i % TONOS.length]}"/><text x="20" y="4">${d.n}</text><text class="f" x="${Math.max(120, W - lx - 6)}" y="4" text-anchor="end">${o.fy(d.y)} · ${Math.round(100 * Math.max(0, d.y) / tot)} %</text></g>`).join("");
    el.innerHTML = `<svg class="graf" viewBox="0 0 ${W} ${H}" height="${H}" role="img" aria-label="${o.aria}">${g}<text class="f" x="${cx}" y="${cy + 6}" text-anchor="middle" style="font-size:17px">${o.fy(tot)}</text></svg>`;
    conTip(el, o.tip);
  }

  /* Evolución con todos los puntos etiquetados. o: {v:[{n, y}], fy, tip, aria} */
  function linea(el, o) {
    const W = ancho(el), H = o.alto || 250, m = { l: 34, r: 34, t: 34, b: 30 }, w = W - m.l - m.r, h = H - m.t - m.b, n = o.v.length;
    const ys = o.v.map(d => d.y), mn = Math.min(...ys), mx = Math.max(...ys), X = i => m.l + w * i / Math.max(1, n - 1), Y = v => m.t + 8 + (h - 26) * (1 - (v - mn) / ((mx - mn) || 1));
    const d = o.v.map((p, i) => (i ? "L" : "M") + X(i) + " " + Y(p.y)).join("");
    el.innerHTML = `<svg class="graf" viewBox="0 0 ${W} ${H}" height="${H}" role="img" aria-label="${o.aria}">
      <defs><linearGradient id="ge" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#10B981" stop-opacity=".25"/><stop offset="1" stop-color="#10B981" stop-opacity="0"/></linearGradient></defs>
      <path d="${d}L${X(n - 1)} ${m.t + h}L${X(0)} ${m.t + h}Z" fill="url(#ge)"/><path d="${d}" fill="none" stroke="#059669" stroke-width="3" stroke-linejoin="round"/>
      ${o.v.map((p, i) => `<g data-k="${i}"><rect x="${X(i) - w / n / 2}" y="0" width="${w / n}" height="${H}" fill="transparent"/><circle cx="${X(i)}" cy="${Y(p.y)}" r="${i === n - 1 ? 7 : 5}" fill="#059669" stroke="#fff" stroke-width="2.5"/><text class="f w" x="${X(i)}" y="${Y(p.y) - 14}" text-anchor="middle">${o.fy(p.y)}</text><text x="${X(i)}" y="${H - 8}" text-anchor="middle">${p.n}</text></g>`).join("")}</svg>`;
    conTip(el, o.tip);
  }
  window.GRAF = { curva, barras, linea, dona, ocultar, tip: mostrar };
})();
