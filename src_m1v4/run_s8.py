"""sub09 con 8 semillas por modelo en vez de 3 (M2): misma receta, menos varianza.
Uso (desde src_m1v4/):  python run_s8.py   ->  subs/final_m1v4cc_s8_regla.csv
Pasos: features (enlace M1 + v4) -> 5 modelos de run_all v4 -> CatBoost prof. 4, 5 y 6 -> ensamble de 8 -> regla.
Las semillas 0, 1 y 2 son las mismas de sub09; se agregan la 3 a la 7."""
import os, re, subprocess, sys, time
from pathlib import Path
import run_all

NS = int(sys.argv[1]) if len(sys.argv) > 1 else 8
os.environ["JUL_SUAVE"] = "1"
AQUI = Path(__file__).resolve().parent


def run(args):
    t = time.time(); print(">>", " ".join(args), flush=True)
    subprocess.run([sys.executable] + args, check=True, cwd=AQUI)
    print(f"   ok ({time.time() - t:.0f}s)", flush=True)


def con_semillas(script, salida_vieja, salida_nueva):
    """Copia final_catd4.py / final_cats.py cambiando 3 semillas por NS y el nombre del CSV."""
    s = (AQUI / script).read_text(encoding="utf-8")
    s = s.replace("range(3)", f"range({NS})").replace("/ 3", f"/ {NS}")
    s = re.sub(rf'"{salida_vieja}"', f'"{salida_nueva}"', s)
    tmp = AQUI / f"_tmp_{script}"
    tmp.write_text(s, encoding="utf-8")
    return tmp.name


if __name__ == "__main__":
    run_all.asegurar_datos()
    for f in ["features.py", "features2.py", "features3.py", "features4.py"]:
        run([f])
    for kind, it, ns, feats, tag, extra in run_all.MODELOS_V4:
        run(["final.py", kind, str(it), str(NS), feats, tag] + ([extra] if extra else []))
    run([con_semillas("final_catd4.py", "final_m1v4c", f"final_m1v4c_s{NS}")])
    run([con_semillas("final_cats.py", "final_m1v4cc", f"final_m1v4cc_s{NS}")])
    run(["regla_ingreso.py", f"final_m1v4cc_s{NS}"])
    for f in AQUI.glob("_tmp_*.py"):
        f.unlink()
    print(f"Listo: subs/final_m1v4cc_s{NS}_regla.csv")
