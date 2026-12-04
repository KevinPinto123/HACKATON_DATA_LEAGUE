"""Regla del cambio de INGRESO: sube al tope a los clientes cuyo ingreso declarado cambio frente al mes anterior.

Cuando el banco evalua un credito nuevo, actualiza el ingreso declarado; el mes siguiente casi siempre hay
desembolso. Entre los registros enlazados con el mes anterior (segundo pase de link_m1.py), los que tienen
D1_INGRESO distinto de 0 desembolsaron el 94 % (jun), 94 % (jul) y 89 % (ago) de las veces, frente a ~21 %.
Son ~150 por mes (155 en la prueba). LightGBM no los separa porque pide >= 1000 filas por hoja.

Validacion honesta (regla aprendida en may-jul, aplicada a la OOF de agosto, folds de cliente):
  +0.00181 y +0.00192 de AUC (dos semillas), sube en los 3 folds, IC95 bootstrap [+0.0014, +0.0025].

Uso (desde src_m1v4/, despues de run_all.py v4):
    python regla_ingreso.py final_m1v4      ->  subs/final_m1v4_regla.csv
Solo cambia esas filas: P_nueva = 0.90 + 0.09 * P (quedan arriba y conservan su orden entre ellas)."""
import sys
import pandas as pd
from pathlib import Path
from link import OUT

nombre = sys.argv[1] if len(sys.argv) > 1 else "final_m1v4"
SUBS = Path(__file__).resolve().parents[1] / "subs"
sub = pd.read_csv(SUBS / f"{nombre}.csv")
f = pd.read_parquet(OUT / "feats.parquet", columns=["ID_REGISTRO", "M", "D1_INGRESO"])
te = f[f.M == 4]
cambio = set(te.loc[te.D1_INGRESO.notna() & (te.D1_INGRESO != 0), "ID_REGISTRO"])
r = sub.ID_REGISTRO.isin(cambio)
sub.loc[r, "PROBABILIDAD"] = 0.90 + 0.09 * sub.loc[r, "PROBABILIDAD"]
sub["PROBABILIDAD"] = sub.PROBABILIDAD.round(6).clip(0, 1)
assert len(sub) == 68248 and sub.PROBABILIDAD.notna().all()
sub.to_csv(SUBS / f"{nombre}_regla.csv", index=False, float_format="%.6f")
print(f"{int(r.sum())} filas con cambio de INGRESO subidas al tope -> subs/{nombre}_regla.csv")
