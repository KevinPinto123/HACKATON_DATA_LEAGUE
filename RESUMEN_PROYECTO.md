# Data League 2026 · Reto 1 — Documento maestro del proyecto (equipo Wiskiti)

Para **Fabiana** (y su asistente de IA, si lo usa) y para todo el equipo. Estado al **jueves 3 de diciembre, 3:30 p.m. (Lima)**.

- Repositorio **privado**: no hacerlo público. Contiene la estrategia y la data de la competencia.
- Es el documento principal: lo que dice aquí manda sobre `ESTADO_RETO1.md` (bitácora anterior, más corta).
- Convención: toda cifra es **medida** salvo que diga *estimado*. "CV" es la validación honesta de la sección 4.
  "Público" es el puntaje del leaderboard de Kaggle.

---

## 0. Resumen en 12 líneas

1. **Tarea:** estimar la probabilidad de que cada cliente reciba un desembolso de crédito de consumo en octubre 2025. Métrica: ROC-AUC.
2. **Kaggle hoy:** somos **#2 público con 0.725135**. #1 DataTech 0.725512 (+0.0004), #3 BLAD 26 0.724793.
3. Esa diferencia **es ruido**: entre dos modelos parecidos varía ±0.0009 en el público y ±0.0005 en el privado.
4. **Top 10:** el puesto 10 está en 0.720802. Le llevamos +0.0043. Es un margen cómodo, pero no hay que descuidarlo.
5. **Cierre:** viernes 4 a las **6:00 p.m. (Lima)**. Se eligen **máximo 3** envíos con **código reproducible** y **6 decimales**.
6. El **sábado 5** el top 10 va a la semifinal técnica y la final con jurado. Ahí se deciden los premios.
7. **Hallazgo 1:** la data es un **panel oculto**: los mismos clientes cada mes con IDs distintos. Lo reconstruimos.
8. **Hallazgo 2:** la **etiqueta de julio está contaminada** (incluye desembolsos de septiembre). Mal usada, infla el AUC a 0.78–0.81.
9. **Validación honesta** agrupada por cliente: CV 0.7263 vs público 0.7251 (diferencia estable de ~0.001).
10. Modelo final: ensamble de 5 árboles (LightGBM ×3, XGBoost, CatBoost) × 3 semillas. `run_all.py` lo reproduce **idéntico**.
11. Probamos 13 ideas más: el ensamble está **saturado** (sección 7). La única mejora con potencial real es **mejorar el enlace de clientes** (M1).
12. **Finales a marcar:** `sub06_ens5_6dec` (principal) y `final_v2` (cobertura).

---

## 1. Reglas y fechas (bases oficiales, en `bases/`)

| Regla | Detalle |
|---|---|
| Equipos | De 2 a 4 integrantes, mayores de 18 años. Inscripción en https://data-league-2026.web.app/ |
| Envíos | Máximo 10 por día y por equipo. **Solo una persona del equipo envía**: Kevin, cuenta `KEVIN PINTO`, equipo Kaggle `Wiskiti` |
| Formato | `ID_REGISTRO, PROBABILIDAD`; una fila por cada uno de los 68,248 registros; **probabilidades con 6 decimales** |
| Finales | Al cierre, cada equipo elige **máximo 3** envíos. **Deben tener código reproducible** |
| Ranking | El público es el 30 % de la prueba; el final, el 70 % privado. El ranking de Kaggle es referencia: la organización elige a los 10 semifinalistas verificando las reglas |
| Fechas | Cierre de envíos: **vie 4 dic, 6:00 p.m.** · Anuncio: vie 4, 7:00 p.m. · Presencial: **sáb 5 dic** en FIEECS-UNI |
| Sábado | 9:00 a.m.–3:00 p.m. construcción (laptops propias, internet e IA libres) · semifinal técnica (3 jurados por sala) · gran final (5 jurados + 1 sorpresa, presentación ejecutiva) · premios S/ 500 / 300 / 200 |
| Kaggle | Prohibido compartir código o datos en privado **fuera del equipo**: Fabiana debe estar en el equipo de Kaggle |

El contador de envíos se reinicia a las 7:00 p.m. de Lima (medianoche UTC). Envíos de hoy jueves: usamos 2, quedan 8 hasta las 7 p.m. El viernes hay 10, hasta las 6 p.m.

---

## 2. La data

### 2.1 Archivos

En el repo están comprimidos en `data/reto1_datos.zip` (49.8 MB). `run_all.py` los extrae solo, en
`data-league-2026-reto-1-anticipa-quien-tomara-un-credito/`.

| Archivo | Filas | Columnas | Contenido |
|---|---|---|---|
| `entrenamiento.csv` (110 MB) | 272,730 | 50 | Cortes de may–ago 2025, con `TARGET` |
| `prueba.csv` (27 MB) | 68,248 | 49 | Corte de sep 2025, sin `TARGET` (hay que predecir octubre) |
| `plantilla_envio.csv` | 68,248 | 2 | `ID_REGISTRO, PROBABILIDAD` (viene con 0.5) |
| `diccionario.xlsx` | — | — | Descripción de las 49 variables. Dice "6 cortes may-25 a oct-25", pero solo nos dan 5 |

**TARGET = 1:** el cliente desembolsa un crédito en el mes siguiente, en cualquier entidad del sistema financiero.

