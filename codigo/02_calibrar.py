"""
02_calibrar.py - Corre una calibracion y su validacion, y guarda parametros, metricas y series completas.

Uso: python codigo/02_calibrar.py MODELO RANGOS BLOQUES CAL [FUNCION]
  MODELO: M1 o M2 · RANGOS: guia o chicama · BLOQUES: iguales, quiebre2005 o terciles · CAL: A (V1) o B (V2) · FUNCION: NSE (defecto) o KGE
  Con BLOQUES=terciles: A = anos humedos, B = anos secos; CAL=A es V3 y CAL=B es V4 (tercil medio fuera de las metricas).
Ejemplo: python codigo/02_calibrar.py M2 chicama iguales A
Salidas: parametros/soluciones/<id>.json, resultados/series/<id>.csv.gz
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import calibracion as C

modelo, rangos, bloques, cal = sys.argv[1:5]
funcion = sys.argv[5] if len(sys.argv) > 5 else "NSE"
exp = ({"A": "V3", "B": "V4"} if bloques == "terciles" else {"A": "V1", "B": "V2"})[cal]   # terciles: A humedos, B secos
id_exp = f"{exp}_{modelo}_{rangos}_{bloques}" + ("" if funcion == "NSE" else f"_{funcion}")
F, m, res, seg = C.calibrar(modelo, rangos, bloques, cal=cal, funcion=funcion, semilla=42)
df, met = C.evaluar(modelo, F, m, res.x)
sol = C.guardar(id_exp, modelo, rangos, bloques, cal, funcion, res, seg, F, m, df, met, 42)
val = "B" if cal == "A" else "A"
print(f"{id_exp}: {dict((k, round(v, 4)) for k, v in sol['parametros'].items())}")
print(f"   {funcion} calibracion ({cal}) = {sol['objetivo_optimo']:.3f}; NSE val ({val}) = {met[val]['NSE']:.3f}, KGE val = {met[val]['KGE']:.3f}; "
      f"{sol['evaluaciones']} evaluaciones, {seg:.0f} s, exito={sol['exito']}")
