"""Arma la presentación en un solo HTML (imágenes incrustadas, funciona sin internet).
Uso:  python presentacion/capturas.py   (capturas reales de la demo)
      python presentacion/hacer_presentacion.py  ->  presentacion/PREVIA_presentacion.html
Teclas: flechas o espacio = avanzar · F = pantalla completa · N = notas del orador."""
import base64, io
from pathlib import Path
from PIL import Image

R = Path(__file__).resolve().parent
LOGO = (R.parent / "previa/PREVIA-logo.svg").read_text(encoding="utf-8").strip()
QR = (R / "img/qr_demo.svg").read_text(encoding="utf-8").strip()   # https://previa-demo.vercel.app (hecho con segno, se lee con cualquier celular)


def img(n, ancho=1800):
    im = Image.open(R / "img" / f"{n}.jpg").convert("RGB")
    if im.width > ancho: im = im.resize((ancho, round(im.height * ancho / im.width)), Image.LANCZOS)
    b = io.BytesIO(); im.save(b, "JPEG", quality=84, optimize=True)
    return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()


# ---------- gráficos (SVG, paleta de PREVIA; el gris es la referencia "al azar") ----------
V, VO, GR, TX, T2, NAR = "#059669", "#047857", "#64748B", "#0F172A", "#526077", "#C2410C"


def g_julio():
    """Tasa de desembolso por corte: julio sale anómalo."""
    d = [("May", 18.2), ("Jun", 18.2), ("Jul", 28.4), ("Ago", 19.4)]
    W, H, b, t = 560, 320, 270, 62
    y = lambda v: b - (b - t) * v / 30
    s = f'<line x1="20" x2="{W-20}" y1="{b}" y2="{b}" stroke="#CBD5E1"/>'
    for i, (m, v) in enumerate(d):
        x = 60 + i * 125; c = NAR if m == "Jul" else V
        s += (f'<g><title>{m} 2025: {v} %</title><path d="M{x} {b}V{y(v)+4}q0 -4 4 -4h64q4 0 4 4V{b}Z" fill="{c}"/>'
              f'<text x="{x+36}" y="{y(v)-10}" text-anchor="middle" class="f">{v} %</text>'
              f'<text x="{x+36}" y="{b+24}" text-anchor="middle">{m}</text></g>')
    s += f'<text x="{60+2*125+36}" y="{y(28.4)-36}" text-anchor="middle" class="f" fill="{NAR}" style="fill:{NAR}">contaminado</text>'
    return f'<svg class="graf" viewBox="0 0 {W} {H}" role="img" aria-label="Tasa de desembolso por mes">{s}</svg>'


def g_cv():
    """Nuestra validación (CV) contra Kaggle en cada versión: van juntas."""
    et = ["Base", "Ensamble", "Enlace", "Regla", "Red"]
    cv = [0.7222, 0.7263, 0.7294, 0.7297, 0.7306]; kg = [0.7217, 0.7251, 0.7272, 0.7279, 0.7288]
    W, H, l, r, t, b = 680, 340, 70, 190, 24, 300
    x = lambda i: l + (W - l - r) * i / 4; y = lambda v: b - (b - t) * (v - 0.720) / 0.012
    s = ""
    for v in (0.720, 0.724, 0.728, 0.732):
        s += f'<line x1="{l}" x2="{W-r}" y1="{y(v)}" y2="{y(v)}" stroke="#EDF1F4"/><text x="{l-10}" y="{y(v)+5}" text-anchor="end">{v:.3f}</text>'
    for i, e in enumerate(et): s += f'<text x="{x(i)}" y="{H-8}" text-anchor="middle">{e}</text>'
    for serie, c, nom in ((kg, GR, "Kaggle público"), (cv, V, "Nuestra CV")):
        s += f'<path d="M{" L".join(f"{x(i):.1f} {y(v):.1f}" for i, v in enumerate(serie))}" fill="none" stroke="{c}" stroke-width="3" stroke-linejoin="round"/>'
        s += "".join(f'<g><title>{nom} · {et[i]}: {v:.4f}</title><circle cx="{x(i):.1f}" cy="{y(v):.1f}" r="7" fill="{c}" stroke="#fff" stroke-width="2.5"/></g>' for i, v in enumerate(serie))
        s += f'<text x="{x(4)+14}" y="{y(serie[-1])+5}" class="f">{nom} {serie[-1]:.4f}</text>'
    return f'<svg class="graf" viewBox="0 0 {W} {H}" role="img" aria-label="CV contra Kaggle por versión">{s}</svg>'