### 2.2 Filas y tasa de TARGET por corte

| Corte (`FECHA`) | Filas | Tasa TARGET | Nota |
|---|---|---|---|
| 2025-05-31 | 67,069 | 18.16 % | normal |
| 2025-06-30 | 68,622 | 18.21 % | normal |
| 2025-07-31 | 68,525 | **28.40 %** | **anómalo** (sección 3.2) |
| 2025-08-31 | 68,514 | 19.36 % | normal |
| 2025-09-30 (prueba) | 68,248 | — | se predice octubre |

### 2.3 Variables (47 además de ID, FECHA y TARGET)

| Grupo | Variables |
|---|---|
| Créditos vigentes en la entidad | `MESES_PENDIENTES_MAX`, `AVANCE_MONTO_MAX` (tiene negativos, mín. −155), `NRO_CUO_PAG_MIN`, `MESES_VIG_CREORI_MIN`, `AVANCE_CUO_TOT`, `NRO_CREDITOS_ACTUAL_ENT`, `PLAZO_MESES_MIN_ORI` (**en días**, máx. 5,476), `SALDO_VIGENTE`, `TASA_MAXIMA_ACTUAL_ENT` |
| Historia en la entidad | `ANTIGUEDAD_PRIMER_DESEM_ENT`, `NRO_MESES_ACTIVO_ENT_ULT60M`, `MONTO_DESEMBOLSADO_ENT`, `TASA_MIN_ENT`, `TASA_MAX_ENT`, `PLAZO_PROM_MESES_ENT`, `SALDO_STDDEV_ENT_ULT6M/12M/24M/60M`, `SALDO_COEF_VAR_ENT_ULT6M/12M/24M/ULTTOTAL`, `TICKET_PROMEDIO_DESEM_ENT_ULTTOTAL`, `NRO_DESEMBOLSOS_ENT_ULT60M`, `NRO_PRODUCTOS_ENT_ULTTOTAL` |
| Sistema financiero (RCC) | `PEOR_CALIFICACION_RCC_ULT12M` (texto: `0.NORMAL`, `1.CPP`, `2.DEFICIENTE`, `3.DUDOSO`, `4.EN PERDIDA`, `8.SIN CALIFICACION`), `ANTIGÜEDAD_SF` (se renombra `ANTIGUEDAD_SF` por la tilde), `NROENT_USO_TARJ_RCC`, `NROENT_TOT_RCC`, `SOW_ENT`, `SALCAP_TOT_RCC`, `NROENT_DIR_CONSUMO_RCC_3M`, `MTOUSO_TARJETA_RCC`, `RATIOSALDO_RCC_3M`, `PEOR_ATRASO_RCC`, `SALDO_CMAC_ENTRE_SALDOTOT(_3M)`, `PROM_INC_RCC_ULT60M`, `SALDO_CONVENIO_PROM_RCC_ULT12M`, `SALDO_CONSUMO_PROM_RCC_ULT3M` |
| Perfil | `INGRESO`, `GENERO` (M/F), `EDAD` (18–92), `ESTADO_CIVIL` (6 valores), `TIPO_VIVIENDA` (5 valores + 22 nulos), `NIVEL_EDUCATIVO` (9 valores + 1.1 % nulos) |

Nulos: muy pocos. Lo máximo es `NIVEL_EDUCATIVO` (1.1 %) e `INGRESO` (0.6 %); el resto está por debajo de 0.5 %.

### 2.4 Variables con más señal (AUC de cada una sola; may, jun y ago)

| Variable | AUC | Lectura |
|---|---|---|
| `TARGET_LAG1` (etiqueta del mes anterior, panel) | 0.699* | *inflado: incluye agosto, cuya etiqueta previa es julio (contaminada). En meses normales da ~0.56 sola, pero **duplica la tasa**: 31.5 % vs 15.8 % en junio |
| `NROENT_DIR_CONSUMO_RCC_3M` | 0.655 | más entidades con deuda de consumo → más propenso |
| `NROENT_TOT_RCC` | 0.639 | idem |
| `MTOUSO_TARJETA_RCC` / `TARJ_INGRESO` | 0.635 / 0.633 | uso de tarjetas |
| `NROENT_USO_TARJ_RCC` | 0.631 | |
| `SALDO_DEUDA_FUERA` (deuda fuera de la entidad) / `SOW_ENT` | 0.612 / 0.612 (inversa) | |

---

## 3. Hallazgos clave (lo que nos diferencia)

### 3.1 Panel oculto: los clientes se repiten cada mes

- Cada mes hay ~68k registros con `ID_REGISTRO` aleatorio, pero **son casi los mismos clientes**.
- `ANTIGUEDAD_PRIMER_DESEM_ENT` es un `MONTHS_BETWEEN` estilo Oracle: parte entera = meses, fracción = días/31.
  Invirtiéndolo se obtiene la **fecha exacta del primer desembolso** (`oracle_anchor` en `src/link.py`).
- **Llave del cliente:** fecha del primer desembolso + `GENERO` + `INGRESO` + (`ANTIGUEDAD_SF` − mes). Resultado:
  111,218 clientes. Enlaza con el mes anterior el **79.4 % (jun), 80.5 % (jul), 85.0 % (ago) y 80.8 % (sep, prueba)**.
