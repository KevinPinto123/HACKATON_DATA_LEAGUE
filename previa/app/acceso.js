/* PREVIA · acceso de demostración.
   OJO: es una puerta en el navegador, no seguridad real. Los datos viajan dentro del mismo HTML; para proteger datos
   de verdad hace falta un servidor que autentique. Aquí solo se evita que se abra la app sin pasar por el ingreso.
   Las credenciales NO están en el código: construir.py guarda solo un hash (PBKDF2) a partir de variables de entorno. */
(function () {
  "use strict";
  const C = window.ACCESO_CFG, KS = "previa:sesion", $ = s => document.querySelector(s);
  const hex = b => [...new Uint8Array(b)].map(x => x.toString(16).padStart(2, "0")).join("");
  const enc = new TextEncoder(), esc = s => String(s).replace(/[&<>"]/g, x => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[x]);
  async function hash(u, c) {
    const k = await crypto.subtle.importKey("raw", enc.encode(c), "PBKDF2", false, ["deriveBits"]);
    return hex(await crypto.subtle.deriveBits({ name: "PBKDF2", hash: "SHA-256", iterations: C.i, salt: enc.encode(C.s + ":" + u.trim().toLowerCase()) }, k, 256));
  }
  let fallos = 0;
  const sesion = () => { try { return sessionStorage.getItem(KS) === "1"; } catch (e) { return false; } };
  const marca = v => { try { v ? sessionStorage.setItem(KS, "1") : sessionStorage.removeItem(KS); } catch (e) { /* sin almacenamiento: no recuerda la sesión */ } };

  function pintar(alEntrar) {
    document.body.classList.add("sin-sesion");
    const e = $("#acceso"); e.hidden = false;
    e.innerHTML = `<form class="caja" autocomplete="off" novalidate>
      <span class="logo">${$(".marca .logo").innerHTML}</span>
      <h1>Ingresar</h1><p class="sua">Acceso de demostración para el jurado.</p>
      <label class="c">Usuario<input type="text" name="u" autocomplete="username" autocapitalize="off" spellcheck="false" required></label>
      <label class="c">Clave<input type="password" name="c" autocomplete="current-password" required></label>
      <p class="err" id="acc-err" role="alert" aria-live="assertive"></p>
      <button class="b p" type="submit">Entrar</button>
      ${C.d ? `<div class="demo"><span>Cuenta demo · <b>${esc(C.d[0])}</b> / <b>${esc(C.d[1])}</b></span><button class="b s" type="button" id="acc-demo">Entrar con la cuenta demo</button></div>` : ""}</form>`;
    const f = e.querySelector("form"), er = $("#acc-err"), bt = f.querySelector("button");
    f.u.focus();
    const bd = $("#acc-demo"); if (bd) bd.onclick = () => { f.u.value = C.d[0]; f.c.value = C.d[1]; f.requestSubmit(); };
    f.onsubmit = async ev => {
      ev.preventDefault(); if (bt.disabled) return;
      if (!f.u.value || !f.c.value) { er.textContent = "Escribe usuario y clave."; return; }
      bt.disabled = true; er.textContent = "";
      let ok = false; try { ok = (await hash(f.u.value, f.c.value)) === C.h; } catch (x) { er.textContent = "Este navegador no permite validar el acceso."; bt.disabled = false; return; }
      if (ok) { marca(true); fallos = 0; e.hidden = true; e.innerHTML = ""; document.body.classList.remove("sin-sesion"); alEntrar(); return; }
      fallos++; f.c.value = ""; er.textContent = "Usuario o clave incorrectos.";
      setTimeout(() => { bt.disabled = false; f.c.focus(); }, Math.min(400 * 2 ** (fallos - 1), 8000));   // espera creciente tras cada error
    };
  }
  window.ACCESO = {
    requerido: !!C,
    /* Llama a `inicio` solo cuando hay sesión; si no, muestra el ingreso primero. */
    proteger(inicio) { if (!C || sesion()) { inicio(); return; } pintar(inicio); },
    salir() { marca(false); location.hash = ""; location.reload(); }
  };
})();
