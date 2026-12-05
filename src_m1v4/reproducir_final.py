"""Modelo final en un comando: datos crudos -> subs/final_nn_p40.csv (Kaggle privado 0.733736).
Uso:  python src_m1v4/reproducir_final.py      (antes: pip install -r requirements.txt torch)
Equivale a correr, en orden, los cuatro pasos de abajo desde src_m1v4/."""
import subprocess, sys, time
from pathlib import Path

PASOS = [["run_all.py", "v4"],      # enlace de clientes, features y 5 modelos  -> final_m1v4
         ["final_catd4.py"],        # CatBoost 6                                -> final_m1v4c
         ["final_cats.py"],         # CatBoost 7 y 8                            -> final_m1v4cc
         ["nn_final.py", "0.4"]]    # red neuronal (40 %) + regla de ingreso    -> final_nn_p40
if __name__ == "__main__":
    t = time.time()
    for p in PASOS:
        print("\n=====", " ".join(p), flush=True)
        subprocess.run([sys.executable] + p, check=True, cwd=Path(__file__).resolve().parent)
    print(f"\nListo en {(time.time() - t) / 60:.0f} min: subs/final_nn_p40.csv")