- Los no enlazados **no son clientes nuevos** (0 % tiene antigüedad < 1.5 meses). Son clientes que salen y
  entran del panel, o fallas de la llave (sección 9, M1).
- **Llaves alternativas probadas** (enlace de ago→sep / duplicados):

| Llave | Enlace sep | Registros con mes duplicado | Veredicto |
|---|---|---|---|
| primer desembolso + género + ingreso + antig. SF | 80.8 % | 149 | **la que usamos** |
| sin INGRESO | 84.1 % | 101,778 | demasiadas colisiones |
| + EDAD | 74.5 % | 11,007 | EDAD cambia (cumpleaños) |
| primer desembolso + género + EDAD | 80.0 % | 141,467 | colisiones |

- **Quien desembolsa tiende a salir del panel al mes siguiente.** Entre los registros sin continuación, el
  TARGET es 60.2 % (jul→ago) y 45.1 % (ago→sep), frente a 13–23 % de los que siguen. La presencia al mes
  siguiente según TARGET: 0.87 vs 0.55 (may), 0.86 vs 0.54 (jun), 0.92 vs 0.68 (jul), 0.87 vs 0.54 (ago).
  **No se puede usar para predecir** (no hay corte de octubre).

### 3.2 La etiqueta de julio está contaminada

| Evidencia | Valor |
|---|---|
| Tasa de julio | 28.4 % vs 18–19 % en los otros meses |
| AUC de la etiqueta del mes anterior, sola | may→jun 0.563 · jun→jul 0.568 · **jul→ago 0.817** |
| Tasa en agosto según julio | julio = 1 → 62.5 % · julio = 0 → 6.1 % |
| Etiqueta del mes m vs salto del saldo RCC en el corte m+2 (prueba independiente) | may 0.710 · jun 0.741 · **jul 0.629**. Con `SALDO_CONSUMO_PROM`: 0.728 · 0.754 · **0.607** |

**Conclusión:** la etiqueta de julio mezcla desembolsos de agosto **y de septiembre** (septiembre es la
etiqueta de agosto). Consecuencias:
- Validar en agosto entrenando con julio **filtra la respuesta**. Así medimos AUC falsos de 0.784 (may–jul → ago),
  0.800 (jun–jul → ago) y **0.811 (solo julio → ago)**, contra 0.720 honesto. Es probable que otros equipos estén
  validando así.
- **Julio limpio:** se entrena con julio, pero con peso 0 en los casos ambiguos (julio = 1 y agosto = 1: puede
  ser solo el desembolso de septiembre).
- La etiqueta de julio **nunca** se usa como historia del cliente.

### 3.3 El RCC viene con un mes de rezago

`SALCAP_TOT_RCC(corte m) = SALDO_VIGENTE(corte m−1)` cuando `SOW_ENT` = 100. Un desembolso hecho en el mes m
se ve en el RCC del corte m+2.

### 3.4 Septiembre→octubre se comporta "normal"

Lo comprobamos en Kaggle: con peso fuerte a la etiqueta de agosto el público cae a **0.678**; con peso leve sube a 0.722.
El artefacto de julio **no** se repite en la prueba.

---

## 4. Validación (cómo medimos sin engañarnos)

- **CV honesta** (`src/hcv.py` y `src/models.py`):
  - Se valida en **agosto**, con 3 folds por cliente (`FOLD` = hash del `CLIENT_ID` mod 3).
  - Los clientes de cada fold de validación se **excluyen del entrenamiento en todos los meses**: el modelo no puede memorizar al cliente.
  - Se entrena con may + jun + julio limpio.
- **Calibración frente a Kaggle:** la CV sale ~0.001 por encima del público, estable en 7 envíos (0.7222 vs 0.7217; 0.7256 vs 0.7245; 0.7263 vs 0.7251).
- **Piso de ruido** (bootstrap sobre las predicciones de agosto):

| | Público (30 %) | Privado (70 %) |
|---|---|---|
| Variación del AUC de un modelo | ±0.0043 | ±0.0027 |
| Variación de la **diferencia** entre 2 modelos parecidos | ±0.0009 | ±0.0005 |

- **Regla para aceptar un cambio** (tomada del método del equipo PUCP):
  1. Sube la CV ≥ +0.0005.
  2. Sube en los 3 folds.
  3. **Aporta al ensamble**: `python ens_eval.py <oof_nuevo>` da el aporte con IC95 por bootstrap.

  El público **solo confirma**; no se decide con él.

---

## 5. Pipeline y features

