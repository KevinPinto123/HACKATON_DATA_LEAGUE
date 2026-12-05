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

## Acceso de demostración

`construir.py` lee `PREVIA_USUARIO` y `PREVIA_CLAVE` (variables de entorno) y guarda solo un hash en el HTML; la clave no está en el repo.
La demo pública muestra esa cuenta y un botón «Entrar con la cuenta demo» para entrar con un clic; `local/PREVIA.html` no la lleva. Sin esas variables la app se arma sin ingreso. Es una puerta en el navegador, **no seguridad real**: los datos van dentro del mismo HTML.

```
PREVIA_USUARIO=... PREVIA_CLAVE=... python previa/construir.py
PREVIA_USUARIO=... PREVIA_CLAVE=... node previa/probar_acceso.js   # entrar, salir, clave errada, acceso directo
```

## Probar

```
node previa/probar_motor.js           # el motor de JavaScript da lo mismo que LightGBM
python previa/probar_app.py demo      # recorre toda la app en Chrome (también: local, o la URL pública)
```

Si el HTML se armó con acceso, `probar_app.py` entra con las mismas `PREVIA_USUARIO` y `PREVIA_CLAVE`.

## Desplegar la demo

```
cd previa/demo && vercel deploy          # vista previa, para validar
cd previa/demo && vercel deploy --prod   # producción
```

No hay CI/CD: el proyecto de Vercel no está conectado a GitHub. Antes de desplegar, arma con las variables de acceso; sin ellas la demo sale sin ingreso.

Landing (`landing/`, proyecto `previa-landing`): copia la presentación a su lado y despliega.

```
cp presentacion/PREVIA_presentacion.html landing/presentacion.html
cd landing && vercel deploy --prod
```


## Qué es real y qué no

- Lista del mes: modelo final (AUC 0.731). Al cargar un mes nuevo: modelo ligero, calculado en el navegador.
- «Agosto real»: resultados que ya ocurrieron, con clientes que el modelo no vio.
- Costos, margen y cierre: supuestos editables. Ubicaciones y respuestas: simuladas, y dicho en pantalla.
- WhatsApp, Gmail y llamada abren la aplicación con todo listo; enviar lo decide la persona.
- `ejemplo_mes_nuevo.csv`: corte ficticio para mostrar «Actualizar mes».
