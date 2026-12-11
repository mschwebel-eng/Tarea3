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

from modelos import simular_m1, simular_m2, simular_m4
import metricas as Mt

RAIZ = Path(__file__).resolve().parents[1]
INICIO_DATOS = "1981-01-01"
FIN_CALENTAMIENTO = "1997-12-31"
BLOQUES = {"iguales": {"A": ("1998-01-01", "2011-12-31"), "B": ("2012-01-01", "2025-12-31")},
           "quiebre2005": {"A": ("1998-01-01", "2004-12-31"), "B": ("2005-01-01", "2025-12-31")}}
NOMBRES = {"M1": ["Sc", "k"], "M2": ["FC", "beta", "LP", "PERC", "k1", "k2"],
           "M4a": ["FC", "beta", "LP", "PERC", "k1", "k2"], "M4b": ["lambda", "beta", "LP", "PERC", "k1", "k2"]}
_M4 = {}


def datos_m4():
    """Forzamientos por banda (08_unidades_m4.py), areas y AWC; se cargan una vez."""
    if not _M4:
        B = pd.read_csv(RAIZ / "datos/forzamientos/m4_bandas_diario.csv", parse_dates=["fecha"]).set_index("fecha").loc[INICIO_DATOS:]
        U = pd.read_csv(RAIZ / "parametros/unidades_m4.csv")
        nb = len(U)
        _M4.update(P=B[[f"P_b{i+1}" for i in range(nb)]].values, ETp=B[[f"ETp_b{i+1}" for i in range(nb)]].values,
                   areas=U.area_km2.values, AWC=U.AWC_0_100cm_mm.values, indice=B.index)
    return _M4


def par_unidades(modelo, x):
    """Lista de dicts de parametros de M2, uno por banda. M4a: los mismos seis; M4b: FC_i = lambda * AWC_i."""
    d = datos_m4()
    p = dict(zip(NOMBRES[modelo], x))
    if modelo == "M4b":
        lam = p.pop("lambda")
        return [{**p, "FC": lam * a} for a in d["AWC"]]
    return [dict(p) for _ in d["AWC"]]


def cargar_forzamientos():
    F = pd.read_csv(RAIZ / "datos/forzamientos/forzamientos_diarios.csv", parse_dates=["fecha"]).set_index("fecha")
    return F.loc[INICIO_DATOS:]


def clasificar_anos():
    """V3/V4 (guia 5.1): terciles de la precipitacion anual de los anos con >= 90 % de dias con caudal
    (resultados/balance_anual.csv, escrito por 01_datos_balance.py). Devuelve (dict ano -> clase, limites)."""
    an = pd.read_csv(RAIZ / "resultados/balance_anual.csv")
    t1, t2 = np.quantile(an.P, [1 / 3, 2 / 3], method="weibull")   # mismo criterio que statistics.quantiles (n+1)
    clase = {int(a): ("seco" if p <= t1 else "humedo" if p >= t2 else "medio") for a, p in zip(an.fecha, an.P)}
    return clase, (float(t1), float(t2))


def mascaras(F, bloques):
    """Devuelve dict de mascaras booleanas: calentamiento, A, B (estas dos solo con caudal observado valido).
    Con bloques='terciles', A = anos humedos y B = anos secos; el tercil medio se simula pero no entra en ninguna mascara."""
    valido = F.q_obs.notna().values
    idx = F.index
    m = {"calentamiento": (idx <= FIN_CALENTAMIENTO)}
    if bloques == "terciles":
        clase, _ = clasificar_anos()
        c = np.array([clase.get(a, "sin_clase") for a in idx.year])
        m["A"] = (c == "humedo") & valido & ~m["calentamiento"]
        m["B"] = (c == "seco") & valido & ~m["calentamiento"]
    for b, (ini, fin) in BLOQUES.get(bloques, {}).items():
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
    if modelo in ("M4a", "M4b"):
        d = datos_m4()
        assert d["indice"].equals(F.index), "las fechas de las bandas no coinciden con las de M2"
        return simular_m4(d["P"], d["ETp"], d["areas"], par_unidades(modelo, x))[0]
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
    if modelo in ("M2", "M4a", "M4b"):   # k2 - k1 <= -1e-6  (k2 < k1)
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