def g_finales():
    """Las 3 finales en el ranking privado (puntos: la diferencia es pequeña, el eje no empieza en 0)."""
    d = [("Árboles + regla", "sub09", 0.733152, GR), ("Árboles + red 40 % + regla", "sub12", 0.733736, "#34C393"), ("Árboles + red 30 % + regla", "sub11", 0.733746, V)]
    W, H, l, r = 720, 250, 250, 70
    x = lambda v: l + (W - l - r) * (v - 0.7328) / (0.7348 - 0.7328)
    s = ""
    for v in (0.733, 0.734):
        s += f'<line x1="{x(v)}" x2="{x(v)}" y1="20" y2="{H-40}" stroke="#EDF1F4"/><text x="{x(v)}" y="{H-14}" text-anchor="middle">{v:.3f}</text>'
    s += f'<line x1="{x(0.734547)}" x2="{x(0.734547)}" y1="14" y2="{H-40}" stroke="{TX}" stroke-dasharray="4 5"/><text x="{x(0.734547)}" y="12" text-anchor="middle" class="f">#1 · 0.7345</text>'
    for i, (n, sub, v, c) in enumerate(d):
        yy = 52 + i * 60; mejor = i == 2
        s += (f'<g><title>{sub}: {v:.6f}</title><text x="{l-18}" y="{yy+5}" text-anchor="end" class="{"f" if mejor else ""}">{n}</text>'
              f'<line x1="{x(0.7328)}" x2="{x(v)}" y1="{yy}" y2="{yy}" stroke="#E2E8F0" stroke-width="2"/>'
              f'<circle cx="{x(v)}" cy="{yy}" r="{11 if mejor else 8}" fill="{c}" stroke="#fff" stroke-width="3"/>'
              f'<text x="{x(v)+(18 if mejor else 14)}" y="{yy+5}" class="f">{v:.4f}{"  ★" if mejor else ""}</text></g>')
    return f'<svg class="graf" viewBox="0 0 {W} {H}" role="img" aria-label="AUC privado de las 3 finales">{s}</svg>'


# ---------- diapositivas ----------
def marco(src, clase=""):
    return f'<figure class="marco {clase}"><img src="{src}" alt=""></figure>'


S = []
S.append(("hook", f"""
<div class="portada">
  <div class="izq">
    <div class="logo">{LOGO}</div>
    <p class="kick">Reto 1 · Anticipa quién tomará un crédito</p>
    <p class="antes">Hoy, llamando al azar: <b>1 de cada 5</b> llamadas termina en crédito.</p>
    <h1>Con PREVIA, casi <em>1 de cada 2</em>.</h1>
    <p class="lead">PREVIA le dice al banco a quién llamar primero, por qué canal y cuánto va a ganar. <small>Llamando al 10 % de clientes con mayor probabilidad: 48 % de éxito frente a 19 %, medido en agosto real.</small></p>
    <div class="chips"><span><b>#4</b> de Kaggle (privado) · AUC 0.734</span><span><b>2.5×</b> más éxito que llamar al azar</span></div>
    <p class="eq">Equipo Wiskiti · Data League 2026</p>
  </div>
  <div class="der">{marco(img("oportunidades"), "incl")}<p class="cap">Captura real de PREVIA · demo con clientes ficticios</p></div>
</div>""", "Abrir con la cifra, no con el equipo. «Hoy el banco llama al azar y solo 1 de cada 5 llamadas termina en crédito. Si llama primero al 10 % que PREVIA pone arriba, casi 1 de cada 2 termina en crédito (48 %).» La captura usa clientes ficticios: por eso ahí dice 44 %. 30 s."))

S.append(("problema", f"""
<p class="kick">El problema</p><h2>El banco no puede llamar a todos sus clientes</h2>
<div class="tres">
  <div class="dato"><b>68,248</b><span>clientes en la cartera cada mes (corte de septiembre)</span></div>
  <div class="dato"><b>1 de cada 5</b><span>toma un crédito si se llama al azar (19.4 %)</span></div>
  <div class="dato neg"><b>−S/ 3,946</b><span>se pierde llamando al azar al 30 % de la cartera <small>(supuestos: llamada S/ 6, margen S/ 300 por crédito, la llamada asegura 1 de cada 10 créditos)</small></span></div>
</div>
<div class="cien"><div class="grilla">{''.join('<i class=on></i>' if k < 19 else '<i></i>' for k in range(100))}</div><p><b>Hoy, de cada 100 llamadas al azar, solo 19 terminan en crédito.</b> Las otras 81 cuestan tiempo, dinero y desgastan la relación con el cliente.</p></div>
<div class="decision"><div><small>La decisión que apoyamos</small><b>¿A quién contacto primero, por qué canal y a cuántos?</b></div>
  <ul><li><b>Gerente comercial:</b> decide presupuesto y metas con cifras.</li><li><b>Asesor:</b> recibe su lista, el motivo y el mensaje listo.</li><li><b>Cliente:</b> menos llamadas que no le interesan.</li></ul></div>""",
 "Conectar con negocio (criterio 1). Cada llamada cuesta y desgasta la relación. La meta no es solo un AUC: es una lista que el banco use. 40 s."))

