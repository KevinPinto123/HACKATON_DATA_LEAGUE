"""Arma PREVIA en un solo HTML, sin librerias ni internet.  Uso:  python previa/construir.py
  previa/demo/index.html      clientes ficticios: es la version que se despliega
  previa/local/PREVIA.html    cartera real del reto: solo en la laptop, no se publica ni se comparte"""
import re, os, json, hashlib, secrets, urllib.parse
from pathlib import Path

A = Path(__file__).resolve().parent
lee = lambda p: (A / p).read_text(encoding="utf-8")
logo = (A / "PREVIA-logo.svg").read_text(encoding="utf-8").strip()
trazos = "".join(re.findall(r"<path[^>]*/>", logo)[:3])                  # los 3 primeros trazos son el icono
icono = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 10 102 82">{trazos}</svg>'
def acceso():
    """Acceso de demostración. Usuario y clave salen de PREVIA_USUARIO y PREVIA_CLAVE (variables de entorno): nunca del repo.
    Solo se guarda un hash PBKDF2 en el HTML. Sin variables, la app se arma sin ingreso.
    La demo pública (clientes ficticios) además muestra esa cuenta con un botón para entrar con un clic;
    el HTML con la cartera real nunca la lleva."""
    u, c = os.environ.get("PREVIA_USUARIO", ""), os.environ.get("PREVIA_CLAVE", "")
    if not (u and c): print("AVISO: sin PREVIA_USUARIO/PREVIA_CLAVE, la app queda SIN ingreso"); return None
    sal, it = secrets.token_hex(8), 200_000
    h = hashlib.pbkdf2_hmac("sha256", c.encode(), f"{sal}:{u.strip().lower()}".encode(), it, 32).hex()
    return {"s": sal, "i": it, "h": h}, [u.strip(), c]
ACC = acceso()
def cfg(demo): return "null" if not ACC else json.dumps(dict(ACC[0], d=ACC[1]) if demo else ACC[0], ensure_ascii=False)
for datos, sal in (("clientes_demo.js", "demo/index.html"), ("clientes_real.js", "local/PREVIA.html")):
    if not (A / "datos" / datos).exists():
        print("falta", datos); continue
    js = [lee("app/acceso.js"), lee("datos/metricas.js"), lee("datos/modelo.js"), lee("datos/" + datos), lee("app/motor.js"), lee("app/graficos.js"), lee("app/app.js")]
    h = lee("app/index.html")
    for k, v in {"{{ACCESO}}": cfg(datos == "clientes_demo.js"), "{{CSS}}": lee("app/estilos.css"), "{{LOGO}}": logo, "{{ICONO_URI}}": urllib.parse.quote(icono), "{{ICONO}}": icono,
                 "{{SCRIPTS}}": "\n".join(f"<script>{s}</script>" for s in js)}.items():
        h = h.replace(k, v)
    o = A / sal; o.parent.mkdir(exist_ok=True); o.write_text(h, encoding="utf-8"); print(sal, o.stat().st_size // 1024, "KB")
