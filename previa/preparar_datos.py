"""Arma los datos de PREVIA. Uso:  python previa/preparar_datos.py
  datos/metricas.js        resultados agregados de agosto (validacion honesta del modelo final sub12)
  datos/modelo.js          modelo ligero para el navegador
  datos/clientes_real.js   corte de septiembre con el puntaje de sub12. NO se publica ni se sube a internet
  datos/clientes_demo.js   8,000 clientes SINTETICOS (copula gaussiana); ninguno corresponde a una persona de la data"""
import base64, json, os, sys
from pathlib import Path
RAIZ = Path(__file__).resolve().parents[1]; D = RAIZ / "previa" / "datos"
import numpy as np, pandas as pd, lightgbm as lgb
from scipy.stats import norm
from sklearn.metrics import roc_auc_score
W = RAIZ / "work_m1v4"
lg = lambda p: np.log(np.clip(p, 1e-5, 1 - 1e-5) / (1 - np.clip(p, 1e-5, 1 - 1e-5)))
sig = lambda z: 1 / (1 + np.exp(-z))
js = lambda nom, var, o: (D / nom).write_text(f"window.{var}=" + (o if isinstance(o, str) else json.dumps(o, separators=(",", ":"))) + ";\n", encoding="utf-8")

mod = json.load(open(D / "modelo.json")); cols = mod["cols"]; js("modelo.js", "MODELO", json.dumps(mod, separators=(",", ":")))
f = pd.read_parquet(W / "feats4.parquet", columns=["ID_REGISTRO", "M", "D1_INGRESO"] + cols)

# --- 1. agosto: predicciones fuera de muestra del modelo final (8 arboles + red 0.4 + regla)
o = pd.read_csv(W / "oof_agosto_ensamble8.csv"); r = np.load(W / "nns_cv.npz")
red = pd.Series((lg(r["chica_0"]) + lg(r["ancha_0"])) / 2, index=r["ids"])
p = sig(0.6 * lg(o.PRED_ENSAMBLE8.values) + 0.4 * o.ID_REGISTRO.map(red).values)
x = o.ID_REGISTRO.map(f[f.M == 3].set_index("ID_REGISTRO").D1_INGRESO)
p = np.where((x.notna() & (x != 0)).values, 0.90 + 0.09 * p, p); y = o.TARGET.values.astype(int)
i = np.argsort(-p, kind="stable"); ys, ps = y[i], p[i]; n = len(y)
corte = [round(q * n / 200) for q in range(201)]; ac = np.r_[0, ys.cumsum()]
M = dict(n=n, total=int(y.sum()), tasa=round(y.mean(), 4), auc=round(roc_auc_score(y, p), 4), acum=[int(ac[k]) for k in corte],
         deciles=[[round(a.mean(), 4), round(b.mean(), 4)] for a, b in zip(np.array_split(ps, 10), np.array_split(ys, 10))],
         segmentos=[[q, round(ac[int(q * n)] / int(q * n), 4), round(ac[int(q * n)] / y.sum(), 4)] for q in (.05, .1, .2, .3, .4, .5)],
         versiones=[["Base", .7222], ["Ensamble", .7263], ["Enlace", .7286], ["Regla", .7297], ["Red", round(roc_auc_score(y, p), 4)]],
         privado=0.7337, puesto=4)
js("metricas.js", "METRICAS", M); print({k: M[k] for k in ("n", "total", "tasa", "auc", "segmentos")})

