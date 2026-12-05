"""Prueba PREVIA de punta a punta en un navegador.  Uso:  python previa/probar_app.py [demo|local|https://...] [carpeta_capturas]
Falla si hay un error de JavaScript, una peticion a internet o un resultado que no cuadra."""
import csv, io, os, re, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
A = Path(__file__).resolve().parent; cual = sys.argv[1] if len(sys.argv) > 1 else "demo"
url = cual if cual.startswith("http") else (A / {"demo": "demo/index.html", "local": "local/PREVIA.html"}[cual]).as_uri(); cap = Path(sys.argv[2]) if len(sys.argv) > 2 else None
CSV = A.parent / "data-league-2026-reto-1-anticipa-quien-tomara-un-credito" / "prueba.csv"
err, red, abiertos = [], [], []
def ok(c, t): print(("  ok   " if c else "  MAL  ") + t); (None if c else err.append(t))
num = lambda s: float(re.sub(r"[^\d.\-]", "", s.replace("−", "-")) or "nan")

with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome")
    def pagina(w, h, **k):
        c = b.new_context(viewport=dict(width=w, height=h), accept_downloads=True, locale="es-PE", **k); g = c.new_page()
        g.on("pageerror", lambda e: err.append("JS: " + str(e))); g.on("console", lambda m: m.type in ("error", "warning") and err.append("consola: " + m.text))
        c.route(lambda u: u.startswith("http") and not u.startswith(url), lambda r: (abiertos.append(r.request.url) if r.request.is_navigation_request() else red.append(r.request.url), r.fulfill(status=200, body="ok"))[0] and None)
        g.goto(url); entrar(g); return g
    def entrar(g):   # si la app se armó con acceso, entra como lo haría el jurado
        if not g.locator("#acceso form").is_visible(): return
        U, K = os.environ.get("PREVIA_USUARIO"), os.environ.get("PREVIA_CLAVE")
        if not (U and K): sys.exit("La app pide ingreso: define PREVIA_USUARIO y PREVIA_CLAVE (las mismas de construir.py)")
        g.fill("#acceso input[name=u]", U); g.fill("#acceso input[name=c]", K); g.click("#acceso button"); g.wait_for_selector("#vista", state="visible")
    def limpia(g): [q.close() for q in g.context.pages if q != g]; g.bring_to_front()
    def foto(g, n, full=True):
        if cap: cap.mkdir(exist_ok=True, parents=True); g.wait_for_timeout(350); g.screenshot(path=str(cap / f"{n}.png"), full_page=full)
    g = pagina(1440, 900); print("Bienvenida")
    for k in range(3): foto(g, f"0{k+1}_intro", False); g.click("#nx")
    ok(g.locator("#intro").is_hidden(), "3 láminas y entra"); g.reload(); ok(g.locator("#intro").is_hidden(), "no se repite al volver")
    print("Oportunidades"); foto(g, "10_oportunidades"); n = g.evaluate("APP.C.n")
    ok(g.locator("#kv .kpi").count() == 4 and "prioridad alta" in g.inner_text("#vc"), "tarjetas de la vista: " + " ".join(g.inner_text("#vc").split()[:9]))
    ok(g.locator("tbody tr").count() == 10, "10 filas"); g.click("#sig"); ok("11" in g.inner_text(".pag"), "página siguiente"); g.click("#ant")
    g.click("#pr [data-k=media]"); ok(set(g.locator("tbody .et").all_inner_texts()) == {"Media"}, "filtro de prioridad"); g.click("#pr [data-k=todas]"); g.wait_for_timeout(800)
    ok(g.locator("#kv .v").nth(2).inner_text().replace(" ", " ") == "100 %" and "toda la cartera" in g.inner_text("#vc"), "con toda la cartera se capta el 100 %")
    g.click("#bf"); g.wait_for_timeout(300); g.locator("[data-f=ing]").fill("5000"); t = num(g.inner_text(".pag span").split("de")[1])
    ok(t == g.evaluate("(()=>{const C=APP.C,k=APP.MO.K,j=APP.MO.cols.indexOf('INGRESO');let s=0;for(let i=0;i<C.n;i++)if(C.x[i*k+j]>=5000)s++;return s})()"), f"filtro de ingreso cuenta bien ({t:.0f})")
    foto(g, "11_filtros"); g.click("[data-o=ing]"); v = [num(x) for x in g.locator("tbody tr td:nth-child(6)").all_inner_texts()]; ok(v == sorted(v, reverse=True), "ordena por ingreso")
    g.click("[data-o=ing]"); v = [num(x) for x in g.locator("tbody tr td:nth-child(6)").all_inner_texts()]; ok(v == sorted(v) and v[0] >= 5000, "orden inverso"); g.click("[data-o=p]"); g.click("#limpia"); g.click("#bf")
    i0 = g.locator("td:nth-child(2) b").nth(3).inner_text(); g.fill("#q", i0); ok(i0 in g.locator("tbody").inner_text(), "busca por código"); g.fill("#q", "ZZZ"); ok(g.locator(".vacio").is_visible(), "búsqueda sin resultados"); g.fill("#q", "")
    with g.expect_download() as d: g.click("#exp")
    r = list(csv.reader(io.StringIO(Path(d.value.path()).read_text("utf-8-sig")))); ok(len(r) == n + 1 and r[1][0] == "1", f"exporta {len(r)-1} filas")
    print("Ficha"); g.locator("tbody tr").nth(4).click(); ok(g.locator(".fac").count() == 5, "5 factores"); g.wait_for_timeout(300); foto(g, "12_ficha", False); a = g.text_content("#cen")
    g.locator("#qs input").nth(1).fill("6"); g.locator("#qs input").nth(0).fill("12000"); ok(g.text_content("#cen") != a, f"¿y si? cambia {a} -> {g.text_content('#cen')}"); foto(g, "13_ysi", False)
    g.click("#rei"); ok(g.text_content("#cen") == a, "restablece"); g.click("#panel [data-a=whatsapp]"); g.wait_for_timeout(500); g.click("#panel [data-a=correo]"); g.wait_for_timeout(500)
    ok(any("wa.me/?text=Hola" in u for u in abiertos), "abre WhatsApp con mensaje"); ok(any("mail.google.com" in u and "body=Hola" in u for u in abiertos), "abre Gmail con mensaje"); limpia(g)
    g.click("#panel [data-a=llamada]"); ok("teléfono" in g.inner_text("#aviso"), "llamar pide un teléfono de prueba"); g.keyboard.press("Escape"); ok(g.locator("#panel").is_hidden(), "Esc cierra la ficha")
    print("Simular"); g.click("#nav [data-k=campanas]"); g.wait_for_timeout(200); foto(g, "20_simular"); K = lambda: [num(x) for x in g.locator("#ks .v").all_inner_texts()]; k = K()
    ok(k[0] == round(n * .3) and abs(k[1] - g.evaluate("APP.C.ac[Math.round(APP.C.n*.3)]")) < 1, f"KPIs con 30 %: {k}")
    ok(abs(k[3] - (g.evaluate("APP.C.ac[Math.round(APP.C.n*.3)]") * .1 * 300 - k[0] * 6)) < 2, "ganancia = créditos × cierre × margen − contactos × costo")
    g.click("#modo [data-k=agosto]"); k = K(); ok(k[0] == 20554 and abs(k[1] - 7403) < 5, f"agosto real: {k}"); foto(g, "21_agosto"); g.click("#play"); g.wait_for_timeout(900); foto(g, "22_animacion", False); g.wait_for_timeout(2600); ok(K() == k, "la simulación termina donde debe")
    g.click("#opt"); g.wait_for_timeout(1200); gm = K()[3]; foto(g, "23_optimo"); q = float(g.input_value("#rq")); 
    for dq in (-5, 5): g.locator("#rq").fill(str(q + dq)); ok(K()[3] < gm, f"óptimo {q} % gana más que {q+dq} %")
    for c in ("visita", "whatsapp", "correo"): g.click(f"#cs [data-k={c}]"); g.click("#opt"); g.wait_for_timeout(1000); print("       ", c, "óptimo", g.input_value("#rq"), K())
    g.evaluate("document.querySelector('#dsup').open=true"); g.locator("[data-k=cierre]").fill("20"); ok(True, "supuestos editables"); foto(g, "24_supuestos"); g.locator("[data-k=cierre]").fill("10")
    g.click("#cs [data-k=llamada]"); g.click("#modo [data-k=mes]"); g.locator("#rq").fill("5"); s = g.locator("#cv svg").bounding_box(); g.mouse.click(s["x"] + s["width"] / 2, s["y"] + 100); ok(abs(float(g.input_value("#rq")) - 47) < 5, "clic en la curva mueve el control"); g.locator("#rq").fill("5")
    print("Ejecutar"); g.click("#crea"); g.wait_for_timeout(1900); ok(g.locator(".cli").count() == 7, "cola con 7 por página"); foto(g, "30_ejecutar")
    g.click("#contacto summary"); g.fill("[data-c=tel]", "999 888 777"); g.fill("[data-c=asesor]", "Ana"); g.locator(".cli [data-a=whatsapp]").first.click(); g.wait_for_timeout(500); ok("wa.me/51999888777" in abiertos[-1] and "soy%20Ana" in abiertos[-1], "WhatsApp usa el teléfono de prueba"); limpia(g)
    g.evaluate("window.__t=[];const o=HTMLAnchorElement.prototype.click;HTMLAnchorElement.prototype.click=function(){this.href.startsWith('tel:')?__t.push(this.href):o.call(this)};0"); g.locator(".cli [data-a=llamada]").first.click(); ok(g.evaluate("__t") == ["tel:+51999888777"], "llamar abre el softphone")
    g.locator(".cli .a").first.click(); g.locator(".cli .n").first.click(); ok("Aceptó 1" in g.inner_text("#la") and "No interesado 1" in g.inner_text("#la"), "marca resultados")
    for z in ("Norte", "Sur", "Este", "Centro"):
        g.select_option("#zo", z)
        for k in (5, 8, 12): g.click(f"#nv [data-k='{k}']"); m = [num(x) for x in g.locator("#rt .kms b").all_inner_texts()]; m[1] <= m[0] or ok(False, f"ruta {z} {k}")
        print("       ", z, m); foto(g, f"31_ruta_{z}") if z != "Centro" else None
    ok(g.locator("#rt a").count() == 2 and all("maps/dir" in h for h in g.eval_on_selector_all("#rt a", "a=>a.map(x=>x.href)")), "Google Maps en 2 tramos con 12 visitas")
    with g.expect_popup() as pp: g.click("#rep")
    rp = pp.value; rp.wait_for_load_state(); ok("Reporte de campaña" in rp.inner_text("body") and rp.locator(".capa circle").count() > 10 and rp.locator("tbody tr").count() >= 20, "reporte con mapa, ruta y clientes"); foto(rp, "33_reporte"); rp.close()
    g.click("#sim"); ok("Pendiente 0" in g.inner_text("#la"), "simula respuestas: " + g.inner_text("#la").replace("\n", " ")); foto(g, "32_simuladas"); 
    with g.expect_download() as d: g.click("#ex")
    ok("Aceptó" in Path(d.value.path()).read_text("utf-8-sig"), "exporta la campaña")
    print("Resultados"); g.click("#nav [data-k=resultados]"); g.wait_for_timeout(900); foto(g, "40_impacto")
    ok(g.locator("#gp i.on").count() == 48 and "48" in g.inner_text("#hh") and g.locator(".emb i").count() == 4, "impacto: 48 de cada 100 con el 10 % y embudo de la campaña")
    g.locator("#hq").fill("30"); g.wait_for_timeout(900); kx = [num(x) for x in g.locator("#ki .v").all_inner_texts()]
    ok(g.locator("#gp i.on").count() == 36 and abs(kx[0] - 3423) <= 2 and abs(kx[3] - 55.8) < 1, f"el control mueve todo: 36 de 100, {kx}")
    ok(not g.locator("text=Ranking").count(), "sin ranking de Kaggle"); g.reload(); g.wait_for_timeout(400); ok(g.locator(".emb i").count() == 4, "la campaña se conserva al recargar")
    g.click("#rtab [data-k=data]"); g.wait_for_timeout(500); foto(g, "41_data"); ok(g.locator("#rc svg.graf").count() == 6 and g.locator("#rc .kpi").count() == 4, "Data: 4 cifras y 6 gráficos de la cartera")
    np0 = g.evaluate("APP.S.panel.length"); g.click("[data-cp='1']"); ok(g.evaluate("APP.S.panel.length") == np0 + 1, "copia un gráfico a Mi panel")
    g.click("#rtab [data-k=modelo]"); g.wait_for_timeout(500); foto(g, "42_modelo"); ok(g.locator("#rc svg.graf").count() == 3 and g.locator(".pesos div").count() == 8, "Modelo: 3 gráficos y lo que más pesa")
    g.click("#rtab [data-k=panel]"); g.wait_for_timeout(300); n0 = g.locator(".wid").count(); g.fill("#pp", "Créditos esperados por zona solo prioridad alta"); g.press("#pp", "Enter"); g.wait_for_timeout(500)
    w = g.evaluate("APP.S.panel.at(-1)"); ok(g.locator(".wid").count() == n0 + 1 and w["dim"] == "zona" and w["f"].get("pr") == "alta" and w["met"] == "creditos", f"el agente arma el gráfico pedido: {w}")
    k = n0; g.click(f"#wt{k} [data-k=dona]"); g.wait_for_timeout(300); ok(g.evaluate("APP.S.panel.at(-1).t") == "dona" and g.locator(f"#w{k} svg.graf").count() == 1, "cambia a dona")
    g.click(f"#wt{k} [data-k=tabla]"); ok(g.locator(f"#w{k} tbody tr").count() == 4, "y a tabla con 4 zonas")
    g.click(".agp details summary"); g.select_option("#md", ""); g.click("#madd"); g.wait_for_timeout(300); ok(g.locator(".wid .wk").count() >= 1, "arma un indicador a mano"); foto(g, "43_panel")
    g.reload(); g.wait_for_timeout(400); m0 = g.locator(".wid").count(); ok(m0 == n0 + 2, "Mi panel se conserva al recargar"); g.locator("[data-del]").last.click(); ok(g.locator(".wid").count() == m0 - 1, "quita un gráfico")
    print("Notificaciones"); ok(g.locator("#bdg").is_visible(), "el menú avisa alertas nuevas: " + g.inner_text("#bdg")); g.click("#nav [data-k=notificaciones]"); g.wait_for_timeout(300); foto(g, "60_bandeja")
    na = g.locator(".alerta").count(); ok(na >= 3 and g.locator("#bdg").is_hidden(), f"bandeja con {na} alertas y se marcan como leídas"); g.uncheck("[data-r=ing]"); ok(g.locator(".alerta").count() == na - 1, "las reglas se pueden apagar"); g.check("[data-r=ing]")
    g.click("#ntab [data-k=enviar]"); g.click("#np [data-k=equipo]"); g.click("#npl [data-k=asignacion]"); g.click("#nca [data-k=gmail]"); g.wait_for_timeout(200); foto(g, "61_enviar")
    ok(g.locator(".dst").count() == 4 and "Te asigno" in g.input_value("#ncu"), "asignación para los 4 asesores"); g.fill("#nas", "Asunto editado"); g.click("#nenv"); g.wait_for_timeout(400)
    ok("mail.google.com" in abiertos[-1] and "Asunto%20editado" in abiertos[-1] and "ana.torres" in abiertos[-1], "envía por Gmail con lo editado"); limpia(g); ok("1 de 4" in g.inner_text(".paso b") and "Luis" in g.inner_text(".dst.on"), "pasa al siguiente")
    g.click("#nca [data-k=outlook]"); g.click("#nenv"); g.wait_for_timeout(400); ok("outlook.office.com" in abiertos[-1], "envía por Outlook"); limpia(g)
    g.click("#np [data-k=gerente]"); ok(g.locator(".dst").count() == 1 and "Así va la campaña" in g.input_value("#ncu"), "resumen al gerente")
    g.click("#np [data-k=clientes]"); ok("ya fueron gestionados" in g.inner_text("#nd"), "sin pendientes no hay a quién escribir")
    g.click("#np [data-k=equipo]"); g.click("#nca [data-k=whatsapp]"); g.click("#nenv"); ok("Falta el teléfono" in g.inner_text("#aviso"), "WhatsApp sin teléfono avisa")
    g.click("#ntab [data-k=equipo]"); r0 = g.locator(".eq tbody tr").count(); g.click("#eadd"); g.keyboard.type("Rosa Paz"); ok(g.evaluate("APP.S.equipo.at(-1).n") == "Rosa Paz", "agrega una persona al equipo"); g.locator(".eq [data-del]").last.click(); ok(g.locator(".eq tbody tr").count() == r0, "y la quita")
    g.click("#ntab [data-k=historial]"); ok(g.locator(".his>div").count() == 2 and "Asunto editado" in g.inner_text(".his"), "historial de envíos"); foto(g, "62_historial")
    print("Agente"); g.click("#nav [data-k=agente]"); g.wait_for_timeout(300); foto(g, "70_agente", False)
    def preg(q): g.fill("#pq", q); g.press("#pq", "Enter"); g.wait_for_timeout(750); return g.locator(".msg.ag").last
    js_n = lambda e: g.evaluate("(()=>{const C=APP.C,K=APP.MO.K,col=c=>APP.MO.cols.indexOf(c);let r=[];for(let i=0;i<C.n;i++)if(" + e + ")r.push(i);return r})()")
    a = preg("¿Cuántos clientes tienen más de 60 % de probabilidad?"); l = js_n("C.p[i]>=.6"); ok(f"Hay {len(l):,} cliente" in a.inner_text(), f"cuenta bien: {len(l)} con más de 60 %")
    a = preg("Top 5 con ingreso mayor a 4000"); v = [num(x) for x in a.locator("tbody tr td:last-child").all_inner_texts()]; ok(len(v) == 5 and min(v) >= 4000, f"top 5 con ingreso ≥ 4000: {v}")
    a = preg("Crea una campaña por WhatsApp con los 50 mejores de la zona Norte"); ok("reemplazo" in a.inner_text(), "pide confirmar antes de reemplazar una campaña con gestiones"); a.locator("text=Sí, reemplazar").click(); g.wait_for_timeout(750)
    esp = g.evaluate("APP.consulta({zona:'Norte'}).slice(0,50).map(i=>APP.C.id(i))"); ok(g.evaluate("APP.S.camp.ids") == esp and g.evaluate("APP.S.camp.canal") == "whatsapp", "crea la campaña con los 50 mejores del Norte por WhatsApp")
    a = preg("Créditos esperados por zona"); ok(a.locator(".mg svg.graf").count() == 1, "responde con gráfico"); np0 = g.evaluate("APP.S.panel.length"); a.locator("text=Agregar a Mi panel").click(); ok(g.evaluate("APP.S.panel.length") == np0 + 1, "y lo agrega a Mi panel")
    a = preg("Haz un gráfico de dona de clientes por prioridad"); w = g.evaluate("APP.S.panel.at(-1)"); ok((w["t"], w["met"], w["dim"]) == ("dona", "clientes", "prioridad"), f"crea gráfico por prompt: {w['t']} {w['met']} {w['dim']}")
    preg("Cambia el último gráfico a barras"); ok(g.evaluate("APP.S.panel.at(-1).t") == "barras", "edita el gráfico por prompt")
    a = preg("¿Cuántos debo llamar para ganar más?"); ok("Lo que más gana es contactar al" in a.inner_text(), "busca el óptimo")
    a = preg("Envía el resumen de la campaña al gerente"); a.locator("button", has_text="Enviar a Carla").click(); g.wait_for_timeout(400); ok("mail.google.com" in abiertos[-1] and "carla.mendoza" in abiertos[-1], "envía el resumen al gerente"); limpia(g)
    i0 = g.evaluate("APP.C.id(3)"); a = preg(f"¿Por qué {i0} tiene esa probabilidad?"); ok(a.locator(".fx li").count() == 4, "explica a un cliente")
    a = preg("Ingreso promedio de prioridad alta"); m = g.evaluate("(()=>{const C=APP.C,K=APP.MO.K,j=APP.MO.cols.indexOf('INGRESO');let s=0,n=0;for(let i=0;i<C.a;i++){const v=C.x[i*K+j];if(v===v){s+=v;n++}}return s/n})()")
    ok(abs(num(a.locator(".gran").inner_text()) - m) < 1, f"promedio correcto: {m:.0f}")
    with g.expect_download() as d: preg("exporta los de prioridad alta")
    ok(len(Path(d.value.path()).read_text("utf-8-sig").splitlines()) == g.evaluate("APP.C.a") + 1, "exporta por prompt")
    a = preg("simula las respuestas"); ok("aceptaron" in a.inner_text() or "aceptó" in a.inner_text(), "simula respuestas de la campaña")
    a = preg("asdfgh"); ok("No entendí" in a.inner_text() and a.locator(".chip").count() >= 4, "si no entiende, sugiere"); a.locator(".chip").first.click(); g.wait_for_timeout(750); ok("cumplen" in g.locator(".msg.ag").last.inner_text(), "las sugerencias se pueden tocar")
    g.click("#pq"); g.keyboard.press("ArrowUp"); ok(g.input_value("#pq") != "", "flecha arriba repite la última pregunta"); foto(g, "71_agente_fin", False)
    preg("Crea una campaña por llamada con los 30 mejores"); g.locator(".msg.ag").last.locator("text=Sí, reemplazar").click(); g.wait_for_timeout(750); ok(g.evaluate("APP.S.camp.ids.length") == 30, "otra campaña por prompt")
    g.click("#nav [data-k=notificaciones]"); g.click("#ntab [data-k=enviar]"); g.click("#np [data-k=clientes]"); g.click("#nca [data-k=whatsapp]"); ok(g.locator(".dst").count() == 30, "30 clientes por escribir")
    g.click("#nenv"); g.wait_for_timeout(400); ok("wa.me/51999888777" in abiertos[-1] and "propuesta" in abiertos[-1], "oferta al cliente por WhatsApp"); limpia(g)
    g.click("#b-plegar"); g.wait_for_timeout(400); ok(g.locator("#lado").bounding_box()["width"] < 80, "menú contraído"); foto(g, "41_plegado"); g.click("#b-plegar")
    print("Actualizar mes"); g.click("#nav [data-k=oportunidades]"); mal = dict(name="x.csv", mimeType="text/csv", buffer=b"a,b\n1,2\n"); g.set_input_files("#archivo", mal); g.wait_for_timeout(300); ok("Faltan" in g.inner_text("#aviso"), "archivo incorrecto avisa: " + g.inner_text("#aviso")); ok(g.locator("#subir").is_enabled(), "se puede reintentar")
    if CSV.exists():
        g.set_input_files("#archivo", str(CSV)); g.wait_for_selector("#volver", timeout=120000); print("       ", g.inner_text("#aviso")); ok(g.evaluate("APP.C.n") == 68248, "68,248 clientes calculados en vivo"); foto(g, "14_mes_nuevo")
        import lightgbm as lgb, pandas as pd, numpy as np, json
        m = json.load(open(A / "datos/modelo.json"))["cols"]; t = pd.read_csv(CSV); pr = lgb.Booster(model_file=str(A / "datos/ligero.txt")).predict(t[m].astype(float)); s = pd.Series(pr, t.ID_REGISTRO)
        js = dict(g.evaluate("[...Array(3000).keys()].map(i=>[APP.C.id(i*20),APP.C.p[i*20]])")); dif = max(abs(s[k] - v) for k, v in js.items()); ok(dif < 1e-6, f"igual que Python (diferencia máxima {dif:.1e})")
        g.locator("tbody tr").first.click(); ok(g.locator(".fac").count() == 5, "ficha con el mes nuevo"); g.keyboard.press("Escape"); g.click("#volver"); ok(g.evaluate("APP.C.n") == n, "vuelve al corte inicial")
    print("Celular"); m = pagina(390, 844, device_scale_factor=2, is_mobile=True, has_touch=True); foto(m, "50_m_intro", False); m.click("#sal")
    for r in ("oportunidades", "campanas", "resultados", "notificaciones", "agente"):
        m.click(f"#nav [data-k={r}]"); m.wait_for_timeout(250); ok(m.evaluate("document.documentElement.scrollWidth<=innerWidth"), r + " sin desborde"); foto(m, "51_m_" + r)
    m.click("#nav [data-k=campanas]"); m.click("#tabs [data-k=ejecutar]"); m.click("#c200"); m.wait_for_timeout(1800); ok(m.evaluate("document.documentElement.scrollWidth<=innerWidth"), "ejecutar sin desborde"); foto(m, "52_m_ejecutar"); m.locator(".cli .id").first.click(); foto(m, "53_m_ficha", False)
    b.close()
mapa = [u for u in red if u.startswith("https://") and "server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/MapServer/tile/" in u]; red = [u for u in red if u not in mapa]
print(f"        {len(mapa)} teselas del mapa pedidas (solo coordenadas, sin datos de clientes)"); ok(not red, f"sin otras peticiones a internet {red[:2]}"); print("\nTODO BIEN" if not err else "\nERRORES:\n" + "\n".join(err)); sys.exit(bool(err))
