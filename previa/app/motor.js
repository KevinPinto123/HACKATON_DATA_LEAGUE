/* PREVIA · motor: corre el LightGBM ligero en el navegador (sin servidor, los datos no salen del equipo) */
(function (g) {
  "use strict";
  const sig = z => 1 / (1 + Math.exp(-z));
  const lg = p => { p = Math.min(1 - 1e-5, Math.max(1e-5, p)); return Math.log(p / (1 - p)); };
  const baja = (a, i, v) => {                       // ¿la fila va a la izquierda en el nodo i?
    if (v !== v) { if (a.d[i] !== 2) return a.d[i] === 1; v = 0; }
    return v <= a.t[i];
  };
  function Motor(m) {
    const A = m.arboles, K = m.cols.length;
    const crudo = (x, o = 0) => {
      let s = 0;
      for (let k = 0; k < A.length; k++) {
        const a = A[k]; let i = 0;
        while (i >= 0) i = baja(a, i, x[o + a.f[i]]) ? a.l[i] : a.r[i];
        s += a.h[-i - 1];
      }
      return s;
    };
    const aportes = (x, o = 0) => {                 // cuánto movió cada variable el puntaje (camino por cada árbol)
      const c = new Float64Array(K);
      for (const a of A) {
        let i = 0;
        while (i >= 0) {
          const j = baja(a, i, x[o + a.f[i]]) ? a.l[i] : a.r[i];
          c[a.f[i]] += (j >= 0 ? a.v[j] : a.h[-j - 1]) - a.v[i]; i = j;
        }
      }
      return c;
    };
    return { cols: m.cols, K, crudo, aportes, prob: (x, o) => sig(crudo(x, o)) };
  }

  /* CSV: separador , o ; y comillas. Devuelve {ids, x} con las columnas del modelo */
  const filaCSV = (l, sep) => {
    if (!l.includes('"')) return l.split(sep);
    const r = []; let c = "", q = false;
    for (let i = 0; i < l.length; i++) {
      const h = l[i];
      if (h === '"') { if (q && l[i + 1] === '"') { c += h; i++; } else q = !q; }
      else if (h === sep && !q) { r.push(c); c = ""; } else c += h;
    }
    r.push(c); return r;
  };
  async function leerCSV(texto, cols, avance) {
    const L = texto.replace(/^﻿/, "").split(/\r?\n/); while (L.length && !L[L.length - 1].trim()) L.pop();
    if (L.length < 2) throw Error("El archivo está vacío");
    const sep = (L[0].match(/;/g) || []).length > (L[0].match(/,/g) || []).length ? ";" : ",";
    const cab = filaCSV(L[0], sep).map(s => s.trim().toUpperCase()), pos = cols.map(c => cab.indexOf(c));
    const falta = cols.filter((c, i) => pos[i] < 0);
    if (falta.length) throw Error(`Faltan ${falta.length} columnas: ${falta.slice(0, 3).join(", ")}${falta.length > 3 ? "…" : ""}`);
    let pi = cab.indexOf("ID_REGISTRO"); if (pi < 0) pi = cab.findIndex(c => c.startsWith("ID")); 
    const n = L.length - 1, K = cols.length, x = new Float32Array(n * K), ids = new Array(n);
    for (let i = 0; i < n; i++) {
      const f = filaCSV(L[i + 1], sep); ids[i] = pi >= 0 && f[pi] ? f[pi].trim() : "F" + (i + 1);
      for (let j = 0; j < K; j++) { const s = (f[pos[j]] || "").trim(), v = s === "" ? NaN : Number(sep === ";" ? s.replace(",", ".") : s); x[i * K + j] = v; }
      if (avance && i % 4000 === 3999) await avance(i / n);
    }
    const ip = cab.indexOf("FECHA"); const fecha = ip >= 0 ? filaCSV(L[1], sep)[ip].trim() : "";
    return { ids, x, n, fecha };
  }

  /* Ruta: vecino más cercano + 2-opt + reubicación. pts[0] es la agencia; va y vuelve */
  const km = (a, b) => {                            // línea recta × 1.3 para aproximar calles
    const r = Math.PI / 180, dy = (b[0] - a[0]) * r, dx = (b[1] - a[1]) * r * Math.cos((a[0] + b[0]) / 2 * r);
    return 6371 * Math.hypot(dx, dy) * 1.3;
  };
  const largo = (P, o) => o.reduce((s, p, i) => s + km(P[p], P[o[(i + 1) % o.length]]), 0);
  function ruta(P) {
    const n = P.length, o = [0], libre = new Set([...Array(n).keys()].slice(1));
    while (libre.size) { const u = P[o[o.length - 1]]; let m = -1, d = 1e9; for (const j of libre) { const e = km(u, P[j]); if (e < d) { d = e; m = j; } } o.push(m); libre.delete(m); }
    let mejor = largo(P, o), sigue = true, r = o;
    while (sigue) {
      sigue = false;
      for (let i = 1; i < n; i++) for (let j = 1; j < n; j++) {
        if (i === j) continue;
        const c = i < j ? [...r.slice(0, i), ...r.slice(i, j + 1).reverse(), ...r.slice(j + 1)] : null;
        const s = r.filter((_, k) => k !== i); s.splice(j, 0, r[i]);
        for (const q of [c, s]) if (q) { const l = largo(P, q); if (l < mejor - 1e-9) { mejor = l; r = q; sigue = true; } }
      }
    }
    return r;
  }
  g.PREVIA = { Motor, leerCSV, ruta, largo, km, sig, lg };
})(typeof window !== "undefined" ? window : globalThis);
if (typeof module !== "undefined") module.exports = globalThis.PREVIA;
