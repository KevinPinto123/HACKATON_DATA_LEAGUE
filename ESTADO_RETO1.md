# Estado del proyecto · Data League 2026, Reto 1 (quién tomará un crédito)

> **Documento histórico.** La versión vigente y completa es [RESUMEN_PROYECTO.md](RESUMEN_PROYECTO.md). Las cifras de aquí
> (por ejemplo, el corte del top 10, que el jueves 3 ya estaba en 0.7208) pueden estar desactualizadas.


Documento de traspaso para el equipo y su asistente de IA. Estado al **miércoles 2 de diciembre, 11 p.m. (Lima)**.
**No subirlo a un repositorio público:** describe la estrategia.

Convención: las cifras son **medidas** salvo que diga *estimado*. "CV" = validación honesta (sección 3).

---

## 1. Resumen en 10 líneas

- Tarea: probabilidad de que cada cliente reciba un desembolso de consumo en octubre. Métrica ROC-AUC.
- Kaggle: equipo **Wiskiti**, **#1 público con 0.725135** (`sub05_ens5`). Detrás: BLAD 26 0.724793, Yunna 0.724678.
- Esa ventaja (+0.0003 a +0.0005) **es ruido**: la diferencia entre dos modelos parecidos varía ±0.0009 en el
  público y ±0.0005 en el privado (medido por bootstrap). Hoy estamos empatados arriba.
- El corte del top 10 está en ~0.70; estamos 0.025 por encima. **La clasificación es casi segura.**
- Los premios no los da Kaggle: el top 10 pasa a una semifinal técnica y una final con jurado (sábado 5).
- Lo que más aportó: descubrir que es un **panel oculto** y que la **etiqueta de julio está contaminada**.
- Validación honesta (agrupada por cliente) que coincide con el público: CV 0.7263 vs público 0.7251.
- **Incumplimiento a corregir:** las bases piden probabilidades con **6 decimales**; nuestros CSV tienen más.
- Cierre de envíos: **viernes 4, 6:00 p.m. (Lima)** = 23:00 UTC. Se eligen máximo **3**, con código reproducible.
- Envíos: 10 hasta el jueves 7 p.m. (Lima) y 10 más el viernes hasta las 6 p.m.

## 2. Datos y hallazgos clave

| Hallazgo | Evidencia | Consecuencia |
|---|---|---|
| **Panel oculto.** Los IDs son aleatorios, pero los mismos clientes se repiten cada mes | `ANTIGUEDAD_PRIMER_DESEM_ENT` es un `MONTHS_BETWEEN` de Oracle: se reconstruye la fecha del primer desembolso. Con género, ingreso y antigüedad en el sistema se enlaza el 80–85 % mes a mes | Para cada cliente de septiembre conocemos sus etiquetas de mayo, junio y agosto (datos legítimos de entrenamiento) |
| **TARGET de julio contaminado** | Tasa 28 % (otros meses 18–19 %). Julio predice agosto con AUC 0.82 (otros pares de meses: 0.56). Contra el RCC, julio solo explica el desembolso de agosto con AUC 0.63 (otros meses 0.71–0.74): incluye desembolsos de septiembre | Validar en agosto entrenando con julio **filtra la respuesta** (da 0.78–0.81 falso). Probablemente así validan otros equipos |
| El RCC viene con 1 mes de rezago | `SALCAP_TOT_RCC(jun) = SALDO_VIGENTE(may)` cuando SOW = 100 | Un desembolso del mes m aparece en el RCC del corte m+2 |
| Quien desembolsa en la entidad sale del panel al mes siguiente | Entre los que no reaparecen, el TARGET es 45–60 % (vs 13–23 %) | No se puede usar para septiembre (no hay corte de octubre) |
| Septiembre→octubre se comporta "normal" | Dar peso fuerte a la etiqueta de agosto: público 0.678; peso leve: 0.722 | El artefacto de julio **no** se repite en la prueba |

## 3. Validación

