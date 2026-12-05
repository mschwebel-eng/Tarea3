"""
calibracion.py - Funciones comunes de calibracion y validacion (guia, seccion 5 y 3A.1).

* Un solo simulador por modelo (simular), usado igual por el optimizador y por la validacion.
* Mascaras de calentamiento, calibracion y validacion que no se superponen (se comprueba con assert).
* Evolucion diferencial de SciPy con semilla, presupuesto y criterio de convergencia registrados.
* k2 < k1 se impone como restriccion lineal del optimizador (no con recortes de estados).
"""
from pathlib import Path
import json
import time

import numpy as np
import pandas as pd
from scipy.optimize import differential_evolution, LinearConstraint

from modelos import simular_m1, simular_m2
import metricas as Mt

RAIZ = Path(__file__).resolve().parents[1]
INICIO_DATOS = "1981-01-01"
FIN_CALENTAMIENTO = "1997-12-31"
BLOQUES = {"iguales": {"A": ("1998-01-01", "2011-12-31"), "B": ("2012-01-01", "2025-12-31")},
           "quiebre2005": {"A": ("1998-01-01", "2004-12-31"), "B": ("2005-01-01", "2025-12-31")}}
NOMBRES = {"M1": ["Sc", "k"], "M2": ["FC", "beta", "LP", "PERC", "k1", "k2"]}


def cargar_forzamientos():
    F = pd.read_csv(RAIZ / "datos/forzamientos/forzamientos_diarios.csv", parse_dates=["fecha"]).set_index("fecha")
    return F.loc[INICIO_DATOS:]


def mascaras(F, bloques):
    """Devuelve dict de mascaras booleanas: calentamiento, A, B (estas dos solo con caudal observado valido)."""
    valido = F.q_obs.notna().values
    idx = F.index
    m = {"calentamiento": (idx <= FIN_CALENTAMIENTO)}
    for b, (ini, fin) in BLOQUES[bloques].items():
        m[b] = (idx >= ini) & (idx <= fin) & valido
    assert not (m["calentamiento"] & m["A"]).any() and not (m["calentamiento"] & m["B"]).any() and not (m["A"] & m["B"]).any(), \
        "las mascaras se superponen"
    return m


def leer_rangos(modelo, version):
    R = pd.read_csv(RAIZ / "parametros/rangos.csv")
    R = R[(R.modelo == modelo) & (R.version == version)].set_index("parametro").loc[NOMBRES[modelo]]
    return [(float(a), float(b)) for a, b in zip(R.minimo, R.maximo)]


def simular(modelo, F, x):
    """EL simulador: el mismo para calibrar y para validar. x: vector de parametros en el orden de NOMBRES[modelo]."""
    P, ETp = F.P.values, F.ETp.values
    if modelo == "M1":
        Sc, k = x
        return simular_m1(P, ETp, k=k, Sc=Sc, S0=0.0)
    par = dict(zip(NOMBRES["M2"], x))
    return simular_m2(P, ETp, par)


def objetivo_factory(modelo, F, mascara_cal, funcion="NSE"):
    obs = F.q_obs.values[mascara_cal]

    def objetivo(x):
        sim = simular(modelo, F, x).q.values[mascara_cal]
        if funcion == "NSE":
            return -Mt.nse(obs, sim)
        return -Mt.kge(obs, sim)[0]
    return objetivo


def calibrar(modelo, version_rangos, bloques, cal="A", funcion="NSE", semilla=42, popsize=15, maxiter=100, tol=1e-4):
    F = cargar_forzamientos()
    m = mascaras(F, bloques)
    limites = leer_rangos(modelo, version_rangos)
    restricciones = ()
    if modelo == "M2":   # k2 - k1 <= -1e-6  (k2 < k1)
        restricciones = (LinearConstraint(np.array([[0, 0, 0, 0, -1, 1]]), -np.inf, -1e-6),)
    t0 = time.time()
    res = differential_evolution(objetivo_factory(modelo, F, m[cal], funcion), limites, seed=semilla, popsize=popsize,
                                 maxiter=maxiter, tol=tol, polish=False, constraints=restricciones, updating="deferred")
    return F, m, res, time.time() - t0


def evaluar(modelo, F, m, x):
    """Metricas en A y B con el MISMO simulador que usa la calibracion."""
    df = simular(modelo, F, x)
    out = {}
    for b in ("A", "B"):
        out[b] = Mt.todas(F.q_obs.values[m[b]], df.q.values[m[b]])
    return df, out


def guardar(id_exp, modelo, version_rangos, bloques, cal, funcion, res, segundos, F, m, df, met, semilla):
    sol = {"id": id_exp, "modelo": modelo, "rangos": version_rangos, "bloques": bloques, "calibracion": cal,
           "validacion": "B" if cal == "A" else "A", "funcion_objetivo": funcion, "semilla": semilla,
           "parametros": dict(zip(NOMBRES[modelo], map(float, res.x))), "objetivo_optimo": float(-res.fun),
           "evaluaciones": int(res.nfev), "iteraciones": int(res.nit), "exito": bool(res.success), "mensaje": str(res.message),
           "segundos": round(segundos, 1), "metricas": met}
    d = RAIZ / "parametros/soluciones"; d.mkdir(parents=True, exist_ok=True)
    (d / f"{id_exp}.json").write_text(json.dumps(sol, indent=2, ensure_ascii=False), encoding="utf-8")
    s = RAIZ / "resultados/series"; s.mkdir(parents=True, exist_ok=True)
    out = df.copy(); out.index = F.index; out["q_obs"] = F.q_obs.values
    out.round(5).to_csv(s / f"{id_exp}.csv.gz", compression="gzip")
    return sol
