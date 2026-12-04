import numpy as np, pandas as pd
from link import load, link, OUT

CAT = ["GENERO", "ESTADO_CIVIL", "TIPO_VIVIENDA", "NIVEL_EDUCATIVO"]
LAG_VARS = ["SALCAP_TOT_RCC", "SALDO_VIGENTE", "NROENT_TOT_RCC", "SOW_ENT", "MTOUSO_TARJETA_RCC",
            "NROENT_USO_TARJ_RCC", "NROENT_DIR_CONSUMO_RCC_3M", "SALDO_CONSUMO_PROM_RCC_ULT3M",
            "NRO_DESEMBOLSOS_ENT_ULT60M", "MONTO_DESEMBOLSADO_ENT", "MESES_VIG_CREORI_MIN",
            "NRO_CREDITOS_ACTUAL_ENT", "RATIOSALDO_RCC_3M", "PEOR_ATRASO_RCC", "SALDO_CMAC_ENTRE_SALDOTOT",
            "SALDO_CONVENIO_PROM_RCC_ULT12M", "PROM_INC_RCC_ULT60M", "TASA_MAXIMA_ACTUAL_ENT", "INGRESO"]


def build():
    df = link(load())
    df["CALIF"] = df.PEOR_CALIFICACION_RCC_ULT12M.str[0].astype(float)
    for c in CAT:
        df[c] = df[c].astype("category")
    eps = 1.0
    df["DEUDA_INGRESO"] = df.SALCAP_TOT_RCC / (df.INGRESO + eps)
    df["SALDOENT_INGRESO"] = df.SALDO_VIGENTE / (df.INGRESO + eps)
    df["CONSUMO_INGRESO"] = df.SALDO_CONSUMO_PROM_RCC_ULT3M / (df.INGRESO + eps)
    df["TARJ_INGRESO"] = df.MTOUSO_TARJETA_RCC / (df.INGRESO + eps)
    df["SALDO_DEUDA_FUERA"] = df.SALCAP_TOT_RCC - df.SALDO_VIGENTE
    df["SALDO_SOBRE_TICKET"] = df.SALDO_VIGENTE / (df.TICKET_PROMEDIO_DESEM_ENT_ULTTOTAL + eps)
    df["TICKET_INGRESO"] = df.TICKET_PROMEDIO_DESEM_ENT_ULTTOTAL / (df.INGRESO + eps)
    df["PLAZO_ORI_MESES"] = df.PLAZO_MESES_MIN_ORI / 30.4
    df["PLAZO_RESTANTE"] = df.PLAZO_ORI_MESES - df.MESES_VIG_CREORI_MIN
    df["FRAC_PLAZO"] = df.MESES_VIG_CREORI_MIN / (df.PLAZO_ORI_MESES + 0.1)
    df["CUOTAS_RESTANTES_RATIO"] = df.MESES_PENDIENTES_MAX / (df.NRO_CUO_PAG_MIN + df.MESES_PENDIENTES_MAX + 0.1)
    df["DESEM_POR_ANIO"] = df.NRO_DESEMBOLSOS_ENT_ULT60M / (np.minimum(df.ANTIGUEDAD_PRIMER_DESEM_ENT, 60) / 12 + 0.1)
    df["MESES_ACTIVO_RATIO"] = df.NRO_MESES_ACTIVO_ENT_ULT60M / np.minimum(df.ANTIGUEDAD_PRIMER_DESEM_ENT + 1, 60)
    df["CV6_12"] = df.SALDO_COEF_VAR_ENT_ULT6M - df.SALDO_COEF_VAR_ENT_ULT12M
    df["SD6_SALDO"] = df.SALDO_STDDEV_ENT_ULT6M / (df.SALDO_VIGENTE + eps)
    df["TASA_SPREAD"] = df.TASA_MAX_ENT - df.TASA_MIN_ENT
    df["CMAC_DELTA3M"] = df.SALDO_CMAC_ENTRE_SALDOTOT - df.SALDO_CMAC_ENTRE_SALDOTOT_3M
    df["DIA_PRIMER_DES"] = df.first_key.str.split("_").str[1].replace("E", "31").astype(float)
    df["ANT_ENT_SF"] = df.ANTIGUEDAD_PRIMER_DESEM_ENT / (df.ANTIGUEDAD_SF + 1)

    # ---------- panel: lags por cliente ----------
    df = df.sort_values(["CLIENT_ID", "M"]).reset_index(drop=True)
    g = df.groupby("CLIENT_ID")
    prevM = g.M.shift(1)
    contiguous = (df.M - prevM) == 1
    df["PRESENT_PREV"] = contiguous.astype(int)
    df["GAP_PREV"] = (df.M - prevM)
    df["N_APARICIONES_PREV"] = g.cumcount()
    df["TARGET_LAG1"] = g.TARGET.shift(1).where(contiguous)
    df["TARGET_SUM_PREV"] = g.TARGET.transform(lambda s: s.shift(1).cumsum())
    df["TARGET_MEAN_PREV"] = df.TARGET_SUM_PREV / df.N_APARICIONES_PREV.replace(0, np.nan)
    # meses desde ultimo TARGET=1 conocido
    lastpos = df.M.where(df.TARGET == 1)
    df["LAST_POS_M"] = lastpos.groupby(df.CLIENT_ID).transform(lambda s: s.shift(1).ffill())
    df["MESES_DESDE_POS"] = df.M - df.LAST_POS_M
    for v in LAG_VARS:
        lag = g[v].shift(1).where(contiguous)
        df[f"D1_{v}"] = df[v] - lag
        first = g[v].transform("first")
    for v in ["SALCAP_TOT_RCC", "SALDO_CONSUMO_PROM_RCC_ULT3M", "NROENT_TOT_RCC", "MTOUSO_TARJETA_RCC"]:
        lag2 = g[v].shift(2).where((df.M - g.M.shift(2)) == 2)
        df[f"D2_{v}"] = df[v] - lag2
    df["NUEVO_CRED_ENT"] = (df.D1_MESES_VIG_CREORI_MIN < 0).astype(float).where(contiguous)
    df["PCT_D1_SALCAP"] = df.D1_SALCAP_TOT_RCC / (df.SALCAP_TOT_RCC - df.D1_SALCAP_TOT_RCC + eps)
    df = df.drop(columns=["LAST_POS_M"])
    df.to_parquet(OUT / "feats.parquet")
    return df


DROP = ["ID_REGISTRO", "FECHA", "TARGET", "F", "M", "CLIENT_ID", "first_key", "sf0",
        "PEOR_CALIFICACION_RCC_ULT12M", "FOLD", "L_AUG", "Y", "W"]


def feat_cols(df):
    return [c for c in df.columns if c not in DROP]


if __name__ == "__main__":
    df = build()
    print(df.shape)
    tr = df[df.M < 4]
    for c in ["PRESENT_PREV", "TARGET_LAG1", "NUEVO_CRED_ENT"]:
        print(tr.groupby([c], dropna=False).TARGET.agg(["size", "mean"]))