S.append(("datos", f"""
<p class="kick">Entender la data · criterio 1</p><h2>Dos hallazgos antes de modelar</h2>
<div class="dos">
  <div class="tarj"><h3><span class="n">1</span>Panel oculto: los mismos clientes cada mes</h3>
    <p>El <b>ID_REGISTRO es nuevo cada mes</b>: no es un ID de cliente. El cliente es el mismo, pero no hay con qué unir los meses. La antigüedad del primer crédito es una fecha disfrazada: al invertirla reconstruimos a cada cliente.</p>
    <div class="flujo-id"><span>ID 1028 · mayo</span><i></i><span>ID 5531 · junio</span><i></i><span>ID 0917 · julio</span></div>
    <p class="chico sua2">Armamos nuestra propia llave: fecha del primer crédito + género + ingreso + antigüedad en el sistema financiero. Solo con variables entregadas, sin usar la etiqueta. En el banco se usaría su ID de cliente real.</p>
    <div class="mini2"><div><b>84 %</b><span>enlazados mes a mes</span></div><div><b>31.5 % vs 15.8 %</b><span>quien tomó crédito antes vuelve a tomar el doble</span></div></div></div>
  <div class="tarj"><h3><span class="n">2</span>La etiqueta de julio está contaminada</h3>
    {g_julio()}
    <p>En julio, 28 % «tomó crédito» frente al 18–19 % normal: la etiqueta mezcla créditos de agosto y de septiembre. Usado sin cuidado da un AUC <b>falso de hasta 0.81</b>; el real es <b>0.72</b>. Lo corregimos en vez de usarlo a ciegas.</p></div>
</div>""", "Aquí ganamos la semifinal técnica. Explicar el panel oculto con el ejemplo de IDs. Julio: «si nos quedábamos con 0.81 nos engañábamos». 60 s."))

S.append(("validacion", f"""
<p class="kick">Modelo sin trampa · criterio 2</p><h2>Medimos como si fuera el futuro</h2>
<div class="dos ancho">
  <div>
    <div class="linea-t"><span class="tr">Mayo</span><span class="tr">Junio</span><span class="tr">Julio <small>corregido</small></span><span class="va">Agosto <small>validación</small></span><span class="te">Septiembre <small>predice octubre</small></span></div>
    <ul class="check"><li><b>Folds por cliente:</b> el cliente que validamos nunca está en el entrenamiento.</li><li><b>Sin fuga:</b> la historia solo usa meses pasados; julio nunca entra como historia.</li><li><b>Honestos:</b> ajustamos mirando agosto, así que la CV puede ser algo optimista. Por eso la comparamos con Kaggle en cada versión.</li></ul>
  </div>
  <div class="tarj">{g_cv()}<p class="pie">Nuestra validación (agosto) y el ranking público de Kaggle subieron juntos en cada versión, con 0.002 de diferencia como máximo. Por eso confiamos en lo que medimos.</p></div>
</div>""", "Etapas: Base = un LightGBM; Ensamble = 5 modelos; Enlace = enlace corregido + 8 modelos; Regla = regla de ingreso; Red = red neuronal. Mensaje: los números son creíbles. Si preguntan por fuga: folds por cliente, historia solo pasada, julio nunca como historia. 45 s."))

S.append(("modelo", """
<p class="kick">Cómo funciona · en 30 segundos</p><h2>Muchas opiniones distintas, una sola probabilidad</h2>
<div class="tubo">
  <div class="caja"><b>Data</b><small>5 cortes mensuales · 47 variables</small></div><i></i>
  <div class="caja"><b>Enlace de clientes</b><small>reconstruye su historia</small></div><i></i>
  <div class="caja"><b>166 variables</b><small>deuda / ingreso, tarjetas, cambios mes a mes, créditos previos</small></div><i></i>
  <div class="par"><div class="caja v"><b>8 modelos de árboles</b><small>LightGBM · XGBoost · CatBoost · peso 70 %</small></div><div class="caja v"><b>Red neuronal</b><small>peso 30 %</small></div></div><i></i>
  <div class="caja"><b>Regla de ingreso</b><small>si cambió → 90 % o más</small></div><i></i>
  <div class="caja y"><b>Probabilidad</b><small>por cliente</small></div>
</div>
<div class="cuatro">
  <div><b>Árboles</b><span>Miles de preguntas sí/no: ¿cuántas entidades le prestan?, ¿usa sus tarjetas?, ¿ya tomó créditos?</span></div>
  <div><b>Red neuronal</b><span>Mira los mismos datos de otra forma. Sola es algo peor, pero <b>se equivoca distinto</b> y por eso suma.</span></div>
  <div><b>Mezcla</b><span>Promediar opiniones distintas reduce el error (70 % árboles, 30 % red).</span></div>
  <div><b>Regla de ingreso</b><span>Si su ingreso declarado cambió de un mes a otro, toma crédito el 89–94 % de las veces. Son pocos (145 en agosto) y los árboles no los separan bien.</span></div>
</div>
<div class="pesa"><b>Lo que más pesa:</b><span>entidades con deuda de consumo</span><span>uso de tarjetas</span><span>créditos previos del cliente</span><span>cambios de deuda mes a mes</span></div>""", "Super breve. Si el jurado pide detalle: 3 semillas por modelo, mezcla en escala logit, red tipo TabM con 8 tramos por variable. Con red al 30 % o al 40 % el resultado es prácticamente el mismo (0.73375 vs 0.73374). Hipótesis de la regla: el banco actualiza el ingreso al evaluar un crédito (no confirmada). En producción bastaría un CatBoost (0.728). 50 s."))

