"""Capturas reales de PREVIA (demo con clientes ficticios) para la presentación.  Uso:  python presentacion/capturas.py"""
from pathlib import Path
from playwright.sync_api import sync_playwright
R = Path(__file__).resolve().parent; url = (R.parent / "previa/demo/index.html").as_uri(); I = R / "img"; I.mkdir(exist_ok=True)
CSV = R.parent / "previa/ejemplo_mes_nuevo.csv"
def foto(x, n, **k): x.screenshot(path=str(I / f"{n}.jpg"), type="jpeg", quality=88, **k)
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome"); c = b.new_context(viewport=dict(width=1440, height=900), device_scale_factor=2, locale="es-PE"); g = c.new_page()
    g.goto(url); g.wait_for_timeout(500); foto(g, "intro"); [g.click("#nx") for _ in range(3)]; g.wait_for_timeout(1200)
    foto(g, "oportunidades")
    g.locator("tbody tr").first.click(); g.wait_for_timeout(500); g.locator("#qs input").nth(1).fill("6"); g.wait_for_timeout(300); foto(g.locator("#panel"), "ficha"); g.keyboard.press("Escape")
    g.set_input_files("#archivo", str(CSV)); g.wait_for_selector("#volver", timeout=60000); g.wait_for_timeout(900); foto(g, "mes_nuevo"); g.click("#volver"); g.wait_for_timeout(400)
    g.click("#nav [data-k=campanas]"); g.wait_for_timeout(600); g.click("#opt"); g.wait_for_timeout(1300); foto(g, "simular")
    g.click("#ver [data-k=captura]"); g.locator("#rq").fill("30"); g.wait_for_timeout(400)
    g.click("#tabs [data-k=ejecutar]"); g.click("#c200"); g.wait_for_load_state("networkidle"); g.wait_for_timeout(2500)
    foto(g.locator("#ct > .tarj").nth(1), "mapa"); foto(g.locator("#ct > .tarj").first, "campana")
    with g.expect_popup() as pp: g.click("#rep")
    r = pp.value; r.set_viewport_size(dict(width=1000, height=1300)); r.wait_for_load_state("networkidle"); r.wait_for_timeout(1500); foto(r.locator(".hoja"), "reporte"); r.close()
    g.click("#nav [data-k=resultados]"); g.wait_for_timeout(2200); foto(g.locator(".heroe"), "heroe")
    for k, n in ((0, "g_segmento"), (1, "g_predicho"), (2, "g_auc")): foto(g.locator(".rej > .tarj").nth(k), n)
    foto(g.locator("#vista > .tarj").last, "integracion")
    b.close()
print("listo", sorted(x.name for x in I.iterdir()))
