// node previa/probar_motor.js  -> compara el motor de JavaScript con LightGBM (Python) en 400 clientes
const fs = require("fs"), P = require("./app/motor.js"), d = __dirname + "/datos/";
const M = P.Motor(JSON.parse(fs.readFileSync(d + "modelo.json"))), t = JSON.parse(fs.readFileSync(d + "prueba_motor.json"));
let m64 = 0, m32 = 0, suma = 0;
t.x.forEach((f, i) => {
  const x = f.map(v => v === null ? NaN : v), y = Float32Array.from(x);
  m64 = Math.max(m64, Math.abs(M.prob(x) - t.p[i])); m32 = Math.max(m32, Math.abs(M.prob(y) - t.p[i]));
  const b = JSON.parse(fs.readFileSync(d + "modelo.json")).arboles.reduce((s, a) => s + a.v[0], 0);
  if (i < 20) suma = Math.max(suma, Math.abs(b + M.aportes(x).reduce((s, v) => s + v, 0) - M.crudo(x)));
});
console.log("diferencia máxima", m64.toExponential(1), "| con float32", m32.toExponential(1), "| suma de aportes", suma.toExponential(1));
if (m64 > 1e-9 || suma > 1e-6) process.exit(1);