S.append(("resultado", f"""
<p class="kick">Resultado · criterio 2</p><h2>De la línea base al #4 de Kaggle</h2>
<div class="dos">
  <div class="tarj"><h3>Cada paso sumó (AUC de nuestra validación)</h3>{marco(img("g_auc", 1300), "plano")}
    <p class="pie">Línea base: un LightGBM simple, 0.722 → modelo final, 0.731. Un modelo al azar daría 0.50.</p></div>
  <div class="tarj"><h3>Nuestras 3 finales en el ranking privado</h3>{g_finales()}
    <div class="mejor"><b>★ La mejor: árboles + red neuronal al 30 % + regla (0.7337, puesto #4).</b> La red aportó <b>+0.0006</b> sobre la versión sin red porque se equivoca distinto que los árboles. Con 30 % o 40 % de red da casi igual. Quedamos a 0.0008 del primero.</div></div>
</div>""", "Mostrar que no fue suerte: cada paso medido y la mejor final se explica por la red neuronal. Las tres finales tienen código reproducible. 45 s."))

S.append(("previa", f"""
<p class="kick">La solución · MVP</p><h2>PREVIA: la lista del mes, con el porqué</h2>
<div class="app2">
  {marco(img("oportunidades"))}
  <div class="lado">{marco(img("ficha", 900), "alto")}</div>
  <ul class="notas"><li><b>1</b><span>Lista ordenada por probabilidad, prioridad y canal sugerido</span></li><li><b>2</b><span>Las cifras cambian con cada filtro</span></li><li><b>3</b><span><b>¿Por qué?</b> Explicación automática por cliente</span></li><li><b>4</b><span><b>¿Y si cambia?</b> Simula escenarios al instante</span></li><li><b>5</b><span>WhatsApp, Gmail o llamada con el mensaje listo</span></li></ul>
</div>""", "Aquí va la demo en vivo (2 min): abrir PREVIA, filtrar prioridad alta, abrir la ficha del primero, mover un control de «¿Y si cambia?», tocar WhatsApp. Capturas con clientes ficticios."))

S.append(("campanas", f"""
<p class="kick">De la lista a la acción · innovación</p><h2>Pregunta, simula, ejecuta y avisa</h2>
<div class="acc4">
  <div class="grande">{marco(img("agente", 1700))}<p><b>Agente conectado a la cartera.</b> Se le pregunta en español y responde con cifras y gráficos. También ejecuta: crea campañas, simula, exporta y arma tus propios indicadores.</p></div>
  <div class="col3">
    <div class="it">{marco(img("simular", 900))}<p><b>Cuántos contactar.</b> El punto de mayor ganancia según canal y costos.</p></div>
    <div class="it">{marco(img("mapa", 900))}<p><b>Ruta sobre mapa real</b>, 30 % menos km, y reporte en PDF en un clic. <small>(Ubicaciones simuladas.)</small></p></div>
    <div class="it">{marco(img("notificaciones", 900))}<p><b>Notificaciones.</b> Cada asesor recibe su lista y su ruta; el gerente, el resumen. Por Gmail, Outlook o WhatsApp.</p></div>
  </div>
</div>""", "Innovación (20 % en la final). Mostrar en vivo: pedirle al agente «Crea una campaña por WhatsApp con los 50 mejores de la zona Norte» y luego «Créditos esperados por zona». Si preguntan: el agente funciona en el navegador, con reglas en español, sin enviar datos a internet; en producción se conectaría a un modelo de lenguaje dentro del banco. Notificaciones deja el mensaje listo y la persona confirma el envío. Las ubicaciones del mapa son simuladas porque la data no trae direcciones."))

