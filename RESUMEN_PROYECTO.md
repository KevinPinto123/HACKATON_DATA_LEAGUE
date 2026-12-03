# Data League 2026 · Reto 1 — Resumen del proyecto y pendientes

Para: **Fabiana** (y su asistente de IA, si lo usa). Estado al **jueves 3 de diciembre, madrugada (Lima)**.
Repositorio privado: no lo hagas público antes del cierre, porque describe la estrategia.

---

## 1. Dónde estamos (en 1 minuto)

- **Reto:** estimar la probabilidad de que cada cliente reciba un desembolso de consumo en octubre. Métrica ROC-AUC.
- **Kaggle:** el equipo es **Wiskiti**, **#2 público con 0.725135**. Arriba está DataTech con 0.725512 (+0.0004).
  Debajo: BLAD 26 0.724793 y Los hipergalácticos 0.724678.
- **Esa diferencia es ruido.** Medimos que, entre dos modelos parecidos, la diferencia varía ±0.0009 en el
  público (30 %) y ±0.0005 en el privado (70 %). Los 4 primeros están empatados en la práctica.
- **El top 10 no corre riesgo:** el puesto 10 está ~0.025 por debajo.
- **El premio no lo da Kaggle:** el top 10 pasa a la semifinal técnica y la final con jurado del **sábado 5** (FIEECS-UNI).
  Ahí pesa la presentación tanto como el modelo.
- **Fechas:** los envíos cierran el **viernes 4 a las 6:00 p.m. (Lima)**. Se eligen máximo 3 finales, con código
  reproducible y probabilidades con 6 decimales. Hay 10 envíos por día.

## 2. Qué se hizo (y cuánto aportó)

| # | Qué | Aporte | Archivo |
|---|---|---|---|
| 1 | **Descubrir el panel oculto.** Los IDs cambian cada mes, pero los clientes se repiten. `ANTIGUEDAD_PRIMER_DESEM_ENT` es un `MONTHS_BETWEEN` de Oracle, así que de ahí se reconstruye la fecha del primer desembolso. Con género, ingreso y antigüedad en el sistema, enlaza el 80–85 % de los clientes mes a mes | habilita los puntos 4 y 6 | `src/link.py` |
| 2 | **Detectar que la etiqueta de julio está contaminada.** Tasa 28 % vs 18–19 %; incluye desembolsos de septiembre. Si validas en agosto entrenando con julio, el AUC sale 0.78–0.81 **falso** | evita engañarnos | — |
| 3 | **Validación honesta:** valida en agosto, 3 folds por cliente, y excluye a los clientes de validación de todos los meses de entrenamiento. Coincide con Kaggle (CV ≈ público + 0.001) | confianza | `src/hcv.py`, `src/models.py` |
| 4 | Features v1: originales, ratios (deuda/ingreso, tarjeta/ingreso, plazo restante…), deltas mes a mes | base 0.7222 | `src/features.py` |
| 5 | **Julio limpio:** se entrena con julio, pero sin los ambiguos (julio = 1 y agosto = 1) | **+0.0022** | `src/models.py` |
| 6 | Features v2: deuda fuera de la entidad, tarjetas por entidad, máx./mín. históricos del cliente | +0.0006 | `src/features2.py` |
| 7 | Features v3: historia de etiquetas **limpias** del cliente (mayo, junio y agosto; julio nunca) | +0.0004 en CV (más en la prueba: el 81 % tiene la etiqueta de agosto) | `src/features3.py` |
| 8 | Ensamble de 5 modelos: LightGBM, LightGBM extra-trees ×2, XGBoost y CatBoost, 3 semillas cada uno | +0.0007 | `src/final.py`, `src/blend.py` |
| 9 | **Pipeline reproducible:** `run_all.py` regenera el envío **idéntico** (diferencia 0.0) en 15 min | requisito de las bases | `src/run_all.py`, `REPRODUCIR.md` |
| 10 | 6 decimales en todos los CSV | requisito de las bases | `src/blend.py` |

Evolución en Kaggle: 0.7217 → 0.7222 → 0.7245 → **0.7251**.

