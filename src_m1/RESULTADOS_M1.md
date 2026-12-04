# M1 y M2 (3 dic): para pegar en la seccion 7 de RESUMEN_PROYECTO.md

## M1: enlace de clientes (ACEPTADO)
Causa: si el primer desembolso fue a fin de mes, MONTHS_BETWEEN sale entero y la llave tomaba el dia
de la foto (30 o 31): partia a un mismo cliente en dos. Correccion en oracle_anchor + segundo pase
(link_m1.py) que une registros sueltos cuando cambia INGRESO. No usa TARGET ni meses futuros.

Enlace del conjunto de prueba (sep con ago): 80.8% -> 84.0%. Filas con mes duplicado: 16 -> 27.

CV honesta (agosto, folds por cliente); diferencias medidas sobre los mismos registros:

| Modelo | Antes | Ahora | Dif | Por fold |
|---|---|---|---|---|
| lgb | 0.72545 | 0.72564 | +0.00020 | -0.0012 / +0.0010 / +0.0007 |
| lgbx | 0.72556 | 0.72618 | +0.00061 | -0.0005 / +0.0006 / +0.0017 |
| xgb | 0.72545 | 0.72598 | +0.00053 | -0.0004 / +0.0010 / +0.0009 |
| cat | 0.72424 | 0.72741 | +0.00317 | +0.0014 / +0.0048 / +0.0029 |
| lgb v2 extra | 0.72561 | 0.72563 | +0.00002 | -0.0006 / +0.0005 / +0.0001 |
| **Ensamble** | **0.72629** | **0.72811** | **+0.00183** | **+0.0003 / +0.0030 / +0.0020** |

IC95 bootstrap de la mejora del ensamble: [+0.0011, +0.0028].
Nota: al cambiar CLIENT_ID cambia el reparto de clientes en los folds de entrenamiento.
La referencia "lgb v2 extra" se volvio a entrenar con el mismo script en ambas versiones.

## M2: 10 semillas en vez de 3
Entrenado con 10 semillas por modelo (final_m1.csv). No se puede medir en CV con este esquema;
estimado del documento: +0.0001 a +0.0003.

## M3: Optuna (PENDIENTE)
Script listo: exp_optuna.py (solo LightGBM: lgb y lgbx). XGBoost no esta incluido.

## Reproducir
Desde src_m1/:  python run_all.py   ->  subs/final_m1.csv  (usa work_m1/, no toca work/).
El CSV entregado se entreno en Linux con 2 hilos; al repetirlo con otros hilos puede variar levemente.