S.append(("impacto", f"""
<p class="kick">¿Funciona? · medido con 68,514 clientes que el modelo no vio</p><h2>Agosto real: lo que habría ganado el banco</h2>
<div class="imp">
  <div class="tarj">{marco(img("g_segmento", 1300), "plano")}<p class="pie">Éxito por llamada según cuánto de la cartera contactas. Línea punteada: al azar (19 %).</p></div>
  <div class="tarj">{marco(img("g_predicho", 1300), "plano")}<p class="pie">Lo que el modelo predijo y lo que pasó, en 10 grupos: casi iguales. Las probabilidades se pueden creer.</p></div>
  <div class="cifras">
    <div><b>48 %</b><span>de éxito llamando al 10 % de arriba (2.5× el azar)</span></div>
    <div><b>56 %</b><span>de los créditos del mes, llamando a 3 de cada 10</span></div>
    <div class="v"><b>S/ 98,766</b><span>de ganancia con PREVIA frente a <b>−S/ 3,946</b> al azar <small>(llamando al 30 % de la cartera; mismos supuestos, editables en PREVIA)</small></span></div>
  </div>
</div>""", "Línea base del reto = llamar al azar. Todo medido en agosto con clientes no vistos. La ganancia depende de supuestos que el banco cambia en pantalla. 40 s."))

S.append(("cierre", f"""
<p class="kick">Escalable y responsable</p><h2>Listo para usarse cada mes</h2>
<div class="fin">
  <div class="tarj">{marco(img("mes_nuevo", 1500))}<p class="pie"><b>Actualizar mes:</b> sube el corte nuevo y lo calcula en el navegador, sin servidor (68,248 clientes en ~2 s), con un modelo ligero de 20 variables (AUC 0.718), no con el ensamble final de 0.7337.</p></div>
  <div class="col">
    <div class="tarj"><h3>Integración con el banco</h3><div class="flujo"><span>Core + RCC</span><span class="y">PREVIA</span><span>App del asesor</span><span>CRM</span></div><p class="chico">Corte mensual → lista priorizada → contacto → registro. Reentrenar cada mes con un comando.</p></div>
    <div class="tarj"><h3>Uso responsable</h3><ul class="check chico"><li>Solo ordena contactos: <b>no aprueba ni rechaza créditos</b>.</li><li>Sesgo medido en el modelo final (sin la regla de ingreso): en el top 30 % entra el 31 % de las mujeres y el 29 % de los hombres.</li><li>El cálculo en vivo (modelo ligero) no usa género, edad ni estado civil; el modelo final sí los usa. Los datos se calculan en el equipo y solo sale lo que el asesor decide enviar por Gmail, Outlook o WhatsApp.</li><li>Código reproducible de punta a punta. Usamos IA como apoyo, y lo declaramos.</li></ul></div>
  </div>
</div>
<div class="remate"><p>Llamando a <b>3 de cada 10</b> clientes, el banco capta <b>más de la mitad</b> de los créditos. Siguiente paso: un piloto de un mes con grupo de control.</p><div class="qr">{QR}<span>Pruébalo en tu celular<b>previa-demo.vercel.app</b>Botón «Entrar con la cuenta demo»</span></div></div>""",
 "Cerrar con el remate y la propuesta de piloto. El QR abre la demo en el celular del jurado (botón «Entrar con la cuenta demo»). Preguntas típicas: ¿es válido reconstruir clientes? Sí, solo con variables entregadas. ¿Por qué tantos modelos? Promediar reduce error; en producción un CatBoost basta."))