**Finales preparadas** (las dos con 6 decimales y reproducibles):
- `sub06_ens5_6dec`, público 0.725135: la principal (`python run_all.py`).
- `final_v2`, público 0.724686: la de cobertura, sin historia de etiquetas (`python run_all.py v2`).

## 3. Qué se probó y NO sirvió (no repetir sin una idea nueva)

| Idea | Resultado |
|---|---|
| Peso fuerte a la etiqueta de agosto | público 0.678: septiembre→octubre se comporta "normal" |
| Ajuste manual por la etiqueta de agosto sobre el modelo v3 | peor (0.7248): el modelo ya tiene esa información |
| Ambiguos de julio con peso 0.5 | peor (−0.0008) |
| Hiperparámetros de LightGBM (31 / 63 hojas, feature_fraction 0.3) | dentro del ruido |
| Regresión logística por tramos (scorecard) como miembro del ensamble | aporte ≤ 0 |
| Pesos óptimos del ensamble (Caruana) | +0.00002 (nada) |
| CatBoost más profundo (depth 8) | aporte +0.00005 (ruido) |
| Modelo que predice "el cliente sale del panel" | AUC 0.609 (no sirve) |

**Lectura:** con los datos tal como están enlazados hoy, **el modelo está saturado en CV ~0.7263**. Ya no se
mejora ajustando modelos. Para mejorar de verdad hace falta **más información**, y eso solo sale de
enlazar mejor a los clientes o de usar mejor su historia (sección 4).

## 4. Qué podría mejorar de verdad (ordenado por valor esperado)

Las ganancias son **estimadas**. **Regla para aceptar un cambio:** sube la CV ≥ +0.0005, sube en los 3 folds
y suma al ensamble (`src/ens_eval.py`, con intervalo de confianza por bootstrap). No decidir con el público.

| # | Idea | Por qué podría servir | Ganancia estimada | Esfuerzo | Riesgo |
|---|---|---|---|---|---|
| **M1** | **Mejorar el enlace de clientes** (hoy 80–85 % → meta 95 %) | Los registros que no enlazan pierden su historia, que es la señal más fuerte (la etiqueta del mes anterior tiene AUC 0.70 por sí sola). Hoy la llave incluye `INGRESO`, que el banco actualiza cuando el cliente pide un crédito, y justo esos son los positivos. Hacer un 2.º pase para los no enlazados: misma fecha de primer desembolso, mismo género y antigüedad en el sistema, ingreso distinto, desempatando por `TICKET_PROMEDIO_DESEM_ENT_ULTTOTAL`, `MONTO_DESEMBOLSADO_ENT`, `PLAZO_MESES_MIN_ORI` y `EDAD` (±1) | **+0.001 a +0.003** | 2–3 h | bajo si se valida |
| M2 | **10 semillas por modelo** en vez de 3 | Menos varianza; es gratis en riesgo | +0.0001 a +0.0003 | 45 min de cómputo | ninguno |
| M3 | **Optuna** sobre LightGBM y XGBoost con la CV honesta (40–60 pruebas) | No se hizo una búsqueda sistemática, solo 5 configuraciones | +0.0003 a +0.001 | 2 h de cómputo | sobreajustar a la CV si se prueban demasiadas |
| M4 | Iteraciones del modelo final | El final entrena con ~2× datos que la CV y hoy usa 1.15× las iteraciones de la CV. Probar 1.4× | 0 a +0.0005 | 30 min | no se puede validar bien |
| M5 | Usar la etiqueta de julio de los clientes de **prueba** ("desembolsó en agosto" = julio 1 y agosto 0) | Es información pasada legítima para septiembre | desconocida | 1 h | **alto**: en el entrenamiento no hay un equivalente limpio; no se puede validar |

**Recomendación:** M1 primero (es la única con potencial de "salto"), luego M2. M3 solo si sobra tiempo.
M5 no, salvo que alguien encuentre cómo validarla.

## 5. Lo que puede hacer Fabiana (por prioridad)

### A. Imprescindible (cumplimiento)
1. **Unirse al equipo de Kaggle.** Kevin la invita en la pestaña *Team* de la competencia y ella acepta.
   Las reglas de Kaggle prohíben compartir código en privado con quien **no** es del equipo, así que esto
   también protege este repositorio.
