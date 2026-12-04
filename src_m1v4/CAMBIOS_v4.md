# Cambios (3-dic, noche)

`python run_all.py` y `python run_all.py v2` siguen reproduciendo los envíos actuales: el enlace por defecto
es el original (CLIENT_ID verificado idéntico en las 340,978 filas).

## Nuevo: variante v4 (historia extra + julio con etiqueta suave + recencia)

```
cd src
python features.py && python features2.py && python features3.py && python features4.py
python exp_suave.py lgb     # 1) confirmar con LightGBM real (CV agosto, 3 folds por cliente)
python run_all.py v4        # 2) si pasa la regla: subs/final_v4.csv (~15-20 min)
```

- `features4.py`: 36 variables HX_* por cliente (solo meses pasados y el actual): pendiente desde su primer
  mes, cuántas veces subió y nivel frente a su máximo, para 12 variables del sistema financiero.
- `julio.py`: hoy los 8,287 positivos ambiguos de julio (julio=1 y agosto=1) tienen peso 0. Un modelo auxiliar,
  entrenado solo con etiquetas limpias de mayo y junio, estima si desembolsaron en agosto según sus cambios
  julio→agosto. Cada ambiguo entra dos veces: como 1 con peso p y como 0 con peso 1-p. Además, el mes más
  reciente pesa 1.0 y cada mes anterior pesa 0.15 menos.
- CV proxy (HistGradientBoosting, mismos folds, valida agosto):

| Variante | Semilla 0 | Semilla 1 |
|---|---|---|
| Receta actual | 0.72414 | 0.72439 |
| Solo historia extra | 0.72466 (+0.0005) | — |
| Solo julio suave + recencia | 0.72499 (+0.00085) | 0.72499 (+0.00060) |
| **v4: historia extra + julio suave + recencia** | **0.72501 (+0.00087)** | **0.72527 (+0.00088)** |

  v4 sube en los 3 folds con ambas semillas. Correlación de rangos con la receta actual: ~0.992.
- Archivos: `features4.py`, `julio.py`, `exp_suave.py` (nuevos); `final.py` (aplica julio suave si JUL_SUAVE=1);
  `run_all.py` (variante v4: corre features4 y usa tags `*_v4` para no pisar las predicciones de ens5).

## Probado y descartado (CV proxy, valida agosto)

| Idea | Resultado |
|---|---|
| Llave sin INGRESO (¿cambia al pedir crédito?) | No: solo 3–5 % de los sobrantes coinciden, y la EDAD solo es coherente en ~35 % de ellos (falsos) |
| Corrección de fin de mes en `oracle_anchor` (`LINK_V=2`) | Enlace sep 80.8 % → 85.6 %, pero AUC +0.0001 (ago) y −0.0001 (jul): sin efecto |
| Julio completo, sin limpiar | −0.0065 |
| Peso 0 también a julio=1 que sale en agosto | −0.0092 (esos positivos sí sirven) |
| Solo recencia / solo etiqueta suave | +0.0002 / +0.0003 (no pasan la regla) |
| Modelo con más capacidad (63 hojas, min 200) | −0.0005 (la regularización actual es correcta) |
| Probabilidad de salir del panel como variable apilada | +0.00002 |
| Fuga o deriva en septiembre (variables vs agosto) | Ninguna: todas < 0.512 de AUC adversarial |
| Señal en `ID_REGISTRO` u orden de filas | Ninguna (AUC 0.49–0.50) |

## Hallazgo para la presentación

El enlace bajo en junio, julio y septiembre (~80 %) frente a agosto (85 %) era un efecto de `oracle_anchor`:
`MONTHS_BETWEEN` da un entero cuando ambas fechas son fin de mes, y como los cortes alternan meses de 31 y 30
días, el mismo primer desembolso salía como "día 31" en un corte y "día 30" en otro. Con `LINK_V=2` el enlace
queda parejo (~85 % todos los meses) y hay 106,592 clientes en vez de 111,218.

`link.py` también funciona ahora con pandas 3 (en pandas 2 ejecuta exactamente el código original).
