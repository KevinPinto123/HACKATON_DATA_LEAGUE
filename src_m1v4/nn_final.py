"""Red neuronal (ensamble de redes pequenas con codificacion por tramos de cuantiles) sobre M1+v4.
Se mezcla en logit con el ensamble de arboles (final_m1v4cc, peso 0.7 / red 0.3) y se aplica la regla de INGRESO.

CV agosto (mismos folds por cliente): ensamble + regla 0.72965 -> con la red 0.73063, sube en los 3 folds.
Uso (desde src_m1v4/, despues de run_all.py v4, final_catd4.py y final_cats.py):
    pip install torch
    python nn_final.py            ->  subs/final_nn.csv      (peso de la red 0.3, sub11)
    python nn_final.py 0.4        ->  subs/final_nn_p40.csv  (peso de la red 0.4, sub12)
Usa CPU. Puede haber diferencias minimas de decimales entre maquinas."""
import os, gc, sys, time
os.environ["FEATS"] = "feats4.parquet"
from pathlib import Path
import numpy as np, pandas as pd, torch, torch.nn as nn
import models
from models import TLAG, CAT
from hcv import feat_cols
from julio import julio_suave
from link import OUT

SUBS = Path(__file__).resolve().parents[1] / "subs"
lg = lambda p: np.log(np.clip(p, 1e-5, 1 - 1e-5) / (1 - np.clip(p, 1e-5, 1 - 1e-5)))
NB, EPOCAS, LR, WD, DROP, PESO_RED, SEMILLAS = 8, 16, 1.5e-3, 0.2, 0.35, 0.3, 3
if len(sys.argv) > 1:
    PESO_RED = float(sys.argv[1])
SALIDA = "final_nn" if PESO_RED == 0.3 else f"final_nn_p{round(PESO_RED * 100)}"
CONFIGS = {"chica": dict(k=8, h=96), "ancha": dict(k=16, h=160)}

df = julio_suave(models.df, 4).reset_index(drop=True)
cols = [c for c in feat_cols(df) if c not in TLAG]
cat = [c for c in cols if c in CAT]
num = [c for c in cols if c not in cat]
tr = (df.M < 4).values
te = (df.M == 4).values


def preparar(d, ajuste):
    """Cada variable numerica se codifica por tramos de cuantiles (calculados solo en entrenamiento)."""
    X = d[num].astype("float32").replace([np.inf, -np.inf], np.nan).values
    out = []
    for j in range(X.shape[1]):
        x = X[:, j]
        ok = ~np.isnan(x)
        e = np.unique(np.nanquantile(x[ajuste], np.linspace(0, 1, NB + 1)))
        if len(e) < 2:
            continue
        for lo, hi in zip(e[:-1], e[1:]):
            out.append(np.where(ok, np.clip((x - lo) / (hi - lo), 0, 1), 0).astype("float32"))
        if (~ok).mean() > 0.01:
            out.append((~ok).astype("float32"))
    out += list(pd.get_dummies(d[cat].astype(str)).values.astype("float32").T)
    Z = np.empty((len(d), len(out)), dtype="float16")
    for j in range(len(out)):
        Z[:, j] = out[j] - out[j][ajuste].mean()
        out[j] = None
    return Z


class Red(nn.Module):
    """k redes en paralelo que comparten pesos y se diferencian por un factor de entrada y la salida."""

    def __init__(self, n, k, h):
        super().__init__()
        self.inp = nn.Linear(n, h)
        self.r = nn.Parameter(torch.randn(k, h) * 0.2 + 1)
        self.body = nn.Sequential(nn.SiLU(), nn.Dropout(DROP), nn.Linear(h, h), nn.SiLU(), nn.Dropout(DROP),
                                  nn.Linear(h, h // 2), nn.SiLU())
        self.w = nn.Parameter(torch.randn(k, h // 2) / (h // 2) ** 0.5)
        self.b = nn.Parameter(torch.full((k,), -1.5))

    def forward(self, x):
        h = self.inp(x)[:, None, :] * self.r
        return (self.body(h) * self.w).sum(-1) + self.b


def entrenar(Xtr, y, w, Xte, k, h, semilla):
    torch.manual_seed(semilla)
    g = np.random.default_rng(semilla)
    m = Red(Xtr.shape[1], k, h)
    opt = torch.optim.AdamW(m.parameters(), lr=LR, weight_decay=WD)
    bs = 1024
    pasos = len(Xtr) // bs
    sch = torch.optim.lr_scheduler.OneCycleLR(opt, LR, total_steps=pasos * EPOCAS, pct_start=0.15)
    Xt, yt, wt = torch.from_numpy(Xtr), torch.from_numpy(y), torch.from_numpy(w)
    for _ in range(EPOCAS):
        m.train()
        perm = g.permutation(len(Xtr))
        for i in range(pasos):
            j = torch.from_numpy(perm[i * bs:(i + 1) * bs])
            out = m(Xt[j].float())
            loss = (nn.functional.binary_cross_entropy_with_logits(
                out, yt[j][:, None].expand_as(out), reduction="none").mean(1) * wt[j]).mean()
            opt.zero_grad()
            loss.backward()
            opt.step()
            sch.step()
    m.eval()
    with torch.no_grad():
        return torch.sigmoid(torch.cat([m(b.float()) for b in torch.from_numpy(Xte).split(4096)])).mean(1).numpy()


X = preparar(df, tr)
Xtr, Xte = X[tr], X[te]
del X
gc.collect()
y = df.TARGET.values[tr].astype("float32")
w = df.W.values[tr].astype("float32")
w = w / w.mean()
ids_test = df.ID_REGISTRO.values[te]
z_red = np.zeros(len(ids_test))
for nombre, cfg in CONFIGS.items():
    pred = np.zeros(len(ids_test))
    for s in range(SEMILLAS):
        t0 = time.time()
        pred += entrenar(Xtr, y, w, Xte, semilla=s, **cfg) / SEMILLAS
        print(f"red {nombre} semilla {s} ok ({(time.time() - t0) / 60:.1f} min)", flush=True)
    pd.DataFrame({"ID_REGISTRO": ids_test, "P": pred}).to_parquet(OUT / f"test_nn_{nombre}.parquet")
    z_red += lg(pred) / len(CONFIGS)

sub = pd.read_csv(SUBS / "final_m1v4cc.csv")
q = sub.ID_REGISTRO.map(pd.Series(z_red, index=ids_test))
assert q.notna().all()
p = 1 / (1 + np.exp(-((1 - PESO_RED) * lg(sub.PROBABILIDAD.values) + PESO_RED * q.values)))
f = pd.read_parquet(OUT / "feats.parquet", columns=["ID_REGISTRO", "D1_INGRESO"])
cambio = set(f.loc[f.D1_INGRESO.notna() & (f.D1_INGRESO != 0), "ID_REGISTRO"])
p = np.where(sub.ID_REGISTRO.isin(cambio), 0.90 + 0.09 * p, p)
sub["PROBABILIDAD"] = np.round(p, 6).clip(0, 1)
assert len(sub) == 68248 and sub.PROBABILIDAD.notna().all()
sub.to_csv(SUBS / f"{SALIDA}.csv", index=False, float_format="%.6f")
print(f"guardado subs/{SALIDA}.csv")