2. **Confirmar la inscripción del equipo** en https://data-league-2026.web.app/ (de 2 a 4 integrantes).
3. Recordarle a Kevin que **marque las 2 finales** (`sub06_ens5_6dec` y `final_v2`) antes del viernes a las 6 p.m.:
   competencia → *Submissions* → *Select*.

### B. La presentación del sábado (lo que decide el premio)
**Semifinal técnica** (jurado técnico, unos 10 min). Hilo sugerido:
1. El problema: a quién llamar primero.
2. **Hallazgo 1:** el panel oculto (cómo lo reconstruimos y qué permite).
3. **Hallazgo 2:** la fuga en la etiqueta de julio (cómo la detectamos con el RCC y por qué otros pueden estar sobreestimando).
4. La validación honesta y que coincida con Kaggle.
5. El modelo: ensamble de árboles, qué aportó cada paso (tabla de la sección 2).
6. El piso de ruido: por qué no perseguimos el público.

**Final ejecutiva** (jurado de negocio). El mensaje central sale de la curva de captura (predicciones honestas de agosto):

| Si el banco llama al top… | capta este % de los desembolsos | éxito por llamada | vs al azar |
|---|---|---|---|
| 5 % | 13.9 % | 54.0 % | 2.8× |
| 10 % | 24.7 % | 47.9 % | 2.5× |
| 20 % | 41.6 % | 40.3 % | 2.1× |
| 30 % | **55.0 %** | 35.5 % | 1.8× |
| 50 % | 75.7 % | 29.3 % | 1.5× |

> "Llamando a 3 de cada 10 clientes, el banco capta más de la mitad de los desembolsos.
> Si llama solo al 10 %, una de cada dos llamadas termina en desembolso."

Ideas para reforzarla: el costo por desembolso captado frente a llamar al azar, qué variables pesan más (uso de
tarjetas, número de entidades con deuda, historia del cliente) y la recomendación de reentrenar cada mes.

Prepararse también para la **construcción** del sábado (9 a.m.–3 p.m., en laptop): tener el repo clonado, el
entorno instalado y `run_all.py` corrido una vez en su máquina.

### C. Mejoras del modelo (si tiene tiempo y una máquina potente)
- **M1 (mejor enlace):** editar `src/link.py` (función `link`), regenerar con `features.py`, `features2.py`
  y `features3.py`, correr la CV con `src/exp_v3.py lgb`, comparar contra `v3_lgb` (0.72545) y evaluar el
  aporte con `src/ens_eval.py`.
- **M2 (10 semillas):** cambiar el `3` por `10` en la lista `MODELOS` de `src/run_all.py`.
- Cualquier cambio que pase la regla → enviarlo (Kevin tiene la CLI configurada) y agregarlo a este documento.

## 6. Cómo correr el proyecto

```
git clone https://github.com/KevinPinto123/HACKATON_DATA_LEAGUE.git
cd HACKATON_DATA_LEAGUE
pip install -r requirements.txt
# Copiar los 3 CSV de Kaggle (entrenamiento, prueba, plantilla_envio) en:
#   data-league-2026-reto-1-anticipa-quien-tomara-un-credito/
cd src
python run_all.py          # -> subs/final_ens5.csv (principal)
python run_all.py v2       # -> subs/final_v2.csv   (cobertura)
```

Los datos **no** están en el repo: pesan 137 MB y son de la competencia. Se descargan de Kaggle (pestaña *Data*).
Los scripts usan 32 hilos; en una laptop corren igual, solo más lento.

## 7. Mapa de archivos

| Archivo | Qué es |
|---|---|
| `RESUMEN_PROYECTO.md` | este documento |
| `ESTADO_RETO1.md` | bitácora técnica detallada (hallazgos, validación, historial completo) |
| `REPRODUCIR.md` | cómo reproducir los envíos paso a paso |
| `src/run_all.py` | pipeline completo, datos → CSV |
| `src/link.py`, `features*.py` | enlace de clientes y features |
| `src/final.py`, `blend.py` | entrenamiento final y ensamble |
| `src/hcv.py`, `models.py`, `exp_*.py`, `ens_eval.py`, `logit.py` | experimentación y CV honesta |
| `subs/` | CSV enviados a Kaggle |
| `bases/` | bases oficiales y guía del reto |
