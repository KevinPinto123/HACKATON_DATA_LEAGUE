/* PREVIA · aplicación */
(function () {
  "use strict";
  const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const esc = s => String(s).replace(/[&<>"']/g, c => "&#" + c.charCodeAt(0) + ";");
  const nf = new Intl.NumberFormat("es-PE", { maximumFractionDigits: 0 }), menos = t => t.replace("-", "−");
  const ent = v => menos(nf.format(Math.round(v) || 0)), pct = (v, d = 0) => (v * 100).toFixed(d) + " %";
  const sol = v => (Math.round(v) < 0 ? "−" : "") + "S/ " + nf.format(Math.abs(Math.round(v)));
  const corto = v => {
    const a = Math.abs(v), s = v < 0 ? "−" : "", f = (x, d) => x.toFixed(d).replace(/\.0$/, "");
    return s + (a >= 1e6 ? f(a / 1e6, 1) + " M" : a >= 1e3 ? f(a / 1e3, 1) + " k" : Math.round(a));
  };
  const P = window.PREVIA, G = window.GRAF, MT = window.METRICAS, MO = P.Motor(window.MODELO), K = MO.K;
  const col = Object.fromEntries(MO.cols.map((c, i) => [c, i])), DEMO = window.CLIENTES.tipo === "demo";
  const CAP30 = MT.segmentos.find(s => s[0] === .3), T10 = MT.segmentos.find(s => s[0] === .1);

  /* ---------- iconos ---------- */
  const I = {
    obj: '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1"/>',
    camp: '<path d="M4 10v4h3l8 5V5L7 10H4Z"/><path d="M18.5 9a4 4 0 0 1 0 6"/>',
    res: '<path d="M5 20v-8M12 20V5M19 20v-5"/>',
    ayu: '<circle cx="12" cy="12" r="9"/><path d="M9.6 9.4a2.5 2.5 0 1 1 3.6 2.2c-.8.4-1.2 1-1.2 1.800M12 16.800v.1"/>',
    ple: '<path d="M13 7l-5 5 5 5M18 7l-5 5 5 5"/>',
    cre: '<rect x="3" y="6" width="18" height="13" rx="3"/><path d="M3 10.500h18M7 15h4"/>',
    est: '<path d="M12 3.500l2.600 5.400 5.900.8-4.300 4.100 1 5.900-5.200-2.800-5.200 2.800 1-5.900-4.300-4.100 5.900-.8L12 3.500Z"/>',
    ray: '<path d="M13 3 5 14h6l-1 7 8-11h-6l1-7Z"/>',
    sub: '<path d="M12 16V5M7.500 9.500 12 5l4.500 4.500M5 19.500h14"/>',
    baj: '<path d="M12 5v11M7.500 11.500 12 16l4.500-4.500M5 19.500h14"/>',
    bus: '<circle cx="11" cy="11" r="6.500"/><path d="m16 16 4 4"/>',
    fil: '<path d="M4 7h16M7 12h10M10 17h4"/>',
    vis: '<path d="M12 21s7-6 7-11.500a7 7 0 0 0-14 0C5 15 12 21 12 21Z"/><circle cx="12" cy="9.500" r="2.500"/>',
    lla: '<path d="M6 3.500h3l1.500 4.500-2 1.500a12 12 0 0 0 6 6l1.500-2 4.500 1.500v3a2 2 0 0 1-2 2A16 16 0 0 1 4 5.500a2 2 0 0 1 2-2Z"/>',
    wsp: '<path d="M4 20l1.200-4A8 8 0 1 1 8.200 19L4 20Z"/><path d="M9 8.500c0 3.600 2.900 6.500 6.500 6.500l.5-1.700-1.900-.9-.9.8a5 5 0 0 1-2.400-2.400l.8-.9-.9-1.900L9 8.500Z"/>',
    cor: '<rect x="3" y="5.500" width="18" height="13" rx="2.500"/><path d="m4 7.500 8 6 8-6"/>',
    ok: '<path d="m5 12.500 4.500 4.500L19 7.500"/>', x: '<path d="M6 6l12 12M18 6 6 18"/>',
    izq: '<path d="m14.500 6-6 6 6 6"/>', der: '<path d="m9.500 6 6 6-6 6"/>', pla: '<path d="M7 5v14l12-7L7 5Z"/>',
    aju: '<path d="M4 8h10M18 8h2M4 16h2M10 16h10"/><circle cx="16" cy="8" r="2"/><circle cx="8" cy="16" r="2"/>',
    sol: '<circle cx="12" cy="12" r="9"/><path d="M15 9.200c-.5-1.200-1.600-1.800-3-1.800-1.700 0-3 .9-3 2.300 0 3.200 6 1.600 6 4.800 0 1.400-1.300 2.300-3 2.300-1.500 0-2.700-.7-3.200-2M12 5.800v12.400"/>',
    rut: '<circle cx="6" cy="18.500" r="2"/><circle cx="18" cy="5.500" r="2"/><path d="M8 18.500h7.500a3.200 3.200 0 0 0 0-6.500h-7a3.200 3.200 0 0 1 0-6.500H16"/>',
    sal: '<path d="M9 4.500H6a2 2 0 0 0-2 2v11a2 2 0 0 0 2 2h3M16 8l4 4-4 4M20 12H9"/>',
    esc: '<path d="M12 3.500 5 6v5.500c0 4.500 3 7.500 7 9 4-1.500 7-4.500 7-9V6l-7-2.500Z"/><path d="m9 12 2.200 2.200L15.200 10"/>',
    mas: '<path d="M12 5v14M5 12h14"/>', doc: '<path d="M7 3.500h7l4 4V20a.800.800 0 0 1-.800.800H7a.800.800 0 0 1-.800-.800V4.300A.800.800 0 0 1 7 3.500Z"/><path d="M14 3.500V8h4M9.500 12.500h5M9.500 16h5"/>', dad: '<rect x="4" y="4" width="16" height="16" rx="4"/><path d="M9 9v.01M15 9v.01M12 12v.01M9 15v.01M15 15v.01"/>',
    bell: '<path d="M6 16.5V11a6 6 0 0 1 12 0v5.5l1.5 1.5h-15L6 16.5Z"/><path d="M10 20.5a2 2 0 0 0 4 0"/>', bot: '<rect x="4" y="7.5" width="16" height="12" rx="4"/><path d="M12 4v3.5M9 12.5v1M15 12.5v1M2 13v2.5M22 13v2.5"/>',
    env: '<path d="M4.5 12 20 4.5l-4.500 15-3.500-6.500L4.5 12Z"/><path d="m12 13 8-8.500"/>', usr: '<circle cx="12" cy="8.500" r="3.500"/><path d="M5 20a7 7 0 0 1 14 0"/>', cop: '<rect x="8" y="8" width="12" height="12" rx="2.500"/><path d="M16 8V6.500A2.500 2.500 0 0 0 13.500 4h-7A2.500 2.500 0 0 0 4 6.500v7A2.500 2.500 0 0 0 6.500 16H8"/>',
    his: '<circle cx="12" cy="12" r="8.500"/><path d="M12 7.500V12l3 2"/>', bas: '<path d="M5 7h14M10 7V5h4v2M7 7l1 13h8l1-13"/>'
  };
  const ic = n => `<svg class="i" viewBox="0 0 24 24" aria-hidden="true">${I[n]}</svg>`;
  const CAN = { visita: ["Visita", "vis"], llamada: ["Llamada", "lla"], whatsapp: ["WhatsApp", "wsp"], correo: ["Correo", "cor"] }, cnl = k => k === "whatsapp" ? "WhatsApp" : CAN[k][0].toLowerCase();

  /* ---------- estado guardado en este equipo ---------- */
  const LLAVE = "previa:" + window.CLIENTES.tipo;
  const BASE = {
    cfg: { asesor: "", banco: "tu banco", tel: "", mail: "" },
    sup: { cierre: 10, margen: 300, visita: 20, llamada: 6, whatsapp: .5, correo: .1 },   // supuestos editables en pantalla
    canal: "llamada", q: 30, modo: "mes", ver: "captura", camp: null,
    panel: [], envios: [], leidas: [], meta: 10, reglas: { ing: true, alta: true, camp: true, meta: true, corte: true },
    equipo: [["Ana Torres", "Asesora", "Norte"], ["Luis Rojas", "Asesor", "Centro"], ["María Quispe", "Asesora", "Sur"], ["Jorge Huamán", "Asesor", "Este"], ["Carla Mendoza", "Gerente", "Todas"]]
      .map(([n, rol, zona]) => ({ n, rol, zona, mail: n.toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "").replace(" ", ".") + "@banco.example", tel: "" }))   // personas ficticias: se editan en Notificaciones
  };
  let S; try { S = JSON.parse(localStorage.getItem(LLAVE)) || {}; } catch (e) { S = {}; }
  S = { ...BASE, ...S, cfg: { ...BASE.cfg, ...S.cfg }, sup: { ...BASE.sup, ...S.sup }, reglas: { ...BASE.reglas, ...S.reglas } };
  const guardar = () => { try { localStorage.setItem(LLAVE, JSON.stringify(S)); } catch (e) { /* sin espacio o modo privado: sigue en memoria */ } };
  let tAviso;
  const aviso = (t, mal) => { const a = $("#aviso"); a.textContent = t; a.className = "v" + (mal ? " mal" : ""); clearTimeout(tAviso); tAviso = setTimeout(() => a.className = "", mal ? 5200 : 2600); };

  /* ---------- cartera: siempre ordenada de mayor a menor probabilidad ---------- */
  let C;
  const b64 = (s, T) => { const b = atob(s), u = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) u[i] = b.charCodeAt(i); return new T(u.buffer); };
  function usar(c) {
    c.ac = new Float64Array(c.n + 1); for (let i = 0; i < c.n; i++) c.ac[i + 1] = c.ac[i] + c.p[i];
    c.total = c.ac[c.n]; c.a = Math.max(1, Math.round(c.n * .1)); c.m = Math.max(c.a, Math.round(c.n * .3)); c.mapa = null;
    C = c; F.pag = 0; F.sel.clear(); if (typeof AG !== "undefined") AG.msgs.length = 0;
  }
  function inicial() {
    const d = window.CLIENTES, ids = b64(d.ids, Uint32Array);
    usar({ n: d.n, id: i => d.pref + ids[i], p: b64(d.p, Float32Array), x: b64(d.x, Float32Array), cambio: b64(d.cambio, Uint8Array), corte: "setiembre 2025", vivo: false });
  }
  const V = (i, c) => C.x[i * K + col[c]], TXP = { todas: "Todas", alta: "Alta", media: "Media", baja: "Baja" };
  const prio = i => i < C.a ? "alta" : i < C.m ? "media" : "baja";
  const canalDe = i => i < C.a * .1 ? "visita" : i < C.a ? "llamada" : i < C.m ? "whatsapp" : "correo";
  const buscarId = id => { if (!C.mapa) { C.mapa = new Map(); for (let i = 0; i < C.n; i++) C.mapa.set(C.id(i), i); } return C.mapa.get(id); };

  const u1 = (v, s, p) => ent(v) + " " + (Math.round(v) === 1 ? s : p), mes = v => u1(v, "mes", "meses"), por = v => Math.round(v) + " %";
  const NOM = {
    MTOUSO_TARJETA_RCC: ["Uso de tarjetas", sol], NROENT_DIR_CONSUMO_RCC_3M: ["Entidades con consumo", ent],
    PROM_INC_RCC_ULT60M: ["Aumento promedio de deuda", sol], NROENT_USO_TARJ_RCC: ["Tarjetas en uso", v => u1(v, "entidad", "entidades")],
    MESES_PENDIENTES_MAX: ["Le falta por pagar", mes], SOW_ENT: ["Deuda que tiene contigo", por], SALCAP_TOT_RCC: ["Deuda total", sol],
    RATIOSALDO_RCC_3M: ["Deuda vs hace 3 meses", por], INGRESO: ["Ingreso", sol], NROENT_TOT_RCC: ["Entidades con deuda", ent],
    NRO_DESEMBOLSOS_ENT_ULT60M: ["Créditos en 5 años", ent], PLAZO_PROM_MESES_ENT: ["Plazo promedio", mes],
    SALDO_CONVENIO_PROM_RCC_ULT12M: ["Deuda por convenio", sol], AVANCE_MONTO_MAX: ["Avance de pago", por],
    PLAZO_MESES_MIN_ORI: ["Plazo original mínimo", v => mes(v / 30.4)], MESES_VIG_CREORI_MIN: ["Último crédito", v => "hace " + mes(v)],
    TASA_MIN_ENT: ["Tasa mínima", v => v.toFixed(1) + " %"], ANTIGUEDAD_PRIMER_DESEM_ENT: ["Cliente desde hace", v => v >= 24 ? Math.floor(v / 12) + " años" : mes(v)],
    SALDO_VIGENTE: ["Saldo contigo", sol], SALDO_CONSUMO_PROM_RCC_ULT3M: ["Deuda de consumo", sol]
  };
  const valor = (c, v) => v !== v ? "sin dato" : NOM[c][1](v);
  const nuevo = i => C.cambio && C.cambio[i];
  function factores(i) {
    const a = MO.aportes(C.x, i * K), r = MO.cols.map((c, j) => ({ n: NOM[c][0], v: valor(c, C.x[i * K + j]), a: a[j] }));
    if (nuevo(i)) r.push({ n: "Actualizó su ingreso", v: "este mes", a: P.lg(C.p[i]) - P.lg((C.p[i] - .9) / .09), regla: true });   // regla del modelo final
    return r.sort((x, y) => Math.abs(y.a) - Math.abs(x.a));
  }
  const claveDe = i => { const f = factores(i).filter(x => !x.regla); return (i < C.m && f.find(x => x.a > 0)) || f[0]; };
  const oferta = i => V(i, "NROENT_TOT_RCC") >= 3 ? ["Unificar pagos", "juntar tus pagos en una sola cuota"]
    : V(i, "MTOUSO_TARJETA_RCC") > 1500 ? ["Tarjeta a cuotas", "pasar tu tarjeta a cuotas fijas"]
    : V(i, "MESES_PENDIENTES_MAX") <= 6 ? ["Renovación", "renovar tu crédito"] : ["Crédito nuevo", "un crédito con cuota fija a tu medida"];

  /* ---------- contacto: abre el canal con el texto listo; enviar lo decide la persona ---------- */
  const mensaje = i => `Hola${S.cfg.asesor ? ", soy " + S.cfg.asesor : ""}, te escribo de ${S.cfg.banco || "tu banco"}. Tenemos una propuesta para ${oferta(i)[1]}. ¿Te llamo hoy o prefieres mañana?`;
  const cel = () => { const t = S.cfg.tel.replace(/\D/g, ""); return t.length === 9 ? "51" + t : t; };
  const abrir = (u, nueva = true) => { const a = document.createElement("a"); a.href = u; if (nueva) { a.target = "_blank"; a.rel = "noopener noreferrer"; } a.click(); };
  function contactar(canal, i) {
    const m = encodeURIComponent(mensaje(i));
    if (canal === "correo") return abrir(`https://mail.google.com/mail/?view=cm&fs=1&to=${encodeURIComponent(S.cfg.mail)}&su=${encodeURIComponent("Una propuesta para ti")}&body=${m}`);
    if (canal === "whatsapp") return abrir(`https://wa.me/${cel()}?text=${m}`);
    if (!cel()) { aviso("Escribe un teléfono en Contacto de prueba", true); return S.camp ? irEjecutar(true) : null; }
    abrir("tel:+" + cel(), false); aviso("Llamando con tu softphone");
  }
  function bajar(nombre, filas) {
    const q = v => /[",\n;]/.test(v) ? '"' + String(v).replace(/"/g, '""') + '"' : v;
    const u = URL.createObjectURL(new Blob(["﻿" + filas.map(f => f.map(q).join(",")).join("\r\n")], { type: "text/csv;charset=utf-8" }));
    const a = document.createElement("a"); a.href = u; a.download = nombre; a.click(); setTimeout(() => URL.revokeObjectURL(u), 4000);
    aviso(u1(filas.length - 1, "fila exportada", "filas exportadas"));
  }
  function anim(ms, paso, fin) {
    if (matchMedia("(prefers-reduced-motion:reduce)").matches) { paso(1); if (fin) fin(); return () => {}; }
    let vivo = true, t0 = null;
    const f = t => { if (!vivo) return; if (t0 === null) t0 = t; const k = Math.min(1, (t - t0) / ms); paso(k); if (k < 1) requestAnimationFrame(f); else if (fin) fin(); };
    requestAnimationFrame(f); return () => { vivo = false; };
  }
  const rango = r => r.style.setProperty("--q", (r.value - r.min) / (r.max - r.min) * 100 + "%");
  const FMT = { ent, pct: v => pct(v), x: v => v.toFixed(1) + "×", sol, auc: v => v.toFixed(3), pts: v => v.toFixed(1) + " pts" }, PREV = new Map();
  const kpi = (icn, e, v, s, h, tip) => `<div class="tarj kpi${h ? " h" : ""}"${tip ? ` data-tip="${esc(tip)}"` : ""}><div class="e">${ic(icn)}${e}${tip ? '<span class="nf" aria-hidden="true">?</span>' : ""}</div>${Array.isArray(v) ? `<div class="v num" data-n="${v[0]}" data-f="${v[1]}" data-k="${esc(e)}">${FMT[v[1]](v[0])}</div>` : `<div class="v num">${v}</div>`}<div class="s">${s}</div></div>`;
  function animar(r) {   // las cifras suben desde su valor anterior; el texto de ayuda sale al pasar el mouse
    $$(".v[data-n]", r).forEach(el => {
      const k = el.dataset.k, b = +el.dataset.n, a = PREV.has(k) ? PREV.get(k) : 0, f = FMT[el.dataset.f]; PREV.set(k, b);
      if (a !== b) anim(700, t => { if (el.isConnected) el.textContent = f(a + (b - a) * (1 - (1 - t) ** 3)); });
    });
    $$("[data-tip]", r).forEach(el => { el.onpointermove = e => G.tip(e, el.dataset.tip); el.onpointerleave = G.ocultar; });
  }
  const marcar = (cont, b) => $$(cont + " button").forEach(c => c.setAttribute("aria-pressed", c === b));
  const pares = (id, ops, act) => `<div class="seg" id="${id}">${ops.map(([k, t, i]) => `<button data-k="${k}" aria-pressed="${k === act}">${i ? ic(i) : ""}${t}</button>`).join("")}</div>`;

  /* ================= 1. OPORTUNIDADES ================= */
  const F = { pr: "alta", q: "", pmin: 0, ing: 0, deu: 0, ent: 1, cam: false, ab: false, ord: "p", as: false, pag: 0, sel: new Set(), idx: [] }, POR = 10;
  const VORD = { p: i => C.p[i], ing: i => V(i, "INGRESO"), deu: i => V(i, "SALCAP_TOT_RCC") };
  function filtrar() {
    const r = [], q = F.q.trim().toUpperCase(), d = F.pr === "media" ? C.a : F.pr === "baja" ? C.m : 0, h = F.pr === "alta" ? C.a : F.pr === "media" ? C.m : C.n;
    for (let i = d; i < h; i++) {
      if (C.p[i] < F.pmin) break;
      if (F.ing && !(V(i, "INGRESO") >= F.ing)) continue;
      if (F.deu && !(V(i, "SALCAP_TOT_RCC") >= F.deu)) continue;
      if (F.ent > 1 && !(V(i, "NROENT_TOT_RCC") >= F.ent)) continue;
      if (F.cam && !(C.cambio && C.cambio[i])) continue;
      if (q && !C.id(i).toUpperCase().includes(q)) continue;
      r.push(i);
    }
    if (F.ord !== "p" || F.as) {
      const f = VORD[F.ord], s = F.as ? 1 : -1;
      r.sort((a, b) => { const x = f(a), y = f(b); if (x !== x) return y !== y ? a - b : 1; if (y !== y) return -1; return s * (x - y) || a - b; });
    }
    F.idx = r;
  }
  function vOportunidades(v) {
    const des = (k, t, mx, st, mn = 0) => `<label class="c">${t} <output></output><input type="range" data-f="${k}" min="${mn}" max="${mx}" step="${st}" value="${F[k]}"></label>`;
    v.innerHTML = `<div class="cab"><div><h1>Oportunidades</h1><p class="sua">Corte ${esc(C.corte)}${C.vivo ? ' <span class="et media" title="Modelo ligero de 20 variables que corre en el navegador (AUC ${window.MODELO.auc}); no es el ensamble final.">Calculado en vivo · modelo ligero</span>' : DEMO ? ' <span class="et sim">Clientes ficticios</span>' : ""}</p></div>
      ${C.vivo ? '<button class="b" id="volver">Volver al inicial</button>' : ""}<button class="b" id="subir">${ic("sub")}Actualizar mes</button><button class="b" id="exp">${ic("baj")}Exportar</button></div>
      <div class="vis-cab" id="vc"></div><div class="kpis" id="kv"></div>
      <div class="tarj"><div class="fila"><div class="busca">${ic("bus")}<input type="search" id="q" placeholder="Buscar cliente" aria-label="Buscar cliente" value="${esc(F.q)}"></div>
        ${pares("pr", ["todas", "alta", "media", "baja"].map(k => [k, TXP[k]]), F.pr)}<button class="b ch esp" id="bf" aria-expanded="${F.ab}" aria-controls="fil">${ic("fil")}<span></span></button></div>
      <div class="filtros${F.ab ? " ab" : ""}" id="fil"><div><div class="d">${des("pmin", "Probabilidad mínima", .9, .05)}${des("ing", "Ingreso mínimo", 10000, 250)}${des("deu", "Deuda mínima", 100000, 2500)}${des("ent", "Entidades con deuda", 6, 1, 1)}
        <label><input type="checkbox" id="fc" ${F.cam ? "checked" : ""} ${C.cambio ? "" : "disabled"}> Actualizó su ingreso</label><div><button class="b ch" id="limpia">Limpiar filtros</button></div></div></div></div>
      <div id="tb"></div></div>`;
    $("#subir").onclick = () => $("#archivo").click();
    if (C.vivo) $("#volver").onclick = () => { inicial(); pintar(); };
    $("#exp").onclick = () => {
      const l = F.sel.size ? [...F.sel].sort((a, b) => a - b) : F.idx; if (!l.length) return aviso("No hay clientes para exportar", true);
      bajar("previa_oportunidades.csv", [["orden", "cliente", "probabilidad", "prioridad", "canal", "oferta"]].concat(l.map(i => [i + 1, C.id(i), C.p[i].toFixed(4), TXP[prio(i)], CAN[canalDe(i)][0], oferta(i)[0]])));
    };
    const re = () => { F.pag = 0; filtrar(); tabla(); };
    $("#q").oninput = e => { F.q = e.target.value; re(); };
    $$("#pr button").forEach(b => b.onclick = () => { F.pr = b.dataset.k; marcar("#pr", b); re(); });
    $("#bf").onclick = () => { F.ab = !F.ab; $("#fil").classList.toggle("ab", F.ab); $("#bf").setAttribute("aria-expanded", F.ab); };
    const TF = { pmin: x => pct(x), ing: sol, deu: sol, ent: x => x + " o más" }, po = r => { rango(r); r.parentNode.querySelector("output").textContent = TF[r.dataset.f](+r.value); };
    $$("#fil input[type=range]").forEach(r => { po(r); r.oninput = () => { F[r.dataset.f] = +r.value; po(r); re(); }; });
    $("#fc").onchange = e => { F.cam = e.target.checked; re(); };
    $("#limpia").onclick = () => { Object.assign(F, { pmin: 0, ing: 0, deu: 0, ent: 1, cam: false, q: "", pr: "todas", pag: 0 }); pintar(); };
    filtrar(); tabla();
  }
  function tabla() {
    const t = $("#tb"), n = F.idx.length, np = Math.max(1, Math.ceil(n / POR)); F.pag = Math.max(0, Math.min(F.pag, np - 1));
    const vis = F.idx.slice(F.pag * POR, F.pag * POR + POR), act = (F.pmin > 0) + (F.ing > 0) + (F.deu > 0) + (F.ent > 1) + F.cam;
    $("#bf span").textContent = "Filtros" + (act ? " · " + act : ""); flota();
    if (!n) { t.innerHTML = `<div class="vacio">${ic("bus")}<h2>Sin clientes con esos filtros</h2></div>`; return; }
    const th = (k, x) => `<button data-o="${k}" aria-pressed="${F.ord === k}">${x}${F.ord === k ? (F.as ? " ↑" : " ↓") : ""}</button>`;
    t.innerHTML = `<div class="tabla"><table><thead><tr><th><input type="checkbox" id="todos" aria-label="Seleccionar página" ${vis.every(i => F.sel.has(i)) ? "checked" : ""}></th><th>Cliente</th><th>${th("p", "Probabilidad")}</th><th>Prioridad</th><th>Factor clave</th><th class="n">${th("ing", "Ingreso")}</th><th class="n">${th("deu", "Deuda total")}</th><th>Canal</th></tr></thead><tbody>${vis.map(i => {
      const f = claveDe(i), c = CAN[canalDe(i)], id = esc(C.id(i)), s = F.sel.has(i);
      return `<tr data-i="${i}" tabindex="0" class="${s ? "sel" : ""}"><td><input type="checkbox" aria-label="Seleccionar ${id}" ${s ? "checked" : ""}></td><td><b>${id}</b></td><td><div class="pb num" style="--w:${C.p[i] * 100}%"><i></i>${pct(C.p[i])}</div></td><td><span class="et ${prio(i)}">${TXP[prio(i)]}</span>${nuevo(i) ? '<span class="et nue" title="Actualizó su ingreso este mes">Ingreso nuevo</span>' : ""}</td><td><span class="sua">${f.n}</span> <b>${f.v}</b></td><td class="n num">${valor("INGRESO", V(i, "INGRESO"))}</td><td class="n num">${valor("SALCAP_TOT_RCC", V(i, "SALCAP_TOT_RCC"))}</td><td><span class="can">${ic(c[1])}${c[0]}</span></td></tr>`;
    }).join("")}</tbody></table></div><div class="pag"><span class="num">${ent(F.pag * POR + 1)}–${ent(Math.min(n, F.pag * POR + POR))} de ${ent(n)}</span><button class="b ic esp" id="ant" aria-label="Anterior" ${F.pag ? "" : "disabled"}>${ic("izq")}</button><button class="b ic" id="sig" aria-label="Siguiente" ${F.pag < np - 1 ? "" : "disabled"}>${ic("der")}</button></div>`;
    $("#ant").onclick = () => { F.pag--; tabla(); }; $("#sig").onclick = () => { F.pag++; tabla(); };
    $$("th button", t).forEach(b => b.onclick = () => { const k = b.dataset.o; F.as = F.ord === k ? !F.as : false; F.ord = k; F.pag = 0; filtrar(); tabla(); });
    $("#todos").onchange = e => { vis.forEach(i => e.target.checked ? F.sel.add(i) : F.sel.delete(i)); tabla(); };
    $$("tbody tr", t).forEach(r => {
      const i = +r.dataset.i, b = $("input", r); r.firstChild.onclick = e => e.stopPropagation();
      b.onchange = () => { if (b.checked) F.sel.add(i); else F.sel.delete(i); r.classList.toggle("sel", b.checked); $("#todos").checked = vis.every(j => F.sel.has(j)); flota(); };
      r.onclick = () => ficha(i); r.onkeydown = e => { if (e.key === "Enter" && e.target === r) ficha(i); };
    });
  }
  function kpisVista() {   // las 4 tarjetas siguen a los filtros y a la selección
    const k = $("#kv"); if (!k) return;
    const sel = F.sel.size > 0, l = sel ? [...F.sel] : F.idx, n = l.length, tasa = C.total / C.n;
    let s = 0; for (const i of l) s += C.p[i]; const ex = n ? s / n : 0;
    const act = (F.pmin > 0) + (F.ing > 0) + (F.deu > 0) + (F.ent > 1) + F.cam + !!F.q.trim();
    const que = sel ? "los clientes seleccionados" : F.pr === "todas" ? (act ? "los clientes filtrados" : "toda la cartera") : "la prioridad " + TXP[F.pr].toLowerCase() + (act ? " con filtros" : "");
    $("#vc").innerHTML = `<span>Si contactas a <b>${que}</b> · <b class="num">${ent(n)}</b> de ${ent(C.n)} clientes</span>`;
    k.innerHTML = kpi("cre", "Créditos esperados", [s, "ent"], `entre <b>${ent(n)}</b> clientes`, 1, "Suma de las probabilidades: cuántos de estos clientes tomarían un crédito el próximo mes.")
      + kpi("obj", "Éxito por contacto", [ex, "pct"], n ? `<b>1 de cada ${Math.max(1, Math.round(1 / Math.max(ex, 1e-9)))}</b> toma crédito` : "sin clientes", 0, "De cada 100 contactos, cuántos terminan en crédito.")
      + kpi("est", "Captas del mes", [C.total ? s / C.total : 0, "pct"], `de <b>${ent(C.total)}</b> créditos esperados`, 0, "Qué parte de todos los créditos del mes está en este grupo.")
      + kpi("ray", "Mejor que al azar", [tasa ? ex / tasa : 0, "x"], `al azar: <b>${pct(tasa)}</b> de éxito`, 0, "Cuántas veces más créditos por contacto que llamando sin orden.");
    animar(k);
  }
  function flota() {
    kpisVista(); const f = $("#flota"), n = F.sel.size; f.hidden = !n || ruta() !== "oportunidades"; if (f.hidden) return;
    f.innerHTML = `<span><b class="num">${ent(n)}</b> seleccionado${n > 1 ? "s" : ""}</span><button class="b p ch">${ic("camp")}Crear campaña</button><button class="x" aria-label="Quitar selección">${ic("x")}</button>`;
    $(".b", f).onclick = () => crear([...F.sel].sort((a, b) => a - b)); $(".x", f).onclick = () => { F.sel.clear(); tabla(); };
  }

  /* ---------- ficha del cliente ---------- */
  let vuelta = null; const LAR = 2 * Math.PI * 52;
  const anillo = p => `<svg viewBox="0 0 128 128" role="img" aria-label="Probabilidad"><circle cx="64" cy="64" r="52" fill="none" stroke="#E9EEF1" stroke-width="13"/><circle id="arco" cx="64" cy="64" r="52" fill="none" stroke="#059669" stroke-width="13" stroke-linecap="round" stroke-dasharray="${LAR * p} ${LAR}" transform="rotate(-90 64 64)"/><text id="cen" x="64" y="73" text-anchor="middle" font-size="27" font-weight="700" fill="#0F172A">${pct(p)}</text></svg>`;
  const QS = [["MTOUSO_TARJETA_RCC", 20000, 100], ["NROENT_DIR_CONSUMO_RCC_3M", 8, 1], ["MESES_PENDIENTES_MAX", 60, 1], ["SALCAP_TOT_RCC", 100000, 500]];
  function ficha(i) {
    const p = $("#panel"), fs = factores(i).slice(0, 5), mx = Math.max(...fs.filter(f => !f.regla).map(f => Math.abs(f.a)), 1e-6), cn = CAN[canalDe(i)];
    p.innerHTML = `<div class="fila"><h1 style="font-size:22px">${esc(C.id(i))}</h1><span class="et ${prio(i)}">${TXP[prio(i)]}</span><button class="b ic" style="margin-left:auto" id="cie" aria-label="Cerrar">${ic("x")}</button></div>
      <div class="ani">${anillo(C.p[i])}<div><div class="sua">Puesto <b class="num">${ent(i + 1)}</b> de ${ent(C.n)}</div><div style="margin:7px 0;font-size:18px"><b>${oferta(i)[0]}</b></div><span class="can">${ic(cn[1])}${cn[0]}</span></div></div>
      <h3>¿Por qué?<span class="ley" style="margin-left:auto;font-weight:400"><span><i style="background:#E2956B"></i>Baja</span><span><i style="background:#059669"></i>Sube</span></span></h3>
      ${fs.map(f => { const w = Math.min(48, Math.abs(f.a) / mx * (fs[0].regla ? 30 : 48)); return `<div class="fac"><div>${f.n}<small class="num">${f.v}</small></div><div class="ba" title="${f.a > 0 ? "Sube" : "Baja"} la probabilidad"><i style="width:${w}%;${f.a > 0 ? "left:50%;background:#059669" : `left:${50 - w}%;background:#E2956B`}"></i></div></div>`; }).join("")}
      <details class="des" id="qs" open><summary>${ic("aju")}<span>¿Y si cambia?</span><b id="dif"></b></summary><div>${QS.map(([c, m, st]) => { const v = V(i, c), w = v === v ? v : 0; return `<label class="que">${NOM[c][0]} <output class="num">${valor(c, v)}</output><input type="range" data-c="${c}" min="0" max="${Math.max(m, Math.ceil(w / st) * st)}" step="${st}" value="${w}"></label>`; }).join("")}<button class="b ch" id="rei" style="margin-top:8px">Restablecer</button></div></details>
      <div class="acc"><button class="b" data-a="whatsapp">${ic("wsp")}WhatsApp</button><button class="b" data-a="correo">${ic("cor")}Gmail</button><button class="b" data-a="llamada">${ic("lla")}Llamar</button></div>
      <div class="acc" style="margin-top:8px"><button class="b p" id="agr">${ic("mas")}Agregar a campaña</button></div>`;
    const x = new Float64Array(K), orig = () => { for (let j = 0; j < K; j++) x[j] = C.x[i * K + j]; }; orig();
    const z0 = MO.crudo(x);
    const pin = () => {
      const q = P.sig(P.lg(C.p[i]) + MO.crudo(x) - z0), d = Math.round(q * 100) - Math.round(C.p[i] * 100);
      $("#arco").setAttribute("stroke-dasharray", `${LAR * q} ${LAR}`); $("#cen").textContent = pct(q); $("#dif").textContent = d ? `${d > 0 ? "+" : "−"}${Math.abs(d)} pts` : ""; $("#dif").style.color = d > 0 ? "#047857" : "#C2410C";
    };
    $$("#qs input").forEach(r => { rango(r); r.oninput = () => { x[col[r.dataset.c]] = +r.value; rango(r); r.previousElementSibling.textContent = valor(r.dataset.c, +r.value); pin(); }; });
    $("#rei").onclick = () => { orig(); $$("#qs input").forEach(r => { const v = x[col[r.dataset.c]]; r.value = v === v ? v : 0; rango(r); r.previousElementSibling.textContent = valor(r.dataset.c, v); }); pin(); };
    $$("[data-a]", p).forEach(b => b.onclick = () => contactar(b.dataset.a, i));
    $("#agr").onclick = () => {
      if (!S.camp) return crear([i]);
      const id = C.id(i); if (S.camp.ids.includes(id)) return aviso("Ya está en la campaña");
      S.camp.ids.push(id); S.camp.p.push(+C.p[i].toFixed(4)); guardar(); aviso("Agregado a la campaña"); if (ruta() === "campanas") pintar();
    };
    $("#cie").onclick = cerrar; if (p.hidden) vuelta = document.activeElement;
    p.hidden = false; $("#velo").hidden = false; p.scrollTop = 0; $("#cie").focus({ preventScroll: true });
  }
  const cerrar = () => { if ($("#panel").hidden) return; $("#panel").hidden = true; $("#velo").hidden = true; G.ocultar(); if (vuelta && vuelta.isConnected) vuelta.focus({ preventScroll: true }); };

  /* ---------- subir el corte de un mes nuevo: todo se calcula en este equipo ---------- */
  async function subir(file) {
    const b = $("#subir"), t0 = performance.now(), txt = b && b.innerHTML, pasa = async t => { if (b && b.isConnected) b.textContent = t; await new Promise(r => setTimeout(r)); };
    try {
      if (b) b.disabled = true; await pasa("Leyendo…");
      const d = await P.leerCSV(await file.text(), MO.cols, k => pasa("Leyendo " + pct(k))), z = new Float32Array(d.n);
      for (let i = 0; i < d.n; i++) { z[i] = MO.prob(d.x, i * K); if (i % 3000 === 2999) await pasa("Calculando " + pct(i / d.n)); }
      const o = Uint32Array.from(z.keys()).sort((a, c) => z[c] - z[a] || a - c), x = new Float32Array(d.x.length), p = new Float32Array(d.n), ids = new Array(d.n);
      o.forEach((k, i) => { p[i] = z[k]; ids[i] = d.ids[k]; x.set(d.x.subarray(k * K, k * K + K), i * K); });
      const f = new Date(d.fecha + "T12:00:00"), corte = isNaN(f) ? file.name : f.toLocaleDateString("es-PE", { month: "long" }).toLowerCase().replace("sept", "set") + " " + f.getFullYear();
      usar({ n: d.n, id: i => ids[i], p, x, cambio: null, corte, vivo: true }); F.cam = false; pintar();
      aviso(`${ent(d.n)} clientes calculados en ${((performance.now() - t0) / 1000).toFixed(1)} s`);
    } catch (e) { aviso(e.message || "No se pudo leer el archivo", true); if (b && b.isConnected) { b.innerHTML = txt; b.disabled = false; } }
  }

  /* ================= 2. CAMPAÑAS ================= */
  let tab = "simular", parar = () => {};
  const PQ = [...Array(201).keys()].map(i => i / 2), AGO = { n: MT.n, T: MT.total, cr: q => { const t = q * 2, i = Math.min(199, Math.floor(t)); return MT.acum[i] + (MT.acum[i + 1] - MT.acum[i]) * (t - i); } };
  function serie() {   // créditos acumulados al contactar al mejor q %: esperados este mes o reales de agosto
    if (S.modo === "agosto") return AGO;
    return { n: C.n, T: C.total, cr: q => C.ac[Math.round(C.n * q / 100)] };
  }
  function calc(s, q) {
    const n = Math.round(s.n * q / 100), cr = s.cr(q), az = n * s.T / s.n, u = S.sup, g = c => c * u.cierre / 100 * u.margen - n * u[S.canal];
    return { n, cr, az, cap: s.T ? cr / s.T : 0, ex: n ? cr / n : 0, g: g(cr), ga: g(az), cie: cr * u.cierre / 100, inv: n * u[S.canal] };
  }
  const optimo = s => { let m = .5, v = -Infinity; for (const q of PQ) { if (!q) continue; const g = calc(s, q).g; if (g > v) { v = g; m = q; } } return m; };
  function vCampanas(v) {
    v.innerHTML = `<div class="cab"><div><h1>Campañas</h1></div>${pares("tabs", [["simular", "Simular", "aju"], ["ejecutar", "Ejecutar", "pla"]], tab)}</div><div id="ct"></div>`;
    $$("#tabs button").forEach(b => b.onclick = () => { tab = b.dataset.k; pintar(); });
    (tab === "simular" ? vSimular : vEjecutar)($("#ct"), v);
  }
  function vSimular(v, vista) {
    const u = S.sup, campos = [["cierre", "Cierre %"], ["margen", "Margen S/"], ...Object.entries(CAN).map(([k, c]) => [k, c[0] + " S/"])];
    v.innerHTML = `<div class="kpis" id="ks"></div><div class="dos"><div class="tarj ctl"><div class="fila"><label for="rq" class="sua">Contactar al</label><span class="gr num" style="margin-left:auto" id="gq"></span></div>
      <input type="range" id="rq" min="0.5" max="100" step="0.5" value="${S.q}" style="margin-top:14px">
      <div class="canales" id="cs">${Object.entries(CAN).map(([k, c]) => `<button data-k="${k}" aria-pressed="${S.canal === k}">${ic(c[1])}${c[0]}</button>`).join("")}</div>
      <div class="fila"><button class="b p" style="flex:1" id="play">${ic("pla")}Simular</button><button class="b" style="flex:1" id="opt">${ic("est")}Óptimo</button></div>
      <details class="des" id="dsup" ${innerHeight > 760 && innerWidth > 1180 ? "open" : ""} style="margin-bottom:14px"><summary>${ic("sol")}Supuestos</summary><div class="sup">${campos.map(([k, t]) => `<label class="c">${t}<input type="number" min="0" step="any" data-k="${k}" value="${u[k]}"></label>`).join("")}</div></details>
      <button class="b" style="width:100%;margin-top:auto" id="crea">${ic("camp")}Crear campaña</button></div>
      <div class="tarj"><div class="fila">${pares("ver", [["captura", "Captura"], ["ganancia", "Ganancia"]], S.ver)}<span class="esp"></span>${pares("modo", [["mes", "Este mes"], ["agosto", "Agosto real"]], S.modo)}</div>
      <p class="frase" id="fr"></p><div id="cv" style="margin-top:12px"></div><div class="duelo" id="du"></div></div></div>`;
    let act = S.q;
    const dib = (q, hasta) => {
      act = q; const s = serie(), r = calc(s, q), g = S.ver === "ganancia", real = S.modo === "agosto", R = $("#rq");
      $("#gq").textContent = (q % 1 ? q.toFixed(1) : q) + " %"; R.value = q; rango(R);
      $("#ks").innerHTML = kpi(CAN[S.canal][1], "Contactos", ent(r.n), `inversión <b>${sol(r.inv)}</b>`) + kpi("cre", real ? "Tomaron crédito" : "Tomarán crédito", ent(r.cr), `<b>${pct(r.cap)}</b> del total`)
        + kpi("obj", "Éxito por contacto", pct(r.ex), `<b>${(r.az ? r.cr / r.az : 0).toFixed(1)}×</b> vs al azar`) + kpi("sol", "Ganancia neta", sol(r.g), `<b>${ent(r.cie)}</b> créditos cerrados`, 1);
      $("#fr").innerHTML = `${real ? "En agosto, contactando" : "Contactando"} al <b>${q % 1 ? q.toFixed(1) : q} %</b> por ${CAN[S.canal][0].toLowerCase()} ${real ? "se captó" : "captas"} el <b>${pct(r.cap)}</b> de los créditos: <b>${ent(r.cr - r.az)} más</b> que al azar y <b>${sol(r.g)}</b> de ganancia${r.ga < r.g ? ` (al azar: ${sol(r.ga)})` : ""}.`;
      const todo = PQ.map(k => calc(s, k));
      G.curva($("#cv"), {
        a: todo.map(c => g ? c.g : c.cap), b: todo.map((c, i) => g ? c.ga : PQ[i] / 100), alto: 350, corte: q, tope: g ? 0 : 1, optimo: g ? optimo(s) : null,
        aria: (g ? "Ganancia neta" : "Créditos captados") + " según el porcentaje contactado", fy: x => g ? corto(x) : pct(x), fp: x => g ? sol(x) : pct(x),
        elegir: k => { parar(); poner(Math.max(.5, Math.round(k * 2) / 2)); },
        tip: (k, a, b) => `Contactar ${k.toFixed(0)} %<br>PREVIA <b>${g ? sol(a) : pct(a)}</b><br>Al azar <b>${g ? sol(b) : pct(b)}</b>`
      });
      const tope = Math.max(hasta ? calc(s, hasta).cr : r.cr, 1e-9), w = k => Math.max(.4, 78 * k / tope);
      $("#du").innerHTML = `<span>PREVIA</span><div class="bb num"><i style="width:${w(r.cr)}%"></i>${ent(r.cr)}</div><span class="sua">Al azar</span><div class="bb a num"><i style="width:${w(r.az)}%"></i>${ent(r.az)}</div>`;
    };
    const vivo = () => v.isConnected && $("#cv"), poner = q => { S.q = q; guardar(); dib(q); };
    $("#rq").oninput = e => { parar(); poner(+e.target.value); };
    $("#play").onclick = () => { parar(); const fin = S.q; parar = anim(2600, k => vivo() && dib(Math.max(.5, Math.round(fin * (1 - (1 - k) ** 2) * 10) / 10), fin), () => vivo() && poner(fin)); };
    $("#opt").onclick = () => {
      parar(); S.ver = "ganancia"; marcar("#ver", $("#ver [data-k=ganancia]")); const o = optimo(serie()), d = act;
      parar = anim(700, k => vivo() && dib(Math.max(.5, Math.round((d + (o - d) * k) * 2) / 2)), () => vivo() && poner(o));
    };
    const grupo = (s, k) => $$(s + " button").forEach(b => b.onclick = () => { parar(); marcar(s, b); S[k] = b.dataset.k; poner(S.q); });
    grupo("#cs", "canal"); grupo("#ver", "ver"); grupo("#modo", "modo");
    $$("#dsup input").forEach(e => {
      e.oninput = () => { const x = parseFloat(e.value); if (!(x >= 0)) return; S.sup[e.dataset.k] = e.dataset.k === "cierre" ? Math.min(100, x) : x; parar(); poner(S.q); };
      e.onblur = () => { e.value = S.sup[e.dataset.k]; };
    });
    $("#crea").onclick = () => { parar(); crear([...Array(Math.max(1, Math.round(C.n * S.q / 100))).keys()]); };
    vista.redib = () => { parar(); dib(S.q); }; dib(S.q);
  }

  /* ---------- ejecutar ---------- */
  const J = { pag: 0, ver: "pend", zona: "Centro", nv: 8 }, PJ = 7;
  function crear(idx) {
    if (S.camp && Object.keys(S.camp.r).length && !confirm("Ya hay una campaña con resultados. ¿Reemplazarla?")) return;
    nuevaCamp(idx, S.canal); F.sel.clear(); irEjecutar(); aviso("Campaña con " + u1(idx.length, "cliente", "clientes"));
  }
  function nuevaCamp(idx, canal) {
    S.canal = canal; S.camp = { canal, ids: idx.map(C.id), p: idx.map(i => +C.p[i].toFixed(4)), r: {}, sim: false, total: C.n };
    J.pag = 0; J.ver = "pend"; J.elegida = false; guardar();
  }
  function simularResp() {   // respuestas al azar según la probabilidad de cada cliente
    const c = S.camp; let n = 0; c.ids.forEach((id, i) => { if (!c.r[id]) { c.r[id] = Math.random() < c.p[i] * S.sup.cierre / 100 ? "a" : "n"; n++; } });
    if (n) { c.sim = true; guardar(); } return n;
  }
  function irEjecutar(foco) {
    cerrar(); tab = "ejecutar"; if (ruta() !== "campanas") history.pushState(null, "", "#campanas"); pintar();
    if (foco) { $("#contacto").open = true; $("input[data-c=tel]").focus(); }
  }
  const cuenta = () => { const r = Object.values(S.camp.r); return { n: S.camp.ids.length, g: r.length, a: r.filter(x => x === "a").length }; };
  function kpisCamp() {
    const c = S.camp, n = c.ids.length, s = c.p.reduce((a, b) => a + b, 0), u = S.sup, cu = u[c.canal], inv = n * cu, cie = s * u.cierre / 100, tasa = C.total / C.n;
    return kpi("cre", "Tomarán crédito", [s, "ent"], `<b>${pct(s / n)}</b> de éxito · <b>${(s / n / tasa).toFixed(1)}×</b> vs azar`, 0, "Suma de las probabilidades de los clientes de la campaña.")
      + kpi("ok", "Cierres esperados", [cie, "ent"], `con cierre de <b>${u.cierre} %</b>`, 0, "Créditos que se queda el banco, con el supuesto de cierre de Simular.")
      + kpi(CAN[c.canal][1], "Inversión", [inv, "sol"], `${ent(n)} × S/ ${cu} por ${CAN[c.canal][0].toLowerCase()}`)
      + kpi("sol", "Ganancia esperada", [cie * u.margen - inv, "sol"], `margen de <b>${sol(u.margen)}</b> por crédito`, 1, "Cierres esperados × margen − inversión.");
  }
  function vEjecutar(v, vista) {
    if (!S.camp) {
      const k = Math.min(200, C.n); v.innerHTML = `<div class="tarj vacio">${ic("camp")}<h2>Aún no hay campaña</h2><button class="b p" id="c200">${ic("est")}Empezar con los ${ent(k)} mejores</button></div>`;
      $("#c200").onclick = () => crear([...Array(k).keys()]); return;
    }
    v.innerHTML = `<div class="tarj" style="margin-bottom:18px"><div class="fila"><h2 id="tc"></h2><span class="et sim" id="bs">Respuestas simuladas</span><button class="b ch esp" id="sim">${ic("dad")}Simular respuestas</button><button class="b ch" id="ex">${ic("baj")}Exportar</button><button class="b ch p" id="rep">${ic("doc")}Reporte</button><button class="b ch" id="bor">${ic("x")}Cerrar campaña</button></div>
      <div class="kpis mini" id="kc"></div><div class="avz" id="av"></div><div class="ley" id="la"></div></div>
      <div class="tarj" style="margin-bottom:18px"><div class="fila"><h2>Mapa de la campaña</h2><span class="et sim">Ubicaciones simuladas</span><span class="esp"></span><select id="zo" aria-label="Zona"></select>${pares("nv", [[5, "5"], [8, "8"], [12, "12"]], J.nv)}<span class="sua">visitas</span></div><div id="rt"></div></div>
      <div class="tarj">${pares("jv", [["pend", "Pendientes"], ["hechos", "Gestionados"]], J.ver)}<div id="co"></div>
        <details class="des" id="contacto"><summary>${ic("lla")}Contacto de prueba</summary><div class="sup">${[["asesor", "Asesor", "text"], ["banco", "Banco", "text"], ["tel", "Teléfono", "tel"], ["mail", "Correo", "email"]].map(([k, t, y]) => `<label class="c">${t}<input type="${y}" data-c="${k}" autocomplete="off" value="${esc(S.cfg[k])}"></label>`).join("")}</div></details></div>`;
    $("#kc").innerHTML = kpisCamp(); animar($("#kc"));
    $$("#contacto input").forEach(e => e.oninput = () => { S.cfg[e.dataset.c] = e.value.trim(); guardar(); });
    $$("#jv button").forEach(b => b.onclick = () => { J.ver = b.dataset.k; J.pag = 0; marcar("#jv", b); cola(); });
    $("#sim").onclick = () => {
      const n = simularResp(); if (!n) return aviso("Toda la campaña ya está gestionada"); J.ver = "hechos"; J.pag = 0; pintar(); aviso(u1(n, "respuesta simulada", "respuestas simuladas"));
    };
    $("#ex").onclick = () => bajar("previa_campana.csv", [["cliente", "probabilidad", "canal", "resultado"]].concat(S.camp.ids.map((id, i) => [id, S.camp.p[i], CAN[S.camp.canal][0], { a: "Aceptó", n: "No interesado" }[S.camp.r[id]] || "Pendiente"])));
    $("#rep").onclick = reporte;
    $("#bor").onclick = () => { if (confirm("¿Cerrar esta campaña y borrar sus resultados?")) { S.camp = null; guardar(); pintar(); } };
    $("#zo").onchange = e => { J.zona = e.target.value; J.elegida = true; vRuta(); };
    $$("#nv button").forEach(b => b.onclick = () => { J.nv = +b.dataset.k; marcar("#nv", b); vRuta(); });
    vista.redib = vRuta;
    avance(); cola(); vRuta();
  }
  function avance() {
    const c = cuenta(), f = x => 100 * x / c.n; $("#tc").textContent = `${CAN[S.camp.canal][0]} · ${u1(c.n, "cliente", "clientes")}`; $("#bs").hidden = !S.camp.sim;
    $("#av").innerHTML = `<i style="width:${f(c.a)}%;background:#059669"></i><i style="width:${f(c.g - c.a)}%;background:#E2956B"></i>`;
    $("#la").innerHTML = [["#059669", "Aceptó", c.a], ["#E2956B", "No interesado", c.g - c.a], ["#CBD5DD", "Pendiente", c.n - c.g]].map(x => `<span><i style="background:${x[0]}"></i>${x[1]} <b class="num">${ent(x[2])}</b></span>`).join("");
  }
  function cola() {
    const c = S.camp, l = []; c.ids.forEach((id, i) => { if (!c.r[id] === (J.ver === "pend")) l.push(i); });
    if (J.ver === "hechos") l.sort((a, b) => (c.r[c.ids[a]] === "a" ? 0 : 1) - (c.r[c.ids[b]] === "a" ? 0 : 1) || a - b);
    const n = l.length, np = Math.max(1, Math.ceil(n / PJ)); J.pag = Math.max(0, Math.min(J.pag, np - 1));
    if (!n) { $("#co").innerHTML = `<div class="vacio">${ic("ok")}<h2>${J.ver === "pend" ? "Todo gestionado" : "Aún sin gestiones"}</h2></div>`; return; }
    $("#co").innerHTML = `<div class="cola">${l.slice(J.pag * PJ, J.pag * PJ + PJ).map(k => {
      const id = c.ids[k], i = buscarId(id), r = c.r[id], d = i == null ? "disabled" : "", e = esc(id);
      return `<div class="cli" data-k="${k}"><div><button class="id" ${d}>${e}</button><small><b class="num">${pct(c.p[k])}</b>${i != null ? " · " + oferta(i)[0] : ""}</small></div>
      <div class="fila" style="gap:6px;flex-wrap:nowrap">${[["whatsapp", "WhatsApp", "wsp"], ["correo", "Gmail", "cor"], ["llamada", "Llamar", "lla"]].map(([a, t, x]) => `<button class="b ic" data-a="${a}" title="${t}" aria-label="${t}: ${e}" ${d}>${ic(x)}</button>`).join("")}</div>
      <div class="res"><button class="a" data-r="a" title="Aceptó" aria-label="Aceptó: ${e}" aria-pressed="${r === "a"}">${ic("ok")}</button><button class="n" data-r="n" title="No interesado" aria-label="No interesado: ${e}" aria-pressed="${r === "n"}">${ic("x")}</button></div></div>`;
    }).join("")}</div><div class="pag"><span class="num">${ent(J.pag * PJ + 1)}–${ent(Math.min(n, J.pag * PJ + PJ))} de ${ent(n)}</span><button class="b ic esp" id="ja" aria-label="Anterior" ${J.pag ? "" : "disabled"}>${ic("izq")}</button><button class="b ic" id="js" aria-label="Siguiente" ${J.pag < np - 1 ? "" : "disabled"}>${ic("der")}</button></div>`;
    $("#ja").onclick = () => { J.pag--; cola(); }; $("#js").onclick = () => { J.pag++; cola(); };
    $$(".cli").forEach(e => {
      const id = c.ids[+e.dataset.k], i = buscarId(id); $(".id", e).onclick = () => ficha(i);
      $$("[data-a]", e).forEach(b => b.onclick = () => contactar(b.dataset.a, i));
      $$("[data-r]", e).forEach(b => b.onclick = () => { const r = b.dataset.r; if (c.r[id] === r) delete c.r[id]; else c.r[id] = r; guardar(); avance(); cola(); });
    });
  }

  /* ---------- ruta: la data no trae direcciones, se simulan dentro de distritos reales de Lima ---------- */
  const ZON = {
    Norte: [["Los Olivos", -11.991, -77.071], ["Comas", -11.945, -77.056], ["Independencia", -11.992, -77.048], ["S. M. de Porres", -12.004, -77.088]],
    Centro: [["Cercado", -12.051, -77.043], ["Breña", -12.060, -77.052], ["La Victoria", -12.073, -77.017], ["Jesús María", -12.078, -77.049], ["Lince", -12.085, -77.035]],
    Sur: [["Surco", -12.138, -76.992], ["S. J. de Miraflores", -12.157, -76.970], ["Surquillo", -12.112, -77.013], ["V. M. del Triunfo", -12.163, -76.941]],
    Este: [["Ate", -12.043, -76.950], ["S. J. de Lurigancho", -12.004, -77.006], ["Santa Anita", -12.046, -76.972], ["La Molina", -12.080, -76.937], ["San Luis", -12.076, -76.996]]
  };
  const COSTA = [[-11.86, -77.16], [-11.93, -77.14], [-11.98, -77.137], [-12.03, -77.148], [-12.055, -77.15], [-12.07, -77.166], [-12.076, -77.14], [-12.078, -77.105], [-12.092, -77.083], [-12.103, -77.062], [-12.118, -77.047], [-12.133, -77.033], [-12.152, -77.026], [-12.172, -77.034], [-12.183, -77.026], [-12.21, -77.005], [-12.27, -76.95]];
  const dado = (id, s) => { let h = 2166136261 ^ s; for (const c of id) h = Math.imul(h ^ c.charCodeAt(0), 16777619); h ^= h >>> 15; h = Math.imul(h, 2246822507); h ^= h >>> 13; return (h >>> 0) / 4294967296; };
  const lugar = id => { const z = Object.keys(ZON), zo = z[Math.floor(dado(id, 1) * 4)], d = ZON[zo][Math.floor(dado(id, 2) * ZON[zo].length)]; return { zo, d: d[0], p: [d[1] + (dado(id, 3) - .5) * .022, d[2] + (dado(id, 4) - .5) * .022] }; };
  function datosRuta(c, zona, nv) {   // clientes de la zona y ruta de visitas a los primeros pendientes
    const v = [], dots = [];
    c.ids.forEach((id, k) => { const l = lugar(id); if (l.zo !== zona) return; if (dots.length < 600) dots.push({ p: l.p, r: c.r[id] }); if (!c.r[id] && v.length < nv) v.push({ id, k, ...l }); });
    const Z = ZON[zona], d = { v, dots, Z };
    if (v.length < 2) return d;
    const prom = j => Z.reduce((s, x) => s + x[j], 0) / Z.length, ag = [prom(1), prom(2)], pts = [ag, ...v.map(x => x.p)], o0 = pts.map((_, i) => i), o1 = P.ruta(pts);
    // Google Maps acepta hasta 9 paradas intermedias por enlace: si hay más, se parte en tramos
    const g = p => p[0].toFixed(5) + "," + p[1].toFixed(5), seq = o1.slice(1).concat(0).map(i => pts[i]), tram = []; let ini = ag;
    for (let i = 0; i < seq.length; i += 10) { const s = seq.slice(i, i + 10), f = s.pop(); tram.push(`https://www.google.com/maps/dir/?api=1&travelmode=driving&origin=${g(ini)}&destination=${g(f)}${s.length ? "&waypoints=" + encodeURIComponent(s.map(g).join("|")) : ""}`); ini = f; }
    return Object.assign(d, { pts, o0, o1, k0: P.largo(pts, o0), k1: P.largo(pts, o1), tram });
  }

  /* ---------- mapa: calles reales (Esri) si hay internet; sin internet queda el plano de respaldo ---------- */
  const TES = (z, x, y) => `https://server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/MapServer/tile/${z}/${y}/${x}`;
  const wx = lo => (lo + 180) / 360, wy = la => { const s = Math.sin(la * Math.PI / 180); return .5 - Math.log((1 + s) / (1 - s)) / (4 * Math.PI); };
  function mapaHTML(W, H, d) {
    const todo = (d.pts || []).concat(d.dots.map(x => x.p)), xs = todo.map(p => wx(p[1])), ys = todo.map(p => wy(p[0])), pad = 38;
    const x0 = Math.min(...xs), x1 = Math.max(...xs), y0 = Math.min(...ys), y1 = Math.max(...ys);
    const E = Math.min(256 * 2 ** 15.5, (W - 2 * pad) / Math.max(1e-9, x1 - x0), (H - 2 * pad) / Math.max(1e-9, y1 - y0));
    const cx = (x0 + x1) / 2 * E, cy = (y0 + y1) / 2 * E, X = p => wx(p[1]) * E - cx + W / 2, Y = p => wy(p[0]) * E - cy + H / 2, q = p => X(p).toFixed(1) + " " + Y(p).toFixed(1);
    const zt = Math.ceil(Math.log2(E / 256) - 1e-9), n = 2 ** zt, ts = E / n;
    let tes = "";
    for (let x = Math.floor((cx - W / 2) / ts); x <= Math.floor((cx + W / 2) / ts); x++) for (let y = Math.floor((cy - H / 2) / ts); y <= Math.floor((cy + H / 2) / ts); y++)
      tes += `<img alt="" draggable="false" onerror="this.remove()" style="left:${(x * ts - cx + W / 2).toFixed(1)}px;top:${(y * ts - cy + H / 2).toFixed(1)}px;width:${(ts + .6).toFixed(1)}px;height:${(ts + .6).toFixed(1)}px" src="${TES(zt, ((x % n) + n) % n, y)}">`;
    const mar = COSTA.map(q); let rej = ""; for (let a = 0; a < W; a += 44) rej += `M${a} 0V${H}`; for (let a = 0; a < H; a += 44) rej += `M0 ${a}H${W}`;
    const fondo = `<svg class="fondo" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" aria-hidden="true"><path d="${rej}" stroke="#fff" stroke-width="2"/><path d="M${mar[0]}L${mar.join("L")}L-9000 9000L-9000 -9000Z" fill="#CFE6F2"/>${d.Z.map(z => `<text x="${X([z[1], z[2]]).toFixed(0)}" y="${Y([z[1], z[2]]).toFixed(0)}" text-anchor="middle">${z[0]}</text>`).join("")}</svg>`;
    const col = { a: "#059669", n: "#E2956B" };
    let capa = d.dots.map(x => `<circle cx="${X(x.p).toFixed(1)}" cy="${Y(x.p).toFixed(1)}" r="4.2" fill="${col[x.r] || "#1E293B"}" fill-opacity="${x.r ? .95 : .5}" stroke="#fff" stroke-width="1.3"/>`).join("");
    if (d.pts) {
      const tr = o => "M" + o.concat(0).map(i => q(d.pts[i])).join("L"), pin = (p, r, f, t) => `<circle cx="${X(p).toFixed(1)}" cy="${Y(p).toFixed(1)}" r="${r}" fill="${f}" stroke="#fff" stroke-width="2.8"/><text x="${X(p).toFixed(1)}" y="${(Y(p) + 4).toFixed(1)}" text-anchor="middle">${t}</text>`;
      capa += `<path d="${tr(d.o0)}" fill="none" stroke="#475569" stroke-width="2" stroke-dasharray="5 6" opacity=".6"/><path d="${tr(d.o1)}" fill="none" stroke="#fff" stroke-width="9" stroke-linejoin="round" opacity=".85"/><path class="r1" d="${tr(d.o1)}" fill="none" stroke="#059669" stroke-width="4.5" stroke-linejoin="round" stroke-linecap="round"/>`
        + d.o1.slice(1).map((i, k) => `<g><title>${esc(d.v[i - 1].id)} · ${d.v[i - 1].d}</title>${pin(d.pts[i], 12, "#047857", k + 1)}</g>`).join("") + `<g><title>Agencia</title>${pin(d.pts[0], 14, "#0F172A", "A")}</g>`;
    }
    return `<div class="mapa2" style="width:${W}px;height:${H}px">${fondo}<div class="tes">${tes}</div><svg class="capa" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" role="img" aria-label="Mapa de la ruta">${capa}</svg><span class="atr">Mapa © Esri · OpenStreetMap</span></div>`;
  }
  function vRuta() {
    parar(); const c = S.camp, t = $("#rt"); if (!c || !t) return;
    const cnt = Object.fromEntries(Object.keys(ZON).map(z => [z, 0])); c.ids.forEach(id => { if (!c.r[id]) cnt[lugar(id).zo]++; });
    const mas = Object.keys(cnt).sort((a, b) => cnt[b] - cnt[a])[0];
    if (!J.elegida && cnt[J.zona] < 2 && cnt[mas] >= 2) J.zona = mas;
    $("#zo").innerHTML = Object.keys(ZON).map(z => `<option value="${z}"${z === J.zona ? " selected" : ""}>${z} · ${ent(cnt[z])} pendientes</option>`).join("");
    const d = datosRuta(c, J.zona, J.nv);
    if (!d.pts) {
      t.innerHTML = `<div class="vacio">${ic("vis")}<h2>Pocos pendientes en ${J.zona}</h2>${cnt[mas] >= 2 ? `<button class="b p" id="otra">${ic("vis")}Ver ${mas} · ${ent(cnt[mas])} pendientes</button>` : '<p>Agrega más clientes a la campaña desde Oportunidades.</p>'}</div>`;
      const o = $("#otra"); if (o) o.onclick = () => { J.zona = mas; vRuta(); }; return;
    }
    t.innerHTML = `<div class="mapw"><div id="mp"></div><div class="lst"><h3>Orden de visita</h3><ol class="paradas">${d.o1.slice(1).map((i, k) => { const x = d.v[i - 1], j = buscarId(x.id); return `<li><b>${k + 1}</b><div><button class="id" data-i="${j == null ? "" : j}">${esc(x.id)}</button><small>${x.d} · ${pct(c.p[x.k])}${j != null ? " · " + oferta(j)[0] : ""}</small></div></li>`; }).join("")}</ol></div></div>
      <div class="kms num"><div>Por puntaje<b>${d.k0.toFixed(1)} km</b></div><div class="ok">Optimizada<b>${d.k1.toFixed(1)} km</b></div><div class="ok">Ahorro<b>${pct(1 - d.k1 / d.k0)}</b></div></div>
      <div class="fila">${d.tram.map((u, i) => `<a class="b p" target="_blank" rel="noopener noreferrer" href="${esc(u)}">${ic("rut")}Google Maps${d.tram.length > 1 ? " " + (i + 1) : ""}</a>`).join("")}<button class="b" id="ver2">${ic("pla")}Recorrer</button><span class="ley esp"><span><i style="background:#334155;opacity:.5"></i>Pendiente</span><span><i style="background:#059669"></i>Aceptó</span><span><i style="background:#E2956B"></i>No interesado</span></span></div>`;
    const mp = $("#mp"); mp.innerHTML = mapaHTML(Math.max(260, mp.clientWidth), innerWidth < 860 ? 320 : 430, d);
    $$(".paradas .id", t).forEach(b => b.onclick = () => { if (b.dataset.i !== "") ficha(+b.dataset.i); });
    const r = $(".r1", t), L = r.getTotalLength(), an = () => { parar(); r.style.strokeDasharray = L; parar = anim(1600, k => { r.style.strokeDashoffset = L * (1 - k); }, () => { r.style.strokeDasharray = "none"; }); };
    $("#ver2").onclick = an; an();
  }

  /* ---------- reporte de la campaña: se abre en otra pestaña, listo para imprimir o guardar en PDF ---------- */
  function reporte() {
    const c = S.camp, n = c.ids.length, cu = cuenta(), s = c.p.reduce((a, b) => a + b, 0), u = S.sup, inv = n * u[c.canal], cie = s * u.cierre / 100, tasa = C.total / C.n;
    const d = datosRuta(c, J.zona, J.nv), hoy = new Date().toLocaleDateString("es-PE", { day: "numeric", month: "long", year: "numeric" }), est = { a: "Aceptó", n: "No interesado" };
    const zonas = Object.keys(ZON).map(z => { let t = 0, p = 0, a = 0; c.ids.forEach((id, k) => { if (lugar(id).zo !== z) return; t++; p += c.p[k]; if (c.r[id] === "a") a++; }); return [z, t, p, a]; }), zm = Math.max(1, ...zonas.map(z => z[1]));
    const top = c.ids.slice(0, 15).map((id, k) => { const j = buscarId(id), f = j != null ? claveDe(j) : null; return `<tr><td>${k + 1}</td><td><b>${esc(id)}</b></td><td>${pct(c.p[k])}</td><td>${j != null ? oferta(j)[0] : "–"}</td><td>${f ? `${f.n} <b>${f.v}</b>` : "–"}</td><td>${est[c.r[id]] || "Pendiente"}</td></tr>`; }).join("");
    const par = d.pts ? d.o1.slice(1).map((i, k) => { const x = d.v[i - 1], j = buscarId(x.id); return `<tr><td>${k + 1}</td><td><b>${esc(x.id)}</b></td><td>${x.d}</td><td>${pct(c.p[x.k])}</td><td>${j != null ? oferta(j)[0] : "–"}</td></tr>`; }).join("") : "";
    const k5 = [["Clientes", ent(n)], ["Tomarán crédito", ent(s)], ["Éxito esperado", pct(s / n) + " · " + (s / n / tasa).toFixed(1) + "×"], ["Inversión", sol(inv)], ["Ganancia esperada", sol(cie * u.margen - inv)]];
    const css = `*{box-sizing:border-box;-webkit-print-color-adjust:exact;print-color-adjust:exact}body{margin:0;background:#EEF3F1;color:#0F172A;font:13px/1.45 "Segoe UI",system-ui,sans-serif}
.hoja{width:800px;margin:28px auto;background:#fff;padding:34px 40px 30px;border-radius:18px;box-shadow:0 20px 50px -25px rgba(15,23,42,.35)}
header{display:flex;align-items:center;gap:22px;border-bottom:3px solid #059669;padding-bottom:16px;margin-bottom:18px}header svg{height:32px;width:auto}h1{font-size:22px;margin:0}header p{margin:2px 0 0;color:#526077}h2{font-size:14.5px;margin:24px 0 10px}
.k{display:grid;grid-template-columns:repeat(5,1fr);gap:9px}.k div,.k3 div{background:#F5F8F7;border-radius:11px;padding:10px 12px;font-size:11.5px;color:#526077}.k b,.k3 b{display:block;font-size:18px;color:#0F172A;letter-spacing:-.02em}.k3 .h{background:#ECFDF5}.k3 .h b{color:#047857}.k div:last-child{background:linear-gradient(135deg,#047857,#053B2D);color:#C9F5E3}.k div:last-child b{color:#fff}
.bar{height:10px;border-radius:10px;background:#E9EEF1;display:flex;overflow:hidden}.ley{display:flex;gap:16px;color:#526077;font-size:12px;margin:8px 0 0}.ley i{display:inline-block;width:12px;height:4px;border-radius:3px;margin-right:5px;vertical-align:3px}.sim{background:#FEF3C7;color:#854D0E;border-radius:10px;padding:0 8px;font-weight:600}
table{width:100%;border-collapse:collapse;font-size:12px}th{text-align:left;font-weight:600;color:#526077;border-bottom:1px solid #E6EBF1;padding:6px 7px}td{padding:6px 7px;border-bottom:1px solid #F0F3F6}
.dos{display:grid;grid-template-columns:1.55fr 1fr;gap:18px;margin-top:12px;align-items:start}.k3{display:grid;gap:8px;margin-bottom:10px}.dos a{display:block;color:#047857;font-weight:600;margin-top:6px}
.bz{display:block;height:9px;background:#EEF2F4;border-radius:9px;overflow:hidden}.bz i{display:block;height:100%;background:#10B981;border-radius:9px}.zo td{border:0;padding:5px 7px}
.nota{color:#526077;font-size:11px;margin-top:22px;border-top:1px solid #E6EBF1;padding-top:10px}
.mapa2{position:relative;overflow:hidden;border-radius:14px;background:#EEF3EF}.mapa2>*{position:absolute;left:0;top:0}.mapa2 .tes img{position:absolute;max-width:none}.mapa2 .fondo text{font:600 11px "Segoe UI",system-ui;fill:#7C938B}.mapa2 .capa text{font:700 11px "Segoe UI",system-ui;fill:#fff}.mapa2 .atr{left:auto;top:auto;right:6px;bottom:5px;font-size:10px;background:rgba(255,255,255,.85);padding:1px 6px;border-radius:6px;color:#475569}
.imp{position:fixed;top:18px;right:18px;background:#059669;color:#fff;border:0;border-radius:12px;padding:11px 18px;font:600 14px "Segoe UI",system-ui;cursor:pointer;box-shadow:0 10px 25px -10px rgba(4,120,87,.6)}
@page{size:A4;margin:10mm}@media print{body{background:#fff}.imp{display:none}.hoja{margin:0 auto;padding:0;box-shadow:none;border-radius:0}h2{break-after:avoid}table,.mapa2,.dos{break-inside:avoid}}`;
    const html = `<!doctype html><html lang="es"><head><meta charset="utf-8"><title>Reporte de campaña · PREVIA</title><style>${css}</style></head><body><button class="imp" onclick="print()">Imprimir o guardar PDF</button><main class="hoja">
<header>${$(".marca .logo").innerHTML}<div><h1>Reporte de campaña</h1><p>${CAN[c.canal][0]} · corte ${esc(C.corte)} · ${hoy}${DEMO ? " · clientes ficticios" : ""}</p></div></header>
<div class="k">${k5.map(x => `<div>${x[0]}<b>${x[1]}</b></div>`).join("")}</div>
<h2>Avance</h2><div class="bar"><i style="width:${100 * cu.a / n}%;background:#059669"></i><i style="width:${100 * (cu.g - cu.a) / n}%;background:#E2956B"></i></div>
<p class="ley"><span><i style="background:#059669"></i>Aceptó <b>${ent(cu.a)}</b></span><span><i style="background:#E2956B"></i>No interesado <b>${ent(cu.g - cu.a)}</b></span><span><i style="background:#CBD5DD"></i>Pendiente <b>${ent(n - cu.g)}</b></span>${c.sim ? '<span class="sim">Respuestas simuladas</span>' : ""}</p>
<h2>Ruta sugerida de visitas · zona ${J.zona}</h2>${d.pts ? mapaHTML(720, 360, d) + `<div class="dos"><table><thead><tr><th>#</th><th>Cliente</th><th>Distrito</th><th>Prob.</th><th>Oferta</th></tr></thead><tbody>${par}</tbody></table><div><div class="k3"><div>Por puntaje<b>${d.k0.toFixed(1)} km</b></div><div class="h">Optimizada<b>${d.k1.toFixed(1)} km</b></div><div class="h">Ahorro<b>${pct(1 - d.k1 / d.k0)}</b></div></div>${d.tram.map((x, i) => `<a href="${esc(x)}">Abrir en Google Maps${d.tram.length > 1 ? " " + (i + 1) : ""}</a>`).join("")}</div></div>` : `<p class="nota">No hay suficientes visitas pendientes en esta zona para armar una ruta.</p>`}
<h2>Clientes por zona</h2><table class="zo">${zonas.map(z => `<tr><td><b>${z[0]}</b></td><td style="width:46%"><span class="bz"><i style="width:${100 * z[1] / zm}%"></i></span></td><td>${ent(z[1])} clientes</td><td>${ent(z[2])} créditos esperados</td><td>${ent(z[3])} aceptaron</td></tr>`).join("")}</table>
<h2>Primeros ${Math.min(15, n)} clientes de la campaña</h2><table><thead><tr><th>#</th><th>Cliente</th><th>Prob.</th><th>Oferta</th><th>Factor clave</th><th>Estado</th></tr></thead><tbody>${top}</tbody></table>
<p class="nota">Supuestos: cierre ${u.cierre} %, margen ${sol(u.margen)} por crédito, ${CAN[c.canal][0].toLowerCase()} S/ ${u[c.canal]} por contacto. Ubicaciones simuladas dentro de distritos reales de Lima: la data no trae direcciones. PREVIA solo ordena a quién contactar: no aprueba ni rechaza créditos. Mapa © Esri · OpenStreetMap.</p></main></body></html>`;
    const w = window.open(URL.createObjectURL(new Blob([html], { type: "text/html" })), "_blank");
    aviso(w ? "Reporte listo: imprímelo o guárdalo en PDF" : "Permite ventanas emergentes para ver el reporte", !w);
  }

  /* ================= CONSULTAS: un solo motor para Resultados, Notificaciones y el Agente ================= */
  const ZN = Object.keys(ZON), cap = s => s.charAt(0).toUpperCase() + s.slice(1);
  const zonaDe = i => { if (!C.zo) { C.zo = new Uint8Array(C.n); for (let k = 0; k < C.n; k++) C.zo[k] = ZN.indexOf(lugar(C.id(k)).zo); } return ZN[C.zo[i]]; };
  const sumP = l => { let s = 0; for (const i of l) s += C.p[i]; return s; };
  const media = (l, c) => { let s = 0, n = 0; for (const i of l) { const v = V(i, c); if (v === v) { s += v; n++; } } return n ? s / n : 0; };
  const tramo = (v, cs, et) => { if (v !== v) return "Sin dato"; let k = 0; while (k < cs.length && v >= cs[k]) k++; return et[k]; };
  const ET = { ing: ["< S/ 1.5k", "S/ 1.5–2.5k", "S/ 2.5–3.5k", "S/ 3.5–5k", "S/ 5k+"], deu: ["< S/ 5k", "S/ 5–20k", "S/ 20–50k", "S/ 50–100k", "S/ 100k+"], pro: ["< 10 %", "10–20 %", "20–30 %", "30–50 %", "50 %+"], tar: ["Sin uso", "< S/ 1k", "S/ 1–3k", "S/ 3k+"], ent: ["0", "1", "2", "3", "4", "5+"] };
  const DIMS = {
    zona: { n: "zona", g: zonaDe, o: ZN },
    prioridad: { n: "prioridad", g: i => TXP[prio(i)], o: ["Alta", "Media", "Baja"] },
    canal: { n: "canal sugerido", g: i => CAN[canalDe(i)][0], o: Object.values(CAN).map(c => c[0]) },
    oferta: { n: "oferta", g: i => oferta(i)[0], o: ["Unificar pagos", "Tarjeta a cuotas", "Renovación", "Crédito nuevo"] },
    ingreso: { n: "rango de ingreso", g: i => tramo(V(i, "INGRESO"), [1500, 2500, 3500, 5000], ET.ing), o: ET.ing },
    deuda: { n: "rango de deuda", g: i => tramo(V(i, "SALCAP_TOT_RCC"), [5e3, 2e4, 5e4, 1e5], ET.deu), o: ET.deu },
    entidades: { n: "entidades con deuda", g: i => tramo(V(i, "NROENT_TOT_RCC"), [1, 2, 3, 4, 5], ET.ent), o: ET.ent },
    probabilidad: { n: "rango de probabilidad", g: i => tramo(C.p[i], [.1, .2, .3, .5], ET.pro), o: ET.pro },
    tarjeta: { n: "uso de tarjetas", g: i => tramo(V(i, "MTOUSO_TARJETA_RCC"), [.01, 1000, 3000], ET.tar), o: ET.tar },
    nuevo: { n: "ingreso nuevo", g: i => nuevo(i) ? "Ingreso nuevo" : "Sin cambio", o: ["Ingreso nuevo", "Sin cambio"] }
  };
  const scorto = v => (v < 0 ? "−" : "") + "S/ " + corto(Math.abs(v));
  const METS = {
    clientes: { n: "Clientes", f: l => l.length, fm: ent, fc: corto },
    creditos: { n: "Créditos esperados", f: sumP, fm: ent, fc: corto },
    prob: { n: "Probabilidad promedio", f: l => l.length ? sumP(l) / l.length : 0, fm: x => pct(x), fc: x => pct(x) },
    ingreso: { n: "Ingreso promedio", f: l => media(l, "INGRESO"), fm: sol, fc: scorto },
    deuda: { n: "Deuda promedio", f: l => media(l, "SALCAP_TOT_RCC"), fm: sol, fc: scorto },
    ganancia: { n: "Ganancia esperada", f: l => sumP(l) * S.sup.cierre / 100 * S.sup.margen - l.length * S.sup[S.canal], fm: sol, fc: scorto }
  };
  const CAMPOS = {
    p: { n: "Probabilidad", re: /probabilidad|prob\b|puntaje|score/, fm: x => pct(x) },
    INGRESO: { n: "Ingreso", re: /ingresos?|sueldos?|salarios?/, fm: sol },
    NROENT_TOT_RCC: { n: "Entidades con deuda", re: /entidades(?: con deuda)?|bancos/, fm: ent },
    SALCAP_TOT_RCC: { n: "Deuda total", re: /deudas?(?: total)?|endeudamiento/, fm: sol },
    MTOUSO_TARJETA_RCC: { n: "Uso de tarjetas", re: /(?:uso de )?tarjetas?/, fm: sol },
    SALDO_VIGENTE: { n: "Saldo con el banco", re: /saldos?/, fm: sol },
    MESES_PENDIENTES_MAX: { n: "Meses por pagar", re: /meses (?:pendientes|por pagar)|le falta/, fm: mes },
    NRO_DESEMBOLSOS_ENT_ULT60M: { n: "Créditos en 5 años", re: /creditos (?:previos|anteriores|en 5 anos)|desembolsos previos/, fm: ent },
    TASA_MIN_ENT: { n: "Tasa mínima", re: /tasa minima|tasa/, fm: x => x.toFixed(1) + " %" }
  };
  const valCampo = (c, i) => c === "p" ? C.p[i] : V(i, c);
  const cumple = (c, i) => { const x = valCampo(c.c, i); return x === x && (c.op === ">" ? x >= c.v : c.op === "<" ? x <= c.v : c.op === "=" ? Math.abs(x - c.v) < 1e-9 : x >= Math.min(c.v, c.v2) && x <= Math.max(c.v, c.v2)); };
  function consulta(f = {}) {   // siempre devuelve los índices de mayor a menor probabilidad
    const r = [], cs = f.conds || [];
    for (let i = 0; i < C.n; i++) {
      if (f.pr && prio(i) !== f.pr) continue;
      if (f.zona && zonaDe(i) !== f.zona) continue;
      if (f.canal && canalDe(i) !== f.canal) continue;
      if (f.nue && !nuevo(i)) continue;
      if (f.oferta && oferta(i)[0] !== f.oferta) continue;
      if (cs.length && !cs.every(c => cumple(c, i))) continue;
      r.push(i);
    }
    return f.top ? r.slice(0, f.top) : r;
  }
  const opTxt = c => { const fm = CAMPOS[c.c].fm; return c.op === ">" ? "≥ " + fm(c.v) : c.op === "<" ? "≤ " + fm(c.v) : c.op === "=" ? "= " + fm(c.v) : "entre " + fm(c.v) + " y " + fm(c.v2); };
  const descF = (f = {}) => [f.pr && "prioridad " + f.pr, f.zona && "zona " + f.zona, f.canal && "canal " + cnl(f.canal), f.oferta && f.oferta.toLowerCase(), f.nue && "ingreso nuevo",
    ...(f.conds || []).map(c => CAMPOS[c.c].n.toLowerCase() + " " + opTxt(c)), f.top && "top " + ent(f.top)].filter(Boolean).join(" · ");

  /* ---------- gráficos armables (predefinidos, del agente o a mano) ---------- */
  const tituloW = w => (w.dim && w.t !== "kpi" ? METS[w.met].n + " por " + DIMS[w.dim].n : METS[w.met].n) + (descF(w.f) ? " · " + descF(w.f) : "");
  function calcW(w) {
    const l = consulta(w.f), M = METS[w.met];
    if (!w.dim || w.t === "kpi") return { l, total: M.f(l) };
    const D = DIMS[w.dim], g = new Map(D.o.map(k => [k, []]));
    for (const i of l) { const k = D.g(i); if (!g.has(k)) g.set(k, []); g.get(k).push(i); }
    return { l, v: [...g].filter(x => x[1].length).map(([n, x]) => ({ n, y: M.f(x), c: x.length })) };
  }
  function dibW(el, w) {
    if (!el) return;
    const r = calcW(w), M = METS[w.met];
    if (r.v == null) { el.innerHTML = `<div class="wk"><b class="num">${M.fm(r.total)}</b><span>${ent(r.l.length)} de ${ent(C.n)} clientes</span></div>`; return; }
    if (!r.v.length) { el.innerHTML = `<div class="vacio chico">Sin clientes con esos filtros</div>`; return; }
    const t = (w.t === "dona" && r.v.some(x => x.y < 0)) || (w.t === "linea" && r.v.length < 2) ? "barras" : w.t, aria = tituloW(w);
    const tip = k => `${esc(r.v[k].n)}<br>${M.n} <b>${M.fm(r.v[k].y)}</b><br>Clientes <b>${ent(r.v[k].c)}</b>`;
    if (t === "tabla") el.innerHTML = `<div class="wt"><table><thead><tr><th>${cap(DIMS[w.dim].n)}</th><th class="n">${M.n}</th><th class="n">Clientes</th></tr></thead><tbody>${r.v.map(x => `<tr><td>${esc(x.n)}</td><td class="n num"><b>${M.fm(x.y)}</b></td><td class="n num">${ent(x.c)}</td></tr>`).join("")}</tbody></table></div>`;
    else if (t === "dona") G.dona(el, { v: r.v, fy: M.fc, aria, tip });
    else if (t === "linea") G.linea(el, { v: r.v, fy: M.fc, aria, tip });
    else G.barras(el, { v: r.v, fy: M.fc, aria, tip });
  }
  const TIPOS = [["barras", "Barras"], ["linea", "Línea"], ["dona", "Dona"], ["tabla", "Tabla"]];
  const tarjW = (w, k, ed) => `<div class="tarj wid" id="w${k}"><div class="tit"><h2>${esc(tituloW(w))}</h2>${ed
    ? `<div class="esp fila">${w.dim && w.t !== "kpi" ? pares("wt" + k, TIPOS, w.t) : ""}<button class="b ic" data-del="${k}" title="Quitar" aria-label="Quitar ${esc(tituloW(w))}">${ic("bas")}</button></div>`
    : `<button class="b ic esp" data-cp="${k}" title="Copiar a Mi panel" aria-label="Copiar a Mi panel">${ic("mas")}</button>`}</div><div class="wg"></div></div>`;

  /* ================= 3. RESULTADOS ================= */
  const RS = { tab: S.rtab || "impacto", q: 10 };
  function vResultados(v) {
    v.innerHTML = `<div class="cab"><div><h1>Resultados</h1></div>${pares("rtab", [["impacto", "Impacto", "ray"], ["data", "Data", "cre"], ["modelo", "Modelo", "res"], ["panel", "Mi panel", "est"]], RS.tab)}</div><div id="rc"></div>`;
    $$("#rtab button").forEach(b => b.onclick = () => { RS.tab = S.rtab = b.dataset.k; guardar(); pintar(); });
    ({ impacto: rImpacto, data: rData, modelo: rModelo, panel: rPanel })[RS.tab]($("#rc"), v);
  }
  function cardCamp() {
    const c = S.camp ? cuenta() : null, ac = c && Math.max(c.n, S.camp.total);
    return `<div class="tarj"><div class="tit"><h2>Campaña actual</h2>${c && S.camp.sim ? '<span class="et sim">Simulada</span>' : ""}</div>${c ? `<div class="emb num">${[["Cartera", ac, "#A7DCC8"], ["Campaña", c.n, "#34C393"], ["Gestionados", c.g, "#059669"], ["Aceptaron", c.a, "#053B2D"]].map(([t, n, k]) => `<div>${t}<span><i style="width:${75 * Math.sqrt(n / ac)}%;background:${k}"></i>${ent(n)}</span></div>`).join("")}</div>
      <div class="kms num" style="margin-bottom:0"><div>Esperado<b>${pct(S.camp.p.reduce((s, x) => s + x, 0) / c.n * S.sup.cierre / 100, 1)}</b></div><div class="ok">Logrado<b>${c.g ? pct(c.a / c.g, 1) : "–"}</b></div><div class="ok">Margen<b>${sol(c.a * S.sup.margen)}</b></div></div>` : `<div class="vacio" style="padding:40px 10px">${ic("camp")}<h2>Sin campaña activa</h2><a class="b p" href="#campanas">Ir a Campañas</a></div>`}</div>`;
  }
  function rImpacto(el, vista) {
    const bolas = () => [...Array(100).keys()].map(i => `<i style="animation-delay:${i * 6}ms"></i>`).join(""), az = MT.tasa;
    el.innerHTML = `<div class="heroe"><div><span class="sello">Agosto 2025 · ${ent(MT.n)} clientes reales que el modelo no vio</span><h2 id="hh"></h2>
      <div class="hq"><div class="fila"><label for="hq">Contactar al</label><b class="num" id="hqv"></b><div class="seg osc esp" id="hc">${Object.entries(CAN).map(([k, c]) => `<button data-k="${k}" aria-pressed="${S.canal === k}" title="${c[0]}" aria-label="${c[0]}">${ic(c[1])}</button>`).join("")}</div></div><input type="range" id="hq" min="1" max="100" step="1" value="${RS.q}"></div></div>
      <div class="gr2"><div><div class="grilla" id="gp">${bolas()}</div><p><b id="np" class="num"></b> de 100 · PREVIA</p></div><div><div class="grilla az" id="ga">${bolas()}</div><p><b id="na" class="num"></b> de 100 · al azar</p></div></div></div>
      <div class="kpis" id="ki"></div>
      <div class="rej"><div class="tarj"><div class="tit"><h2>Ganancia según cuántos contactas</h2><div class="ley"><span><i style="background:#059669"></i>PREVIA</span><span><i style="background:#A3B0BF"></i>Al azar</span></div></div><div id="gi"></div></div>${cardCamp()}</div>`;
    const dib = q => {
      RS.q = q; const r = calc(AGO, q), np = Math.round(r.ex * 100), na = Math.round(az * 100), R = $("#hq"); R.value = q; rango(R); $("#hqv").textContent = q + " %";
      $("#hh").innerHTML = `De cada 100 contactos, <em>${np}</em> terminan en crédito`;
      $$("#gp i").forEach((b, k) => b.classList.toggle("on", k < np)); $$("#ga i").forEach((b, k) => b.classList.toggle("on", k < na)); $("#np").textContent = np; $("#na").textContent = na;
      let q2 = q; for (let k = .1; k <= q; k += .1) if (AGO.cr(k) >= r.az) { q2 = k; break; }
      const ah = Math.max(0, r.n - Math.round(MT.n * q2 / 100)), cn = cnl(S.canal);
      $("#ki").innerHTML = kpi("cre", "Créditos extra", [r.cr - r.az, "ent"], `<b>${ent(r.cr)}</b> con PREVIA · ${ent(r.az)} al azar`, 0, "Créditos captados con PREVIA menos los que se captan contactando al azar a la misma cantidad de clientes.")
        + kpi("sol", "Ganancia extra", [r.g - r.ga, "sol"], `<b>${sol(r.g)}</b> con PREVIA · ${sol(r.ga)} al azar`, 1, `Por ${cn}: cierre ${S.sup.cierre} %, margen ${sol(S.sup.margen)} y S/ ${S.sup[S.canal]} por contacto. Se editan en Campañas.`)
        + kpi("ray", "Contactos ahorrados", [ah, "ent"], `<b>${pct(r.n ? ah / r.n : 0)}</b> menos para lograr lo mismo que al azar`, 0, "Contactos que PREVIA se ahorra para captar los mismos créditos que al azar.")
        + kpi("est", "Captas del mes", [r.cap, "pct"], `de los créditos, contactando a <b>${ent(r.n)}</b>`, 0, "Parte de todos los créditos de agosto que estaba en el grupo contactado.");
      animar($("#ki"));
      const todo = PQ.map(k => calc(AGO, k));
      G.curva($("#gi"), { a: todo.map(c => c.g), b: todo.map(c => c.ga), alto: 300, corte: q, optimo: optimo(AGO), aria: "Ganancia neta según el porcentaje contactado", fy: corto, fp: sol, elegir: k => dib(Math.max(1, Math.round(k))), tip: (k, a, b) => `Contactar ${k.toFixed(0)} %<br>PREVIA <b>${sol(a)}</b><br>Al azar <b>${sol(b)}</b>` });
    };
    $("#hq").oninput = e => dib(+e.target.value);
    $$("#hc button").forEach(b => b.onclick = () => { S.canal = b.dataset.k; guardar(); marcar("#hc", b); dib(RS.q); });
    vista.redib = () => dib(RS.q); dib(RS.q);
  }
  const PRE = [{ t: "dona", met: "creditos", dim: "prioridad" }, { t: "barras", met: "creditos", dim: "zona" }, { t: "barras", met: "clientes", dim: "probabilidad" },
    { t: "barras", met: "prob", dim: "entidades" }, { t: "barras", met: "prob", dim: "ingreso" }, { t: "dona", met: "creditos", dim: "oferta" }];
  function rData(el, vista) {
    let nn = 0; if (C.cambio) for (let i = 0; i < C.n; i++) nn += C.cambio[i];
    const alta = [...Array(C.a).keys()];
    el.innerHTML = `<div class="kpis">${kpi("usr", "Clientes", [C.n, "ent"], `corte ${esc(C.corte)}`, 1)}${kpi("cre", "Créditos esperados", [C.total, "ent"], `<b>${pct(C.total / C.n)}</b> de éxito promedio`, 0, "Suma de las probabilidades de toda la cartera.")}${kpi("obj", "Concentración", [sumP(alta) / C.total, "pct"], `de los créditos está en el <b>10 %</b> de clientes`, 0, "Qué parte de los créditos esperados está en la prioridad alta.")}${kpi("ray", "Ingreso nuevo", [nn, "ent"], C.cambio ? "clientes, ~9 de cada 10 toman crédito" : "sin dato en este corte", 0, "Clientes cuyo ingreso declarado cambió este mes.")}</div>
      <div class="rej">${PRE.map((w, k) => tarjW(w, k, false)).join("")}</div>`;
    animar(el);
    $$("[data-cp]", el).forEach(b => b.onclick = () => { S.panel.push({ ...PRE[+b.dataset.cp] }); guardar(); aviso("Copiado a Mi panel"); });
    vista.redib = () => PRE.forEach((w, k) => dibW($(`#w${k} .wg`, el), w)); vista.redib();
  }
  let IMP = null;
  function importancia() {   // peso promedio de cada variable en el puntaje, sobre una muestra de la cartera
    if (IMP && IMP.C === C) return IMP.v;
    const s = new Float64Array(K), paso = Math.max(1, Math.floor(C.n / 600)); let n = 0;
    for (let i = 0; i < C.n; i += paso) { const a = MO.aportes(C.x, i * K); for (let j = 0; j < K; j++) s[j] += Math.abs(a[j]); n++; }
    IMP = { C, v: MO.cols.map((c, j) => [NOM[c][0], s[j] / n]).sort((a, b) => b[1] - a[1]).slice(0, 8) }; return IMP.v;
  }
  function rModelo(el, vista) {
    const cal = MT.deciles.reduce((s, d) => s + Math.abs(d[0] - d[1]), 0) / MT.deciles.length, im = importancia(), mx = im[0][1];
    el.innerHTML = `<div class="kpis">${kpi("res", "AUC", [MT.auc, "auc"], "en clientes no vistos", 1, "Qué tan bien ordena: 0.5 es al azar y 1 es perfecto.")}${kpi("obj", "Éxito en el top 10 %", [T10[1], "pct"], `<b>${(T10[1] / MT.tasa).toFixed(1)}×</b> vs al azar`)}${kpi("cre", "Captura con el 30 %", [CAP30[2], "pct"], `<b>${ent(MT.acum[60])}</b> de ${ent(MT.total)} créditos`)}${kpi("esc", "Error de calibración", [cal * 100, "pts"], "entre lo predicho y lo real", 0, "Diferencia promedio entre la probabilidad predicha y la tasa real en 10 grupos.")}</div>
      <div class="rej"><div class="tarj"><div class="tit"><h2>Éxito por segmento</h2><div class="ley"><span><i style="background:#475569"></i>Al azar ${pct(MT.tasa)}</span></div></div><div id="g1"></div></div>
      <div class="tarj"><div class="tit"><h2>Predicho vs real</h2><div class="ley"><span><i style="background:#0F172A"></i>Predicho</span><span><i style="background:#059669"></i>Real</span></div></div><div id="g2"></div></div>
      <div class="tarj"><div class="tit"><h2>Evolución del AUC</h2></div><div id="g3"></div></div>
      <div class="tarj"><div class="tit"><h2>Lo que más pesa</h2></div><div class="pesos">${im.map(([n, x]) => `<div><span>${n}</span><i style="width:${(100 * x / mx).toFixed(1)}%"></i></div>`).join("")}</div></div></div>
      <div class="tarj resp"><h2>${ic("esc")}Uso responsable</h2><ul><li>Solo ordena a quién contactar: no aprueba ni rechaza créditos.</li><li>El cálculo en vivo (modelo ligero) no usa género, edad, estado civil, vivienda ni educación.</li><li>Los datos se calculan en este equipo. Al enviar un aviso se abre tu Gmail, Outlook o WhatsApp con el texto listo; enviarlo lo decides tú.</li></ul></div>`;
    animar(el);
    vista.redib = () => {
      G.barras($("#g1"), { v: MT.segmentos.map(s => ({ n: s[0] * 100 + " %", y: s[1] })), base: MT.tasa, fy: x => pct(x), aria: "Éxito por segmento", tip: k => { const s = MT.segmentos[k]; return `Top ${s[0] * 100} %<br>Éxito <b>${pct(s[1], 1)}</b><br>Captura <b>${pct(s[2], 1)}</b>`; } });
      G.barras($("#g2"), { v: MT.deciles.map((d, i) => ({ n: i + 1, y: d[1], ref: d[0] })), fy: (x, w) => w < 44 ? Math.round(x * 100) : pct(x), aria: "Tasa real y predicha en 10 grupos", tip: k => `Grupo ${k + 1} de 10<br>Predicho <b>${pct(MT.deciles[k][0], 1)}</b><br>Real <b>${pct(MT.deciles[k][1], 1)}</b>` });
      G.linea($("#g3"), { v: MT.versiones.map(x => ({ n: x[0], y: x[1] })), fy: x => x.toFixed(3), aria: "AUC por versión del modelo", tip: k => `${MT.versiones[k][0]}<br>AUC <b>${MT.versiones[k][1].toFixed(4)}</b>` });
    };
    vista.redib();
  }
  const EJW = ["Créditos esperados por zona", "Dona de clientes por prioridad", "Probabilidad promedio por rango de ingreso en líneas", "Indicador de clientes con ingreso nuevo", "Ingreso promedio por oferta solo prioridad alta", "Tabla de ganancia esperada por zona"];
  function rPanel(el, vista) {
    const P = S.panel, op = (id, l, v) => `<select id="${id}">${l.map(([k, t]) => `<option value="${k}"${k === v ? " selected" : ""}>${t}</option>`).join("")}</select>`;
    el.innerHTML = `<div class="tarj agp"><div class="fila"><span class="av">${ic("bot")}</span><h2>Pídele al agente un indicador o gráfico</h2></div>
      <form id="fp" class="pregunta"><input id="pp" autocomplete="off" placeholder="Ej.: créditos esperados por zona solo prioridad alta" aria-label="Describe el gráfico"><button class="b p">${ic("est")}Crear</button></form>
      <div class="sug">${EJW.map(t => `<button class="chip" type="button">${t}</button>`).join("")}</div>
      <details class="des"><summary>${ic("aju")}Armar a mano</summary><div class="mano">
        <label class="c">Qué medir${op("mm", Object.entries(METS).map(([k, m]) => [k, m.n]), "creditos")}</label>
        <label class="c">Agrupar por${op("md", [["", "Sin agrupar (indicador)"], ...Object.entries(DIMS).map(([k, d]) => [k, cap(d.n)])], "zona")}</label>
        <label class="c">Tipo${op("mt", TIPOS, "barras")}</label>
        <label class="c">Prioridad${op("mp", [["", "Todas"], ["alta", "Alta"], ["media", "Media"], ["baja", "Baja"]], "")}</label>
        <label class="c">Zona${op("mz", [["", "Todas"], ...ZN.map(z => [z, z])], "")}</label>
        <button class="b p" id="madd" type="button">${ic("mas")}Agregar</button></div></details></div>
      ${P.length ? `<div class="rej" id="pg">${P.map((w, k) => tarjW(w, k, true)).join("")}</div>` : `<div class="tarj vacio">${ic("est")}<h2>Tu panel está vacío</h2><p>Escribe arriba lo que quieres ver o elige un ejemplo.</p></div>`}`;
    const nuevoW = w => { S.panel.push(w); guardar(); pintar(); aviso("Agregado a Mi panel: " + tituloW(w)); };
    const pedir = t => { const w = widgetDe(entender(t)); if (!w) return aviso("No entendí qué graficar. Prueba: «créditos esperados por zona»", true); nuevoW(w); };
    $("#fp").onsubmit = e => { e.preventDefault(); pedir($("#pp").value); };
    $$(".sug .chip", el).forEach(b => b.onclick = () => pedir(b.textContent));
    $("#madd").onclick = () => { const d = $("#md").value, f = {}; if ($("#mp").value) f.pr = $("#mp").value; if ($("#mz").value) f.zona = $("#mz").value; nuevoW({ t: d ? $("#mt").value : "kpi", met: $("#mm").value, dim: d || null, f }); };
    P.forEach((w, k) => $$(`#wt${k} button`, el).forEach(b => b.onclick = () => { w.t = b.dataset.k; guardar(); marcar("#wt" + k, b); $(`#w${k} h2`).textContent = tituloW(w); dibW($(`#w${k} .wg`), w); }));
    $$("[data-del]", el).forEach(b => b.onclick = () => { S.panel.splice(+b.dataset.del, 1); guardar(); pintar(); });
    vista.redib = () => P.forEach((w, k) => dibW($(`#w${k} .wg`, el), w)); vista.redib();
  }

  /* ================= 4. NOTIFICACIONES ================= */
  const NT = { tab: "bandeja", para: "equipo", pl: "asignacion", canal: "gmail", sel: 0, hechos: new Set(), ed: {} };
  const PL = { equipo: [["asignacion", "Asignación de campaña"], ["prioritarios", "Clientes prioritarios"]], gerente: [["resumen", "Resumen de campaña"], ["impacto", "Impacto del mes"]], clientes: [["oferta", "Oferta personalizada"]] };
  const CNL = { gmail: ["Gmail", "cor"], outlook: ["Outlook", "cor"], correo: ["App de correo", "cor"], whatsapp: ["WhatsApp", "wsp"] };
  const REG = [["ing", "Hay clientes con ingreso nuevo"], ["alta", "Hay clientes de prioridad alta sin campaña"], ["camp", "La campaña avanza"], ["meta", "Se cumple la meta de créditos aceptados"], ["corte", "Se carga un corte nuevo"]];
  const go = r => { cerrar(); if (ruta() === r) pintar(); else location.hash = r; };
  const irNotif = (para, pl) => { Object.assign(NT, { tab: "enviar", para, pl, sel: 0 }); go("notificaciones"); };
  function alertas() {
    const r = [], R = S.reglas;
    if (R.ing && C.cambio) {
      const l = []; for (let i = 0; i < C.n; i++) if (C.cambio[i]) l.push(i);
      if (l.length) r.push({ k: "ing" + C.corte + l.length, ic: "ray", t: `${u1(l.length, "cliente actualizó", "clientes actualizaron")} su ingreso`, d: "Históricamente 9 de cada 10 toman crédito. Conviene contactarlos hoy.", b: [["Crear campaña", "camp", () => crear(l)], ["Ver en la lista", "obj", () => { Object.assign(F, { pr: "todas", cam: true, ab: true, pag: 0 }); go("oportunidades"); }]] });
    }
    if (R.alta) {
      const enC = new Set(S.camp ? S.camp.ids : []), l = []; for (let i = 0; i < C.a; i++) if (!enC.has(C.id(i))) l.push(i);
      if (l.length) r.push({ k: "alta" + C.corte + l.length, ic: "obj", t: `${u1(l.length, "cliente", "clientes")} de prioridad alta sin campaña`, d: `Suman ${ent(sumP(l))} créditos esperados este mes.`, b: [["Crear campaña", "camp", () => crear(l)], ["Avisar al equipo", "env", () => irNotif("equipo", "prioritarios")]] });
    }
    if (S.camp) {
      const c = cuenta();
      if (R.camp) r.push({ k: `camp${c.n}-${c.g}-${c.a}`, ic: "camp", t: `Campaña ${pct(c.g / c.n)} gestionada`, d: `${u1(c.a, "aceptó", "aceptaron")} · ${ent(c.n - c.g)} pendientes.`, b: [["Resumen al gerente", "env", () => irNotif("gerente", "resumen")], ["Ver campaña", "pla", () => irEjecutar()]] });
      if (R.meta && c.a >= S.meta) r.push({ k: `meta${S.meta}-${c.a}`, ic: "est", t: `Meta cumplida: ${u1(c.a, "crédito aceptado", "créditos aceptados")}`, d: `La meta era ${ent(S.meta)}.`, b: [["Avisar al gerente", "env", () => irNotif("gerente", "resumen")]] });
    }
    if (R.corte && C.vivo) r.push({ k: "corte" + C.corte + C.n, ic: "sub", t: `Nuevo corte: ${C.corte}`, d: `${ent(C.n)} clientes recalculados en este equipo.`, b: [["Ver oportunidades", "obj", () => go("oportunidades")]] });
    return r;
  }
  function badge() { const b = $("#bdg"); if (!b) return; const n = alertas().filter(a => !S.leidas.includes(a.k)).length; b.textContent = n; b.hidden = !n; }
  const firma = () => `\n\n${S.cfg.asesor || "Equipo comercial"}\n${S.cfg.banco || "tu banco"} · enviado desde PREVIA`;
  function destinatarios(para, pl) {
    const c = S.camp, eq = S.equipo.filter(p => p.rol !== "Gerente"), d = [];
    if (para === "clientes") {
      if (c) c.ids.forEach((id, k) => { const i = buscarId(id); if (c.r[id] || i == null || d.length >= 40) return; d.push({ k: id, n: id, det: `${pct(c.p[k])} · ${oferta(i)[0]}`, mail: S.cfg.mail, tel: S.cfg.tel, asunto: "Una propuesta para ti", cuerpo: mensaje(i) }); });
      return d;
    }
    if (para === "gerente") {
      let asunto, cuerpo;
      if (pl === "resumen" && c) {
        const cu = cuenta(), s = c.p.reduce((a, b) => a + b, 0), zs = ZN.map(z => [z, c.ids.filter(id => !c.r[id] && lugar(id).zo === z).length]);
        asunto = `Campaña por ${cnl(c.canal)}: ${pct(cu.g / cu.n)} gestionada`;
        cuerpo = `Hola {n},\n\nAsí va la campaña por ${cnl(c.canal)} (corte ${C.corte}):\n• Clientes: ${ent(cu.n)}\n• Gestionados: ${ent(cu.g)} (${pct(cu.g / cu.n)})\n• Aceptaron: ${ent(cu.a)}\n• Créditos esperados: ${ent(s)}\n• Ganancia esperada: ${sol(s * S.sup.cierre / 100 * S.sup.margen - cu.n * S.sup[c.canal])}\n\nPendientes por zona: ${zs.map(z => `${z[0]} ${ent(z[1])}`).join(" · ")}`;
      } else {
        const alta = [...Array(C.a).keys()], r = calc(AGO, 10);
        asunto = `Oportunidades del mes · corte ${C.corte}`;
        cuerpo = `Hola {n},\n\nResumen del corte ${C.corte}:\n• Clientes: ${ent(C.n)}\n• Créditos esperados: ${ent(C.total)}\n• Prioridad alta: ${ent(C.a)} clientes con ${ent(sumP(alta))} créditos esperados (${pct(sumP(alta) / C.total)} del total)\n\nMedido en agosto con clientes que el modelo no vio: contactando al 10 % de arriba, ${Math.round(r.ex * 100)} de cada 100 contactos terminan en crédito (al azar, ${Math.round(MT.tasa * 100)}).`;
      }
      return S.equipo.filter(p => p.rol === "Gerente").map(p => ({ k: p.mail || p.n, n: p.n, det: p.rol, mail: p.mail, tel: p.tel, asunto, cuerpo: cuerpo.replace("{n}", p.n.split(" ")[0]) + firma() }));
    }
    return eq.map(p => {
      const nom = p.n.split(" ")[0], z = ZN.includes(p.zona) ? p.zona : null, base = { k: p.mail || p.n, n: p.n, mail: p.mail, tel: p.tel };
      if (pl === "asignacion" && c) {
        const mios = []; c.ids.forEach((id, k) => { if (!c.r[id] && (!z || lugar(id).zo === z)) mios.push(k); });
        const s = mios.reduce((a, k) => a + c.p[k], 0), ru = z ? datosRuta(c, z, 8) : {};
        const lista = mios.slice(0, 10).map((k, j) => { const i = buscarId(c.ids[k]); return `${j + 1}. ${c.ids[k]} · ${pct(c.p[k])}${i != null ? " · " + oferta(i)[0] : ""}`; }).join("\n");
        return { ...base, det: `${p.zona} · ${u1(mios.length, "cliente", "clientes")}`, asunto: `Tu lista de la campaña${z ? " · zona " + z : ""}`,
          cuerpo: `Hola ${nom},\n\nTe asigno ${u1(mios.length, "cliente", "clientes")}${z ? " de la zona " + z : ""} para la campaña por ${cnl(c.canal)} (corte ${C.corte}). Se esperan ${ent(s)} créditos.${lista ? "\n\nEmpieza por estos:\n" + lista : ""}${mios.length > 10 ? `\n… y ${ent(mios.length - 10)} más en PREVIA` : ""}${ru.tram ? "\n\nRuta sugerida de visitas:\n" + ru.tram[0] : ""}` + firma() };
      }
      const enC = new Set(c ? c.ids : []), l = []; for (let i = 0; i < C.a && l.length < 10; i++) if (!enC.has(C.id(i)) && (!z || zonaDe(i) === z)) l.push(i);
      return { ...base, det: `${p.zona} · ${u1(l.length, "cliente", "clientes")}`, asunto: `Clientes prioritarios de hoy${z ? " · zona " + z : ""}`,
        cuerpo: `Hola ${nom},\n\nEstos clientes${z ? " de la zona " + z : ""} tienen la mayor probabilidad de tomar un crédito este mes:\n${l.map((i, k) => `${k + 1}. ${C.id(i)} · ${pct(C.p[i])} · ${oferta(i)[0]} · ${CAN[canalDe(i)][0]}`).join("\n")}\n\nContáctalos primero.` + firma() };
    });
  }
  function enviarUno(d, canal) {   // abre el canal con todo listo: enviar lo confirma la persona
    const tel = (d.tel || "").replace(/\D/g, ""), su = encodeURIComponent(d.asunto), bo = encodeURIComponent(d.cuerpo), to = encodeURIComponent(d.mail || "");
    if (canal === "whatsapp") { if (!tel) { aviso("Falta el teléfono de " + d.n, true); return false; } abrir(`https://wa.me/${tel.length === 9 ? "51" + tel : tel}?text=${bo}`); }
    else if (canal === "outlook") abrir(`https://outlook.office.com/mail/deeplink/compose?to=${to}&subject=${su}&body=${bo}`);
    else if (canal === "correo") abrir(`mailto:${encodeURIComponent(d.mail || "")}?subject=${su}&body=${bo}`, false);
    else abrir(`https://mail.google.com/mail/?view=cm&fs=1&to=${to}&su=${su}&body=${bo}`);
    S.envios.unshift({ t: Date.now(), a: d.n, c: canal, s: d.asunto }); S.envios.splice(60); guardar(); aviso(`Listo para enviar a ${d.n} por ${CNL[canal][0]}`); return true;
  }
  function vNotificaciones(v) {
    const al = alertas(), nu = al.filter(a => !S.leidas.includes(a.k)).length;
    v.innerHTML = `<div class="cab"><div><h1>Notificaciones</h1></div>${pares("ntab", [["bandeja", "Bandeja" + (nu ? " · " + nu : ""), "bell"], ["enviar", "Enviar", "env"], ["equipo", "Equipo", "usr"], ["historial", "Historial", "his"]], NT.tab)}</div><div id="nc"></div>`;
    $$("#ntab button").forEach(b => b.onclick = () => { NT.tab = b.dataset.k; pintar(); });
    ({ bandeja: nBandeja, enviar: nEnviar, equipo: nEquipo, historial: nHistorial })[NT.tab]($("#nc"), al);
  }
  function nBandeja(el, al) {
    el.innerHTML = `<div class="nb"><div class="alertas">${al.length ? al.map((a, k) => `<div class="tarj alerta${S.leidas.includes(a.k) ? "" : " nueva"}"><span class="ai">${ic(a.ic)}</span><div><h2>${a.t}</h2><p>${a.d}</p><div class="fila">${a.b.map((b, j) => `<button class="b ch${j ? "" : " p"}" data-a="${k}-${j}">${ic(b[1])}${b[0]}</button>`).join("")}</div></div></div>`).join("") : `<div class="tarj vacio">${ic("ok")}<h2>Todo al día</h2></div>`}</div>
      <div class="tarj reglas"><h2>Avisarme cuando…</h2>${REG.map(([k, t]) => `<label class="sw"><input type="checkbox" data-r="${k}" ${S.reglas[k] ? "checked" : ""}><span>${t}</span></label>`).join("")}<label class="c">Meta de créditos aceptados<input type="number" id="meta" min="1" step="1" value="${S.meta}"></label></div></div>`;
    $$("[data-a]", el).forEach(b => b.onclick = () => { const [k, j] = b.dataset.a.split("-").map(Number); al[k].b[j][2](); });
    $$("[data-r]", el).forEach(x => x.onchange = () => { S.reglas[x.dataset.r] = x.checked; guardar(); pintar(); });
    $("#meta").onchange = e => { const x = Math.round(+e.target.value); if (x >= 1) { S.meta = x; guardar(); pintar(); } else e.target.value = S.meta; };
    S.leidas = al.map(a => a.k); guardar(); badge();
  }
  function nEnviar(el) {
    const camp = !!S.camp;
    if (!camp && NT.para === "clientes") NT.para = "equipo";
    if (!camp && NT.pl === "asignacion") NT.pl = "prioritarios";
    if (!camp && NT.pl === "resumen") NT.pl = "impacto";
    if (!PL[NT.para].some(x => x[0] === NT.pl)) NT.pl = PL[NT.para].find(x => camp || !["asignacion", "resumen"].includes(x[0]))[0];
    const D = destinatarios(NT.para, NT.pl), cl = d => NT.para + NT.pl + d.k, hechos = D.filter(d => NT.hechos.has(cl(d))).length;
    NT.sel = Math.max(0, Math.min(NT.sel, D.length - 1));
    el.innerHTML = `<div class="ne"><div class="tarj cfgn">
        <div class="paso"><span>Para</span>${pares("np", [["equipo", "Equipo", "usr"], ["gerente", "Gerente", "est"], ["clientes", "Clientes", "cre"]], NT.para)}</div>
        <div class="paso"><span>Mensaje</span>${pares("npl", PL[NT.para], NT.pl)}</div>
        <div class="paso"><span>Canal</span>${pares("nca", Object.entries(CNL).map(([k, c]) => [k, c[0], c[1]]), NT.canal)}</div>
        <div class="paso"><span>Destinatarios</span><b class="num">${ent(hechos)} de ${ent(D.length)} enviados</b></div>
        <div class="dest" id="nd">${D.map((d, k) => `<button class="dst${k === NT.sel ? " on" : ""}" data-k="${k}"><span class="avt">${esc(d.n.split(" ").map(x => x[0]).join("").slice(0, 2))}</span><span class="dn"><b>${esc(d.n)}</b><small>${esc(d.det)}</small></span>${NT.hechos.has(cl(d)) ? `<span class="okd">${ic("ok")}Enviado</span>` : ""}</button>`).join("") || `<div class="vacio chico">${NT.para === "gerente" ? "Agrega una persona con rol Gerente en Equipo" : NT.para === "clientes" ? "Todos los clientes de la campaña ya fueron gestionados" : "Agrega personas en Equipo"}</div>`}</div></div>
      <div class="tarj correo">${D.length ? `<div class="cc"><span>Para</span><b id="npara"></b></div><input id="nas" aria-label="Asunto"><textarea id="ncu" rows="15" aria-label="Mensaje"></textarea>
        <div class="fila"><button class="b p" id="nenv">${ic("env")}<span></span></button><button class="b" id="ncop">${ic("cop")}Copiar</button></div>` : `<div class="vacio">${ic("cor")}<h2>Nada que enviar</h2></div>`}</div></div>`;
    if (!camp) { ["#np [data-k=clientes]", "#npl [data-k=asignacion]", "#npl [data-k=resumen]"].forEach(s => { const b = $(s); if (b) { b.disabled = true; b.title = "Primero crea una campaña"; } }); }
    $$("#np button").forEach(b => b.onclick = () => { NT.para = b.dataset.k; NT.pl = PL[NT.para][0][0]; NT.sel = 0; nEnviar(el); });
    $$("#npl button").forEach(b => b.onclick = () => { NT.pl = b.dataset.k; NT.sel = 0; nEnviar(el); });
    $$("#nca button").forEach(b => b.onclick = () => { NT.canal = b.dataset.k; nEnviar(el); });
    $$("#nd .dst").forEach(b => b.onclick = () => { NT.sel = +b.dataset.k; nEnviar(el); });
    if (!D.length) return;
    const d = D[NT.sel], e = NT.ed[cl(d)] || {}, wsp = NT.canal === "whatsapp";
    $("#npara").textContent = `${d.n} · ${wsp ? (d.tel || "sin teléfono") : (d.mail || "sin correo")}`; $("#nas").value = e.asunto ?? d.asunto; $("#ncu").value = e.cuerpo ?? d.cuerpo; $("#nas").hidden = wsp;
    $("#nenv span").textContent = NT.hechos.has(cl(d)) ? "Enviar de nuevo" : "Enviar a " + d.n.split(" ")[0];
    const editar = () => { NT.ed[cl(d)] = { asunto: $("#nas").value, cuerpo: $("#ncu").value }; };
    $("#nas").oninput = editar; $("#ncu").oninput = editar;
    $("#nenv").onclick = () => {
      if (!enviarUno({ ...d, asunto: $("#nas").value, cuerpo: $("#ncu").value }, NT.canal)) return;
      NT.hechos.add(cl(d)); const sig = D.findIndex((x, k) => k > NT.sel && !NT.hechos.has(cl(x))); if (sig >= 0) NT.sel = sig; nEnviar(el);
    };
    $("#ncop").onclick = () => {
      const t = (wsp ? "" : $("#nas").value + "\n\n") + $("#ncu").value, ok = () => aviso("Mensaje copiado");
      (navigator.clipboard ? navigator.clipboard.writeText(t) : Promise.reject()).then(ok, () => { $("#ncu").select(); document.execCommand("copy"); ok(); });
    };
  }
  function nEquipo(el) {
    const sel = (c, l, v) => `<select data-c="${c}" aria-label="${c}">${l.map(x => `<option${x === v ? " selected" : ""}>${x}</option>`).join("")}</select>`;
    el.innerHTML = `<div class="tarj"><div class="tabla eq"><table><thead><tr><th>Nombre</th><th>Rol</th><th>Zona</th><th>Correo</th><th>Teléfono</th><th></th></tr></thead><tbody>${S.equipo.map((p, k) => `<tr data-k="${k}"><td><input type="text" data-c="n" value="${esc(p.n)}" aria-label="Nombre"></td><td>${sel("rol", ["Asesor", "Asesora", "Supervisor", "Gerente"], p.rol)}</td><td>${sel("zona", [...ZN, "Todas"], p.zona)}</td><td><input type="email" data-c="mail" value="${esc(p.mail)}" aria-label="Correo"></td><td><input type="tel" data-c="tel" value="${esc(p.tel)}" placeholder="999 888 777" aria-label="Teléfono"></td><td><button class="b ic" data-del="${k}" aria-label="Quitar a ${esc(p.n)}">${ic("bas")}</button></td></tr>`).join("")}</tbody></table></div>
      <div class="fila" style="margin-top:14px"><button class="b p" id="eadd">${ic("mas")}Agregar persona</button></div></div>`;
    $$("tbody tr", el).forEach(r => $$("[data-c]", r).forEach(x => { x.oninput = x.onchange = () => { S.equipo[+r.dataset.k][x.dataset.c] = x.value.trim(); guardar(); }; }));
    $$("[data-del]", el).forEach(b => b.onclick = () => { S.equipo.splice(+b.dataset.del, 1); guardar(); nEquipo(el); });
    $("#eadd").onclick = () => { S.equipo.push({ n: "Nueva persona", rol: "Asesor", zona: "Centro", mail: "", tel: "" }); guardar(); nEquipo(el); const x = $$("tbody [data-c=n]", el).pop(); x.focus(); x.select(); };
  }
  function nHistorial(el) {
    const fe = t => new Date(t).toLocaleString("es-PE", { day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" });
    el.innerHTML = `<div class="tarj">${S.envios.length ? `<div class="his">${S.envios.map(e => `<div><span class="ai">${ic(CNL[e.c][1])}</span><div><b>${esc(e.s)}</b><small>${esc(e.a)} · ${CNL[e.c][0]} · ${fe(e.t)}</small></div></div>`).join("")}</div><div class="fila" style="margin-top:14px"><button class="b" id="hbor">${ic("bas")}Borrar historial</button></div>` : `<div class="vacio">${ic("his")}<h2>Aún no hay envíos</h2></div>`}</div>`;
    const b = $("#hbor"); if (b) b.onclick = () => { S.envios = []; guardar(); nHistorial(el); };
  }

  /* ================= 5. AGENTE: entiende español y trabaja sobre la misma cartera ================= */
  const norm = s => String(s).toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "").replace(/[¿?¡!]/g, " ").replace(/\s+/g, " ").trim();
  const numero = (s, u) => { s = s.replace(/\s/g, ""); let v = /^\d{1,3}([.,]\d{3})+$/.test(s) ? +s.replace(/[.,]/g, "") : parseFloat(s.replace(",", ".")); if (/^(mil|k)/.test(u || "")) v *= 1000; return v; };
  const CANW = [["whatsapp", /whats ?app|wsp|wasap/], ["correo", /correo|e-?mail|\bmail\b|gmail|outlook/], ["visita", /visita|visitar|presencial/], ["llamada", /llamad|llamar|llamo|llame|telefon/]];
  const DIMW = [["nuevo", "ingreso nuevo|cambio de ingreso"], ["zona", "zonas?|distritos?"], ["prioridad", "prioridad(?:es)?"], ["canal", "canal(?:es)?(?: sugeridos?)?"], ["oferta", "ofertas?|productos?"], ["ingreso", "(?:rangos? de )?ingresos?|sueldos?"], ["deuda", "(?:rangos? de )?deudas?"], ["entidades", "(?:numero de )?entidades(?: con deuda)?|bancos"], ["probabilidad", "(?:rangos? de |grupos? de )?probabilidad(?:es)?|deciles?|grupos?"], ["tarjeta", "(?:uso de )?tarjetas?"]];
  const TIPW = [["dona", /\b(?:dona|donut|torta|pastel|circular|pie)\b/], ["linea", /\blineas?\b/], ["tabla", /\btabla\b/], ["kpi", /\b(?:indicador|kpi|cifra)\b/], ["barras", /\b(?:barras?|columnas?)\b/]];
  const MW = [["ganancia", /ganancia|utilidad|margen|rentab|dinero/], ["creditos", /creditos|desembolsos|tomaran|tomarian/], ["ingreso", /ingresos?|sueldo/], ["deuda", /deuda/], ["prob", /probabilidad|tasa|exito|puntaje|conversion/], ["clientes", /clientes|cuant|cantidad|numero de|personas/]];
  const CMP = /(?<=\s)(?:(entre)\s*(?:s\/\s*)?(\d[\d.,]*)\s*(%|mil\b|k\b)?\s*y\s*(?:s\/\s*)?(\d[\d.,]*)\s*(%|mil\b|k\b)?|(mayor(?:es)? (?:a|que|de)|mas de|mas que|arriba de|encima de|sobre|superior(?:es)? a|al menos|minimo(?: de)?|desde|>=?|menor(?:es)? (?:a|que|de)|menos de|debajo de|inferior(?:es)? a|maximo(?: de)?|hasta|<=?|igual a|=)\s*(?:s\/\s*)?(-?\d[\d.,]*)\s*(%|mil\b|k\b|soles)?)/g;
  function entender(t0) {
    let t = " " + norm(t0) + " "; const q = { f: {}, n0: t.trim() }; let m;
    const quita = s => { t = t.replace(s, " "); };
    for (const x of t.match(/\b[a-z]{1,5}-?\d{3,}\b/g) || []) { const i = buscarId(x.toUpperCase()); if (i != null) { q.id = i; quita(x); break; } }
    for (const [k, re] of DIMW) { const r = new RegExp("\\b(?:por|segun|para cada|en cada|por cada|agrupad[oa]s? por)\\s+(?:" + re + ")\\b"); if (r.test(t)) { q.dim = k; quita(r); break; } }
    if ((m = t.match(/\bprioridad (alta|media|baja)\b|\b(alta|media|baja) prioridad\b|\blos de (alta|media|baja)\b/))) { q.f.pr = m[1] || m[2] || m[3]; quita(m[0]); }
    if ((m = t.match(/\bzona\s+(norte|centro|sur|este)\b|\b(?:en|de|del|el)\s+(norte|centro|sur)\b|\b(?:en el|del)\s+(este)\b(?!\s+(?:mes|corte|cliente|ano|grupo))/))) { q.f.zona = cap(m[1] || m[2] || m[3]); quita(m[0]); }
    if ((m = t.match(/\b(unificar pagos|tarjeta a cuotas|renovacion|credito nuevo)\b/))) { q.f.oferta = { "unificar pagos": "Unificar pagos", "tarjeta a cuotas": "Tarjeta a cuotas", renovacion: "Renovación", "credito nuevo": "Crédito nuevo" }[m[1]]; quita(m[0]); }
    if ((m = t.match(/\b(?:con |que )?(?:ingreso nuevo|actualiz\w* (?:su |el )?ingreso|cambi\w* (?:de |su |el )?ingreso)\b/))) { q.f.nue = 1; quita(m[0]); }
    if ((m = t.match(/\bcanal(?: sugerido)? (?:de |por )?(visita|llamada|whatsapp|correo)\b/))) { q.f.canal = m[1]; quita(m[0]); }
    for (const [k, re] of CANW) if (re.test(t)) { q.canal = k; break; }
    for (const [k, re] of TIPW) if (re.test(t)) { q.tipo = k; t = t.replace(re, " "); break; }
    // condiciones: «ingreso mayor a 3000», «más de 60 % de probabilidad», «deuda entre 5 mil y 20 mil»
    const cs = []; for (const [k, c] of Object.entries(CAMPOS)) { const re = new RegExp(c.re.source, "g"); let x; while ((x = re.exec(t))) cs.push({ k, a: x.index, b: x.index + x[0].length }); }
    cs.sort((x, y) => (y.b - y.a) - (x.b - x.a)); const cf = []; for (const c of cs) if (!cf.some(d => c.a < d.b && d.a < c.b)) cf.push(c);
    const borra = [], conds = []; let x; CMP.lastIndex = 0;
    while ((x = CMP.exec(t))) {
      const a = x.index, b = a + x[0].length, uno = !x[1], u = uno ? x[8] : (x[3] || x[5]), w = (x[6] || "");
      let v = numero(uno ? x[7] : x[2], uno ? x[8] : x[3]), v2 = uno ? null : numero(x[4], x[5]);
      if (!(v === v)) continue;
      const op = !uno ? "~" : /al menos/.test(w) ? ">" : /menor|menos|debajo|inferior|maximo|hasta|</.test(w) ? "<" : /igual|^=$/.test(w) ? "=" : ">";
      const ant = cf.filter(c => c.b <= a && a - c.b < 45).sort((p, r) => r.b - p.b)[0], sig = cf.find(c => c.a >= b && c.a - b <= 6), fc = sig || ant;
      const k = fc ? fc.k : u === "%" ? "p" : "INGRESO";
      if (k === "p" && (u === "%" || v > 1)) { v /= 100; if (v2 != null) v2 /= 100; }
      conds.push({ c: k, op, v, v2 }); borra.push([a, b]); if (fc) borra.push([fc.a, fc.b]);
    }
    if (borra.length) { const ar = t.split(""); for (const [a, b] of borra) for (let i = a; i < b; i++) ar[i] = " "; t = ar.join(""); }
    if (conds.length) q.f.conds = conds;
    if ((m = t.match(/\b(?:al|el|del|un|top)\s*(\d+(?:[.,]\d+)?)\s*%/))) { q.share = Math.min(100, numero(m[1])); quita(m[0]); }
    if ((m = t.match(/\b(?:top|primer[oa]s|mejores)\s*(\d[\d.,]*)\b/) || t.match(/\b(\d[\d.,]*)\s*(?:mejores|primer[oa]s|clientes|personas|registros)\b/))) { q.n = Math.round(numero(m[1])); quita(m[0]); }
    if (q.share == null && (m = t.match(/\b(\d+(?:[.,]\d+)?)\s*%/))) q.suelto = Math.min(100, numero(m[1]));
    for (const [k, re] of MW) if (re.test(t)) { q.met = k; break; }
    return q;
  }
  const hayFiltro = f => !!(f.pr || f.zona || f.canal || f.oferta || f.nue || (f.conds && f.conds.length));
  function widgetDe(q) {
    if (!q.met && !q.dim && !hayFiltro(q.f)) return null;
    const kpiW = q.tipo === "kpi" || !q.dim;
    return { t: kpiW ? "kpi" : (q.tipo || "barras"), met: q.met || (q.dim ? "creditos" : "clientes"), dim: q.dim || null, f: { ...q.f } };
  }

  const AG = { msgs: [], hist: [], h: -1 };
  const avatar = () => `<span class="av">${$(".marca .icono svg").outerHTML}</span>`;
  const chips = l => `<div class="sug">${l.map(t => `<button class="chip" data-q="${esc(t)}">${esc(t)}</button>`).join("")}</div>`;
  const EJ = () => [`¿Cuántos clientes tienen más de 60 % de probabilidad?`, "Top 5 con ingreso mayor a 4000", "Crea una campaña por WhatsApp con los 50 mejores de la zona Norte", "Créditos esperados por zona",
    "Haz un gráfico de dona de clientes por prioridad", "¿Cuántos debo llamar para ganar más?", "Envía el resumen al gerente", `¿Por qué ${C.id(0)} tiene esa probabilidad?`];
  const miniK = l => `<div class="mk">${l.map(([t, v, h]) => `<div${h ? ' class="h"' : ""}><small>${t}</small><b class="num">${v}</b></div>`).join("")}</div>`;
  const tablaCli = (l, extra = []) => `<div class="wt"><table><thead><tr><th>#</th><th>Cliente</th><th class="n">Prob.</th><th>Prioridad</th><th>Oferta</th>${extra.map(c => `<th class="n">${CAMPOS[c].n}</th>`).join("")}</tr></thead><tbody>${l.map(i => `<tr><td class="num">${ent(i + 1)}</td><td><button class="id" data-i="${i}">${esc(C.id(i))}</button></td><td class="n num"><b>${pct(C.p[i])}</b></td><td><span class="et ${prio(i)}">${TXP[prio(i)]}</span></td><td>${oferta(i)[0]}</td>${extra.map(c => `<td class="n num">${CAMPOS[c].fm(valCampo(c, i))}</td>`).join("")}</tr>`).join("")}</tbody></table></div>`;
  const deF = f => descF(f) ? " con " + descF(f) : "";
  const exportar = (l, nombre) => bajar(nombre, [["orden", "cliente", "probabilidad", "prioridad", "canal", "oferta"]].concat(l.map(i => [i + 1, C.id(i), C.p[i].toFixed(4), TXP[prio(i)], CAN[canalDe(i)][0], oferta(i)[0]])));
  function aOport(f) {   // lleva los filtros que la lista entiende; avisa lo que no
    Object.assign(F, { pr: f.pr || "todas", q: "", pmin: 0, ing: 0, deu: 0, ent: 1, cam: !!f.nue, ab: true, pag: 0, ord: "p", as: false }); F.sel.clear();
    const no = [f.zona && "zona", f.canal && "canal", f.oferta && "oferta"].filter(Boolean);
    for (const c of f.conds || []) {
      if (c.op !== ">") { no.push(CAMPOS[c.c].n.toLowerCase()); continue; }
      if (c.c === "p") F.pmin = Math.min(.9, Math.round(c.v * 20) / 20); else if (c.c === "INGRESO") F.ing = Math.min(1e4, Math.round(c.v / 250) * 250);
      else if (c.c === "SALCAP_TOT_RCC") F.deu = Math.min(1e5, Math.round(c.v / 2500) * 2500); else if (c.c === "NROENT_TOT_RCC") F.ent = Math.min(6, Math.max(1, Math.round(c.v))); else no.push(CAMPOS[c.c].n.toLowerCase());
    }
    go("oportunidades"); if (no.length) aviso("La lista no filtra por " + no.join(", ") + ": usa al agente para eso", true);
  }
  const botCamp = (l, canal) => ({ t: `Crear campaña con ${ent(l.length)}`, ic: "camp", f: () => preguntarAccion(() => rHacerCamp(l, canal || S.canal, "")) });
  const botExp = (l, n) => ({ t: "Exportar", ic: "baj", f: () => exportar(l, n || "previa_agente.csv") });
  function rHacerCamp(l, canal, d, forzar) {
    if (S.camp && Object.keys(S.camp.r).length && !forzar) return { html: `<p>Ya hay una campaña con ${u1(cuenta().g, "gestión", "gestiones")} registradas. ¿La reemplazo por la nueva de ${u1(l.length, "cliente", "clientes")}?</p>`, bot: [{ t: "Sí, reemplazar", ic: "ok", p: 1, f: () => preguntarAccion(() => rHacerCamp(l, canal, d, true)) }, { t: "Ver campaña actual", ic: "pla", f: () => irEjecutar() }] };
    const prev = S.camp && JSON.parse(JSON.stringify(S.camp)), prevC = S.canal; nuevaCamp(l, canal); badge();
    const s = sumP(l), inv = l.length * S.sup[canal], g = s * S.sup.cierre / 100 * S.sup.margen - inv;
    return { pasos: ["Seleccioné " + u1(l.length, "cliente", "clientes") + (d ? " · " + d : ""), "Creé la campaña por " + cnl(canal)],
      html: `<p>Listo: campaña por <b>${cnl(canal)}</b> con <b>${u1(l.length, "cliente", "clientes")}</b>${d ? " (" + d + ")" : ""}.</p>${miniK([["Créditos esperados", ent(s)], ["Éxito por contacto", pct(s / l.length)], ["Inversión", sol(inv)], ["Ganancia esperada", sol(g), 1]])}`,
      bot: [{ t: "Ver campaña", ic: "pla", p: 1, f: () => irEjecutar() }, { t: "Avisar al equipo", ic: "env", f: () => irNotif("equipo", "asignacion") }, { t: "Deshacer", ic: "izq", f: b => { S.camp = prev; S.canal = prevC; guardar(); badge(); b.disabled = true; aviso(prev ? "Volví a la campaña anterior" : "Campaña deshecha"); } }] };
  }
  const respuestas = {
    saludo: () => ({ html: `<p>¡Hola! Estoy conectado a la cartera de <b>${esc(C.corte)}</b> (${ent(C.n)} clientes). Pregúntame lo que necesites o pídeme una acción.</p>${chips(EJ().slice(0, 4))}` }),
    ayuda: () => ({ html: `<p>Esto es lo que puedo hacer con la cartera:</p><div class="cap4">${[["obj", "Consultar", EJ()[0], EJ()[1]], ["camp", "Ejecutar", EJ()[2], EJ()[5]], ["est", "Personalizar", EJ()[3], EJ()[4]], ["env", "Notificar", EJ()[6], "Avisa al equipo de los clientes prioritarios"]].map(([i, t, a, b]) => `<div><b>${ic(i)}${t}</b>${chips([a, b])}</div>`).join("")}</div>` }),
    noEntendi: () => ({ html: `<p>No entendí del todo. Prueba con alguna de estas:</p>${chips(EJ().slice(0, 6))}` }),
    cliente: i => { const f = claveDe(i); return { pasos: ["Busqué " + C.id(i)], html: `<div class="ccli"><div><b>${esc(C.id(i))}</b> <span class="et ${prio(i)}">${TXP[prio(i)]}</span></div><b class="gran num">${pct(C.p[i])}</b><span>Puesto ${ent(i + 1)} de ${ent(C.n)} · ${oferta(i)[0]} · ${CAN[canalDe(i)][0]}</span><span>${f.n}: <b>${f.v}</b></span></div>`, bot: [{ t: "Ver ficha", ic: "usr", p: 1, f: () => ficha(i) }, { t: "¿Por qué?", ic: "ayu", f: () => preguntar("¿Por qué " + C.id(i) + " tiene esa probabilidad?") }, { t: "WhatsApp", ic: "wsp", f: () => contactar("whatsapp", i) }] }; },
    explicar: i => { const fs = factores(i).slice(0, 4); return { pasos: ["Leí las variables de " + C.id(i), "Calculé cuánto pesa cada una"], html: `<p><b>${esc(C.id(i))}</b> tiene <b>${pct(C.p[i])}</b> de probabilidad (puesto ${ent(i + 1)}). Lo que más influye:</p><ul class="fx">${fs.map(f => `<li class="${f.a > 0 ? "su" : "ba"}">${f.a > 0 ? "▲" : "▼"} <b>${f.n}</b> · ${f.v}<small>${f.a > 0 ? "sube" : "baja"} la probabilidad</small></li>`).join("")}</ul><p>Oferta sugerida: <b>${oferta(i)[0]}</b> por ${cnl(canalDe(i))}.</p>`, bot: [{ t: "Ver ficha", ic: "usr", p: 1, f: () => ficha(i) }] }; },
    resumen: () => {
      const alta = [...Array(C.a).keys()], z = ZN.map(k => [k, sumP(consulta({ zona: k }))]).sort((a, b) => b[1] - a[1])[0], c = S.camp && cuenta();
      return { pasos: [`Revisé ${ent(C.n)} clientes`], html: `<p>Así está la cartera de <b>${esc(C.corte)}</b>:</p>${miniK([["Clientes", ent(C.n)], ["Créditos esperados", ent(C.total)], ["Prioridad alta", ent(C.a) + " clientes"], ["Concentración", pct(sumP(alta) / C.total) + " de los créditos", 1]])}<p>La zona con más créditos esperados es <b>${z[0]}</b> (${ent(z[1])}).${c ? ` La campaña va en <b>${pct(c.g / c.n)}</b> gestionado, con <b>${ent(c.a)}</b> aceptados.` : " Aún no hay campaña activa."}</p>`,
        bot: [botCamp(alta), { t: "Ver oportunidades", ic: "obj", f: () => aOport({ pr: "alta" }) }] };
    },
    responsable: () => ({ html: `<p>PREVIA solo ordena a quién contactar: <b>no aprueba ni rechaza créditos</b>. El cálculo en vivo usa un modelo ligero que no usa género, edad, estado civil, vivienda ni educación. Los datos se calculan en este equipo; solo sale lo que tú decides enviar por Gmail, Outlook o WhatsApp.</p>` }),
    modelo: () => ({ html: `<p>El modelo final combina 8 modelos de árboles y una red neuronal, más una regla para clientes con ingreso nuevo. Medido en agosto con clientes que no vio: <b>AUC ${MT.auc.toFixed(3)}</b>, y contactando al 10 % de arriba, <b>${Math.round(T10[1] * 100)} de cada 100</b> contactos terminan en crédito (al azar, ${Math.round(MT.tasa * 100)}).</p>`, bot: [{ t: "Ver Modelo en Resultados", ic: "res", f: () => { RS.tab = S.rtab = "modelo"; go("resultados"); } }] })
  };
  function rConsulta(q) {
    const f = q.f, l = consulta(f), d = descF(f), pasos = [`Consulté ${ent(C.n)} clientes`, d && "Filtré: " + d, `${ent(l.length)} cumplen`].filter(Boolean);
    if (!l.length) return { pasos, html: `<p>No encontré clientes${deF(f)}. Prueba con un umbral más bajo.</p>` };
    if (q.dim) {
      const w = { t: q.tipo && q.tipo !== "kpi" ? q.tipo : "barras", met: q.met || "creditos", dim: q.dim, f: { ...f } }, r = calcW(w), M = METS[w.met], top = r.v.slice().sort((a, b) => b.y - a.y)[0];
      return { pasos, w, html: `<p><b>${esc(tituloW(w))}</b>. ${cap(DIMS[q.dim].n)} con el valor más alto: <b>${esc(top.n)}</b> (${M.fm(top.y)}).</p>`,
        bot: [{ t: "Agregar a Mi panel", ic: "mas", p: 1, f: b => { S.panel.push({ ...w, f: { ...w.f } }); guardar(); b.disabled = true; aviso("Agregado a Mi panel"); } }, { t: "Ver en Mi panel", ic: "est", f: () => { RS.tab = S.rtab = "panel"; go("resultados"); } }] };
    }
    const n0 = q.n0, extra = [...new Set((f.conds || []).map(c => c.c).filter(c => c !== "p"))];
    if (q.met && q.met !== "clientes" && !q.n && !/(lista|top|muestra|muestrame|quienes|cuales son|dame|mejores)/.test(n0)) {
      const M = METS[q.met];
      return { pasos, html: `<p>${M.n}${d ? " de los clientes con " + d : " de la cartera"}:</p><b class="gran num">${M.fm(M.f(l))}</b><p class="sua">Sobre ${u1(l.length, "cliente", "clientes")}.</p>`, bot: [botCamp(l), botExp(l)] };
    }
    const s = sumP(l);
    if (/cuant|numero de|cantidad|hay /.test(n0) && !q.n) {
      return { pasos, html: `<p>Hay <b>${u1(l.length, "cliente", "clientes")}</b>${deF(f)} (${pct(l.length / C.n, 1)} de la cartera). Se esperan <b>${ent(s)}</b> créditos: <b>${pct(s / l.length)}</b> de éxito por contacto.</p>${tablaCli(l.slice(0, 5), extra)}${l.length > 5 ? `<p class="sua">Los 5 primeros de ${ent(l.length)}.</p>` : ""}`,
        bot: [botCamp(l), botExp(l), { t: "Ver en la lista", ic: "obj", f: () => aOport(f) }] };
    }
    const N = Math.max(1, q.n || 10), v = l.slice(0, N);
    return { pasos, html: `<p>${v.length < N ? "Solo hay" : "Estos son"} <b>${u1(v.length, "cliente", "clientes")}</b>${deF(f)}, de mayor a menor probabilidad:</p>${tablaCli(v.slice(0, 15), extra)}${v.length > 15 ? `<p class="sua">Mostrando 15 de ${ent(v.length)}: exporta para ver todos.</p>` : ""}`, bot: [botCamp(v), botExp(v)] };
  }
  function rSimular(q) {
    const canal = q.canal || S.canal; S.canal = canal; guardar();
    const s = { n: C.n, T: C.total, cr: x => C.ac[Math.round(C.n * x / 100)] }, opt = q.share ?? q.suelto ?? null, x = opt ?? optimo(s), r = calc(s, x);
    return { pasos: [`Simulé ${cnl(canal)} con ${ent(C.n)} clientes`, opt == null ? "Busqué el punto de mayor ganancia" : "Contactando al " + x + " %"],
      html: `<p>${opt == null ? "Lo que más gana es contactar" : "Contactando"} al <b>${x % 1 ? x.toFixed(1) : x} %</b> (${u1(r.n, "cliente", "clientes")}) por ${cnl(canal)}:</p>${miniK([["Créditos esperados", ent(r.cr)], ["Éxito por contacto", pct(r.ex)], ["Al azar", sol(r.ga)], ["Ganancia", sol(r.g), 1]])}`,
      bot: [{ t: "Abrir en Simular", ic: "aju", p: 1, f: () => { S.q = x; S.ver = "ganancia"; S.modo = "mes"; guardar(); tab = "simular"; go("campanas"); } }, botCamp([...Array(r.n).keys()], canal)] };
  }
  function rNotificar(q) {
    const n0 = q.n0, para = /gerente|jef[ea]|supervisor|gerencia|director/.test(n0) ? "gerente" : /\bclientes?\b/.test(n0) && !/equipo|asesor/.test(n0) ? "clientes" : "equipo";
    let pl = PL[para][0][0];
    if (para === "gerente" && (!S.camp || /impacto|mes|cartera|oportunidad/.test(n0))) pl = "impacto";
    if (para === "equipo" && (!S.camp || /prioritari|alta|mejores/.test(n0))) pl = "prioritarios";
    if (para === "clientes" && !S.camp) return { html: "<p>Para escribir a los clientes primero necesito una campaña.</p>", bot: [{ t: "Crear con los 200 mejores", ic: "camp", p: 1, f: () => preguntarAccion(() => rHacerCamp([...Array(Math.min(200, C.n)).keys()], S.canal, "los 200 mejores")) }] };
    const canal = q.canal === "whatsapp" ? "whatsapp" : /outlook/.test(n0) ? "outlook" : "gmail", D = destinatarios(para, pl);
    if (!D.length) return { html: `<p>No hay a quién enviarlo. Agrega personas en Notificaciones › Equipo.</p>`, bot: [{ t: "Abrir Equipo", ic: "usr", f: () => { NT.tab = "equipo"; go("notificaciones"); } }] };
    const d = D[0], cuerpo = esc(d.cuerpo.split("\n").slice(0, 9).join("\n"));
    return { pasos: [`Armé ${u1(D.length, "mensaje", "mensajes")} · ${PL[para].find(x => x[0] === pl)[1].toLowerCase()}`],
      html: `<p>Preparé ${u1(D.length, "mensaje", "mensajes")} por <b>${CNL[canal][0]}</b> para ${D.slice(0, 4).map(x => "<b>" + esc(x.n) + "</b>").join(", ")}${D.length > 4 ? " y " + ent(D.length - 4) + " más" : ""}.</p><div class="mail"><small>${esc(d.asunto)}</small><pre>${cuerpo}${d.cuerpo.split("\n").length > 9 ? "\n…" : ""}</pre></div>`,
      bot: [{ t: "Enviar a " + d.n.split(" ")[0], ic: "env", p: 1, f: b => { if (enviarUno(d, canal)) { NT.hechos.add(para + pl + d.k); b.disabled = true; } } }, { t: D.length > 1 ? "Revisar y enviar todos" : "Editar antes de enviar", ic: "bell", f: () => { NT.canal = canal; irNotif(para, pl); } }] };
  }
  function rCrearW(q) {
    const w = widgetDe(q); if (!w) return { html: `<p>¿Qué quieres medir? Por ejemplo:</p>${chips(EJW.slice(0, 4))}` };
    S.panel.push(w); guardar();
    return { pasos: ["Entendí: " + tituloW(w), "Lo agregué a Mi panel"], w, html: `<p>Listo, agregué <b>${esc(tituloW(w))}</b> a tu panel. Se actualiza solo con la cartera.</p>`,
      bot: [{ t: "Ver en Mi panel", ic: "est", p: 1, f: () => { RS.tab = S.rtab = "panel"; go("resultados"); } }, ...(w.dim ? TIPOS.filter(x => x[0] !== w.t && x[0] !== "tabla").slice(0, 2).map(([k, t]) => ({ t: "Cambiar a " + t.toLowerCase(), ic: "res", f: () => preguntar(`Cambia el último gráfico a ${t.toLowerCase()}`) })) : [])] };
  }
  function rEditarW(q) {
    const m = q.n0.match(/grafic\w* (\d+)/), k = m ? +m[1] - 1 : S.panel.length - 1, w = S.panel[k];
    if (!w) return { html: "<p>No encuentro ese gráfico en tu panel.</p>" };
    if (!w.dim && q.tipo !== "kpi") return { html: "<p>Ese es un indicador sin grupos: no se puede ver como gráfico. Pídeme uno «por zona», «por prioridad»…</p>" };
    w.t = q.tipo; guardar();
    return { pasos: [`Cambié «${tituloW(w)}» a ${TIPOS.concat([["kpi", "indicador"]]).find(x => x[0] === q.tipo)[1].toLowerCase()}`], w, html: "<p>Hecho. Así queda:</p>", bot: [{ t: "Ver en Mi panel", ic: "est", p: 1, f: () => { RS.tab = S.rtab = "panel"; go("resultados"); } }] };
  }
  function rBorrarW(q) {
    if (!S.panel.length) return { html: "<p>Tu panel ya está vacío.</p>" };
    if (/todos|todo el panel|limpia/.test(q.n0)) { const n = S.panel.length; S.panel = []; guardar(); return { html: `<p>Quité ${u1(n, "gráfico", "gráficos")} de tu panel.</p>` }; }
    const m = q.n0.match(/grafic\w* (\d+)/), k = m ? +m[1] - 1 : S.panel.length - 1, w = S.panel[k];
    if (!w) return { html: "<p>No encuentro ese gráfico en tu panel.</p>" };
    S.panel.splice(k, 1); guardar(); return { html: `<p>Quité <b>${esc(tituloW(w))}</b> de tu panel.</p>` };
  }
  function responder(t0) {
    const q = entender(t0), n0 = q.n0, tiene = re => re.test(n0);
    if (/^(hola|buenas|hey|buen dia|que tal)\b/.test(n0) && n0.length < 25) return respuestas.saludo();
    if (tiene(/\bayuda\b|que (puedes|sabes) hacer|como funcionas|que haces|ejemplos/)) return respuestas.ayuda();
    if (tiene(/\b(cambia|cambialo|cambiala|convierte|pasa|ponlo|ponla|hazlo|hazla|muestralo|muestrala)\b/) && q.tipo && !q.dim && S.panel.length) return rEditarW(q);
    if (tiene(/\b(elimina|borra|quita|limpia|saca)/) && tiene(/grafic|indicador|panel|ultimo|todos/)) return rBorrarW(q);
    if (tiene(/grafic|chart|dashboard|tablero|indicador|\bkpi\b|visualiza|\bdona\b|torta|pastel|barras|\bpanel\b/) && !tiene(/campana/)) return rCrearW(q);
    if (tiene(/notifica|envia|enviar|envie|manda|mandar|avisa|avisar|avisale|comunica|informa/)) return rNotificar(q);
    if (tiene(/simula\w* (las |los )?(respuestas|resultados)/)) { if (!S.camp) return { html: "<p>Aún no hay campaña.</p>" }; const n = simularResp(); return { pasos: [n ? `Simulé ${u1(n, "respuesta", "respuestas")}` : "Nada pendiente"], html: `<p>${n ? "Listo. " : ""}${u1(cuenta().a, "cliente aceptó", "clientes aceptaron")} de ${ent(cuenta().n)}.</p>`, bot: [{ t: "Ver campaña", ic: "pla", p: 1, f: () => { J.ver = "hechos"; irEjecutar(); } }] }; }
    if (tiene(/campana/) && tiene(/como va|estado|avance|progreso|status|resultado/) && !tiene(/\b(crea|arma|lanza)/)) {
      if (!S.camp) return { html: "<p>Aún no hay campaña activa.</p>", bot: [botCamp([...Array(Math.min(200, C.n)).keys()])] };
      const c = cuenta(), s = S.camp.p.reduce((a, b) => a + b, 0);
      return { pasos: ["Revisé la campaña"], html: `<p>Campaña por <b>${cnl(S.camp.canal)}</b>: <b>${pct(c.g / c.n)}</b> gestionado.</p>${miniK([["Clientes", ent(c.n)], ["Gestionados", ent(c.g)], ["Aceptaron", ent(c.a), 1], ["Esperados", ent(s * S.sup.cierre / 100)]])}`, bot: [{ t: "Ver campaña", ic: "pla", p: 1, f: () => irEjecutar() }, { t: "Resumen al gerente", ic: "env", f: () => preguntar("Envía el resumen de la campaña al gerente") }] };
    }
    if (tiene(/campana/) && tiene(/\b(crea|crear|creame|arma|armar|lanza|lanzar|genera|haz|hacer|inicia|nueva|prepara|empieza|programa|monta)/)) {
      let l = consulta(q.f); const N = q.n || (q.share ? Math.round(C.n * q.share / 100) : hayFiltro(q.f) ? 0 : 200);
      if (N) l = l.slice(0, N); if (!l.length) return { html: `<p>No encontré clientes${deF(q.f)}.</p>` };
      return rHacerCamp(l, q.canal || S.canal, [descF(q.f), N && hayFiltro(q.f) ? "los " + ent(l.length) + " mejores" : !hayFiltro(q.f) ? "los " + ent(l.length) + " mejores" : ""].filter(Boolean).join(" · "));
    }
    if (tiene(/exporta|descarga|\bcsv\b|excel/)) { let l = consulta(q.f); if (q.n) l = l.slice(0, q.n); if (!l.length) return { html: `<p>No encontré clientes${deF(q.f)}.</p>` }; exportar(l, "previa_agente.csv"); return { pasos: [`Filtré ${ent(l.length)} clientes`, "Generé el CSV"], html: `<p>Descargué <b>${u1(l.length, "cliente", "clientes")}</b>${deF(q.f)} en CSV.</p>` }; }
    if (tiene(/simula|optimo|cuanto (gano|ganaria|ganamos|ganariamos)|cuantos (debo|deberia|conviene|tengo que) (llamar|contactar|visitar)|conviene|rentable|ganar mas/)) return rSimular(q);
    if (tiene(/\b(filtra|abre|abrir|ir a|llevame|ve a)\b/) && tiene(/oportunidades|lista|filtr/)) { aOport(q.f); return { html: `<p>Abrí Oportunidades${deF(q.f)}.</p>` }; }
    if (q.id != null) return tiene(/por que|explica|razon|motivo|factor/) ? respuestas.explicar(q.id) : respuestas.cliente(q.id);
    if (tiene(/responsable|sesgo|genero|privacidad|etic|discrimin/)) return respuestas.responsable();
    if (tiene(/\bmodelo\b|\bauc\b|algoritmo|como predice|precision|que tan bueno/)) return respuestas.modelo();
    if (tiene(/resumen|panorama|como (esta|estamos|va)|estado de la cartera|situacion/) && !q.dim && !hayFiltro(q.f)) return respuestas.resumen();
    if (q.dim || hayFiltro(q.f) || q.met || q.n || tiene(/cuant|cual|quien|lista|muestra|dame|\btop\b|promedio|total|suma|mejores|clientes/)) return rConsulta(q);
    return respuestas.noEntendi();
  }

  function burbuja(m, k) {
    const d = document.createElement("div"); d.className = "msg " + (m.yo ? "yo" : "ag");
    if (m.yo) { d.innerHTML = `<div class="bu">${esc(m.t)}</div>`; return d; }
    d.innerHTML = `${avatar()}<div class="bu">${m.pasos ? `<div class="pasos">${m.pasos.map((p, j) => `<span style="animation-delay:${j * 120}ms">${ic("ok")}${esc(p)}</span>`).join("")}</div>` : ""}${m.html}${m.w ? `<div class="mg" data-m="${k}"></div>` : ""}${m.bot ? `<div class="fila acc2">${m.bot.map((b, j) => `<button class="b ch${b.p ? " p" : ""}" data-b="${j}">${b.ic ? ic(b.ic) : ""}${esc(b.t)}</button>`).join("")}</div>` : ""}</div>`;
    $$("[data-b]", d).forEach(b => b.onclick = () => m.bot[+b.dataset.b].f(b));
    $$("[data-i]", d).forEach(b => b.onclick = () => ficha(+b.dataset.i));
    $$("[data-q]", d).forEach(b => b.onclick = () => preguntar(b.dataset.q));
    return d;
  }
  function agregar(m) {
    const box = $("#msgs"); if (!box) return;
    const k = AG.msgs.indexOf(m), d = burbuja(m, k); box.appendChild(d); if (m.w) dibW($(".mg", d), m.w);
    box.scrollTop = box.scrollHeight;
  }
  function escribiendo(si) {
    const box = $("#msgs"); if (!box) return; const e = $("#esc", box);
    if (si && !e) { box.insertAdjacentHTML("beforeend", `<div class="msg ag" id="esc">${avatar()}<div class="bu puntos"><i></i><i></i><i></i></div></div>`); box.scrollTop = box.scrollHeight; } else if (!si && e) e.remove();
  }
  let ocupado = false;
  function preguntar(t) {
    t = String(t || "").trim(); if (!t || ocupado) return;
    if (ruta() !== "agente") { AG.pend = t; go("agente"); return; }
    AG.hist.push(t); AG.h = -1; const m = { yo: true, t }; AG.msgs.push(m); agregar(m);
    const inp = $("#pq"); if (inp) inp.value = "";
    preguntarAccion(() => responder(t));
  }
  function preguntarAccion(fn) {
    ocupado = true; escribiendo(true);
    setTimeout(() => {
      let r; try { r = fn() || respuestas.noEntendi(); } catch (e) { r = { html: "<p>Algo falló al procesar eso. Prueba con otras palabras.</p>" }; }
      ocupado = false; escribiendo(false); AG.msgs.push(r); agregar(r); if (ruta() === "agente") { const i = $("#pq"); if (i && innerWidth > 860) i.focus({ preventScroll: true }); }
    }, 420);
  }
  function vAgente(v) {
    v.innerHTML = `<div class="cab"><div><h1>Agente</h1></div><span class="et vivo">${ic("dad")}Conectado a la cartera · ${ent(C.n)} clientes</span></div>
      <div class="ag"><div class="tarj chat"><div id="msgs" aria-live="polite"></div><form id="fq" class="pregunta"><input id="pq" autocomplete="off" placeholder="Pregunta o pide una acción…" aria-label="Mensaje al agente"><button class="b p" aria-label="Enviar">${ic("env")}</button></form></div>
      <aside class="tarj puede"><h2>Puedo</h2>${[["obj", "Consultar la cartera", EJ()[0]], ["camp", "Crear y simular campañas", EJ()[2]], ["est", "Armar tus gráficos", EJ()[4]], ["env", "Avisar al equipo y al gerente", EJ()[6]], ["usr", "Explicar a un cliente", EJ()[7]]].map(([i, t, e]) => `<button class="pu" data-q="${esc(e)}"><span class="ai">${ic(i)}</span><span><b>${t}</b><small>${esc(e)}</small></span></button>`).join("")}</aside></div>`;
    const box = $("#msgs");
    if (!AG.msgs.length) AG.msgs.push({ html: `<p>Hola, soy el agente de PREVIA. Tengo acceso a los <b>${ent(C.n)}</b> clientes del corte <b>${esc(C.corte)}</b>: puedo consultarlos, crear campañas, armar gráficos y enviar avisos.</p>${chips(EJ().slice(0, 4))}` });
    AG.msgs.forEach(m => box.appendChild(burbuja(m, AG.msgs.indexOf(m)))); box.scrollTop = box.scrollHeight;
    $$(".puede [data-q]", v).forEach(b => b.onclick = () => preguntar(b.dataset.q));
    const inp = $("#pq");
    $("#fq").onsubmit = e => { e.preventDefault(); preguntar(inp.value); };
    inp.onkeydown = e => {
      if (!AG.hist.length || (e.key !== "ArrowUp" && e.key !== "ArrowDown")) return; e.preventDefault();
      AG.h = e.key === "ArrowUp" ? (AG.h < 0 ? AG.hist.length - 1 : Math.max(0, AG.h - 1)) : AG.h < 0 ? -1 : AG.h + 1;
      if (AG.h >= AG.hist.length) AG.h = -1; inp.value = AG.h < 0 ? "" : AG.hist[AG.h];
    };
    v.redib = () => $$(".mg", box).forEach(e => dibW(e, AG.msgs[+e.dataset.m].w));
    v.redib();
    if (AG.pend) { const t = AG.pend; AG.pend = null; preguntar(t); } else if (innerWidth > 860) inp.focus({ preventScroll: true });
  }

  /* ---------- bienvenida ---------- */
  const fu = 'font-family="Segoe UI,system-ui,sans-serif" font-weight="700"';
  const LAM = [
    ["Prioriza", "A quién contactar primero.", `<svg viewBox="0 0 400 320" aria-hidden="true">${[0, 1, 2, 3].map(i => `<g transform="translate(${20 + i * 12} ${22 + i * 72})"><rect width="${336 - i * 24}" height="58" rx="16" fill="#fff" opacity="${1 - i * .15}"/><circle cx="32" cy="29" r="13" fill="#10B981" opacity=".35"/><rect x="58" y="19" width="70" height="8" rx="4" fill="#0F172A" opacity=".75"/><rect x="58" y="34" width="44" height="6" rx="3" fill="#94A3B8"/><rect x="146" y="25" width="${104 - i * 24}" height="9" rx="5" fill="#059669"/><text x="${320 - i * 24}" y="35" text-anchor="end" font-size="17" ${fu} fill="#047857">${[89, 74, 58, 41][i]} %</text></g>`).join("")}</svg>`],
    ["Simula", "Cuánto ganas antes de llamar.", `<svg viewBox="0 0 400 320" aria-hidden="true"><rect x="14" y="20" width="372" height="280" rx="24" fill="#fff"/><path d="M50 255H350" stroke="#DCE4EA" stroke-width="2"/><path d="M50 255L350 70" stroke="#A3B0BF" stroke-width="3" stroke-dasharray="7 7"/><path d="M50 255C95 130 190 85 350 70" stroke="#059669" stroke-width="6" fill="none" stroke-linecap="round"/><circle cx="156" cy="127" r="12" fill="#059669" stroke="#fff" stroke-width="5"/><rect x="186" y="152" width="112" height="44" rx="13" fill="#0F172A"/><text x="242" y="181" text-anchor="middle" font-size="20" ${fu} fill="#fff">${pct(CAP30[2])}</text></svg>`],
    ["Conéctate", "WhatsApp, Gmail, llamada o visita.", `<svg viewBox="0 0 400 320" aria-hidden="true"><path d="M200 160L80 70M200 160L320 70M200 160L80 250M200 160L320 250" stroke="#A7F3D0" stroke-width="3" stroke-dasharray="6 7"/><circle cx="200" cy="160" r="58" fill="#fff"/><g transform="translate(161 121) scale(.77)">${$(".marca .icono svg").innerHTML}</g>${[["wsp", 80, 70], ["cor", 320, 70], ["lla", 80, 250], ["vis", 320, 250]].map(([k, x, y]) => `<circle cx="${x}" cy="${y}" r="38" fill="#fff"/><g transform="translate(${x - 18} ${y - 18}) scale(1.5)" fill="none" stroke="#047857" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">${I[k]}</g>`).join("")}</svg>`]
  ];
  function intro(k) {
    const e = $("#intro"), l = LAM[k], u = k === LAM.length - 1; e.hidden = false; $("#vista").inert = $("#lado").inert = true;
    e.innerHTML = `<div class="lam"><div class="iz"><span class="logo">${$(".marca .logo").innerHTML}</span><h1>${l[0]}</h1><p>${l[1]}</p><div class="fila"><div class="ptos">${LAM.map((_, i) => `<i class="${i === k ? "o" : ""}"></i>`).join("")}</div><span style="margin-left:auto"></span><button class="b" id="sal" ${u ? "hidden" : ""} style="border:0">Saltar</button><button class="b p" id="nx">${u ? "Empezar" : "Siguiente"}${ic("der")}</button></div></div><div class="de">${l[2]}</div></div>`;
    $("#sal").onclick = finIntro; $("#nx").onclick = () => u ? finIntro() : intro(k + 1); $("#nx").focus({ preventScroll: true });
  }
  const finIntro = () => { $("#intro").hidden = true; $("#vista").inert = $("#lado").inert = false; S.visto = true; guardar(); };

  /* ---------- navegación ---------- */
  const RUT = { oportunidades: ["Oportunidades", "obj", vOportunidades], campanas: ["Campañas", "camp", vCampanas], resultados: ["Resultados", "res", vResultados], notificaciones: ["Notificaciones", "bell", vNotificaciones], agente: ["Agente", "bot", vAgente] };
  const ruta = () => { const h = location.hash.slice(1); return RUT[h] ? h : "oportunidades"; };
  let antes = null;
  function pintar() {
    parar(); G.ocultar(); const r = ruta(), v = $("#vista"); $$("#nav a").forEach(a => a.dataset.k === r ? a.setAttribute("aria-current", "page") : a.removeAttribute("aria-current"));
    v.redib = null; RUT[r][2](v); document.title = RUT[r][0] + " · PREVIA"; $("#flota").hidden = r !== "oportunidades" || !F.sel.size; badge(); if (antes !== r) { scrollTo(0, 0); v.classList.remove("ent"); void v.offsetWidth; v.classList.add("ent"); } antes = r;
  }
  $("#nav").innerHTML = Object.entries(RUT).map(([k, r]) => `<a href="#${k}" data-k="${k}" title="${r[0]}">${ic(r[1])}<span class="tx">${r[0]}</span>${k === "notificaciones" ? '<b class="bdg" id="bdg" hidden></b>' : ""}</a>`).join("");
  $("#b-intro").innerHTML = ic("ayu") + '<span class="tx">Introducción</span>'; $("#b-intro").setAttribute("aria-label", "Introducción");
  $("#b-plegar").innerHTML = ic("ple") + '<span class="tx">Contraer</span>'; $("#b-plegar").setAttribute("aria-label", "Contraer o expandir el menú");
  const plegar = () => { document.body.classList.toggle("plegado", !!S.ple); $("#b-plegar").setAttribute("aria-expanded", !S.ple); };
  $("#b-plegar").onclick = () => { S.ple = !S.ple; guardar(); plegar(); }; $("#b-intro").onclick = () => intro(0); $("#velo").onclick = cerrar;
  $("#archivo").onchange = e => { const f = e.target.files[0]; if (f) subir(f).finally(() => { e.target.value = ""; }); };
  let listo = false;   // hasta pasar el ingreso no hay datos que pintar
  addEventListener("hashchange", () => { if (listo) { cerrar(); pintar(); } });
  addEventListener("keydown", e => {
    const p = $("#panel"), it = !$("#intro").hidden;
    if (e.key === "Escape") { if (it) finIntro(); else cerrar(); }
    if (e.key === "Tab" && !p.hidden) {   // el foco no sale de la ficha
      const f = $$("button:not(:disabled),input,summary", p).filter(x => x.offsetParent), a = f[0], z = f[f.length - 1];
      if (e.shiftKey && document.activeElement === a) { e.preventDefault(); z.focus(); } else if (!e.shiftKey && document.activeElement === z) { e.preventDefault(); a.focus(); }
    }
  });
  let anc = 0; new ResizeObserver(() => { const v = $("#vista"), w = v.clientWidth; if (w === anc) return; const pri = !anc; anc = w; if (!pri && v.redib) v.redib(); }).observe($("#vista"));
  const A = window.ACCESO;
  if (A.requerido) { $("#b-salir").hidden = false; $("#b-salir").innerHTML = ic("sal") + '<span class="tx">Salir</span>'; $("#b-salir").setAttribute("aria-label", "Cerrar sesión"); $("#b-salir").onclick = A.salir; }
  A.proteger(() => { listo = true; plegar(); inicial(); pintar(); if (!S.visto) intro(0); });
  window.APP = { get C() { return C; }, S, MO, entender, consulta, zonaDe, oferta: i => oferta(i)[0], AG };   // solo para las pruebas automáticas
})();
