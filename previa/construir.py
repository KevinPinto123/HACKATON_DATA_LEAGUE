"""Arma PREVIA en un solo HTML, sin librerias ni internet.  Uso:  python previa/construir.py
  previa/demo/index.html      clientes ficticios: es la version que se despliega
  previa/local/PREVIA.html    cartera real del reto: solo en la laptop, no se publica ni se comparte"""
import re, urllib.parse
from pathlib import Path

A = Path(__file__).resolve().parent
lee = lambda p: (A / p).read_text(encoding="utf-8")
logo = (A / "PREVIA-logo.svg").read_text(encoding="utf-8").strip()
trazos = "".join(re.findall(r"<path[^>]*/>", logo)[:3])                  # los 3 primeros trazos son el icono
icono = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 10 102 82">{trazos}</svg>'
for datos, sal in (("clientes_demo.js", "demo/index.html"), ("clientes_real.js", "local/PREVIA.html")):
    if not (A / "datos" / datos).exists():
        print("falta", datos); continue
    js = [lee("datos/metricas.js"), lee("datos/modelo.js"), lee("datos/" + datos), lee("app/motor.js"), lee("app/graficos.js"), lee("app/app.js")]
    h = lee("app/index.html")
    for k, v in {"{{CSS}}": lee("app/estilos.css"), "{{LOGO}}": logo, "{{ICONO_URI}}": urllib.parse.quote(icono), "{{ICONO}}": icono,
                 "{{SCRIPTS}}": "\n".join(f"<script>{s}</script>" for s in js)}.items():
        h = h.replace(k, v)
    o = A / sal; o.parent.mkdir(exist_ok=True); o.write_text(h, encoding="utf-8"); print(sal, o.stat().st_size // 1024, "KB")
