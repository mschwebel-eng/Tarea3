"""
balance.py - Verificacion INDEPENDIENTE del balance de masa a partir de las series guardadas (guia 3.6 y 3B.3).

No usa las funciones de paso: toma el DataFrame que devuelve la simulacion (estados al final de cada dia y flujos del dia) y
comprueba, por compartimento y para el total, que  S_t - S_{t-1} = entradas_t - salidas_t.
Tolerancia numerica explicita: TOL (mm).
"""
import numpy as np
import pandas as pd

TOL = 1e-9   # mm; errores de redondeo de punto flotante en doble precision


def _residual(S, S0, entradas, salidas):
    """Residual diario eps_t = (S_t - S_{t-1}) - (entradas_t - salidas_t)."""
    S = np.asarray(S, dtype=float)
    dS = np.diff(np.concatenate([[S0], S]))
    return dS - (np.asarray(entradas) - np.asarray(salidas))


def balance_m1(df, S0):
    eps = _residual(df.S, S0, df.P, df.E + df.q)
    return pd.DataFrame({"compartimento": ["S (total)"], "residual_acumulado_mm": [eps.sum()], "max_abs_mm": [np.abs(eps).max()]})


def balance_m2(df, iniciales):
    """iniciales: dict con SM, U, L al inicio (antes del primer dia)."""
    filas = []
    comp = {"SM (suelo)": (df.SM, iniciales["SM"], df.P, df.R + df.X + df.E),
            "U (rapido)": (df.U, iniciales["U"], df.R + df.X, df.D + df.qr),
            "L (lento)": (df.L, iniciales["L"], df.D, df.qb)}
    total_S = df.SM + df.U + df.L
    comp["total"] = (total_S, sum(iniciales.values()), df.P, df.E + df.q)
    for nombre, (S, S0, ent, sal) in comp.items():
        eps = _residual(S, S0, ent, sal)
        filas.append({"compartimento": nombre, "residual_acumulado_mm": eps.sum(), "max_abs_mm": np.abs(eps).max()})
    return pd.DataFrame(filas)


def cierra(tabla, tol=TOL):
    """True si todos los compartimentos cierran dentro de la tolerancia (dia a dia)."""
    return bool((tabla.max_abs_mm <= tol).all())