| Paso | Archivo | Qué hace |
|---|---|---|
| Enlace | `src/link.py` | `load()` une train y prueba y crea `M` (0 = may … 4 = sep). `link()` crea `CLIENT_ID` |
| Features v1 | `src/features.py` | **Originales.** **Ratios:** `DEUDA_INGRESO`, `SALDOENT_INGRESO`, `CONSUMO_INGRESO`, `TARJ_INGRESO`, `SALDO_DEUDA_FUERA`, `SALDO_SOBRE_TICKET`, `TICKET_INGRESO`, `PLAZO_ORI_MESES`, `PLAZO_RESTANTE`, `FRAC_PLAZO`, `CUOTAS_RESTANTES_RATIO`, `DESEM_POR_ANIO`, `MESES_ACTIVO_RATIO`, `CV6_12`, `SD6_SALDO`, `TASA_SPREAD`, `CMAC_DELTA3M`, `DIA_PRIMER_DES`, `ANT_ENT_SF`, `CALIF` (número de la calificación). **Panel:** `PRESENT_PREV`, `GAP_PREV`, `N_APARICIONES_PREV`, deltas `D1_*` (19 variables vs el mes anterior) y `D2_*` (4 variables vs 2 meses), `NUEVO_CRED_ENT`, `PCT_D1_SALCAP`. Los `TARGET_*` / `MESES_DESDE_POS` se calculan, pero **no entran al modelo** (incluyen julio) |
| Features v2 | `src/features2.py` | `NENT_FUERA`, `DEUDA_FUERA_INGRESO`, `DEUDA_FUERA_POR_ENT`, `TARJ_POR_ENT`, `CONSUMO_SHARE`, `CONVENIO_SHARE`, `CUOTA_EST`, `CUOTA_INGRESO`, `MONTO_INGRESO`, `INC_INGRESO`, `CONS_ENT_RATIO`, `TARJ_ENT_RATIO`, `RATIOSALDO_DESV`, `EDAD_ANTSF`, `SALDO_REST_PCT`, y `HMAX_` / `HMIN_` / `HDEV_` (máximo, mínimo y desvío vs la media histórica del cliente) de 5 variables RCC |
| Features v3 | `src/features3.py` | Historia de etiquetas **limpias** (solo may, jun y ago; julio nunca): `LC_N`, `LC_SUM`, `LC_MEAN`, `LC_LAST`, `LC_LAST_GAP`, `LC_LAST1`. Cobertura en la prueba: 85.4 % (80.8 % con la etiqueta de agosto) |
| Modelos | `src/models.py` + `src/final.py` | LightGBM: lr 0.02, 15 hojas, `min_child_samples` 1000, `feature_fraction` 0.5, L2 50. XGBoost: eta 0.02, profundidad 5, `min_child_weight` 50. CatBoost: lr 0.04, profundidad 6, L2 10. Pesos: julio ambiguo = 0 |
| Ensamble | `src/blend.py` | Promedio simple en escala logit; redondea a 6 decimales |
| Todo junto | `src/run_all.py` | `python run_all.py` (principal) o `python run_all.py v2` (cobertura) |

**Receta del envío principal** (130 features v3; v2_lgbx usa las 124 de v2):

| Miembro | Iteraciones | Semillas | Features | Parámetros extra |
|---|---|---|---|---|
| v3_lgb | 1400 | 3 | v3 | — |
| v3_lgbx | 1450 | 3 | v3 | extra_trees, 31 hojas, mcs 500 |
| v3_xgb | 1230 | 3 | v3 | — |
| v3_cat | 880 | 3 | v3 | — |
| v2_lgbx | 1550 | 3 | v2 | extra_trees, 31 hojas, mcs 500 |

Las iteraciones salen de la media de la CV × ~1.15, porque el modelo final entrena con más datos.

---

## 6. Historial de envíos a Kaggle

| Envío | CV | Público | Qué es | ¿Elegible como final? |
|---|---|---|---|---|
| sub01_lgb_reg_noJul | 0.7222 | 0.721659 | LightGBM regularizado, sin julio, features v1 | no (decimales) |
| sub02_lagNormal | — | 0.722186 | sub01 + peso leve a la etiqueta de agosto | no |
| sub03_lagFuerte | — | 0.677692 | sub01 + peso fuerte a la etiqueta de agosto | no (malo) |
| sub04_ens3_lag | 0.7256 | 0.724514 | LGB + XGB + Cat, features v2, julio limpio, + peso leve | no |
| sub04_ens3 | 0.7256 | 0.724294 | igual, sin peso leve | no |
| sub05_ens5_lag | 0.7263 | 0.724784 | 5 modelos v3 + peso leve (sobra) | no |
| sub05_ens5 | 0.7263 | 0.725135 | 5 modelos, features v3 | no (decimales) |
| **sub06_ens5_6dec** | **0.7263** | **0.725135** | = sub05 con 6 decimales (`run_all.py`) | **sí, PRINCIPAL** |
| **final_v2** | ~0.7256 | 0.724686 | 4 modelos sin historia de etiquetas (`run_all.py v2`) | **sí, COBERTURA** |

Los CSV están en `subs/`.

---

## 7. Registro completo de experimentos (**NO repetir**)

### 7.1 Primeros pasos: validación con fuga (lo que NO hay que hacer)

| Experimento | AUC | Lección |
|---|---|---|
| LGB base, entrena may–jul, valida ago (sin agrupar) | 0.784 | **falso**: memoriza al cliente con la etiqueta de julio |
| Igual + features de panel | 0.749 | |
| LGB base, entrena may–jun, valida ago | 0.720 | honesto |
| LGB base, entrena solo julio, valida ago | 0.811 | prueba de la fuga |
| LGB base, entrena jun–jul, valida ago | 0.800 | idem |
| LGB base, entrena may–jun, valida jul | 0.739 | |

### 7.2 CV honesta: features y uso de julio

Primeras corridas: lr 0.05, 63 hojas, y la columna `FOLD` se coló como feature (ruido, sin fuga; corregido después).

