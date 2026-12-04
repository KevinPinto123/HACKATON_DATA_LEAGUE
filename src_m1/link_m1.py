"""M1: segundo pase de enlace para registros sin match con el mes anterior (ignora INGRESO)."""
import numpy as np, pandas as pd
from link import load, link, OUT

BASE = ["first_key", "GENERO", "sf0"]
DESEMPATE = ["TICKET_PROMEDIO_DESEM_ENT_ULTTOTAL", "MONTO_DESEMBOLSADO_ENT",
             "PLAZO_MESES_MIN_ORI", "NRO_DESEMBOLSOS_ENT_ULT60M"]


def second_pass(df, min_iguales=3):
    """df es la salida de link(). Devuelve una copia con CLIENT_ID unidos."""
    df = df.copy()
    valido = df.ANTIGUEDAD_PRIMER_DESEM_ENT.notna() & (df.sf0 != -999)
    for m in range(1, int(df.M.max()) + 1):
        ids_ant = set(df.loc[df.M == m - 1, "CLIENT_ID"])
        ids_act = set(df.loc[df.M == m, "CLIENT_ID"])
        cols = BASE + DESEMPATE + ["EDAD", "CLIENT_ID"]
        cur = df.loc[valido & (df.M == m) & ~df.CLIENT_ID.isin(ids_ant), cols]
        prev = df.loc[valido & (df.M == m - 1) & ~df.CLIENT_ID.isin(ids_act), cols]
        c = cur.merge(prev, on=BASE, suffixes=("", "_p"))
        c = c[(c.EDAD - c.EDAD_p).isin([0, 1])]
        iguales = sum(((c[x] == c[x + "_p"]) | (c[x].isna() & c[x + "_p"].isna())).astype(int)
                      for x in DESEMPATE)
        c = c[iguales >= min_iguales]
        # solo parejas unicas en ambos lados
        c = c[~c.CLIENT_ID.duplicated(keep=False) & ~c.CLIENT_ID_p.duplicated(keep=False)]
        # no unir si los dos grupos comparten algun mes
        meses = df[df.CLIENT_ID.isin(set(c.CLIENT_ID) | set(c.CLIENT_ID_p))].groupby("CLIENT_ID").M.agg(set)
        mapa = {a: b for a, b in zip(c.CLIENT_ID, c.CLIENT_ID_p) if not (meses[a] & meses[b])}
        df["CLIENT_ID"] = df.CLIENT_ID.replace(mapa)
        print(f"mes {m}: {len(mapa)} enlaces nuevos")
    return df


def tasas(df):
    for m in range(1, int(df.M.max()) + 1):
        prev = set(df.loc[df.M == m - 1, "CLIENT_ID"])
        print(f"  mes {m}: match con anterior {df.loc[df.M == m, 'CLIENT_ID'].isin(prev).mean():.3f}")
    print("  filas con mes duplicado:", int(df.duplicated(["CLIENT_ID", "M"], keep=False).sum()))


if __name__ == "__main__":
    base = link(load())
    print("ANTES"); tasas(base)
    for k in (4, 3, 2):
        print(f"\nmin_iguales={k}")
        tasas(second_pass(base, k))