# --- 2. clientes
def guardar(nom, ids, p, X, cambio, tipo):
    i = np.argsort(-p, kind="stable"); b = lambda a, t: base64.b64encode(np.ascontiguousarray(a[i]).astype(t).tobytes()).decode()
    js(nom, "CLIENTES", dict(tipo=tipo, n=len(p), pref=ids[0], ids=b(ids[1], "<u4"), p=b(p, "<f4"), x=b(X, "<f4"), cambio=b(cambio, "u1")))
    print(nom, len(p), "media", p.mean().round(4), "top10", np.sort(p)[::-1][:len(p) // 10].mean().round(3), (D / nom).stat().st_size // 1024, "KB")

te = f[f.M == 4].reset_index(drop=True)
s = pd.read_csv(RAIZ / "subs" / "final_nn_p40.csv").set_index("ID_REGISTRO").PROBABILIDAD
pr = te.ID_REGISTRO.map(s).values; assert not np.isnan(pr).any()
num = te.ID_REGISTRO.str.extract(r"^([A-Z]+)(\d+)$"); assert num[0].nunique() == 1 and num.notna().all().all()
guardar("clientes_real.js", (num[0][0], num[1].astype("int64").values), pr, te[cols].values, (te.D1_INGRESO.notna() & (te.D1_INGRESO != 0)).values, "real")

# sinteticos: se aprende la forma de cada variable (101 percentiles redondeados) y su correlacion; luego se sortea
g = np.random.default_rng(2026); N = 8000; T = te[cols].fillna(te[cols].median())
Z = norm.ppf((T.rank(method="average") - .5) / len(T)); C = np.corrcoef(Z.T)
U = norm.cdf(g.multivariate_normal(np.zeros(len(cols)), C, N, method="eigh")); S = np.empty_like(U)
for j, c in enumerate(cols):
    v = T[c].values; ent = (v == np.round(v)).mean() > .99
    q = np.quantile(v, np.linspace(.005, .995, 101)); S[:, j] = np.interp(U[:, j], np.linspace(0, 1, 101), q)
    S[:, j] = np.round(S[:, j], 0 if ent or np.abs(q).max() > 500 else 2)
    if ent: S[:, j] = q.round()[np.clip((U[:, j] * 101).astype(int), 0, 100)]
# coherencia entre variables de un mismo cliente sintetico
K = {c: j for j, c in enumerate(cols)}; una = S[:, K["NROENT_TOT_RCC"]] <= 1
S[una, K["SOW_ENT"]] = 100; S[:, K["SALDO_VIGENTE"]] = np.round(S[:, K["SALCAP_TOT_RCC"]] * S[:, K["SOW_ENT"]] / 100)
for c in ("NROENT_USO_TARJ_RCC", "NROENT_DIR_CONSUMO_RCC_3M"): S[:, K[c]] = np.minimum(S[:, K[c]], S[:, K["NROENT_TOT_RCC"]])
S[S[:, K["NROENT_USO_TARJ_RCC"]] == 0, K["MTOUSO_TARJETA_RCC"]] = 0
L = lgb.Booster(model_file=str(D / "ligero.txt")); ps = L.predict(S)
real = set(map(tuple, T.round(2).values)); assert not any(tuple(z) in real for z in S.round(2)), "un sintetico coincide con uno real"
cam = np.zeros(N, bool); cam[g.choice(N, 18, replace=False)] = True; ps = np.where(cam, .9 + .09 * ps, ps)
guardar("clientes_demo.js", ("CL", 10000 + g.permutation(N)), ps, S, cam, "demo")
# mes nuevo de ejemplo (tambien sintetico) para mostrar "Actualizar mes" en la demo
e = pd.DataFrame(S[g.permutation(N)[:5000]], columns=cols); e.insert(0, "ID_REGISTRO", [f"CL{k}" for k in 30000 + g.permutation(5000)]); e.insert(1, "FECHA", "2025-10-31")
for c in ("INGRESO", "SALCAP_TOT_RCC", "PROM_INC_RCC_ULT60M", "MTOUSO_TARJETA_RCC"): e[c] = (e[c] * g.uniform(.85, 1.15, len(e))).round()
e.to_csv(RAIZ / "previa" / "ejemplo_mes_nuevo.csv", index=False)
# casos de prueba para comparar el motor de JavaScript con LightGBM
q = te[cols].sample(400, random_state=1); json.dump({"x": q.astype(object).where(q.notna(), None).values.tolist(), "p": L.predict(q).tolist()}, open(D / "prueba_motor.json", "w"))
