"""
metricas.py - Metricas de desempeno (guia, seccion 5). Todas se calculan solo sobre los dias de la mascara que se les pase.

Convenciones: PBIAS positivo = sobreestimacion. NSE logaritmico con desplazamiento positivo explicito y comun EPS_LOG (mm/dia),
para que log(q) este definido aunque el caudal sea muy bajo. Devuelven NaN si la metrica no esta definida (p. ej. varianza nula).
"""
import numpy as np

EPS_LOG = 0.01   # mm/dia; desplazamiento comun para el NSE logaritmico (el caudal minimo anual medio es ~0.06 mm/dia)


def _limpiar(obs, sim):
    obs, sim = np.asarray(obs, float), np.asarray(sim, float)
    ok = np.isfinite(obs) & np.isfinite(sim)
    return obs[ok], sim[ok]


def nse(obs, sim):
    obs, sim = _limpiar(obs, sim)
    den = np.sum((obs - obs.mean()) ** 2)
    return np.nan if den == 0 else 1 - np.sum((obs - sim) ** 2) / den


def nse_log(obs, sim, eps=EPS_LOG):
    obs, sim = _limpiar(obs, sim)
    return nse(np.log(obs + eps), np.log(sim + eps))


def kge(obs, sim):
    """Gupta et al. (2009): KGE = 1 - sqrt((r-1)^2 + (alfa-1)^2 + (beta-1)^2). Devuelve (kge, r, alfa, beta)."""
    obs, sim = _limpiar(obs, sim)
    if obs.std() == 0 or sim.std() == 0 or obs.mean() == 0:
        return np.nan, np.nan, np.nan, np.nan
    r = np.corrcoef(obs, sim)[0, 1]
    alfa = sim.std() / obs.std()
    beta = sim.mean() / obs.mean()
    return 1 - np.sqrt((r - 1) ** 2 + (alfa - 1) ** 2 + (beta - 1) ** 2), r, alfa, beta


def pbias(obs, sim):
    obs, sim = _limpiar(obs, sim)
    return np.nan if obs.sum() == 0 else 100 * np.sum(sim - obs) / np.sum(obs)


def mae(obs, sim):
    obs, sim = _limpiar(obs, sim)
    return np.mean(np.abs(sim - obs))


def todas(obs, sim):
    k, r, a, b = kge(obs, sim)
    return {"NSE": nse(obs, sim), "KGE": k, "r": r, "alfa": a, "beta_KGE": b, "NSE_log": nse_log(obs, sim),
            "PBIAS_%": pbias(obs, sim), "MAE_mm_d": mae(obs, sim)}
