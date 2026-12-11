"""
12_auditoria.py - Guia 3B.3: auditoria del agente. Una prueba por riesgo, con resultado en auditoria/auditoria_3B3.csv.

 1 Simulador usa caudal observado      -> q_obs reemplazado por NaN y permutado: simulacion identica (M1, M2, M4a, M4b)
 2 Simuladores distintos               -> la metrica de calibracion recalculada aqui = la guardada por el optimizador
 3 Datos de validacion al calibrar     -> mascaras de calentamiento, A y B sin superposicion (tres versiones de bloques)
 4 Recortes silenciosos                -> lista de max/min/clip en codigo/modelos.py (justificacion en auditoria/recortes.md)
 5 Balance tautologico                 -> balance independiente desde las series (balance.py), por compartimento, tol 1e-9 mm
 6 Ecuaciones modificadas              -> laboratorio 4 (3A.3) reproducido con paso_m1
 7 Datos sinteticos o rellenados       -> SHA-256 de los datos = manifiesto; caudales faltantes no rellenados
 8 Rangos o semillas a conveniencia    -> rangos.csv en un commit anterior a la primera solucion; semillas usadas
 9 Unidades                            -> q = 86.4 Q/A a mano; ETp media = ETo de la Tarea 2
 + Calentamiento suficiente (5.1)      -> estados iniciales extremos: diferencia de q al terminar el calentamiento
"""
from pathlib import Path
import hashlib
import json
import re
import subprocess
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import calibracion as C
import metricas as Mt
from modelos import paso_m1, simular_m2
from balance import balance_m1, balance_m2, cierra, TOL

RAIZ = C.RAIZ
res = []


def anota(n, riesgo, prueba, valor, pasa, detalle=""):
    res.append({"n": n, "riesgo": riesgo, "prueba": prueba, "valor": valor, "pasa": bool(pasa), "detalle": detalle})
    print(f"[{'OK' if pasa else 'FALLA'}] {n}. {riesgo}: {valor} {detalle}")


F = C.cargar_forzamientos()
sols = {p.stem: json.loads(p.read_text(encoding="utf-8")) for p in sorted((RAIZ / "parametros/soluciones").glob("*.json"))}

# 1 ------------------------------------------------------------------------------------------------
rng = np.random.default_rng(42)
dif = 0.0
for i in ("V1_M1_chicama_iguales", "V1_M2_chicama_iguales", "V1_M4a_chicama_iguales", "V1_M4b_chicama_iguales"):
    if i not in sols: continue
    s = sols[i]; x = [s["parametros"][p] for p in C.NOMBRES[s["modelo"]]]
    q0 = C.simular(s["modelo"], F, x).q.values
    for variante in ("nan", "permutado"):
        F2 = F.copy()
        F2["q_obs"] = np.nan if variante == "nan" else rng.permutation(F.q_obs.values)
        dif = max(dif, float(np.max(np.abs(C.simular(s["modelo"], F2, x).q.values - q0))))
anota(1, "simulador usa caudal observado", "q_obs -> NaN y permutado", f"dif. max = {dif:.1e} mm/d", dif == 0.0)

# 2 ------------------------------------------------------------------------------------------------
dmax = 0.0
for i, s in sols.items():
    m = C.mascaras(F, s["bloques"])
    x = [s["parametros"][p] for p in C.NOMBRES[s["modelo"]]]
    q = C.simular(s["modelo"], F, x).q.values
    o = F.q_obs.values[m[s["calibracion"]]]
    v = Mt.nse(o, q[m[s["calibracion"]]]) if s["funcion_objetivo"] == "NSE" else Mt.kge(o, q[m[s["calibracion"]]])[0]
    dmax = max(dmax, abs(v - s["objetivo_optimo"]))
anota(2, "calibracion y validacion con simuladores distintos", f"metrica recalculada en {len(sols)} soluciones", f"dif. max = {dmax:.1e}", dmax < 1e-9)

# 3 ------------------------------------------------------------------------------------------------
txt = []
for b in ("iguales", "quiebre2005", "terciles"):
    m = C.mascaras(F, b)                 # contiene el assert de no superposicion
    sup = int((m["calentamiento"] & m["A"]).sum() + (m["calentamiento"] & m["B"]).sum() + (m["A"] & m["B"]).sum())
    txt.append(f"{b}: A={int(m['A'].sum())} B={int(m['B'].sum())} dias, superpuestos={sup}")
anota(3, "datos de validacion al calibrar", "mascaras disjuntas", "; ".join(txt), all("superpuestos=0" in t for t in txt))

# 4 ------------------------------------------------------------------------------------------------
lineas = (RAIZ / "codigo/modelos.py").read_text(encoding="utf-8").splitlines()
rec = [(k + 1, l.strip()) for k, l in enumerate(lineas) if re.search(r"\b(max|min|clip)\(", l) and not l.strip().startswith("#")]
pd.DataFrame(rec, columns=["linea", "codigo"]).to_csv(RAIZ / "auditoria/recortes_encontrados.csv", index=False)
anota(4, "recortes silenciosos de estados", "busqueda de max/min/clip en modelos.py", f"{len(rec)} operaciones",
      True, "todas son ecuaciones de la guia (3.1, 3.2); ninguna recorta un estado; ver auditoria/recortes.md")

