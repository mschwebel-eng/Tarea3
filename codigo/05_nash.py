"""
05_nash.py - Guia 4.1 (H07): hidrograma unitario de Nash aplicado SOLO al flujo rapido qr de M2; el flujo base qb no se modifica.

* HBV fijo: parametros de V1_M2_chicama_iguales (calibrado con NSE en A). No se recalibra HBV.
* Pesos integrados por dia: w_j = F(j+1) - F(j), con F la CDF gamma(n, k); cola truncada cuando 1 - F < TOL_COLA y pesos
  normalizados para que sumen 1.
* n y k se estiman calibrando solo esos dos parametros en el bloque A (NSE), evolucion diferencial con semilla 42.
* Balance del transito: el agua que entra (qr) = la que sale + la que queda en transito al final (residual ~ 0).
Salidas: resultados/nash.json, resultados/series/V1_M2_nash.csv.gz, figuras/fig_07_nash.png
"""
from pathlib import Path
import json
import sys

import numpy as np
import pandas as pd
from scipy.optimize import differential_evolution
from scipy.stats import gamma
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, str(Path(__file__).resolve().parent))
import calibracion as C
import metricas as Mt

RAIZ = C.RAIZ
TOL_COLA = 1e-6
BASE = "V1_M2_chicama_iguales"


def pesos_nash(n, k, tol=TOL_COLA, jmax=365):
    """Pesos diarios integrados de la cascada de Nash (n reservorios, k en dias)."""
    F = gamma(a=n, scale=k).cdf(np.arange(jmax + 1))
    w = np.diff(F)
    corte = np.searchsorted(F[1:], 1 - tol) + 1          # primer dia en que la cola restante < tol
    w = w[:corte]
    return w / w.sum()


def transitar(qr, w):
    return np.convolve(qr, w)[: len(qr)]


def metr(obs, sim, m):
    o, s = obs[m], sim[m]
    d = Mt.todas(o, s)
    ok = np.isfinite(o)
    d["Q5_sim"] = float(np.quantile(s[ok], 0.95)); d["Q5_obs"] = float(np.quantile(o[ok], 0.95))
    return d


if __name__ == "__main__":
    sol = json.loads((RAIZ / f"parametros/soluciones/{BASE}.json").read_text(encoding="utf-8"))
    F = C.cargar_forzamientos(); m = C.mascaras(F, "iguales")
    x = [sol["parametros"][p] for p in C.NOMBRES["M2"]]
    df = C.simular("M2", F, x)
    obs, qr, qb = F.q_obs.values, df.qr.values, df.qb.values

    def objetivo(v):
        return -Mt.nse(obs[m["A"]], (transitar(qr, pesos_nash(*v)) + qb)[m["A"]])

    res = differential_evolution(objetivo, [(1.0, 6.0), (0.05, 5.0)], seed=42, popsize=15, maxiter=100, tol=1e-4, polish=False)
    n, k = map(float, res.x)
    w = pesos_nash(n, k)
    qr_t = transitar(qr, w)
    q_nash = qr_t + qb
    en_transito = qr.sum() - qr_t.sum()                    # agua que aun no sale al final de la serie
    resumen = {"n": n, "k_dias": k, "tp_dias": (n - 1) * k, "tiempo_medio_dias": n * k, "pesos": [round(v, 6) for v in w],
               "tolerancia_cola": TOL_COLA, "nse_A_optimo": float(-res.fun), "evaluaciones": int(res.nfev), "semilla": 42,
               "balance_transito_mm": {"entra_qr": float(qr.sum()), "sale": float(qr_t.sum()), "en_transito_final": float(en_transito)},
               "sin_nash": {b: metr(obs, df.q.values, m[b]) for b in ("A", "B")},
               "con_nash": {b: metr(obs, q_nash, m[b]) for b in ("A", "B")}}
    (RAIZ / "resultados/nash.json").write_text(json.dumps(resumen, indent=2, ensure_ascii=False), encoding="utf-8")
    out = pd.DataFrame({"q_obs": obs, "q_sin_nash": df.q.values, "q_con_nash": q_nash, "qr": qr, "qr_transitado": qr_t, "qb": qb}, index=F.index)
    out.round(5).to_csv(RAIZ / "resultados/series/V1_M2_nash.csv.gz", compression="gzip")

    fig, ax = plt.subplots(1, 2, figsize=(11, 4), gridspec_kw={"width_ratios": [1, 2.4]})
    ax[0].bar(np.arange(len(w)), w, color="#1d6680"); ax[0].set_xlabel("día j"); ax[0].set_ylabel("peso w_j")
    ax[0].set_title(f"Pesos de Nash: n = {n:.2f}, k = {k:.2f} d", loc="left", fontsize=10)
    s = out.loc["2017-01-15":"2017-05-15"]
    ax[1].plot(s.index, s.q_obs, "k", lw=1.2, label="observado")
    ax[1].plot(s.index, s.q_sin_nash, color="#1d6680", lw=1, label="M2 sin Nash")
    ax[1].plot(s.index, s.q_con_nash, color="#c0392b", lw=1, ls="--", label="M2 con Nash")
    ax[1].set_ylabel("q (mm/día)"); ax[1].legend(fontsize=8); ax[1].set_title("Niño costero 2017 (bloque B)", loc="left", fontsize=10)
    for a in ax: a.grid(alpha=.3)
    fig.tight_layout(); fig.savefig(RAIZ / "figuras/fig_07_nash.png", dpi=150)
    print(json.dumps({k2: resumen[k2] for k2 in ("n", "k_dias", "tp_dias", "tiempo_medio_dias", "nse_A_optimo", "balance_transito_mm")}, indent=1))
    for b in ("A", "B"):
        print(b, "sin", {kk: round(v, 3) for kk, v in resumen["sin_nash"][b].items()})
        print(b, "con", {kk: round(v, 3) for kk, v in resumen["con_nash"][b].items()})
