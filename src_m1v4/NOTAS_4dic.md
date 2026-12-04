# Cambios de Lucia (4-dic, manana)

`python run_all.py v4` sigue reproduciendo final_m1v4 (CLIENT_ID verificado identico; julio.py da las mismas etiquetas).

## exp_optuna_v4.py (mejorado)
    python exp_optuna_v4.py 30 lgbx 180     # 30 pruebas o 180 minutos, lo que pase primero
- Usa todos los hilos de la maquina (models.py fija 32; en una laptop con menos eso la vuelve mas lenta).
- El CSV (work_m1v4/optuna_lgbx.csv) guarda el AUC de cada fold y las iteraciones de cada prueba.
- Al final compara la mejor con la prueba 0 y, si pasa la regla, repite ambas con otra semilla:
  con 30 pruebas, la mejor gana algo solo por suerte. Imprime ACEPTAR o NO aceptar, y las iteraciones
  para el modelo final (CV x 1.15).

## julio.py: arreglo
El modelo auxiliar usaba la media de la etiqueta por cliente y mes. Si un cliente queda con dos registros
en el mismo mes con etiquetas distintas, la media da 0.5 y se cae. Ahora usa el maximo
(con el enlace M1 actual no hay ningun caso asi: resultado identico).

## Correccion del dia 30 en el enlace (opcional, NO mejora)
Clientes con primer desembolso un dia 30 de un mes de 31 dias: desde los cortes de 30 dias (jun, sep)
salen "E" y desde los de 31 dias (may, jul, ago) salen "30", asi que no se enlazan. Son ~1,260 por mes.
Con la correccion el enlace queda parejo: 84.4 / 85.5 / 85.2 / 85.8 % (sep: 84.0 -> 85.8 %).
CV proxy (HistGradientBoosting, mismos folds, receta v4): ago +0.0003 (semilla 0), -0.0003 (semilla 1);
julio -0.0004. Sin efecto: no usarla para enviar. Queda en  python run_all.py v4d30  (usa work_m1v4_d30/).

## exp_m1_check.py
Para ver si la mejora de M1 en CatBoost es real: mismos folds y varias semillas.
    python exp_m1_check.py ../work/feats3.parquet ../work_m1v4/feats3.parquet cat 3
