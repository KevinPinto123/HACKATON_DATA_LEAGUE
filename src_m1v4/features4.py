"""Features v4 = v3 + historia extra del cliente en el sistema financiero.
Por cliente y solo con meses pasados y el actual: pendiente desde su primer mes, cuántas veces subió
y nivel actual frente a su máximo, para 12 variables RCC/entidad (36 columnas HX_*)."""
import numpy as np, pandas as pd
from link import OUT

V = ["SALCAP_TOT_RCC", "NROENT_TOT_RCC", "MTOUSO_TARJETA_RCC", "SALDO_CONSUMO_PROM_RCC_ULT3M", "NROENT_DIR_CONSUMO_RCC_3M",
     "SALDO_VIGENTE", "SOW_ENT", "NROENT_USO_TARJ_RCC", "RATIOSALDO_RCC_3M", "PROM_INC_RCC_ULT60M", "PEOR_ATRASO_RCC",
     "SALDO_CMAC_ENTRE_SALDOTOT"]

df = pd.read_parquet(OUT / "feats3.parquet")
d = df.sort_values(["CLIENT_ID", "M"])
g = d.groupby("CLIENT_ID")
new = {}
for v in V:
    first = g[v].transform("first")
    n = g.cumcount()
    new[f"HX_PEND_{v}"] = (d[v] - first) / n.replace(0, np.nan)
    new[f"HX_NSUBE_{v}"] = (g[v].diff() > 0).astype(float).groupby(d.CLIENT_ID).cumsum().where(n > 0)
    new[f"HX_REL_{v}"] = d[v] / (g[v].cummax() + 1)
nd = pd.DataFrame(new, index=d.index).reindex(df.index)
df = pd.concat([df, nd], axis=1)
df.to_parquet(OUT / "feats4.parquet")
print(df.shape, "nuevas:", nd.shape[1])
