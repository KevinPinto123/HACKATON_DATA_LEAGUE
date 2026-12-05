# Data League 2026 · Reto 1 — Anticipa quién tomará un crédito (equipo Wiskiti)

Modelo para estimar la probabilidad de que cada cliente reciba un desembolso de crédito de consumo en octubre 2025.
Métrica: ROC-AUC. Resultado: **#4 en el ranking privado, 0.733746** (CV honesta 0.7307).

- **PREVIA, el MVP:** [previa/](previa/README.md) · demo con clientes ficticios: https://previa-demo.vercel.app
- **Empieza aquí:** [RESUMEN_PROYECTO.md](RESUMEN_PROYECTO.md): qué se hizo, qué falta y las tareas pendientes.
- Reproducir los envíos: [REPRODUCIR.md](REPRODUCIR.md) (`python src_m1v4/reproducir_final.py`).
- Bitácora técnica detallada: [ESTADO_RETO1.md](ESTADO_RETO1.md).

## Qué hay en cada carpeta

| Carpeta | Contenido |
|---|---|
| `previa/` | El MVP: app en un solo HTML (`app/`, `datos/`), scripts para construirla y probarla. `demo/` es lo que se publica |
| `src_m1v4/` | **Modelo final** (8 árboles + red neuronal + regla de ingreso). `reproducir_final.py` lo arma todo; `logs/` guarda las corridas largas |
| `src_m1/` | Versión M1 (enlace de clientes corregido), paso intermedio |
| `src/` | Primera versión (sub01–sub06) |
| `subs/` | Todos los envíos a Kaggle (`subNN_*.csv`) y los finales (`final_*.csv`) |
| `work/`, `work_m1v4/` | Predicciones de validación y de la red ya calculadas (lo pesado se regenera y no se sube) |
| `docs/` | Guía de la presentación (`hacer_guia.py` → PDF) e imágenes |
| `bases/` | Bases oficiales de la competencia |
| `data/` | Data del reto comprimida (`reto1_datos.zip`); los scripts la descomprimen solos |

## Cómo trabajar en el repo

```
git clone https://github.com/KevinPinto123/HACKATON_DATA_LEAGUE.git
cd HACKATON_DATA_LEAGUE
pip install -r requirements.txt torch
git pull                         # siempre antes de empezar
git checkout -b mi-cambio        # una rama por tarea
git add <archivos> && git commit -m "qué cambié"
git push -u origin mi-cambio     # y abrir un Pull Request hacia main
```

**Nunca subir ni compartir** `previa/local/PREVIA.html` ni `previa/datos/clientes_real.js`: tienen la cartera real
del reto y publicarla descalifica. Ya están en `.gitignore`; no forzarlos con `git add -f`.
La demo pública (`previa/demo/`) usa solo clientes ficticios.

El repositorio es privado: la data del reto está en `data/` solo para uso del equipo.