| Experimento | CV |
|---|---|
| base, entrena may–jul | 0.7187 |
| base, entrena may–jun | 0.7197 |
| base + deltas, may–jul | 0.7163 |
| base + deltas, may–jun | 0.7206 |
| base + deltas, julio con peso 0.5 | 0.7175 |
| Regularizado (15 hojas, mcs 1000), may–jun, lr 0.05 / **0.02** / 7 hojas | 0.7216 / **0.7222** / 0.7214 |
| **Julio limpio** (v1) | **0.7244** (+0.0022) |
| XGBoost v1, may–jun | 0.7224 |
| **Features v2** + julio limpio: LGB / XGB / CatBoost | **0.7250** / 0.7249 / 0.7242 |
| v2 con los ambiguos de julio a peso 0.5 | 0.7242 (peor) |
| Ensamble v2 (LGB + XGB + Cat) | 0.7256 |

### 7.3 Ajuste de hiperparámetros de LightGBM (v2, julio limpio)

| Config | CV |
|---|---|
| referencia (15 hojas, mcs 1000, ff 0.5) | 0.72501 |
| 31 hojas, mcs 500, ff 0.4, L2 20 | 0.72521 |
| 63 hojas, mcs 2000, ff 0.4, lr 0.01 | 0.72524 |
| ff 0.3, mcs 1500 | 0.72500 |
| **extra_trees**, 31 hojas, mcs 500 | **0.72561** |

### 7.4 Features v3 (historia limpia) y ensamble final

| Experimento | CV |
|---|---|
| LGB v3 | 0.72545 |
| LGB extra-trees v3 | 0.72556 |
| XGB v3 | 0.72545 |
| CatBoost v3 | 0.72424 |
| **Ensamble de 5** (lgb, lgbx, xgb, cat v3 + lgbx v2) | **0.72629** |

La CV no puede medir bien el valor de v3. En agosto la historia tiene mínimo 2 meses de antigüedad (julio
excluido), mientras que en la prueba el 81 % tiene la etiqueta del mes anterior.

### 7.5 Ideas probadas que NO pasaron

| Idea | Resultado medido | Por qué falla |
|---|---|---|
| Ajuste manual por la etiqueta del mes anterior (estimado en may→jun) | +0.001 en jun; público +0.0005 sobre sub01 | Sirvió antes de v3; con v3 empeora (0.7248 vs 0.7251) |
| Peso fuerte a la etiqueta de agosto | público 0.678 | sep→oct es "normal" |
| Regresión logística por tramos (scorecard), C = 0.005 / 0.01 / 0.02 / 0.1 | 0.7171 / 0.7159 / 0.7146 / 0.7131. Aporte al ensamble con peso 0.1: −0.00003, IC [−0.00016, +0.00010] | Ve lo mismo que los árboles, peor |
| Pesos Caruana (selección greedy) | 0.72631 vs 0.72629 (promedio simple) | El promedio simple ya está balanceado |
| CatBoost profundidad 8, lr 0.03, L2 20 | 0.72474 solo. Aporte: +0.00005, IC [−0.00008, +0.00017] | Ruido |
| Modelo que predice "sale del panel el mes siguiente" | 0.609 | Salir depende sobre todo de que el crédito termine |
| Ajuste manual sobre el modelo con v3 (sub05b) | público 0.7248 vs 0.7251 | Duplica la historia |

### 7.6 Lo que se descartó sin probar (y por qué)

| Idea | Por qué no |
|---|---|
| Pseudo-etiquetas con la prueba | El equipo PUCP midió aporte 0.0000; además entrena con las entradas de la prueba |
| Redes neuronales profundas | En datos tabulares de este tamaño los árboles dominan |
| Usar "sale del panel" como feature | Requiere el corte de octubre (no existe) |

### 7.7 M1 (enlace de clientes) y M2 (10 semillas), 3 dic

#### M1: enlace de clientes (ACEPTADO)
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

#### M2: 10 semillas en vez de 3
Entrenado con 10 semillas por modelo (final_m1.csv). No se puede medir en CV con este esquema;
estimado del documento: +0.0001 a +0.0003.

#### M3: Optuna (PENDIENTE)
Script listo: exp_optuna.py (solo LightGBM: lgb y lgbx). XGBoost no esta incluido.

#### Reproducir
Desde src_m1/:  python run_all.py   ->  subs/final_m1.csv  (usa work_m1/, no toca work/).
El CSV entregado se entreno en Linux con 2 hilos; al repetirlo con otros hilos puede variar levemente.

CSV: `subs/final_m1.csv` (10 semillas). Aun sin puntaje publico.

### 7.8 M1 + v4 (4 dic)

Combina la correccion de enlace (M1: fin de mes en oracle_anchor + link_m1.py) con la variante v4 de Lucia
(features4.py: historia extra; julio.py: etiqueta suave de julio y recencia).

CV honesta (agosto, mismos registros y mismos folds de referencia), ensamble de 5 en logit:

| Version | CV | Folds |
|---|---|---|
| sub06 (actual) | 0.72628 | 0.72653 / 0.72618 / 0.72627 |
| v4 sola | 0.72690 | 0.72704 / 0.72648 / 0.72727 |
| M1 sola (final_m1) | 0.72811 | 0.72684 / 0.72907 / 0.72844 |
| **M1 + v4** | **0.72863** | **0.72757 / 0.72911 / 0.72921** |