- **CV honesta:** se valida en **agosto**. Hay 3 folds por cliente, y los clientes de cada fold de validación
  se excluyen del entrenamiento **en todos los meses** (sin memorización).
- Se entrena con mayo, junio y julio "limpio" (julio=1 y agosto=1 → peso 0, porque podría ser solo el
  desembolso de septiembre).
- La historia de etiquetas del cliente usa solo los meses limpios (may, jun, ago); julio nunca entra como rezago.
- **Calibración frente a Kaggle:** la CV sale ~0.001 por encima del público, de forma estable en 5 envíos.
- **Piso de ruido** (bootstrap sobre las predicciones de agosto): el AUC de un modelo varía ±0.0043 en el
  público y ±0.0027 en el privado; la diferencia entre dos modelos parecidos, ±0.0009 y ±0.0005.

**Criterio de aceptación** (tomado del método del equipo PUCP): un cambio entra solo si (a) sube la CV
≥ +0.0005, (b) sube en los 3 folds y (c) aporta **al ensamble**, no solo como modelo suelto. El público
solo confirma; no se decide con él.

## 4. Historial de envíos

| Envío | CV | Público | Qué cambió |
|---|---|---|---|
| sub01 | 0.7222 | 0.721659 | LightGBM regularizado, sin julio |
| sub02 | — | 0.722186 | sub01 + peso leve a la etiqueta de agosto |
| sub03 | — | 0.677692 | sub01 + peso fuerte a la etiqueta de agosto (**descartado**) |
| sub04b | 0.7256 | 0.724294 | ensamble LGB+XGB+Cat, features v2, julio limpio |
| sub04 | 0.7256 | 0.724514 | sub04b + peso leve a la etiqueta de agosto |
| **sub05** | **0.7263** | **0.725135** | 5 modelos, features v3 (historia limpia dentro del modelo), extra-trees |
| sub05b | 0.7263 | 0.724784 | sub05 + peso leve (sobra: el modelo ya tiene la historia) |
| **sub06_ens5_6dec** | 0.7263 | **0.725135** | = sub05 con 6 decimales (`run_all.py`). **Final principal** |
| **final_v2** | ~0.7256 | 0.724686 | 4 modelos sin historia de etiquetas, 6 decimales (`run_all.py v2`). **Final de cobertura** |

## 5. Qué ya está hecho

- [x] Enlace de clientes entre meses (`src/link.py`).
- [x] Features v1: originales, ratios, deltas mes a mes (`src/features.py`).
- [x] Features v2: deuda fuera de la entidad, tarjetas por entidad, máximos y mínimos históricos (`src/features2.py`). +0.0006.
- [x] Features v3: historia de etiquetas limpias, `LC_*` (`src/features3.py`). +0.0004 en CV; en la prueba debería rendir más (*estimado*), porque el 81 % tiene la etiqueta de agosto.
- [x] Julio limpio en el entrenamiento: +0.0022.
- [x] Ajuste de hiperparámetros de LightGBM: 5 configuraciones; queda `extra_trees`.
- [x] Ensamble de 5 modelos (LGB v3, LGB extra-trees v3, XGB v3, CatBoost v3, LGB extra-trees v2), 3 semillas cada uno.
- [x] Envío automático con la CLI de Kaggle.

## 6. Qué se probó y se descartó (y por qué)

