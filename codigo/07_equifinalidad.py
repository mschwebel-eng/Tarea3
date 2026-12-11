"""
07_equifinalidad.py - Guia 6.3 (H09): muestreo independiente de M2 por hipercubo latino.

* Rangos: version "chicama" de parametros/rangos.csv (fijados antes de calibrar). Semilla 42.
* Se generan 4 000 puntos de hipercubo latino y se conservan, en orden, los primeros 2 000 que cumplen k2 < k1
  (el filtro rompe en parte la estratificacion del hipercubo; se documenta).
* Aceptables: NSE en el bloque A >= 0.557 (0.05 por debajo del optimo de evolucion diferencial, 0.607; umbral de la autora).
* Envolventes 5-95 % en el bloque B (validacion) de q, ET real y SM; NO son intervalos probabilisticos calibrados.
Salidas: resultados/equifinalidad_muestras.csv, resultados/equifinalidad_resumen.json, figuras/fig_09_dotty.png,
         figuras/fig_10_envolventes.png
"""
from pathlib import Path
import json
import sys

import numpy as np
import pandas as pd
from scipy.stats import qmc, spearmanr
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, str(Path(__file__).resolve().parent))
import calibracion as C
import metricas as Mt

RAIZ = C.RAIZ
UMBRAL, NOPT, N = 0.557, 0.607, 2000
nombres = C.NOMBRES["M2"]
lim = np.array(C.leer_rangos("M2", "chicama"))
X = qmc.scale(qmc.LatinHypercube(d=6, seed=42).random(2 * N), lim[:, 0], lim[:, 1])
X = X[X[:, 5] < X[:, 4]][:N]
assert len(X) == N

F = C.cargar_forzamientos(); m = C.mascaras(F, "iguales")
obs = F.q_obs.values
filas, guard = [], {}
for i, x in enumerate(X):
    df = C.simular("M2", F, x)
    nA, nB = Mt.nse(obs[m["A"]], df.q.values[m["A"]]), Mt.nse(obs[m["B"]], df.q.values[m["B"]])
    kB = Mt.kge(obs[m["B"]], df.q.values[m["B"]])[0]
    filas.append({**dict(zip(nombres, x)), "NSE_A": nA, "NSE_B": nB, "KGE_B": kB,
                  "E_mm_ano": df.E.values[m["B"]].mean() * 365.25, "aceptable": nA >= UMBRAL})
    if nA >= UMBRAL:
        guard[i] = df.loc[m["B"], ["q", "E", "SM"]].values
    if (i + 1) % 250 == 0:
        print(f"{i + 1} muestras, {len(guard)} aceptables", flush=True)
T = pd.DataFrame(filas)
T.to_csv(RAIZ / "resultados/equifinalidad_muestras.csv", index=False)
Acc = T[T.aceptable]

res = {"muestras": N, "semilla": 42, "umbral_NSE_A": UMBRAL, "aceptables": int(len(Acc)),
       "rangos_aceptables": {p: [float(Acc[p].min()), float(Acc[p].max())] for p in nombres} if len(Acc) else {},
       "spearman_aceptables": {}, "envolventes_B": {}}
if len(Acc) >= 3:
    for a in range(6):
        for b in range(a + 1, 6):
            r = spearmanr(Acc[nombres[a]], Acc[nombres[b]])
            res["spearman_aceptables"][f"{nombres[a]}-{nombres[b]}"] = [round(float(r.statistic), 3), float(r.pvalue)]
    S = np.stack(list(guard.values()))           # (aceptables, dias B, 3)
    lo, med, hi = np.quantile(S, [0.05, 0.5, 0.95], axis=0)
    for j, v in enumerate(["q", "E", "SM"]):
        res["envolventes_B"][v] = {"ancho_medio": float((hi[:, j] - lo[:, j]).mean()), "mediana_media": float(med[:, j].mean()),
                                   "ancho_relativo": float((hi[:, j] - lo[:, j]).mean() / med[:, j].mean())}
    res["NSE_B_aceptables"] = [float(Acc.NSE_B.min()), float(Acc.NSE_B.max())]
    res["E_mm_ano_B_aceptables"] = [float(Acc.E_mm_ano.min()), float(Acc.E_mm_ano.max())]
    idx = F.index[m["B"]]
    sel = (idx >= "2016-09-01") & (idx <= "2018-08-31")
    fig, ax = plt.subplots(3, 1, figsize=(10, 8), sharex=True)
    for j, (v, u) in enumerate([("q", "mm/día"), ("E", "mm/día"), ("SM", "mm")]):
        ax[j].fill_between(idx[sel], lo[sel, j], hi[sel, j], color="#1d6680", alpha=.3, label="envolvente 5–95 % de los aceptables")
        ax[j].plot(idx[sel], med[sel, j], color="#1d6680", lw=1, label="mediana")
        if v == "q":
            ax[j].plot(idx[sel], obs[m["B"]][sel], "k", lw=.8, label="observado")
        ax[j].set_ylabel(f"{v} ({u})"); ax[j].grid(alpha=.3)
    ax[0].legend(fontsize=8); ax[0].set_title(f"Envolventes de {len(Acc)} conjuntos aceptables (NSE_A ≥ {UMBRAL}), bloque B, 2016–2018", loc="left", fontsize=10)
    fig.tight_layout(); fig.savefig(RAIZ / "figuras/fig_10_envolventes.png", dpi=150)
(RAIZ / "resultados/equifinalidad_resumen.json").write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")

fig, ax = plt.subplots(2, 3, figsize=(11, 6), sharey=True)
for a, p in zip(ax.flat, nombres):
    a.scatter(T[p], T.NSE_A, s=4, color="#9aa7ae")
    a.scatter(Acc[p], Acc.NSE_A, s=8, color="#c0392b")
    a.axhline(UMBRAL, color="k", lw=.7, ls="--"); a.set_xlabel(p); a.set_ylim(max(-1, T.NSE_A.min()), 0.65); a.grid(alpha=.3)
ax[0, 0].set_ylabel("NSE bloque A"); ax[1, 0].set_ylabel("NSE bloque A")
fig.suptitle(f"Gráficas de puntos: {N} muestras de hipercubo latino; rojo = aceptables ({len(Acc)})", fontsize=10)
fig.tight_layout(); fig.savefig(RAIZ / "figuras/fig_09_dotty.png", dpi=150)
print(json.dumps(res, indent=1, ensure_ascii=False))
