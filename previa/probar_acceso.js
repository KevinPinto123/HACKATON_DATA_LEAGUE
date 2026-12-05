/* Prueba del ingreso.  Uso:  PREVIA_USUARIO=x PREVIA_CLAVE=y node previa/probar_acceso.js   (después de construir.py con las mismas variables) */
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(); const errs = [];
  const p = await b.newPage({ viewport: { width: 1280, height: 800 } });
  p.on('pageerror', e => errs.push('JS: ' + e.message));
  const U = process.env.PREVIA_USUARIO, K = process.env.PREVIA_CLAVE;
  if (!U || !K) { console.log('Define PREVIA_USUARIO y PREVIA_CLAVE (las mismas con las que armaste el HTML)'); process.exit(1); }
  const url = require('url').pathToFileURL(require('path').resolve(__dirname, 'demo/index.html')).href;
  const ok = (c, t) => console.log((c ? 'ok  ' : 'MAL ') + t);
  await p.goto(url);
  ok(await p.locator('#acceso form').isVisible(), 'sin sesión: se ve el ingreso');
  ok(!(await p.locator('#vista').isVisible()) && !(await p.locator('#lado').isVisible()), 'sin sesión: no se ve la app');
  ok((await p.locator('#vista').innerHTML()).length === 0, 'sin sesión: la app no se pintó');
  await p.goto(url + '#campanas');
  ok(await p.locator('#acceso form').isVisible() && !(await p.locator('#vista').isVisible()), 'acceso directo a #campanas sin sesión: pide ingreso');
  await p.fill('input[name=u]', U); await p.fill('input[name=c]', K + 'x');
  await p.click('#acceso button'); await p.waitForTimeout(800);
  ok((await p.textContent('#acc-err')).includes('incorrectos'), 'clave errada: mensaje de error');
  ok(!(await p.locator('#vista').isVisible()), 'clave errada: no entra');
  await p.waitForTimeout(600);
  await p.fill('input[name=u]', U.toUpperCase()); await p.fill('input[name=c]', K); await p.click('#acceso button');
  await p.waitForSelector('#vista', { state: 'visible' });
  ok(await p.locator('#acceso').isHidden(), 'clave correcta: entra');
  ok((await p.locator('#vista').innerHTML()).length > 1000, 'la app se pintó');
  await p.reload(); ok(await p.locator('#acceso').isHidden(), 'recargar mantiene la sesión');
  ok(await p.locator('#b-salir').isVisible(), 'botón Salir visible');
  await p.click('#b-intro').catch(()=>{});
  await p.evaluate(() => document.querySelector('#b-salir').click()); await p.waitForTimeout(500);
  ok(await p.locator('#acceso form').isVisible(), 'salir: vuelve al ingreso');
  await p.goto(url + '#resultados'); ok(await p.locator('#acceso form').isVisible(), 'tras salir, acceso directo pide ingreso');
  ok((await p.textContent('#acceso .demo')).includes(U), 'la demo muestra la cuenta demo');
  await p.click('#acc-demo'); await p.waitForSelector('#vista', { state: 'visible' });
  ok(await p.locator('#acceso').isHidden() && (await p.locator('#vista').innerHTML()).length > 1000, 'cuenta demo: entra con un clic');
  if (errs.length) process.exitCode = 1;
  ok(errs.length === 0, 'sin errores JS ' + errs.join(' | '));
  await b.close();
})();