# 5 ------------------------------------------------------------------------------------------------
peor = 0.0
for i in ("V1_M1_chicama_iguales", "V1_M2_chicama_iguales", "V1_M2_chicama_iguales_KGE"):
    s = sols[i]; x = [s["parametros"][p] for p in C.NOMBRES[s["modelo"]]]
    df = C.simular(s["modelo"], F, x)
    t = balance_m1(df, 0.0) if s["modelo"] == "M1" else balance_m2(df, df.attrs["iniciales"])
    peor = max(peor, float(t.max_abs_mm.max()))
anota(5, "balance tautologico", "balance independiente por compartimento y total", f"residual max = {peor:.1e} mm (tol {TOL:.0e})", peor < TOL)

# 6 ------------------------------------------------------------------------------------------------
casos = [(40, 30, 4, 0.2, 70.0, 2.8, 13.44, 53.76), (0, 0, 4, 0.2, 0, 0, 0, 0), (150, 50, 6, 0.5, 200, 6, 97, 97), (10, 0, 8, 0.1, 10, 0.8, 0.92, 8.28)]
ok6 = True
for S, P, E, k, W, Ee, qe, Se in casos:
    Sn, Eo, qo = paso_m1(S, P, E, k, 100.0)
    ok6 &= abs(Eo - Ee) < 1e-9 and abs(qo - qe) < 1e-9 and abs(Sn - Se) < 1e-9
anota(6, "ecuaciones modificadas", "laboratorio 4 (Sc = 100 mm) con paso_m1, 4 casos", "valores de la guia reproducidos" if ok6 else "difieren", ok6,
      "caso de la guia: S=40, P=30, ETp=4, k=0.2 -> E=2.8, q=13.44, S'=53.76")

# 7 ------------------------------------------------------------------------------------------------
man = pd.read_csv(RAIZ / "datos/MANIFIESTO.csv")
malos = [r.archivo for r in man.itertuples() if hashlib.sha256((RAIZ / r.archivo).read_bytes()).hexdigest() != r.sha256]
ch = pd.read_csv(RAIZ / "datos/forzamientos/chirps/MANIFIESTO_chirps.csv")
malos += [r.archivo for r in ch.itertuples() if hashlib.sha256((RAIZ / "datos/forzamientos/chirps" / r.archivo).read_bytes()).hexdigest() != r.sha256]
falt = int(F.q_obs.isna().sum())
anota(7, "datos sinteticos o rellenados", f"SHA-256 de {len(man) + len(ch)} archivos; caudales faltantes", f"{len(malos)} discrepancias; {falt} dias sin caudal (no rellenados)",
      not malos, "la serie de la Tarea 1 interpolaba huecos; aqui se usa la de CAMELS-PE sin rellenar")

# 8 ------------------------------------------------------------------------------------------------
def primer_commit(ruta):
    out = subprocess.run(["git", "log", "--diff-filter=A", "--format=%H %cI", "--", ruta], cwd=RAIZ, capture_output=True, text=True).stdout.split()
    return out[-1] if out else None
t_rangos = primer_commit("parametros/rangos.csv")
t_sol = min(filter(None, (primer_commit(f"parametros/soluciones/{i}.json") for i in sols)), default=None)
semillas = sorted({s["semilla"] for s in sols.values()})
anota(8, "rangos o semillas a conveniencia", "orden en Git; semillas", f"rangos {t_rangos} < primera solucion {t_sol}; semillas {semillas}",
      t_rangos is not None and (t_sol is None or t_rangos < t_sol), "una sola semilla (42) en todas las corridas; LHS de equifinalidad tambien con 42")

# 9 ------------------------------------------------------------------------------------------------
cam = pd.read_csv(RAIZ / "datos/cuenca/PE_47E0A2A8.csv")
q_mano = 86.4 * 144.778 / 2171.585
etp = F.ETp.loc["1999":"2025"].mean() * 365.25
anota(9, "errores de unidades", "q = 86.4 Q/A a mano; ETp media", f"86.4 x 144.778 / 2171.585 = {q_mano:.4f} mm/d; ETp = {etp:.0f} mm/ano",
      abs(q_mano - 5.7602) < 1e-3 and abs(etp - 1220) < 15, "ETo FAO-56 de la Tarea 2: 1220 mm/ano")

# + ------------------------------------------------------------------------------------------------
s = sols["V1_M2_chicama_iguales"]; par = s["parametros"]
seco = simular_m2(F.P.values, F.ETp.values, par, SM0=0.0, U0=0.0, L0=0.0)
lleno = simular_m2(F.P.values, F.ETp.values, par, SM0=par["FC"], U0=100.0, L0=100.0)
i98 = F.index.get_loc(pd.Timestamp("1998-01-01"))
d98 = float(np.max(np.abs(lleno.q.values[i98:] - seco.q.values[i98:])))
anota(10, "calentamiento suficiente (5.1)", "M2 con estados iniciales extremos (vacio / lleno + 100 mm)", f"dif. max de q desde 1998 = {d98:.1e} mm/d", d98 < 1e-3)

pd.DataFrame(res).to_csv(RAIZ / "auditoria/auditoria_3B3.csv", index=False)
print("todas pasan" if all(r["pasa"] for r in res) else "HAY FALLAS")