| Idea | Resultado | Por qué no |
|---|---|---|
| Validar en agosto entrenando con julio | 0.78–0.81 | Falso: julio filtra la etiqueta de agosto |
| Peso fuerte a la etiqueta de agosto | público 0.678 | La relación sep→oct es normal |
| Ajuste post-hoc por etiqueta de agosto sobre sub05 | 0.7248 vs 0.7251 | Duplica la información que el modelo ya tiene |
| Ambiguos de julio con peso 0.5 | 0.7242 vs 0.7250 | Meten ruido |
| 31 / 63 hojas, feature_fraction 0.3 | 0.7250–0.7252 | Dentro del ruido |
| Deltas mes a mes sin julio limpio | ±0.0003 | Ruido |
| Miembro logístico por tramos (scorecard) | solo 0.7171; aporte al ensamble ≤ 0 (IC95 [−0.0002, +0.0001] con peso 0.1) | Ve lo mismo que los árboles, pero peor |
| Pesos Caruana en vez de promedio simple | 0.72631 vs 0.72629 | El promedio simple ya está balanceado |
| CatBoost depth 8 | solo 0.7247 (vs 0.7242); aporte al ensamble +0.00005, IC95 [−0.0001, +0.0002] | Ruido |
| Modelo que predice "sale del panel" | 0.609 | Salir del panel depende sobre todo de que el crédito termine |
| Pseudo-etiquetas en la prueba | no se probó | El equipo PUCP: aporte 0.0000; además entrena con las entradas de la prueba |
| Redes neuronales / arquitecturas complejas | no se probó | En datos tabulares los árboles dominan; el aprendizaje PUCP era de imágenes 2D |

## 7. Qué sirve del documento del equipo PUCP (otra competencia)

Es otra tarea (clima, redes 2D), así que **su código y sus modelos no se reutilizan**. Sí sirve el método:

| Lección PUCP | ¿Aplica? | Cómo |
|---|---|---|
| Juzgar un cambio por su **aporte al ensamble**, con IC por bootstrap | **Sí** | Criterio de la sección 3 |
| Medir el piso de ruido antes de decidir | **Sí, ya hecho** | ±0.0005 en el privado |
| Un miembro **de otra familia** (su ridge, correlación 0.8) sumó más que mejorar una red | **Sí, prioridad** | Nuestros 5 modelos son árboles con correlación 0.99. Falta un miembro lineal o logístico |
| Selección Caruana de pesos sobre OOF | Sí | Sustituye el promedio simple; ganancia *estimada* pequeña |
| Tratar aparte un régimen especial (sus 00 UTC) | Quizás | Clientes con y sin historia de agosto. Riesgo de sobreajuste |
| No elegir finales por el público; elegir 2–3 distintos | **Sí** | Sección 9 |
| Pseudo-etiquetas, análogos, losses raras | No | No aportaron allá y no aplican aquí |

## 8. Pendientes, por prioridad

**A. Cumplimiento (obligatorio; si falla, no importa el puntaje)**

| # | Tarea | Estado |
|---|---|---|
| A1 | CSV con **6 decimales**: `blend.py` ya redondea siempre. `sub06_ens5_6dec` = sub05 redondeado, público 0.725135 (idéntico) | **hecho** |
| A2 | **Código reproducible:** `src/run_all.py` (enlace → features → 5 modelos → ensamble) y `requirements.txt` con versiones (Python 3.13.7). Se corre desde `src/` | **hecho y verificado**: reproduce `sub06` idéntico (dif. 0.0) en 15 min. Guía: `REPRODUCIR.md` |
| A3 | Equipo de **2 a 4 integrantes** inscrito en la web de Data League. En Kaggle el equipo tiene 1 miembro: confirmar que basta con que envíe una sola persona | **verificar (Kevin)** |
| A4 | Marcar en Kaggle (web → Submissions → *Select*) **sub06_ens5_6dec** y **final_v2**. Solo se pueden elegir archivos de 6 decimales: los sub01–sub05 no | falta (manual, Kevin) |

**B. Mejoras del modelo** (ganancias *estimadas*; se aceptan solo con el criterio de la sección 3)

| # | Tarea | Ganancia estimada | Costo |
|---|---|---|---|
| B1 | Miembro logístico (variables en cuantiles + interacciones) para diversificar | +0.0005 a +0.002 | 1 h |
| B2 | Pesos Caruana sobre OOF en vez de promedio simple | +0.0001 a +0.0005 | 20 min |
| B3 | CatBoost más profundo (depth 8) + 5 semillas en todos los modelos | +0.0002 a +0.0008 | 1–2 h de cómputo |
| B4 | Limpieza de features (sacar las de importancia ~0) | 0 a +0.0005 | 30 min |
| B5 | Más peso a agosto (el mes más parecido a septiembre) | desconocida; no se puede validar bien | — |

