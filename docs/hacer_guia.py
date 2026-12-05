"""Genera docs/Guia_Presentacion_Hillary.pdf.  Uso:  python docs/hacer_guia.py"""
import os
from pathlib import Path
import matplotlib
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Image, KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

AQUI = Path(__file__).resolve().parent
FD = os.path.join(os.path.dirname(matplotlib.__file__), "mpl-data", "fonts", "ttf")
for n, f in (("DV", "DejaVuSans"), ("DVB", "DejaVuSans-Bold")):
    pdfmetrics.registerFont(TTFont(n, os.path.join(FD, f + ".ttf")))
pdfmetrics.registerFontFamily("DV", normal="DV", bold="DVB", italic="DV", boldItalic="DVB")
TI, T2, VE, VO, LI, SU = [colors.HexColor(c) for c in ("#0F172A", "#526077", "#047857", "#053B2D", "#DCE4EA", "#ECFDF5")]
base = ParagraphStyle("b", fontName="DV", fontSize=9.6, leading=14, textColor=TI, spaceAfter=5)
E = lambda n, **k: ParagraphStyle(n, parent=base, **k)
h1 = E("h1", fontName="DVB", fontSize=17, leading=22, spaceAfter=8); h2 = E("h2", fontName="DVB", fontSize=11.5, leading=15, spaceBefore=9, spaceAfter=4, textColor=VE)
cel = E("c", fontSize=8.7, leading=12, spaceAfter=0); celb = E("cb", fontSize=8.7, leading=12, spaceAfter=0, fontName="DVB"); chi = E("s", fontSize=8.4, leading=11.5, textColor=T2)
bul = E("bl", bulletFontName="DV", leftIndent=14, bulletIndent=2, spaceAfter=3); dic = E("d", leftIndent=10, backColor=SU, borderPadding=(7, 9, 7, 9), spaceBefore=8, spaceAfter=12)
S = []; W = A4[0] - 3.6 * cm
P = lambda t, e=base: S.append(Paragraph(t, e))
B = lambda xs, m="•": [S.append(Paragraph(x, bul, bulletText=m)) for x in xs]
def T(filas, anchos, cab=True, negrita=True):
    t = Table([[Paragraph(str(c), celb if (cab and i == 0) or (negrita and j == 0) else cel) for j, c in enumerate(f)] for i, f in enumerate(filas)], colWidths=[a * W for a in anchos], repeatRows=int(cab))
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LINEBELOW", (0, 0), (-1, -1), .4, LI), ("TOPPADDING", (0, 0), (-1, -1), 4.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 4.5), ("LEFTPADDING", (0, 0), (-1, -1), 6)] + ([("BACKGROUND", (0, 0), (-1, 0), SU)] if cab else [])))
    S.extend([t, Spacer(1, 8)])
