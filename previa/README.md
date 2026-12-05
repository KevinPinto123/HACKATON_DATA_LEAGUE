# PREVIA

A quién contactar, cuánto se gana y cómo ejecutarlo. Un solo HTML: sin servidor, sin librerías y sin internet.

| | Archivo | Datos |
|---|---|---|
| Demo pública | `demo/index.html` · https://previa-demo.vercel.app | 8,000 clientes ficticios |
| Versión del evento | `local/PREVIA.html` (no está en el repo) | Cartera real del reto: **no publicar ni compartir** |

## Construir

```
python src_m1v4/reproducir_final.py   # puntajes del modelo final (solo si falta subs/final_nn_p40.csv)
python previa/entrenar_ligero.py      # modelo ligero para el navegador: 20 variables, AUC 0.718
python previa/preparar_datos.py       # métricas de agosto, clientes reales y ficticios
python previa/construir.py            # arma los dos HTML
```

## Probar

```
node previa/probar_motor.js           # el motor de JavaScript da lo mismo que LightGBM
python previa/probar_app.py demo      # recorre toda la app en Chrome (también: local, o la URL pública)
```

## Desplegar la demo

```
cd previa/demo && vercel deploy --prod
```

## Qué es real y qué no

- Lista del mes: modelo final (AUC 0.731). Al cargar un mes nuevo: modelo ligero, calculado en el navegador.
- «Agosto real»: resultados que ya ocurrieron, con clientes que el modelo no vio.
- Costos, margen y cierre: supuestos editables. Ubicaciones y respuestas: simuladas, y dicho en pantalla.
- WhatsApp, Gmail y llamada abren la aplicación con todo listo; enviar lo decide la persona.
- `ejemplo_mes_nuevo.csv`: corte ficticio para mostrar «Actualizar mes».
