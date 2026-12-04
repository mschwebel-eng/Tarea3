"""
modelos.py - Modelos conceptuales de la Tarea 3 (paso diario, todo en mm de lamina sobre el area que representa el estado).

M1: reservorio lineal (guia, seccion 3.1).   M2: HBV simplificado (seccion 3.2).   M4a/M4b: HBV semidistribuido (seccion 3.4).

Reglas de la guia (3A.1, 3A.2):
  * la funcion de un paso NO usa caudales observados;
  * la funcion de un paso NO calcula el residual de masa (seria cero por construccion): el balance se verifica aparte, con las
    series guardadas (balance.py);
  * se devuelven y guardan TODOS los estados y flujos, no solo el caudal.
Convencion: los estados "sin prima" son los del final del dia anterior; los flujos son laminas acumuladas durante el dia (mm).
"""
import numpy as np
import pandas as pd


# =============================================================================== M1: reservorio lineal
def paso_m1(S, P, ETp, k, Sc):
    """Un dia de M1. S: almacenamiento al final del dia anterior (mm). Devuelve (S_nuevo, E, q)."""
    W = S + P                                   # agua disponible: lo que habia mas la lluvia del dia
    E = min(W, ETp * min(1.0, W / Sc))          # ET real: la demanda, reducida si hay poca agua (W < Sc), nunca mas que W
    q = k * (W - E)                             # descarga: una fraccion k del agua que queda despues de la ET
    S_nuevo = W - E - q                         # lo que queda almacenado al final del dia
    return S_nuevo, E, q


def simular_m1(P, ETp, k, Sc, S0=0.0):
    """Recorre la serie con paso_m1. P y ETp: arreglos diarios (mm). Devuelve un DataFrame con estados y flujos."""
    n = len(P)
    S_fin, E, q = np.zeros(n), np.zeros(n), np.zeros(n)
    S = S0
    for t in range(n):
        S, E[t], q[t] = paso_m1(S, P[t], ETp[t], k, Sc)
        S_fin[t] = S
    return pd.DataFrame({"P": P, "ETp": ETp, "E": E, "q": q, "S": S_fin})


# =============================================================================== M2: HBV simplificado
def paso_m2(SM, U, L, P, ETp, FC, beta, LP, PERC, k1, k2):
    """Un dia de M2. Estados al final del dia anterior: SM (suelo), U (deposito rapido), L (deposito lento), en mm.
    Devuelve los tres estados nuevos y todos los flujos del dia (mm)."""
    # --- suelo
    R = P * (SM / FC) ** beta                   # recarga: fraccion de la lluvia que pasa al deposito rapido (mas si el suelo esta humedo)
    W = SM + P - R                              # agua en el suelo despues de recibir la lluvia que no fue recarga
    X = max(0.0, W - FC)                        # excedente por saturacion: lo que no cabe en el suelo (ecuacion del modelo, no un recorte)
    W = min(W, FC)                              # el suelo queda, como mucho, lleno
    E = min(W, ETp * min(1.0, W / (LP * FC)))   # ET real: demanda completa si W >= LP*FC; reducida si el suelo esta mas seco
    SM_nuevo = W - E                            # humedad del suelo al final del dia
    # --- deposito rapido (respuesta rapida)
    U_ast = U + R + X                           # recibe la recarga y el excedente
    D = min(PERC, U_ast)                        # percolacion hacia el deposito lento, limitada por PERC y por el agua que hay
    qr = k1 * (U_ast - D)                       # descarga rapida
    U_nuevo = U_ast - D - qr
    # --- deposito lento (flujo base)
    L_ast = L + D                               # recibe la percolacion
    qb = k2 * L_ast                             # descarga lenta (flujo base)
    L_nuevo = L_ast - qb
    q = qr + qb                                 # caudal total del dia
    return SM_nuevo, U_nuevo, L_nuevo, {"R": R, "X": X, "E": E, "D": D, "qr": qr, "qb": qb, "q": q}


def simular_m2(P, ETp, par, SM0=None, U0=0.0, L0=0.0):
    """Recorre la serie con paso_m2. par: dict con FC, beta, LP, PERC, k1, k2. SM0 por defecto = 50 % de FC.
    Devuelve un DataFrame con los forzamientos, los tres estados (final del dia) y todos los flujos."""
    n = len(P)
    SM = 0.5 * par["FC"] if SM0 is None else SM0
    U, L = U0, L0
    nombres = ["R", "X", "E", "D", "qr", "qb", "q"]
    flujos = {nm: np.zeros(n) for nm in nombres}
    est = {"SM": np.zeros(n), "U": np.zeros(n), "L": np.zeros(n)}
    for t in range(n):
        SM, U, L, f = paso_m2(SM, U, L, P[t], ETp[t], par["FC"], par["beta"], par["LP"], par["PERC"], par["k1"], par["k2"])
        for nm in nombres:
            flujos[nm][t] = f[nm]
        est["SM"][t], est["U"][t], est["L"][t] = SM, U, L
    df = pd.DataFrame({"P": P, "ETp": ETp, **flujos, **est})
    df.attrs["iniciales"] = {"SM": 0.5 * par["FC"] if SM0 is None else SM0, "U": U0, "L": L0}
    return df


# =============================================================================== M4: HBV semidistribuido
def simular_m4(P_unidades, ETp_unidades, areas, par_unidades, SM0_rel=0.5):
    """Reutiliza simular_m2 en cada unidad y pondera por area: q = sum(A_i/A * q_i).
    P_unidades, ETp_unidades: arreglos (dias x unidades); areas: km2 por unidad; par_unidades: lista de dicts (uno por unidad).
    SM0_rel: humedad inicial relativa SM/FC, igual en todas las unidades. Devuelve (DataFrame agregado, lista de DataFrames por unidad)."""
    areas = np.asarray(areas, dtype=float)
    w = areas / areas.sum()
    por_unidad = [simular_m2(P_unidades[:, i], ETp_unidades[:, i], par_unidades[i], SM0=SM0_rel * par_unidades[i]["FC"])
                  for i in range(len(areas))]
    agregado = sum(w[i] * por_unidad[i][["P", "ETp", "R", "X", "E", "D", "qr", "qb", "q", "SM", "U", "L"]] for i in range(len(areas)))
    agregado.attrs["iniciales"] = {e: sum(w[i] * por_unidad[i].attrs["iniciales"][e] for i in range(len(areas))) for e in ["SM", "U", "L"]}
    return agregado, por_unidad
