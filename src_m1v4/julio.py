"""Variante v4: julio con etiqueta suave + ponderación por recencia.

1. Etiqueta suave de julio. Hoy los positivos ambiguos de julio (julio=1 y agosto=1) tienen peso 0.
   Un modelo auxiliar ("nowcast") estima si ese cliente desembolsó en agosto mirando cómo cambió
   entre el corte de julio y el de agosto (variables D1_*). Se entrena SOLO con etiquetas limpias
   de mayo y junio, así que no usa agosto (la validación). Cada ambiguo se duplica:
   copia positiva con peso p y copia negativa con peso 1 - p.
2. Recencia: el mes anterior al objetivo pesa 1.0 y cada mes más antiguo 0.15 menos
   (CV, objetivo agosto: may 0.70 / jun 0.85 / jul 1.0; final, objetivo septiembre:
   may 0.55 / jun 0.70 / jul 0.85 / ago 1.0).

CV proxy (HistGradientBoosting, mismos folds por cliente, valida agosto), sola:
  semilla 0: 0.72414 -> 0.72499 (+0.00085); semilla 1: 0.72439 -> 0.72499 (+0.00060)
Junto con features4.py (variante v4): +0.00087 y +0.00088, sube en los 3 folds con ambas semillas.
"""
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier

PASO_RECENCIA = 0.15
NIVELES_NOWCAST = ["PRESENT_PREV", "NUEVO_CRED_ENT", "PCT_D1_SALCAP", "SALCAP_TOT_RCC", "NROENT_TOT_RCC",
                   "NRO_DESEMBOLSOS_ENT_ULT60M", "MESES_VIG_CREORI_MIN", "SALDO_VIGENTE"]


def nowcast_agosto(df):
    """Probabilidad de que cada cliente presente en agosto haya desembolsado durante agosto."""
    # max: si un cliente quedo con dos registros en el mismo mes, la media daria 0.5 (no es una etiqueta)
    lab = df.pivot_table(index="CLIENT_ID", columns="M", values="TARGET", aggfunc="max")
    y_prev = pd.Series(np.nan, index=df.index)
    for m in (1, 2):                       # filas de jun y jul con la etiqueta (limpia) de may y jun
        s = df.M == m
        y_prev[s] = df.loc[s, "CLIENT_ID"].map(lab[m - 1])
    cols = [c for c in df.columns if c.startswith("D1_")] + [c for c in NIVELES_NOWCAST if c in df]
    tr = df[df.M.isin([1, 2]) & (df.PRESENT_PREV == 1) & y_prev.notna()]
    m = HistGradientBoostingClassifier(learning_rate=0.05, max_iter=600, max_leaf_nodes=31,
                                       min_samples_leaf=200, random_state=0)
    m.fit(tr[cols], y_prev[tr.index])
    ago = df[(df.M == 3) & (df.PRESENT_PREV == 1)]
    p = pd.Series(m.predict_proba(ago[cols])[:, 1], index=ago.CLIENT_ID.values)
    return p[~p.index.duplicated()]


def julio_suave(df, mes_obj):
    """Devuelve df con las copias suaves de julio y la recencia aplicada en W.
    mes_obj: mes que se predice con este entrenamiento (3 = CV en agosto, 4 = final)."""
    lab = df.pivot_table(index="CLIENT_ID", columns="M", values="TARGET")
    l_aug = df.CLIENT_ID.map(lab[3])
    amb = (df.M == 2) & (df.TARGET == 1) & (l_aug == 1)
    p = df.loc[amb, "CLIENT_ID"].map(nowcast_agosto(df)).dropna()
    pos = df.loc[p.index].copy()
    neg = pos.copy()
    pos["W"] = p.values
    neg["W"] = 1 - p.values
    neg["TARGET"] = 0
    if "Y" in neg:
        pos["Y"] = 1
        neg["Y"] = 0
    out = pd.concat([df, pos, neg], ignore_index=True)
    rec = (1 - PASO_RECENCIA * (mes_obj - 1 - out.M)).clip(0.4, 1.0)
    out["W"] = out.W * rec
    print(f"julio suave: {len(p)} ambiguos recuperados (p media {p.mean():.3f}); "
          f"recencia por mes {dict(zip(range(mes_obj), rec.groupby(out.M).first().round(2).tolist()))}", flush=True)
    return out
