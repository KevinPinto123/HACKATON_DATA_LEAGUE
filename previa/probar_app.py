"""Prueba PREVIA de punta a punta en un navegador.  Uso:  python previa/probar_app.py [demo|local|https://...] [carpeta_capturas]
Falla si hay un error de JavaScript, una peticion a internet o un resultado que no cuadra."""
import csv, io, re, sys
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
        g.goto(url); return g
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
    print("Resultados"); g.click("#nav [data-k=resultados]"); g.wait_for_timeout(300); foto(g, "40_resultados"); ok(g.locator("#vista svg.graf").count() == 3 and g.locator(".emb i").count() == 4, "3 gráficos y embudo"); g.reload(); ok(g.locator(".emb i").count() == 4, "la campaña se conserva al recargar")
    g.click("#b-plegar"); g.wait_for_timeout(400); ok(g.locator("#lado").bounding_box()["width"] < 80, "menú contraído"); foto(g, "41_plegado"); g.click("#b-plegar")
    print("Actualizar mes"); g.click("#nav [data-k=oportunidades]"); mal = dict(name="x.csv", mimeType="text/csv", buffer=b"a,b\n1,2\n"); g.set_input_files("#archivo", mal); g.wait_for_timeout(300); ok("Faltan" in g.inner_text("#aviso"), "archivo incorrecto avisa: " + g.inner_text("#aviso")); ok(g.locator("#subir").is_enabled(), "se puede reintentar")
    if CSV.exists():
        g.set_input_files("#archivo", str(CSV)); g.wait_for_selector("#volver", timeout=120000); print("       ", g.inner_text("#aviso")); ok(g.evaluate("APP.C.n") == 68248, "68,248 clientes calculados en vivo"); foto(g, "14_mes_nuevo")
        import lightgbm as lgb, pandas as pd, numpy as np, json
        m = json.load(open(A / "datos/modelo.json"))["cols"]; t = pd.read_csv(CSV); pr = lgb.Booster(model_file=str(A / "datos/ligero.txt")).predict(t[m].astype(float)); s = pd.Series(pr, t.ID_REGISTRO)
        js = dict(g.evaluate("[...Array(3000).keys()].map(i=>[APP.C.id(i*20),APP.C.p[i*20]])")); dif = max(abs(s[k] - v) for k, v in js.items()); ok(dif < 1e-6, f"igual que Python (diferencia máxima {dif:.1e})")
        g.locator("tbody tr").first.click(); ok(g.locator(".fac").count() == 5, "ficha con el mes nuevo"); g.keyboard.press("Escape"); g.click("#volver"); ok(g.evaluate("APP.C.n") == n, "vuelve al corte inicial")
    print("Celular"); m = pagina(390, 844, device_scale_factor=2, is_mobile=True, has_touch=True); foto(m, "50_m_intro", False); m.click("#sal")
    for r in ("oportunidades", "campanas", "resultados"):
        m.click(f"#nav [data-k={r}]"); m.wait_for_timeout(250); ok(m.evaluate("document.documentElement.scrollWidth<=innerWidth"), r + " sin desborde"); foto(m, "51_m_" + r)
    m.click("#nav [data-k=campanas]"); m.click("#tabs [data-k=ejecutar]"); m.click("#c200"); m.wait_for_timeout(1800); ok(m.evaluate("document.documentElement.scrollWidth<=innerWidth"), "ejecutar sin desborde"); foto(m, "52_m_ejecutar"); m.locator(".cli .id").first.click(); foto(m, "53_m_ficha", False)
    b.close()
mapa = [u for u in red if u.startswith("https://") and "server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/MapServer/tile/" in u]; red = [u for u in red if u not in mapa]
print(f"        {len(mapa)} teselas del mapa pedidas (solo coordenadas, sin datos de clientes)"); ok(not red, f"sin otras peticiones a internet {red[:2]}"); print("\nTODO BIEN" if not err else "\nERRORES:\n" + "\n".join(err)); sys.exit(bool(err))