M1+v4 contra M1: +0.00051, IC95 [+0.0001, +0.0009]; sube en los 3 folds (en el segundo casi nada).
Contra sub06: +0.0023, IC95 [+0.0016, +0.0034].

Por modelo, v4 sola (antes -> despues): lgb .72545->.72591, lgbx .72556->.72675, xgb .72529->.72597,
cat .72414->.72483, v2x .72561->.72545.
Sobre M1: lgb .72564->.72650, lgbx .72618->.72667, xgb .72598->.72703, cat .72741->.72742, v2x .72563->.72605.

Cautela: en M1, casi toda la mejora por modelo viene de CatBoost; en LightGBM solo +0.0002 (coincide con la
prueba de Lucia con un modelo sustituto). Confirmar con el puntaje publico.

Reproducir: copiar esta carpeta como src_m1v4/ en la raiz y correr  python run_all.py v4  ->  subs/final_m1v4.csv
(3 semillas, usa work_m1v4/). Entrenado en Linux con 2 hilos; con otros hilos puede variar levemente.

CSV: `subs/final_m1v4.csv`. Sin puntaje publico al escribir esto.

### 7.9 CatBoost adicionales sobre M1+v4 (4 dic)

| Ensamble | CV | Publico |
|---|---|---|
| M1+v4 (5 modelos, final_m1v4 = sub07) | 0.72863 | 0.727028 |
| + CatBoost prof. 4 (final_m1v4c = sub08) | 0.72918 | 0.727171 |
| + 3 CatBoost: prof. 4, 5 y 6 (final_m1v4cc) | 0.72937 | no enviado solo (base de sub09) |

No sumaron al ensamble (no repetir): LGB 7 hojas, XGB prof. 3, XGB lossguide, LGB ff 0.25, LGB extra-trees 63 hojas.
Codigo: src_m1v4/ -> run_all.py v4, final_catd4.py, final_cats.py.

---

## 8. Qué se aprendió del documento del equipo PUCP (otra competencia)

Era otra tarea (clima, redes 2D): **su código no se reutiliza**. Adoptamos su método:
- Aceptar un cambio por su **aporte al ensamble**, con IC por bootstrap.
- Medir el piso de ruido antes de decidir.
- No elegir las finales por el público.
- Buscar **información nueva** y no otra forma de mirar lo mismo: un miembro de otra familia (su ridge) les sumó.
  Aquí lo probamos con la logística, y no sumó.

---

## 9. Qué podría mejorar de verdad (pendiente, ordenado por valor esperado)

| # | Idea | Detalle | Ganancia *estimada* | Esfuerzo | Riesgo |
|---|---|---|---|---|---|
| **M1** | **Mejorar el enlace de clientes** (80.8 % → meta 90–95 %) | La historia del cliente duplica la tasa de desembolso (31.5 % vs 15.8 %), y entre 15 % y 20 % de los registros la pierden. La llave incluye `INGRESO`, que el banco actualiza cuando el cliente pide un crédito: justo los positivos. **Cómo:** en `link()` de `src/link.py`, 2.º pase solo para los registros que no enlazaron con el mes anterior. Candidatos con la misma fecha de primer desembolso + `GENERO` + (`ANTIGUEDAD_SF` − mes) e ingreso distinto; desempatar con `TICKET_PROMEDIO_DESEM_ENT_ULTTOTAL`, `MONTO_DESEMBOLSADO_ENT`, `PLAZO_MESES_MIN_ORI`, `NRO_DESEMBOLSOS_ENT_ULT60M` iguales y `EDAD` ±1; aceptar solo emparejamientos **únicos** | **+0.0005 a +0.002** | 2–3 h | bajo, si se valida |
| M2 | 10 semillas por modelo (hoy 3) | menos varianza | +0.0001 a +0.0003 | 45 min de cómputo | ninguno |
| M3 | Optuna sobre LightGBM y XGBoost con la CV honesta (40–60 pruebas) | nunca se hizo una búsqueda sistemática | +0.0003 a +0.001 | 2 h | sobreajustar la CV |
| M4 | Iteraciones del modelo final 1.4× (hoy 1.15×) | el final entrena con ~2× datos | 0 a +0.0005 | 30 min | no se puede validar |
| M5 | Etiqueta de julio de los clientes de **prueba** ("desembolsó en agosto" = julio 1 y agosto 0) | es información pasada legítima | desconocida | 1 h | **alto**: no se puede validar; **no hacer** salvo idea nueva |

**Cómo validar M1** (pasos exactos):
1. Medir el enlace nuevo: `python link.py` imprime el % de enlace por mes. Comprobar que no aparezcan meses duplicados por cliente.
2. Regenerar features: `python features.py && python features2.py && python features3.py`.
3. CV: `python exp_v3.py lgb` → comparar contra **0.72545** (`oof_v3_lgb`). Luego `python exp_v3.py lgbx`, `xgb`, `cat`.
4. Aporte al ensamble: armar el ensamble con los OOF nuevos y compararlo con **0.72629** usando `ens_eval.py`.
5. Si pasa la regla de la sección 4 → actualizar `run_all.py`, generar el CSV y pasárselo a Kevin para enviarlo.

**Expectativa honesta:** los 4 primeros del público están dentro del ruido. M1 es la única idea con potencial de
"salto"; M2–M4 son décimas. No reaccionar a cambios del público.

