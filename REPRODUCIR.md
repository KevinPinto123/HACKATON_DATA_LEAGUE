# Reto 1 · Cómo reproducir los envíos (equipo Wiskiti)

## Requisitos

- Python 3.11 o superior (probado con 3.13.7 en Windows 11, 32 hilos).
- `pip install -r requirements.txt`
- La data **no está en el repo**: copia `entrenamiento.csv`, `prueba.csv` y `plantilla_envio.csv` (Kaggle, Data League 2026 · Reto 1) en `data/`. Ver README.

## Modelo final (ranking privado: 0.733746, puesto 4)

```
pip install -r requirements.txt
python src_m1v4/reproducir_final.py   # -> subs/final_nn.csv (= sub11) y subs/final_nn_p40.csv (= sub12)
```

8 modelos de árboles + red neuronal + regla de ingreso. Con red al 30 % (sub11): privado 0.733746, público 0.728819 (el puntaje del ranking).
Con red al 40 % (sub12): privado 0.733736, público 0.728921. CV propia 0.7307.
La red usa CPU y puede variar en los últimos decimales entre computadoras. La app PREVIA se construye con los pasos de
[previa/README.md](previa/README.md).

## Versión anterior (sub06) en un solo comando

```
cd src
python run_all.py          # envío principal  -> subs/final_ens5.csv  (= sub06_ens5_6dec en Kaggle)
python run_all.py v2       # envío de cobertura -> subs/final_v2.csv
```

Tarda ~15 minutos por variante (verificado también en un clon limpio del repo). Todas las semillas están fijas. Verificado: `final_ens5.csv` sale **idéntico**
(diferencia 0.0 en las 68,248 filas) al archivo enviado. Las probabilidades se escriben con 6 decimales.

## Qué hace cada paso

| Paso | Script | Salida |
|---|---|---|
| 1. Enlaza los registros del mismo cliente entre meses y arma las features base | `features.py` (usa `link.py`) | `work/feats.parquet` |
| 2. Features del sistema financiero y estadísticos históricos del cliente | `features2.py` | `work/feats2.parquet` |
| 3. Historia de etiquetas pasadas del cliente (solo mayo, junio y agosto) | `features3.py` | `work/feats3.parquet` |
| 4. Entrena cada modelo con mayo–agosto y predice septiembre | `final.py` | `work/test_<modelo>.parquet` |
| 5. Promedia los modelos (escala logit) y escribe el CSV | `blend.py` | `subs/<nombre>.csv` |

## Decisiones de modelado (resumen)

- **Enlace de clientes:** los IDs cambian cada mes. `ANTIGUEDAD_PRIMER_DESEM_ENT` es un `MONTHS_BETWEEN`, así
  que de ahí se reconstruye la fecha del primer desembolso. Con género, ingreso y antigüedad en el sistema
  sirve como llave.
- **Etiqueta de julio:** tiene tasa 28 % e incluye desembolsos de septiembre. Se entrena con julio, pero se
  quitan (peso 0) los casos ambiguos: julio = 1 y agosto = 1.
- **Validación:** se valida en agosto con 3 folds por cliente; los clientes de validación se excluyen del
  entrenamiento en todos los meses. CV 0.7263, público 0.7251.
- **Modelos:** LightGBM (normal y extra-trees), XGBoost y CatBoost, 3 semillas cada uno, en promedio simple.
  Las iteraciones salen de la CV × ~1.15.
- **Scripts de experimentación** (no necesarios para reproducir): `hcv.py`, `models.py`, `exp_*.py`,
  `logit.py`, `ens_eval.py`.
