# M1 + v4 (4 dic)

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
