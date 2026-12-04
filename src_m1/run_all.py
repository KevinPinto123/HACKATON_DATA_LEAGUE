"""Pipeline reproducible completo: datos crudos -> CSV final.
Uso (desde la carpeta src_m1/):  python run_all.py [ens5|v2]
Usa los CSV de ../data-league-2026-reto-1-anticipa-quien-tomara-un-credito/; si no están, los extrae de ../data/reto1_datos.zip
"""
import subprocess, sys, time, json, zipfile
from pathlib import Path

PY = sys.executable
XT = json.dumps({"extra_trees": True, "num_leaves": 31, "min_child_samples": 500})
# (modelo, iteraciones, semillas, features, etiqueta, parámetros extra)
MODELOS = [
    ("lgb", 1400, 10, "feats3.parquet", "v3_lgb", None),
    ("lgb", 1450, 10, "feats3.parquet", "v3_lgbx", XT),
    ("xgb", 1230, 10, "feats3.parquet", "v3_xgb", None),
    ("cat", 880, 10, "feats3.parquet", "v3_cat", None),
    ("lgb", 1550, 10, "feats2.parquet", "v2_lgbx", XT),
]
SALIDA = "final_m1"
# Variante de cobertura: sin historia de etiquetas (solo features v2)
MODELOS_V2 = [
    ("lgb", 1300, 10, "feats2.parquet", "v2_lgb", None),
    ("xgb", 1230, 10, "feats2.parquet", "v2_xgb", None),
    ("cat", 950, 10, "feats2.parquet", "v2_cat", None),
    ("lgb", 1550, 10, "feats2.parquet", "v2_lgbx", XT),
]


def run(args):
    t = time.time(); print(">>", " ".join(args), flush=True)
    subprocess.run([PY] + args, check=True)
    print(f"   ok ({time.time() - t:.0f}s)", flush=True)


def asegurar_datos():
    """Si faltan los CSV, los extrae de data/reto1_datos.zip (incluido en el repo)."""
    raiz = Path(__file__).resolve().parents[1]
    dest = raiz / "data-league-2026-reto-1-anticipa-quien-tomara-un-credito"
    faltan = [f for f in ["entrenamiento.csv", "prueba.csv", "plantilla_envio.csv"] if not (dest / f).exists()]
    if faltan:
        zp = raiz / "data" / "reto1_datos.zip"
        print(f">> extrayendo {faltan} desde {zp}", flush=True)
        dest.mkdir(exist_ok=True)
        with zipfile.ZipFile(zp) as z:
            z.extractall(dest)


if __name__ == "__main__":
    asegurar_datos()
    variante = sys.argv[1] if len(sys.argv) > 1 else "ens5"   # ens5 (principal) | v2 (cobertura)
    if variante == "v2":
        MODELOS, SALIDA = MODELOS_V2, "final_m1_v2"
    run(["features.py"])    # enlace de clientes + features v1  -> work/feats.parquet
    run(["features2.py"])   # features v2                         -> work/feats2.parquet
    run(["features3.py"])   # historia de etiquetas limpias       -> work/feats3.parquet
    for kind, it, ns, feats, tag, extra in MODELOS:
        run(["final.py", kind, str(it), str(ns), feats, tag] + ([extra] if extra else []))
    run(["blend.py", SALIDA, "0"] + [m[4] for m in MODELOS])
    print("Listo: subs/%s.csv" % SALIDA)