def IM(n, w=1.0, junto=None):
    a, b = ImageReader(str(AQUI / "img" / n)).getSize(); im = Image(str(AQUI / "img" / n), width=W * w, height=W * w * b / a)
    im = Table([[im]], style=[("BOX", (0, 0), (-1, -1), .6, LI), ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0), ("TOPPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 0)])
    S.append(KeepTogether((junto or []) + [im, Spacer(1, 10)]))

# ---------- 1
P("Guía para Hillary", h1); P("Equipo Wiskiti · Data League 2026 · Reto 1 · Sábado 5 de diciembre, FIEECS-UNI", chi)
P("<b>La idea en una frase:</b> PREVIA le dice al banco a quién contactar este mes, cuánto va a ganar y cómo ejecutarlo.", dic)
P("Números para memorizar", h2)
T([["Dato", "Valor", "Cómo decirlo"],
   ["Puesto privado", "#4 (0.7337)", "Cuartos entre todos los equipos del reto, a 0.0008 del primero"],
   ["AUC propio", "0.731", "En clientes que el modelo nunca vio. Kaggle privado dio 0.734: no hay sobreajuste"],
   ["Contactar al 30 %", "56 %", "Con 3 de cada 10 contactos encontramos más de la mitad de los créditos"],
   ["Top 10 %", "48 % de éxito", "Casi 1 de cada 2. Al azar sería 1 de cada 5 (19 %): 2.5 veces mejor"],
   ["Créditos de octubre", "13,136", "De 68,248 clientes, los que esperamos que tomen un crédito"],
   ["Velocidad", "1 segundo", "Para calcular un mes completo, en la misma laptop y sin internet"]], [.22, .2, .58])
P("El sábado", h2)
T([["9:00 – 15:00", "Construcción. Va todo el equipo, con laptops"], ["15:00", "Semifinal técnica"], ["17:00", "Gran final"],
   ["Por confirmar", "Minutos de exposición, orden, y si se puede llevar avanzado el MVP. Preguntar a la organización apenas lleguen"]], [.22, .78], cab=False)
P("Se entregan tres cosas: <b>MVP funcional, presentación y código reproducible.</b>")
P("Dónde está PREVIA", h2)
B(["<b>Demo pública</b> (clientes ficticios): <b>previa-demo.vercel.app</b>. Sirve en celular y en computadora.",
   "<b>Versión del evento</b> (cartera real del reto): archivo PREVIA.html en la laptop de Kevin. Abre sin internet. <b>No se comparte ni se sube</b>: las reglas prohíben publicar la data.",
   "<b>Ingreso:</b> las dos piden usuario y clave. En la demo pública basta el botón <b>Entrar con la cuenta demo</b>; en PREVIA.html se escribe la cuenta del jurado, que tiene Kevin."])
S.append(PageBreak())

# ---------- 2
P("La demo, paso a paso", h1); P("Dos minutos y medio. Las capturas usan clientes ficticios, por eso las cifras cambian un poco frente a la versión del evento.", chi)
IM("previa_1_oportunidades.png", .74, [Paragraph("1. Oportunidades · 45 s", h2), Paragraph("Mostrar la lista, hacer clic en un cliente y mover «¿Y si cambia?».", base), Paragraph("«Esta es la lista de hoy, del más probable al menos probable. Aquí veo por qué este cliente está arriba y qué ofrecerle.»", dic)])
IM("previa_2_simular.png", .74, [Paragraph("2. Campañas · Simular · 45 s", h2), Paragraph("Elegir «Agosto real», presionar <b>Simular</b> y luego <b>Óptimo</b>.", base), Paragraph("«Esto ya pasó: son los resultados reales de agosto. Llamando al 38.5 % se gana lo máximo; más llamadas restan. Al azar, se pierde dinero.»", dic)])
S.append(PageBreak())
IM("previa_3_ejecutar.png", .7, [Paragraph("3. Campañas · Ejecutar · 40 s", h2), Paragraph("<b>Crear campaña</b>, abrir WhatsApp, marcar un resultado y mostrar la ruta.", base), Paragraph("«De la lista a la acción: el mensaje ya sale escrito, y la ruta ordena las visitas para recorrer menos kilómetros.»", dic)])
IM("previa_4_resultados.png", .7, [Paragraph("4. Resultados · 20 s", h2), Paragraph("«Predicho vs real»: la marca negra casi toca cada barra.", base), Paragraph("«Cuando PREVIA dice 33 %, ocurre 33 %. Por eso el banco puede presupuestar con esto.»", dic)])
P("Para cerrar, en Oportunidades: <b>Actualizar mes</b>, subir el archivo del nuevo corte y mostrar el segundo que tarda. Con la demo pública se usa <b>ejemplo_mes_nuevo.csv</b>; con la versión del evento, prueba.csv.")
P("Antes de salir a exponer", h2)
B(["Abrir «Contacto de prueba» en Ejecutar y poner un teléfono y un correo <b>del equipo</b>.", "Dejar cerrada la campaña anterior para empezar limpio.", "Tener la demo pública abierta en otro equipo, por si falla la laptop."], "☐")
S.append(PageBreak())

# ---------- 3
P("Qué puntúa el jurado", h1); P("Cada criterio va de 1 a 4.", chi)
P("Semifinal técnica · 15:00", h2)
T([["Criterio", "Peso", "Qué mostrar"],
   ["Modelo", "25 %", "Validación separada por cliente, 8 modelos de árboles + red neuronal, 0.731 propio y 0.734 en Kaggle"],
   ["Escalabilidad", "25 %", "«Actualizar mes» en vivo: 68,248 clientes en 1 s. Bloque «Integración con el banco»"],
   ["Negocio y datos", "20 %", "Los dos hallazgos: clientes repetidos con otro código y julio contaminado"],
   ["Comunicación", "20 %", "Frases cortas, un mensaje por pantalla, todos responden"],
   ["Código reproducible", "10 %", "REPRODUCIR.md: pasos desde la data hasta el archivo final, más las pruebas automáticas de PREVIA"]], [.23, .1, .67])
P("Si hay empate, pasa quien tenga mejor puntaje privado.", chi)
P("Gran final · 17:00", h2)
T([["Criterio", "Peso", "Qué mostrar"],
   ["MVP, resultados y código", "30 %", "Demo completa en vivo. Mostrar resultados fijos baja a 2 puntos: hay que <b>mover</b> los controles"],
   ["Innovación", "20 %", "Simulador con resultados reales, explicación por cliente, «¿Y si cambia?» y ruta optimizada"],
   ["Comunicación", "20 %", "Contarlo como historia de un asesor, sin palabras técnicas"],
   ["Negocio", "15 %", "Más créditos con menos llamadas: 56 % de los créditos con el 30 % de los contactos"],
   ["Escalabilidad", "15 %", "Carga mensual, integración y «Uso responsable»: sesgo, privacidad e IA declarada"]], [.23, .1, .67])
P("Guion de la final", h2)
T([["Problema", "«Un asesor tiene 68 mil clientes y tiempo para unos pocos. Si llama al azar, 4 de cada 5 no quieren un crédito.»"],
   ["Solución", "«PREVIA le dice a quién contactar, cuánto va a ganar y cómo hacerlo.»"],
   ["Demo", "Los cuatro pasos de las páginas 2 y 3"],
   ["Prueba", "«En agosto, con clientes que el modelo no vio, el 30 % de los contactos trajo el 56 % de los créditos.»"],
   ["Cierre", "«Cada mes se sube el corte y en un segundo está la nueva lista. Mañana puede estar en la app de los asesores.»"]], [.17, .83], cab=False)
S.append(PageBreak())

# ---------- 4
P("Cómo se hizo el modelo", h1)
T([["1. Descubrir", "Los clientes se repiten cada mes con otro código. Los reconocimos por la fecha de su primer crédito y así vimos su historia"],
   ["2. Limpiar", "Julio marca 28 % de créditos; lo normal es 18–19 %. Mezcla meses siguientes, así que sus casos dudosos pesan menos"],
   ["3. Medir bien", "Probamos en agosto con clientes que nunca aparecieron en el entrenamiento"],
   ["4. Combinar", "60 % de 8 modelos de árboles y 40 % de una red neuronal. Cada uno se equivoca distinto"],
   ["5. Ajustar", "Quien actualizó su ingreso este mes casi siempre toma un crédito (cerca de 9 de 10). Son 155 clientes y van primero"]], [.19, .81], cab=False)
T([["Versión", "Propio", "Kaggle público"], ["5 modelos", "0.7263", "0.7251"], ["+ mejor reconocimiento de clientes", "0.7286", "0.7270"], ["+ 3 modelos", "0.7294", "0.7272"], ["+ regla del ingreso", "0.7297", "0.7279"], ["+ red neuronal (final)", "0.7307", "0.7289"]], [.5, .25, .25])
P("Preguntas probables", h1)
T([["¿No están sobreajustados?", "No. Nuestra prueba propia dio 0.731 y el puntaje privado 0.734. Y lo que predecimos coincide con lo que pasó en cada grupo"],
   ["¿Reconocer clientes no viola su privacidad?", "No identificamos personas ni usamos datos externos: solo vemos que dos registros son del mismo cliente anónimo. Un banco ya tiene ese código"],
   ["¿El modelo discrimina?", "Lo medimos. En el top 30 % entra el 31 % de las mujeres y el 29 % de los hombres, con tasas reales casi iguales (19.2 % y 19.5 %). Los mayores de 60 entran menos (19 %) porque también toman menos créditos (15 %)"],
   ["¿Usan género y edad?", "El modelo del ranking sí recibe esas variables del reto. El cálculo en vivo de PREVIA no las usa, y pierde poco: 0.718 frente a 0.731"],
   ["¿Por qué dos modelos?", "El completo tarda más y arma la lista del mes. El ligero corre al instante en el navegador para cargar un mes nuevo y simular"],
   ["¿De dónde sale la ganancia?", "De supuestos nuestros y editables: cierre 10 %, margen S/ 300, llamada S/ 6. El banco pone los suyos. Los créditos sí vienen del modelo"],
   ["¿El crédito es con el banco?", "El reto predice un crédito en cualquier entidad. Por eso existe el supuesto de cierre: la parte que el banco logra ganar"],
   ["¿Las rutas y teléfonos son reales?", "No. La data no trae direcciones ni contactos: son simulados y está escrito en pantalla. El cálculo de la ruta sí es real"],
   ["¿WhatsApp y llamadas funcionan?", "Sí: abre WhatsApp, Gmail o el teléfono de la computadora (por ejemplo, Zadarma) con todo listo. Enviar lo decide el asesor"],
   ["¿Qué falta para usarlo en un banco?", "Conectar el corte mensual y la app del asesor, agregar usuarios y permisos, y medir con un grupo de control"],
   ["¿Usaron IA?", "Sí, como apoyo para programar y revisar; está permitido. Las decisiones y la validación son del equipo"]], [.29, .71], cab=False)

# ---------- 5
S.append(KeepTogether([Paragraph("Pendientes", h1)] + [Paragraph(x, bul, bulletText="☐") for x in (
    "Cada integrante: <b>constancia de matrícula</b> y DNI. Solo participan estudiantes de pregrado matriculados.",
    "Diapositivas cortas: problema, solución, demo, prueba y cierre. Una idea por lámina.",
    "Ensayar dos veces con reloj y decidir quién responde modelo, negocio y código.",
    "Kevin: laptop con PREVIA.html, cargador, adaptador HDMI y la demo pública de respaldo.")]
    + [Paragraph("Evitar", h2)] + [Paragraph(x, bul, bulletText="✕") for x in (
    "Mostrar o enviar la data, los códigos reales de clientes o PREVIA.html fuera del equipo: es motivo de descalificación.",
    "Decir que PREVIA «aprueba créditos». Solo ordena a quién contactar.",
    "Decir que el 56 % son ventas del banco. Son créditos que esos clientes toman en todo el sistema.",
    "Discutir con el jurado. Si no sabemos algo: «no lo medimos; lo haríamos así».")]))

def pie(c, d):
    c.saveState(); c.setFillColor(VE); c.rect(0, A4[1] - .28 * cm, A4[0], .28 * cm, stroke=0, fill=1); c.setFont("DV", 7.5); c.setFillColor(T2)
    c.drawString(1.8 * cm, 1 * cm, "Wiskiti · uso interno del equipo"); c.drawRightString(A4[0] - 1.8 * cm, 1 * cm, str(d.page)); c.restoreState()
o = AQUI / "Guia_Presentacion_Hillary.pdf"
SimpleDocTemplate(str(o), pagesize=A4, leftMargin=1.8 * cm, rightMargin=1.8 * cm, topMargin=1.5 * cm, bottomMargin=1.7 * cm, title="Guía para Hillary · PREVIA", author="Equipo Wiskiti").build(S, onFirstPage=pie, onLaterPages=pie)
print(o.name, o.stat().st_size // 1024, "KB")