css = """
*{box-sizing:border-box;margin:0}html,body{height:100%;background:#0B1F19;overflow:hidden}
body{font-family:"Segoe UI Variable Text","Segoe UI",system-ui,sans-serif;color:#0F172A}
#esc{position:absolute;left:50%;top:50%;width:1600px;height:900px;transform-origin:0 0}
.sl{position:absolute;inset:0;background:#F5F8F7;padding:62px 76px 54px;display:none;flex-direction:column;overflow:hidden}
.sl.on{display:flex;animation:ent .45s both}@keyframes ent{from{opacity:0;transform:translateY(14px)}}
.sl:before{content:"";position:absolute;left:0;top:0;right:0;height:6px;background:linear-gradient(90deg,#10B981,#047857)}
.kick{color:#047857;font-weight:700;font-size:17px;letter-spacing:.06em;text-transform:uppercase;margin-bottom:8px}
h2{font-size:46px;letter-spacing:-.03em;line-height:1.08;margin-bottom:30px;font-weight:750}h3{font-size:21px;margin-bottom:12px;display:flex;align-items:center;gap:10px}
p,li,span,small{font-size:19px;line-height:1.45}b{font-weight:700}em{font-style:normal;color:#6EE7B7}
.tarj{background:#fff;border:1px solid #E6EBF1;border-radius:22px;padding:24px 26px;box-shadow:0 1px 2px rgba(15,23,42,.04),0 14px 34px -18px rgba(15,23,42,.18)}
.marco{border-radius:14px;overflow:hidden;box-shadow:0 24px 50px -22px rgba(5,40,31,.45),0 0 0 1px rgba(15,23,42,.08);background:#fff;line-height:0}.marco img{width:100%;display:block}
.marco.plano{box-shadow:none;border-radius:0}.pie{color:#526077;font-size:16.5px;margin-top:12px}.chico,.chico li{font-size:16.5px}
.graf{width:100%;display:block}.graf text{font:15px "Segoe UI",system-ui,sans-serif;fill:#526077}.graf .f{fill:#0F172A;font-weight:700}
/* portada */
#s1{background:linear-gradient(140deg,#047857,#053B2D 62%,#03251C);color:#fff}#s1:before{display:none}
.portada{display:grid;grid-template-columns:1fr 1.05fr;gap:50px;align-items:center;height:100%}
.portada .logo svg{height:46px;width:auto}.portada .logo svg path{fill:#fff}.portada .logo svg path:nth-child(-n+3){fill:#6EE7B7}
.portada .kick{color:#A7F3D0;margin-top:44px}.portada h1{font-size:64px;line-height:1.06;letter-spacing:-.035em;margin:8px 0 20px}
.portada .lead{font-size:24px;color:#D1FAE5;max-width:640px}.portada .lead small{display:block;font-size:17px;color:#A7F3D0;margin-top:10px}.antes{font-size:26px;color:#D1FAE5;margin-top:4px}.antes b{color:#fff;font-size:26px}.cap{text-align:center;color:#8FD9BC;font-size:15px;margin-top:18px}.chips{display:flex;gap:12px;margin-top:30px;flex-wrap:wrap}.chips span{background:rgba(255,255,255,.1);border:1px solid rgba(167,243,208,.3);border-radius:30px;padding:9px 18px;font-size:17px}.chips b{color:#6EE7B7}
.eq{margin-top:56px;color:#8FD9BC;font-size:17px}.marco.incl{transform:perspective(1600px) rotateY(-9deg) rotateX(3deg);box-shadow:0 50px 80px -30px rgba(0,0,0,.6)}
/* problema */
.tres{display:grid;grid-template-columns:repeat(3,1fr);gap:22px}.dato{background:#fff;border-radius:22px;padding:28px;border:1px solid #E6EBF1}.dato b{display:block;font-size:52px;letter-spacing:-.03em;color:#047857}.dato.neg b{color:#C2410C}.dato span{color:#334155}.dato small{display:block;color:#64748B;font-size:15px;margin-top:6px}
.decision{margin-top:26px;display:grid;grid-template-columns:1fr 1.15fr;gap:30px;align-items:center;background:linear-gradient(135deg,#047857,#053B2D);color:#fff;border-radius:24px;padding:30px 36px}.decision small{color:#A7F3D0;font-size:16px;display:block}.decision>div b{font-size:34px;line-height:1.15;letter-spacing:-.02em}
.decision ul{list-style:none;padding:0;display:grid;gap:10px}.decision li{color:#D1FAE5}.decision li b{color:#fff}
/* datos */
.dos{display:grid;grid-template-columns:1fr 1fr;gap:24px;align-items:start}.dos.ancho{grid-template-columns:1fr 1.1fr;align-items:start}
.n{width:30px;height:30px;border-radius:50%;background:#059669;color:#fff;display:grid;place-items:center;font-size:16px;flex:none}
.flujo-id{display:flex;align-items:center;gap:10px;margin:22px 0}.flujo-id span{background:#ECFDF5;border:1.5px dashed #34C393;border-radius:12px;padding:10px 14px;font-size:16px;font-weight:600;color:#047857}.flujo-id i{flex:1;height:2px;background:#34C393;position:relative}.flujo-id i:after{content:"";position:absolute;right:-2px;top:-5px;border:6px solid transparent;border-left:9px solid #34C393}
.mini2{display:grid;grid-template-columns:1fr 1.3fr;gap:14px;margin-top:8px}.mini2 div{background:#F5F8F7;border-radius:14px;padding:14px 16px}.mini2 b{display:block;font-size:30px;color:#047857;letter-spacing:-.02em}.mini2 span{font-size:16px;color:#526077}
/* validación */
.linea-t{display:grid;grid-template-columns:repeat(5,1fr);gap:6px;margin:6px 0 28px}.linea-t span{border-radius:12px;padding:14px 10px;text-align:center;font-weight:700;font-size:17px}.linea-t small{display:block;font-weight:500;font-size:14px}
.tr{background:#D1FAE5;color:#047857}.va{background:#059669;color:#fff}.te{background:#0F172A;color:#fff}
.check{list-style:none;padding:0;display:grid;gap:16px}.check li{padding-left:36px;position:relative}.check li:before{content:"";position:absolute;left:0;top:4px;width:22px;height:22px;border-radius:50%;background:#059669 url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='white' stroke-width='3.2' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='m6 12.5 4 4 8-9'/%3E%3C/svg%3E") center/15px no-repeat}
.check.chico{gap:9px}.check.chico li{padding-left:30px}.check.chico li:before{width:19px;height:19px;background-size:12px}
/* modelo */
.tubo{display:flex;align-items:center;gap:0;margin:6px 0 30px}.tubo>i{width:26px;height:2px;background:#94A3B8;flex:none;position:relative}.tubo>i:after{content:"";position:absolute;right:-1px;top:-5px;border:6px solid transparent;border-left:8px solid #94A3B8}
.caja{background:#fff;border:1px solid #E6EBF1;border-radius:16px;padding:16px 14px;text-align:center;flex:1;min-width:0;box-shadow:0 10px 24px -18px rgba(15,23,42,.3)}.caja b{display:block;font-size:19px}.caja small{display:block;font-size:14.5px;color:#526077;line-height:1.3;margin-top:4px}
.caja.v{background:#ECFDF5;border-color:#A7F3D0}.caja.y{background:linear-gradient(135deg,#059669,#047857);color:#fff;border:0}.caja.y small{color:#D1FAE5}.par{display:grid;gap:10px;flex:1.3}
.cuatro{display:grid;grid-template-columns:repeat(4,1fr);gap:18px}.cuatro div{background:#fff;border-radius:18px;padding:20px;border-top:4px solid #059669;box-shadow:0 10px 24px -18px rgba(15,23,42,.3)}.cuatro div>b{display:block;font-size:20px;margin-bottom:6px}.cuatro span{font-size:16.5px;color:#334155}
/* resultado */
.mejor{background:#ECFDF5;border-radius:14px;padding:14px 18px;margin-top:8px;font-size:17px;color:#053B2D}.mejor b{font-size:17px}
/* previa */
.app2{display:grid;grid-template-columns:1fr 300px 290px;gap:24px;align-items:start;flex:1;min-height:0}.lado .marco.alto{max-height:640px}
.notas{list-style:none;padding:0;display:grid;gap:14px}.notas li{display:flex;gap:12px;align-items:flex-start;font-size:18px}.notas li>b:first-child{width:30px;height:30px;border-radius:50%;background:#059669;color:#fff;display:grid;place-items:center;font-size:15px;flex:none;margin-top:1px}
/* campañas */
.tres-img{display:grid;grid-template-columns:1.25fr 1.25fr .8fr;gap:24px;align-items:start}.tres-img p{margin-top:14px;font-size:17.5px;color:#334155}.marco.recorte{max-height:520px}
.acc4{display:grid;grid-template-columns:1.45fr 1fr;gap:26px;align-items:start}.acc4 .grande p{margin-top:14px;font-size:18px;color:#334155}.col3{display:grid;gap:14px}.col3 .it{display:grid;grid-template-columns:210px 1fr;gap:16px;align-items:center;background:#fff;border:1px solid #E6EBF1;border-radius:16px;padding:10px 16px 10px 10px}.col3 .marco{border-radius:10px;box-shadow:0 0 0 1px rgba(15,23,42,.08)}.col3 p{font-size:16px;color:#334155;line-height:1.38}.col3 small{font-size:14px;color:#64748B}
/* impacto */
.imp{display:grid;grid-template-columns:1fr 1fr 360px;gap:22px;align-items:start}.cifras{display:grid;gap:14px}.cifras div{background:#fff;border-radius:18px;padding:18px 22px;border:1px solid #E6EBF1}.cifras b{display:block;font-size:42px;letter-spacing:-.03em;color:#047857;line-height:1.1}.cifras span{font-size:16.5px;color:#334155}.cifras small{font-size:14px;color:#64748B}
.cifras .v{background:linear-gradient(135deg,#047857,#053B2D);border:0}.cifras .v b{color:#fff}.cifras .v span{color:#D1FAE5}.cifras .v span b{display:inline;font-size:16.5px;color:#FBD5C0}.cifras .v small{color:#A7F3D0}
/* cierre */
.fin{display:grid;grid-template-columns:1.05fr 1fr;gap:24px;align-items:start}.col{display:grid;gap:18px}
.flujo{display:flex;gap:8px}.flujo span{flex:1;border:1px solid #E6EBF1;border-radius:12px;padding:10px 6px;text-align:center;font-weight:700;font-size:15.5px}.flujo .y{background:#059669;color:#fff;border-color:#059669}
.remate{margin-top:auto;background:#0F172A;color:#fff;border-radius:18px;padding:18px 26px;font-size:22px;display:flex;align-items:center;gap:28px;padding-top:10px;padding-bottom:10px}.remate p{margin:0;flex:1}.remate .qr{display:flex;align-items:center;gap:14px;flex:none}.remate .qr svg{width:80px;height:80px;border-radius:8px;display:block}.remate .qr span{font-size:14px;color:#CBD5E1;line-height:1.35;display:flex;flex-direction:column}.remate .qr span b{font-size:17px;color:#6EE7B7;margin:2px 0}.remate b{color:#6EE7B7;font-size:22px}
.sl>h2+*{margin-top:auto}.sl>:last-child{margin-bottom:auto}.sl>h2{margin-bottom:22px}#s1>.portada{margin:0}
.cien{display:grid;grid-template-columns:330px 1fr;gap:34px;align-items:center;margin:26px 0 0;background:#fff;border:1px solid #E6EBF1;border-radius:22px;padding:22px 30px}.cien p{font-size:21px;color:#334155}.cien p b{color:#0F172A;font-size:24px;display:block;margin-bottom:6px;line-height:1.25}
.grilla{display:grid;grid-template-columns:repeat(20,1fr);gap:5px}.grilla i{aspect-ratio:1;border-radius:50%;background:#E2E8F0}.grilla i.on{background:#059669}
.sua2{color:#526077;margin:0 0 14px}.pesa{display:flex;gap:10px;align-items:center;flex-wrap:wrap;margin-top:22px}.pesa b{font-size:18px;margin-right:4px}.pesa span{background:#ECFDF5;color:#047857;border-radius:30px;padding:7px 16px;font-size:16.5px;font-weight:600}
/* chrome */
#bar{position:fixed;left:0;bottom:0;height:4px;background:#10B981;transition:width .3s;z-index:5}
#num{position:fixed;right:18px;bottom:12px;color:#8FD9BC;font:600 14px "Segoe UI",system-ui;z-index:5}
#notas{position:fixed;left:0;right:0;bottom:0;background:rgba(3,25,19,.94);color:#D1FAE5;padding:16px 24px 22px;font-size:17px;display:none;z-index:6;line-height:1.5}#notas.on{display:block}
#ayuda{position:fixed;left:18px;bottom:12px;color:#5B8F7C;font:13px "Segoe UI",system-ui;z-index:5}
@media print{html,body{overflow:visible;background:#fff}#esc{position:static;transform:none!important}.sl{position:relative;display:flex!important;page-break-after:always;animation:none}#bar,#num,#notas,#ayuda{display:none}@page{size:1600px 900px;margin:0}}
"""

