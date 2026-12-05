"""Modelo ligero de PREVIA: LightGBM pequeno que corre en el navegador (sin servidor).
Usa solo variables crudas de UN corte mensual y deja fuera genero, edad, estado civil, vivienda y educacion.
CV honesta: valida agosto, 3 folds por cliente, entrena con may + jun + julio limpio (igual que el modelo principal).
Uso (despues de src_m1v4/run_all.py v4):  python previa/entrenar_ligero.py   ->  previa/datos/modelo.json"""
import os, sys, json
from pathlib import Path
RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src_m1v4")); os.environ["FEATS"] = "feats4.parquet"
import numpy as np, pandas as pd, lightgbm as lgb
from sklearn.metrics import roc_auc_score
import models
from julio import julio_suave

SAL = RAIZ / "previa" / "datos"; SAL.mkdir(exist_ok=True)
CRUDAS = ["MESES_PENDIENTES_MAX", "AVANCE_MONTO_MAX", "NRO_CUO_PAG_MIN", "MESES_VIG_CREORI_MIN", "AVANCE_CUO_TOT",
          "ANTIGUEDAD_PRIMER_DESEM_ENT", "NRO_MESES_ACTIVO_ENT_ULT60M", "ANTIGUEDAD_SF", "MONTO_DESEMBOLSADO_ENT", "TASA_MIN_ENT",
          "PLAZO_PROM_MESES_ENT", "TASA_MAX_ENT", "SALDO_STDDEV_ENT_ULT6M", "SALDO_COEF_VAR_ENT_ULT6M", "SALDO_COEF_VAR_ENT_ULT12M",
          "TICKET_PROMEDIO_DESEM_ENT_ULTTOTAL", "NRO_DESEMBOLSOS_ENT_ULT60M", "NRO_PRODUCTOS_ENT_ULTTOTAL", "NRO_CREDITOS_ACTUAL_ENT",
          "PLAZO_MESES_MIN_ORI", "SALDO_VIGENTE", "TASA_MAXIMA_ACTUAL_ENT", "NROENT_USO_TARJ_RCC", "NROENT_TOT_RCC", "SOW_ENT",
          "SALCAP_TOT_RCC", "NROENT_DIR_CONSUMO_RCC_3M", "MTOUSO_TARJETA_RCC", "RATIOSALDO_RCC_3M", "PEOR_ATRASO_RCC",
          "SALDO_CMAC_ENTRE_SALDOTOT", "PROM_INC_RCC_ULT60M", "INGRESO", "SALDO_CONVENIO_PROM_RCC_ULT12M", "SALDO_CONSUMO_PROM_RCC_ULT3M"]
P = dict(objective="binary", learning_rate=0.06, num_leaves=12, min_child_samples=600, feature_fraction=0.6,
         bagging_fraction=0.8, bagging_freq=1, lambda_l2=30, verbose=-1, seed=0, n_jobs=16)


def cv(cols, rondas=None):
    d = julio_suave(models.df, 3); va = d.M == 3
    o = pd.Series(np.nan, index=d.index); imp = np.zeros(len(cols)); its = []
    for k in range(3):
        a, b = d[(d.M < 3) & (d.FOLD != k)], d[va & (d.FOLD == k)]
        # rondas fijas: no se elige el corte mirando la validacion
        m = lgb.train(P, lgb.Dataset(a[cols], a.Y, weight=a.W), rondas)
        o[b.index] = m.predict(b[cols]); imp += m.feature_importance("gain")
    f = [roc_auc_score(d.Y[va & (d.FOLD == k)], o[va & (d.FOLD == k)]) for k in range(3)]
    return roc_auc_score(d.Y[va], o[va]), np.round(f, 4), pd.Series(imp, cols).sort_values(ascending=False)


def exportar(m, cols, auc, ruta):
    """Arboles en arreglos planos: hijo >= 0 es nodo interno, hijo < 0 es la hoja -(h+1)."""
    arb = []
    for t in m.dump_model()["tree_info"]:
        n = {k: [] for k in ("f", "t", "l", "r", "d", "v", "h")}
        def rec(x):
            if "leaf_value" in x and "split_feature" not in x:
                n["h"].append(x["leaf_value"]); return -len(n["h"])
            i = len(n["f"]); assert x["decision_type"] == "<="
            n["f"].append(x["split_feature"]); n["t"].append(x["threshold"]); n["v"].append(x["internal_value"])
            # d: 0 = faltante a la derecha, 1 = a la izquierda, 2 = faltante se lee como cero
            n["d"].append(2 if x["missing_type"] == "None" else int(x["default_left"])); n["l"].append(0); n["r"].append(0)
            l = rec(x["left_child"]); r = rec(x["right_child"]); n["l"][i], n["r"][i] = l, r
            return i
        rec(t["tree_structure"]); arb.append(n)
    json.dump({"cols": cols, "auc": round(auc, 4), "arboles": arb}, open(ruta, "w"), separators=(",", ":"))


if __name__ == "__main__":
    _, _, imp = cv(CRUDAS, 250)
    cols = list(imp.index[:20])
    auc, f, _ = cv(cols, 250); print("CV agosto con 20 variables:", round(auc, 5), "folds", f)
    d = julio_suave(models.df, 4); a = d[d.M < 4]
    m = lgb.train(P, lgb.Dataset(a[cols], a.Y, weight=a.W), 250)
    m.save_model(str(SAL / "ligero.txt")); exportar(m, cols, auc, SAL / "modelo.json")
    te = d[d.M == 4]; print("media en septiembre:", m.predict(te[cols]).mean().round(4), "| KB:", (SAL / "modelo.json").stat().st_size // 1024)
