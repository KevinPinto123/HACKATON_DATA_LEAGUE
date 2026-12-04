"""Features v2: comportamiento en el sistema financiero + estadísticos históricos del cliente."""
import numpy as np, pandas as pd
from link import OUT

df = pd.read_parquet(OUT / "feats.parquet").sort_values(["CLIENT_ID", "M"]).reset_index(drop=True)
e = 1.0
df["NENT_FUERA"] = df.NROENT_TOT_RCC - 1
df["DEUDA_FUERA_INGRESO"] = df.SALDO_DEUDA_FUERA / (df.INGRESO + e)
df["DEUDA_FUERA_POR_ENT"] = df.SALDO_DEUDA_FUERA / (df.NENT_FUERA.clip(lower=0) + e)
df["TARJ_POR_ENT"] = df.MTOUSO_TARJETA_RCC / (df.NROENT_USO_TARJ_RCC + e)
df["CONSUMO_SHARE"] = df.SALDO_CONSUMO_PROM_RCC_ULT3M / (df.SALCAP_TOT_RCC + e)
df["CONVENIO_SHARE"] = df.SALDO_CONVENIO_PROM_RCC_ULT12M / (df.SALCAP_TOT_RCC + e)
df["CUOTA_EST"] = df.SALDO_VIGENTE / df.MESES_PENDIENTES_MAX.clip(lower=1)
df["CUOTA_INGRESO"] = df.CUOTA_EST / (df.INGRESO + e)
df["MONTO_INGRESO"] = df.MONTO_DESEMBOLSADO_ENT / (df.INGRESO + e)
df["INC_INGRESO"] = df.PROM_INC_RCC_ULT60M / (df.INGRESO + e)
df["CONS_ENT_RATIO"] = df.NROENT_DIR_CONSUMO_RCC_3M / (df.NROENT_TOT_RCC + e)
df["TARJ_ENT_RATIO"] = df.NROENT_USO_TARJ_RCC / (df.NROENT_TOT_RCC + e)
df["RATIOSALDO_DESV"] = df.RATIOSALDO_RCC_3M - 100
df["EDAD_ANTSF"] = df.EDAD - df.ANTIGUEDAD_SF / 12
df["SALDO_REST_PCT"] = 100 - df.AVANCE_MONTO_MAX
g = df.groupby("CLIENT_ID")
for v in ["NROENT_TOT_RCC", "MTOUSO_TARJETA_RCC", "SALCAP_TOT_RCC", "NROENT_DIR_CONSUMO_RCC_3M", "SOW_ENT"]:
    df[f"HMAX_{v}"] = g[v].cummax()
    df[f"HMIN_{v}"] = g[v].cummin()
    df[f"HDEV_{v}"] = df[v] - g[v].transform(lambda s: s.expanding().mean())
df.to_parquet(OUT / "feats2.parquet")
print(df.shape)