js = """
const sl=[...document.querySelectorAll('.sl')],N=[...document.querySelectorAll('.sl')].map(s=>s.dataset.notas);let i=Math.max(0,Math.min(sl.length-1,(parseInt(location.hash.slice(1))||1)-1));
const esc=document.getElementById('esc');function ajusta(){const k=Math.min(innerWidth/1600,innerHeight/900);esc.style.transform=`translate(-50%,-50%) scale(${k})`;esc.style.left='50%';esc.style.top='50%';esc.style.transformOrigin='center';}
function ver(n){i=Math.max(0,Math.min(sl.length-1,n));sl.forEach((s,k)=>s.classList.toggle('on',k===i));document.getElementById('bar').style.width=(100*(i+1)/sl.length)+'%';document.getElementById('num').textContent=(i+1)+' / '+sl.length;document.getElementById('notas').textContent=N[i];history.replaceState(null,'','#'+(i+1));}
addEventListener('keydown',e=>{if(['ArrowRight','ArrowDown','PageDown',' ','Enter'].includes(e.key)){e.preventDefault();ver(i+1)}else if(['ArrowLeft','ArrowUp','PageUp','Backspace'].includes(e.key)){e.preventDefault();ver(i-1)}else if(e.key==='Home')ver(0);else if(e.key==='End')ver(sl.length-1);else if(e.key==='f'||e.key==='F'){document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen()}else if(e.key==='n'||e.key==='N')document.getElementById('notas').classList.toggle('on')});
addEventListener('click',e=>{if(e.target.closest('a'))return;ver(e.clientX>innerWidth/2?i+1:i-1)});addEventListener('resize',ajusta);ajusta();ver(i);
"""

cuerpo = "".join(f'<section class="sl" id="s{k+1}" data-notas="{n.replace(chr(34), "&quot;")}">{h}</section>' for k, (_, h, n) in enumerate(S))
html = f"""<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>PREVIA · Wiskiti · Data League 2026</title><style>{css}</style></head>
<body><div id="esc">{cuerpo}</div><div id="bar"></div><div id="num"></div><div id="notas"></div><div id="ayuda">← → avanzar · F pantalla completa · N notas</div><script>{js}</script></body></html>"""
o = R / "PREVIA_presentacion.html"; o.write_text(html, encoding="utf-8"); print(o.name, len(S), "diapositivas", o.stat().st_size // 1024, "KB")