**Actualización jue 3 (madrugada):** B1, B2 y B3 están probados y no pasan el criterio (sección 6).
**El ensamble está saturado en CV ~0.7263.** Se congela la receta de sub05/sub06.

Expectativa honesta (antes de probarlas): entre todo, +0.001 a +0.003. Los rivales están a 0.0005, así que el primer puesto
del privado es casi una moneda al aire. El top 10 no está en riesgo.

**C. Lo que decide los premios: sábado 5 (presencial)**

| # | Tarea |
|---|---|
| C1 | Presentación técnica (semifinal): panel oculto, fuga de julio, validación honesta, ensamble, piso de ruido |
| C2 | Presentación ejecutiva (final): a quién llamar primero. Curva de captura (abajo) |

**Curva de captura** (medida con las predicciones honestas de agosto, ensamble final, tasa base 19.4 %):

| Si el banco llama al top… | capta este % de los desembolsos | tasa de éxito por llamada | vs llamar al azar |
|---|---|---|---|
| 5 % | 13.9 % | 54.0 % | 2.8× |
| 10 % | 24.7 % | 47.9 % | 2.5× |
| 20 % | 41.6 % | 40.3 % | 2.1× |
| 30 % | 55.0 % | 35.5 % | 1.8× |
| 50 % | 75.7 % | 29.3 % | 1.5× |

Mensaje: **llamando a 3 de cada 10 clientes, el banco capta más de la mitad de los desembolsos**, y cada llamada
rinde 1.8 veces más que al azar. Si llama solo al 10 %, una de cada dos llamadas termina en desembolso.
| C3 | Prepararse para la "construcción" (9 a.m.–3 p.m.): pipeline listo para correr en laptop, con notebook limpio |

## 9. Plan por día y selección final

| Cuándo (Lima) | Qué |
|---|---|
| Mié 2, noche | A1 (re-envío de sub05 con 6 decimales), B1, B2 |
| Jue 3 | A2, B3 y B4; enviar solo lo que pase el criterio (quedan 10 envíos hasta las 7 p.m.) |
| Vie 4, antes de las 3 p.m. | Congelar el modelo. Reproducir desde cero y verificar que el CSV es idéntico |
| Vie 4, antes de las 6 p.m. | **Marcar 3 finales:** (1) el mejor ensamble por CV, (2) sub05 redondeado (seguro), (3) una variante distinta (p. ej. el mejor sin CatBoost o sin historia) para cubrirnos si el privado se comporta diferente |
| Sáb 5 | C1–C3 |

## 10. Código

| Qué | Dónde |
|---|---|
| Enlace de clientes | `src/link.py` |
| Features v1 / v2 / v3 | `src/features.py`, `src/features2.py`, `src/features3.py` |
| CV honesta | `src/hcv.py`, `src/models.py` |
| Entrenamiento final por modelo | `src/final.py <lgb\|xgb\|cat> <iters> <semillas> <feats> <tag> [params]` |
| Ensamble y CSV | `src/blend.py <nombre> <ajuste 0\|1> <tags...>` |
| Envíos | `subs/`; CLI en `C:\Users\Kevin\AppData\Roaming\Python\Python313\Scripts\kaggle.exe` |
| Bases oficiales | `bases/` |

Receta exacta de `sub05`: `final.py` con `lgb 1400 3 feats3.parquet v3_lgb`, `lgb 1450 3 feats3.parquet v3_lgbx {extra_trees, 31 hojas, mcs 500}`,
`xgb 1230 3 feats3.parquet v3_xgb`, `cat 880 3 feats3.parquet v3_cat` y `lgb 1550 3 feats2.parquet v2_lgbx {igual}`; luego
`blend.py sub05_ens5 0 v3_lgb v3_lgbx v3_xgb v3_cat v2_lgbx`.