---

## 10. Tareas de Fabiana (por prioridad)

### A. Cumplimiento (hoy)
1. **Unirse al equipo de Kaggle:** Kevin la invita desde la pestaña *Team* y ella acepta. Así el repo privado no rompe la regla de compartir código.
2. **Confirmar la inscripción del equipo** (2–4 integrantes) en https://data-league-2026.web.app/.
3. Recordarle a Kevin que marque **`sub06_ens5_6dec` y `final_v2`** como finales antes del viernes a las 6 p.m.
   (competencia → *Submissions* → *Select*). Los sub01–sub05 **no** se pueden elegir: no tienen 6 decimales.

### B. Presentación del sábado (lo que decide el premio)

**Semifinal técnica** (jurado técnico, ~10 min). Hilo sugerido:
1. El problema: a quién llamar primero.
2. **Hallazgo 1:** el panel oculto (cómo lo reconstruimos con `MONTHS_BETWEEN`).
3. **Hallazgo 2:** la fuga en julio, con la evidencia de la sección 3.2. "Con fuga daba 0.81; el real es 0.72."
4. La validación honesta y que coincida con Kaggle.
5. Qué aportó cada paso (sección 7).
6. El piso de ruido: por qué no perseguimos el público.

**Final ejecutiva** (jurado de negocio). Curva de captura medida con las predicciones honestas de agosto (tasa base 19.4 %):

| Si el banco llama al top… | capta este % de los desembolsos | éxito por llamada | vs al azar |
|---|---|---|---|
| 5 % | 13.9 % | 54.0 % | 2.8× |
| 10 % | 24.7 % | 47.9 % | 2.5× |
| 20 % | 41.6 % | 40.3 % | 2.1× |
| 30 % | **55.0 %** | 35.5 % | 1.8× |
| 40 % | 66.3 % | 32.1 % | 1.7× |
| 50 % | 75.7 % | 29.3 % | 1.5× |

> "Llamando a 3 de cada 10 clientes, el banco capta más de la mitad de los desembolsos.
> Si llama solo al 10 %, una de cada dos llamadas termina en desembolso."

Para reforzarla: el costo por desembolso captado vs llamar al azar, las variables que más pesan (entidades con
deuda, uso de tarjetas, historia del cliente) y la recomendación de reentrenar cada mes.

**Construcción del sábado** (9 a.m.–3 p.m.): tener el repo clonado, el entorno instalado y `run_all.py` corrido una vez.

### C. Mejorar el modelo (si tiene tiempo y una PC potente)
- **M1** con los pasos de la sección 9, luego M2.
- Antes de probar cualquier cosa, revisar la sección 7 para no repetir.
- Todo resultado nuevo, bueno o malo, se anota en la sección 7 de este documento.

---

## 11. Cómo correr el proyecto

```
git clone https://github.com/KevinPinto123/HACKATON_DATA_LEAGUE.git
cd HACKATON_DATA_LEAGUE
pip install -r requirements.txt
cd src
python run_all.py          # extrae la data si falta -> subs/final_ens5.csv (principal)
python run_all.py v2       # -> subs/final_v2.csv (cobertura)
```

| Requisito / paso | Detalle |
|---|---|
| Python **3.11 o superior** | Probado con 3.13.7 (Windows 11). Con 3.10 o menos, `requirements.txt` no instala |
| Acceso al repo | Kevin la agrega como colaboradora (repo privado) |
| Data | Ya viene en `data/reto1_datos.zip`; `run_all.py` la extrae sola. También se puede bajar de Kaggle (*Data* → *Download All*) |
| Primera corrida | `run_all.py` genera las features en `work/` (las necesitan los experimentos). ~15 min con 32 hilos; en laptop, 30–60 min |
| Comprobación | `subs/final_ens5.csv` debe salir **idéntico** a `subs/sub06_ens5_6dec.csv`. Verificado en un clon limpio |
| Comparar mejoras | `work/oof_*.parquet` trae las predicciones de validación de todos los modelos probados. `python ens_eval.py <nombre>` mide el aporte contra el ensamble actual sin re-entrenar |
| Envíos | Solo Kevin envía (CLI de Kaggle configurada en su PC) |

---

## 12. Mapa de archivos

| Archivo | Estado | Qué es |
|---|---|---|
| `RESUMEN_PROYECTO.md` | vigente | este documento (maestro) |
| `ESTADO_RETO1.md` | histórico | bitácora anterior |
| `REPRODUCIR.md`, `requirements.txt` | vigente | reproducción |
| `data/reto1_datos.zip` | vigente | la data de la competencia |
| `bases/` | vigente | bases oficiales y guía del reto (PDF) |
| `src/run_all.py` | vigente | pipeline completo |
| `src/link.py`, `features.py`, `features2.py`, `features3.py` | vigente | enlace y features |
| `src/final.py`, `blend.py` | vigente | entrenamiento final y ensamble |
| `src/hcv.py`, `models.py` | vigente | CV honesta |
| `src/exp_f2.py`, `exp_v2models.py`, `exp_tune.py`, `exp_v3.py`, `exp_more.py`, `logit.py`, `ens_eval.py` | vigente | experimentos de las secciones 7.2–7.5 |
| `src/cv.py`, `exp1.py`, `exp2.py`, `predict.py`, `lagadj.py` | **antiguo** | primeros experimentos. `cv.py` y `exp1.py` validan **con fuga** (7.1): **no usar para decidir** |
| `subs/` | vigente | todos los CSV enviados + `final_ens5.csv` / `final_v2.csv` |
| `work/oof_*.parquet` | vigente | predicciones de validación de agosto por modelo |

