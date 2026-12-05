"""Reconstruye un CLIENT_ID enlazando registros entre cortes mensuales."""
import os
import numpy as np, pandas as pd
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data"   # aquí van entrenamiento.csv, prueba.csv y plantilla_envio.csv (ver README)
# DIA30=1 activa la correccion del dia 30 (ver oracle_anchor) y escribe en otra carpeta,
# para que "run_all.py v4" siga reproduciendo final_m1v4 sin cambios.
DIA30 = os.environ.get("DIA30", "0") == "1"
OUT = Path(__file__).resolve().parents[1] / ("work_m1v4_d30" if DIA30 else "work_m1v4")  # no pisa work/
OUT.mkdir(exist_ok=True)


def oracle_anchor(fecha, months):
    """Invierte MONTHS_BETWEEN(fecha, d) -> (indice de mes, dia) de la fecha d."""
    # MONTHS_BETWEEN entero (primer desembolso a fin de mes): el dia no es recuperable -> "E"
    entero = np.isclose(months, np.round(months), atol=1e-6) & (months > -999)
    whole = np.floor(months + 1e-9)
    frac_days = np.round((months - whole) * 31)
    mi = fecha.dt.year * 12 + fecha.dt.month - 1 - whole
    day = fecha.dt.day - frac_days
    # si day<=0, pasa al mes anterior (aprox)
    mi = np.where(day <= 0, mi - 1, mi)
    day = np.where(day <= 0, day + 31, day)
    # Primer desembolso un dia 30 de un mes de 31 dias (p. ej. 30-mar): desde un corte de 30 dias
    # (jun, sep) MONTHS_BETWEEN da entero -> "E", pero desde uno de 31 dias (may, jul, ago) sale "30".
    # Se lleva a "E" para que el mismo cliente tenga la misma llave en todos los cortes.
    if DIA30:
        mes31 = np.isin(np.mod(mi, 12) + 1, [1, 3, 5, 7, 8, 10, 12])
        entero = entero | (mes31 & (day == 30))
    dia = pd.Series(day, index=fecha.index).astype("Int64").astype(str).where(~entero, "E")
    return pd.Series(mi, index=fecha.index).astype("Int64").astype(str) + "_" + dia


def _join(d):
    if int(pd.__version__.split(".")[0]) < 3:
        return d.astype(str).agg("|".join, axis=1)
    return d.apply(lambda s: s.map(str)).agg("|".join, axis=1)


def load():
    tr = pd.read_csv(DATA / "entrenamiento.csv")
    te = pd.read_csv(DATA / "prueba.csv")
    df = pd.concat([tr, te], ignore_index=True)
    sf = [c for c in df.columns if c.startswith("ANTIG") and c.endswith("_SF")][0]
    df = df.rename(columns={sf: "ANTIGUEDAD_SF"})
    df["F"] = pd.to_datetime(df.FECHA)
    df["M"] = (df.F.dt.year * 12 + df.F.dt.month) - (2025 * 12 + 5)  # 0..4
    return df


def link(df):
    df = df.copy()
    df["first_key"] = oracle_anchor(df.F, df.ANTIGUEDAD_PRIMER_DESEM_ENT.fillna(-999))
    df["sf0"] = (df.ANTIGUEDAD_SF - df.M).fillna(-999)
    keys = ["first_key", "GENERO", "INGRESO", "sf0"]
    k = _join(df[keys])
    df["CLIENT_ID"] = pd.factorize(k)[0]
    # Grupos con meses duplicados -> desambiguar añadiendo EDAD y estado civil
    dup = df.groupby("CLIENT_ID").M.transform(lambda s: s.duplicated(keep=False).any())
    if dup.any():
        k2 = k[dup] + "|" + _join(df.loc[dup, ["ESTADO_CIVIL", "NIVEL_EDUCATIVO", "TIPO_VIVIENDA"]])
        df.loc[dup, "CLIENT_ID"] = df.CLIENT_ID.max() + 1 + pd.factorize(k2)[0]
    from link_m1 import second_pass  # M1: une registros sueltos cuyo INGRESO cambio
    return second_pass(df)


if __name__ == "__main__":
    df = link(load())
    g = df.groupby("CLIENT_ID")
    s = g.size(); nm = g.M.nunique()
    print("clientes", len(s), "dist tamaños", s.value_counts().sort_index().to_dict())
    print("grupos con meses duplicados", (s != nm).sum(), "filas", s[s != nm].sum())
    te = df[df.M == 4]
    prev = set(df.loc[df.M == 3, "CLIENT_ID"])
    print("test con match en agosto: %.3f" % te.CLIENT_ID.isin(prev).mean())
    for m in range(1, 5):
        cur = df[df.M == m]; p = set(df.loc[df.M == m - 1, "CLIENT_ID"])
        print(m, "match prev %.3f" % cur.CLIENT_ID.isin(p).mean())
    df[["ID_REGISTRO", "CLIENT_ID"]].to_parquet(OUT / "client_map.parquet")
