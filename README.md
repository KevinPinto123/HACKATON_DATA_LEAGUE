# Data League 2026 · Reto 1 — Anticipa quién tomará un crédito (equipo Wiskiti)

Modelo que estima la probabilidad de que cada cliente reciba un desembolso de **crédito de consumo en octubre 2025**, a partir del corte de septiembre. Con él se construyó **PREVIA**, la lista mensual de clientes ordenada por esa probabilidad.

## Métrica y resultado

- **Métrica del reto: ROC-AUC** sobre la etiqueta oculta de octubre (la calcula Kaggle).
- **Puntaje en el ranking privado: 0.733746 (puesto 4)**, del envío `subs/sub11_nn.csv` (árboles + red neuronal al 30 % + regla de ingreso). Público: 0.728819.
- Nuestras 3 finales marcadas en Kaggle (el ranking toma la mejor): `sub11_nn` 0.733746 · `sub12_nn_p40` (red al 40 %) 0.733736 · `sub09_m1v4cc_regla` (sin red) 0.733152.
- Validación propia (agosto, 3 folds por cliente): 0.7306 con red al 30 % (0.7307 con red al 40 %).
- El código genera `subs/final_nn.csv` y `subs/final_nn_p40.csv`, **idénticos fila por fila** a `sub11_nn.csv` y `sub12_nn_p40.csv` (diferencia máxima 0.0 en las 68,248 filas; se comprueba en `notebooks/02_comprobacion_envio_final.ipynb`). La red corre en CPU y en otra computadora puede variar en los últimos decimales (no en el orden de la lista).

## Estructura del repositorio

| Carpeta / archivo | Contenido |
|---|---|
| `data/` | **Vacía.** Aquí se copian `entrenamiento.csv` y `prueba.csv` (y `plantilla_envio.csv`). No se suben al repo |
| `notebooks/` | Análisis y pruebas: `01_exploracion_datos.ipynb` (tasas por corte, ID que cambia, nulos) y `02_comprobacion_envio_final.ipynb` (formato y coincidencia del envío) |
| `src/` | Primera versión del pipeline (envíos sub01–sub06): enlace de clientes, variables, modelos y predicción |
| `src_m1/` | Versión intermedia con el enlace de clientes corregido |
| `src_m1v4/` | **Modelo final**: preparación, 8 árboles, red neuronal, regla de ingreso y predicción. `reproducir_final.py` lo arma todo |
| `subs/` | Todos los envíos a Kaggle (`subNN_*.csv`) y los CSV que genera el código (`final_*.csv`) |
| `work/`, `work_m1v4/` | Intermedios: solo se suben las predicciones de validación (`oof_*.parquet`); lo demás se regenera |
| `models/` | No se incluye: los modelos se reentrenan con los scripts (opcional según las bases) |
| `previa/` | PREVIA, el MVP: app en un solo HTML. Demo con clientes ficticios (funciona en celular; botón «Entrar con la cuenta demo»): https://previa-demo.vercel.app ([detalle](previa/README.md)) |
| `presentacion/`, `landing/`, `docs/` | Presentación, página del producto (https://previa-landing-nine.vercel.app) y guía de la presentación |
| `bases/` | Bases oficiales de la competencia |
| `requirements.txt` | Librerías y versiones |
| `REPRODUCIR.md`, `RESUMEN_PROYECTO.md`, `ESTADO_RETO1.md` | Detalle de cada paso, resumen del proyecto y bitácora técnica |

## Datos: dónde colocarlos

Los datos son de la competencia (Kaggle, *Data League 2026 · Reto 1: Anticipa quién tomará un crédito*) y **no están en el repositorio**. Descarga estos archivos y cópialos en `data/`:

```
data/entrenamiento.csv      # 272,730 filas: cortes de mayo a agosto 2025, con TARGET
data/prueba.csv             # 68,248 filas: corte de septiembre 2025, sin TARGET
data/plantilla_envio.csv    # formato del envío: ID_REGISTRO, PROBABILIDAD
data/diccionario.xlsx       # (opcional) descripción de las variables
```

Si falta alguno, `run_all.py` se detiene con un mensaje que dice cuál.

## Cómo reproducir el envío elegido, paso a paso

Requisitos: Python 3.11 o superior (probado con 3.13) y solo CPU.

```bash
git clone https://github.com/KevinPinto123/HACKATON_DATA_LEAGUE.git
cd HACKATON_DATA_LEAGUE

python -m venv .venv && source .venv/bin/activate     # en Windows: .venv\Scripts\activate
pip install -r requirements.txt                       # librerías y versiones fijas

# 1. copiar los CSV a data/ (ver sección anterior)

# 2. generar el modelo final -> subs/final_nn.csv (= sub11) y subs/final_nn_p40.csv (= sub12)
python src_m1v4/reproducir_final.py

# 3. comprobar que coincide con el envío de Kaggle: abrir y ejecutar
jupyter nbconvert --to notebook --execute --inplace notebooks/02_comprobacion_envio_final.ipynb
```

`reproducir_final.py` corre en orden `run_all.py v4` (enlace de clientes, variables y 5 modelos de árboles), `final_catd4.py` y `final_cats.py` (3 CatBoost más) y `nn_final.py` (red neuronal + regla de ingreso) con peso 30 % (`final_nn.csv`, sub11) y 40 % (`final_nn_p40.csv`, sub12).

Qué hace el modelo: 8 árboles (promedio en logit) + red neuronal 30 % + regla de ingreso (si el cliente actualizó su ingreso, `p = 0.90 + 0.09·p`). Todas las semillas están fijas. Más detalle en [REPRODUCIR.md](REPRODUCIR.md) y [RESUMEN_PROYECTO.md](RESUMEN_PROYECTO.md).

## Notebooks

```bash
pip install -r requirements.txt
cd notebooks && jupyter nbconvert --to notebook --execute --inplace 01_exploracion_datos.ipynb
```

Ambos leen de `../data/` y `../subs/`; ejecutar desde `notebooks/`.

## Cómo trabajar en el repo

```bash
git pull                         # siempre antes de empezar
git checkout -b mi-cambio        # una rama por tarea
git add <archivos> && git commit -m "qué cambié"
git push -u origin mi-cambio     # y abrir un Pull Request hacia main
```

**Nunca subir ni compartir** `previa/local/PREVIA.html` ni `previa/datos/clientes_real.js`: tienen la cartera real del reto. Ya están en `.gitignore`; no forzarlos con `git add -f`. La demo pública (`previa/demo/`) usa solo clientes ficticios.