### 7.10 Regla de INGRESO (sub09) y puntajes del 4 dic

- Regla (`src_m1v4/regla_ingreso.py`, idea de Lucía): si `D1_INGRESO` existe y es distinto de 0, `P = 0.90 + 0.09*P`. Usa solo el corte actual y el anterior.
- Tasa de desembolso de esas filas (mayo-agosto, con etiqueta): junio 94.4 % (125 filas), julio 93.8 % (160), agosto 89.0 % (145); el resto 18-28 %. En prueba: 155 filas.
- Se definió y midió con los meses etiquetados, no con el puntaje público.
- CV agosto sobre el ensamble de 8: 0.72937 -> 0.72965 (+0.00028), sube en los 3 folds.
- Público: sub06 0.725135 | sub07 (final_m1v4) 0.727028 | sub08 (final_m1v4c) 0.727171 | sub09 (final_m1v4cc + regla) 0.727921.
- La mejora pública (+0.0008) es mayor que la de CV (+0.0003): parte puede ser ruido.

Reproducir sub09 desde `src_m1v4/`:

    python run_all.py v4
    python final_catd4.py
    python final_cats.py
    python regla_ingreso.py final_m1v4cc

### 7.11 Verificación final y pruebas del 4 dic (tarde, Kevin)

- **Reproducción:** clon limpio de `m1-enlace` en Windows (32 hilos), con los 4 comandos de arriba. El CSV no sale
  idéntico bit a bit (se entrenó en Linux con 2 hilos), pero la correlación de rangos con sub09 es 0.99993. Enviado
  como **sub10: público 0.727852**, frente a 0.727921 de sub09 (diferencia de ruido). **El código de sub09 es reproducible.**
- **Optuna sobre lgbx** (`work_m1v4/optuna_lgbx.csv`): la mejor zona (min_child ~210, feature_fraction ~0.75) sube
  el modelo solo de 0.7267 a 0.7287. Pero en el ensamble de 8 + regla suma solo +0.0001 (0.72965 a 0.72973–0.72978),
  y con algunos pesos baja en el fold 1. **No pasa la regla: no se usa.**
- **Regla con otros cambios del perfil** (estado civil, vivienda, educación): casi nunca cambian (0–17 por mes). Sin señal.
- **Registros sin enlazar con un candidato de ingreso distinto:** 50–66 por mes, con tasa normal (17–28 %).
  El segundo pase de `link_m1.py` ya captura todos los casos reales.

### 7.12 Red neuronal (final_nn = sub11, Fabiana)

- `src_m1v4/nn_final.py` (requiere `pip install torch`): ensamble de redes pequeñas con codificación por tramos de cuantiles, 2 tamaños x 3 semillas.
- Mezcla en logit: 0.7 árboles (final_m1v4cc) + 0.3 red, y luego la regla de INGRESO.
- CV agosto: ensamble + regla 0.72965 -> 0.73063, sube en los 3 folds (0.72535/0.73440/0.72929 -> 0.72729/0.73521/0.72944).
- La variante y el peso se eligieron con esa misma validación, así que la ganancia real puede ser algo menor.

Reproducir desde `src_m1v4/`: `python run_all.py v4`, `python final_catd4.py`, `python final_cats.py`, `python nn_final.py`.
- **Público: sub11 0.728819** (sub09: 0.727921). Código en el commit e7f0474; `final_nn.csv` del repo = sub11, idéntico.

- **sub12 (final_nn_p40): público 0.728921.** Es la misma red con peso 0.4 en vez de 0.3; verificado en las 68,248 filas
  (diferencia máxima 0.000001). CV 0.73067 (medida por Fabiana) contra 0.73063: empatados. Reproducir: igual que sub11,
  con `python nn_final.py 0.4` al final.

**Finales (4 dic, 5:55 p.m.):** sub12_nn_p40, sub11_nn y sub09_m1v4cc_regla.

### 7.13 Resultado privado y MVP (4 dic, noche)

- **Ranking privado: #4 con 0.733746** (#1 0.734547). Por envío: sub13 0.733775, sub11 0.733746, sub12 0.733736, sub10 0.733164, sub09 0.733152, sub08 0.732457.
- Modelo final en agosto (68,514 clientes no vistos, tasa 19.4 %): top 10 % = 48.4 % de éxito y 25.0 % de los créditos; top 30 % = 36.0 % y **55.8 %**. Predicho y real casi iguales en los 10 grupos.
- Sesgo (sin la regla de ingreso): en el top 30 % entra el 31.3 % de las mujeres y el 29.1 % de los hombres (tasa real 19.2 % y 19.5 %); mayores de 60: 18.8 % (tasa real 15.0 %).
- **PREVIA**: [previa/README.md](previa/README.md). Demo con clientes ficticios: https://previa-demo.vercel.app. La versión con la cartera real (`previa/local/PREVIA.html`) no se publica ni se comparte.
- Guía de Hillary: `python docs/hacer_guia.py`.
