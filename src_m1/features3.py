"""Features v3 = v2 + historia de etiquetas limpias (excluye julio, que está entrelazado con agosto)."""
import numpy as np, pandas as pd
from link import OUT
df = pd.read_parquet(OUT / "feats2.parquet")
lab = df.pivot_table(index="CLIENT_ID", columns="M", values="TARGET")
CLEAN = [0, 1, 3]
L = {m: df.CLIENT_ID.map(lab[m]) if m in lab else pd.Series(np.nan, index=df.index) for m in CLEAN}
s = pd.Series(0.0, index=df.index); n = pd.Series(0.0, index=df.index)
last = pd.Series(np.nan, index=df.index); gap = pd.Series(np.nan, index=df.index)
for m in CLEAN:
    ok = (df.M > m) & L[m].notna()
    s[ok] += L[m][ok]; n[ok] += 1
    last[ok] = L[m][ok]; gap[ok] = (df.M - m)[ok]
df["LC_N"] = n
df["LC_SUM"] = s.where(n > 0)
df["LC_MEAN"] = (s / n).where(n > 0)
df["LC_LAST"] = last
df["LC_LAST_GAP"] = gap
df["LC_LAST1"] = last.where(gap == 1)
df.to_parquet(OUT / "feats3.parquet")
for m in range(5):
    x = df[df.M == m]; print(m, "cobertura LC_LAST %.3f" % x.LC_LAST.notna().mean(), "gap1 %.3f" % x.LC_LAST1.notna().mean())
