"""
11_almacenamientos.py - Guia 6.0: analisis profundo de los almacenamientos de M2 y de una configuracion mas (M4b).

* Series sincronizadas (P, ETp, E, SM/FC, U, L, qr, qb, q) del bloque de validacion B completo y de tres episodios:
  creciente (feb-abr 2017, Nino costero), recesion prolongada (may-oct 2018) y transicion seca-humeda (sep 2013 - ene 2014).
* Balance por compartimento y por episodio: inicial, final, entradas, salidas y residual (independiente de modelos.py:
  se calcula con las series guardadas). Para M4b los estados son laminas ponderadas por area sobre la cuenca; la capacidad
  es FC_efectiva = sum(w_i * lambda * AWC_i).
* Ciclo mensual de E, ETp, E/ETp y q (para contrastar H01).
Uso: python codigo/11_almacenamientos.py
Salidas: resultados/balance_episodios.csv, resultados/ciclo_mensual_M2.csv, figuras/fig_13_*.png
"""
from pathlib import Path
import json
import sys

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, str(Path(__file__).resolve().parent))
import calibracion as C

RAIZ = C.RAIZ
EPISODIOS = {"creciente 2017": ("2017-02-01", "2017-04-30"), "recesion 2018": ("2018-05-01", "2018-10-31"),
             "transicion 2013-14": ("2013-09-01", "2014-01-31")}
CONFIG = {"M2": "V1_M2_chicama_iguales", "M4b": "V1_M4b_chicama_iguales"}


def capacidad(nombre, sol):
    if nombre == "M4b":
        U = pd.read_csv(RAIZ / "parametros/unidades_m4.csv")
        return float((U.fraccion_area * sol["parametros"]["lambda"] * U.AWC_0_100cm_mm).sum())
    return sol["parametros"]["FC"]


def balance(s, ini, fin):
    """s: serie completa; balance del periodo [ini, fin] con estados al final del dia previo a ini."""
    i0 = s.index.get_loc(pd.Timestamp(ini))
    a, e = s.iloc[i0 - 1], s.loc[ini:fin]
    z = e.iloc[-1]
    fil = []
    for comp, ent, sal in (("SM", e.P.sum(), e.E.sum() + e.R.sum() + e.X.sum()),
                           ("U", e.R.sum() + e.X.sum(), e.D.sum() + e.qr.sum()),
                           ("L", e.D.sum(), e.qb.sum())):
        fil.append({"compartimento": comp, "inicial": a[comp], "final": z[comp], "entradas": ent, "salidas": sal,
                    "residual": ent - sal - (z[comp] - a[comp])})
    tot_in, tot_out = e.P.sum(), e.E.sum() + e.q.sum()
    dS = sum(z[c] - a[c] for c in ("SM", "U", "L"))
    fil.append({"compartimento": "total", "inicial": sum(a[c] for c in ("SM", "U", "L")), "final": sum(z[c] for c in ("SM", "U", "L")),
                "entradas": tot_in, "salidas": tot_out, "residual": tot_in - tot_out - dS})
    return fil


def panel(s, cap, titulo, archivo):
    fig, ax = plt.subplots(6, 1, figsize=(11, 12), sharex=True)
    ax[0].bar(s.index, s.P, color="#4a9cc0", width=1); ax[0].set_ylabel("P (mm/d)"); ax[0].invert_yaxis()
    ax[1].plot(s.index, s.ETp, color="#9a7d0a", lw=.9, label="ETp"); ax[1].plot(s.index, s.E, color="#1e8449", lw=.9, label="E real")
    ax[1].set_ylabel("mm/d"); ax[1].legend(fontsize=8)
    ax[2].plot(s.index, s.SM / cap, color="#8a5a2b", lw=1); ax[2].set_ylabel("SM/FC (–)"); ax[2].set_ylim(0, 1)
    ax[3].plot(s.index, s.U, color="#1d6680", lw=1, label="U (rápido)"); ax[3].plot(s.index, s.L, color="#7d3c98", lw=1, label="L (lento)")
    ax[3].set_ylabel("mm"); ax[3].legend(fontsize=8)
    ax[4].plot(s.index, s.R + s.X, color="#8a5a2b", lw=.9, label="R+X (suelo→U)"); ax[4].plot(s.index, s.D, color="#7d3c98", lw=.9, label="D (U→L)")
    ax[4].set_ylabel("mm/d"); ax[4].legend(fontsize=8)
    ax[5].plot(s.index, s.q_obs, "k", lw=1, label="q obs"); ax[5].plot(s.index, s.q, color="#c0392b", lw=1, label="q sim")
    ax[5].fill_between(s.index, 0, s.qb, color="#7d3c98", alpha=.25, label="qb (lento)")
    ax[5].set_ylabel("q (mm/d)"); ax[5].legend(fontsize=8)
    ax[0].set_title(titulo, loc="left", fontsize=10)
    for a in ax: a.grid(alpha=.3)
    fig.tight_layout(); fig.savefig(RAIZ / f"figuras/{archivo}", dpi=130); plt.close(fig)


filas = []
for nom, i in CONFIG.items():
    f = RAIZ / f"resultados/series/{i}.csv.gz"
    if not f.exists():
        print("falta", f.name); continue
    sol = json.loads((RAIZ / f"parametros/soluciones/{i}.json").read_text(encoding="utf-8"))
    s = pd.read_csv(f, parse_dates=[0], index_col=0)
    cap = capacidad(nom, sol)
    panel(s.loc["2012":"2025"], cap, f"{nom}: series sincronizadas, bloque de validación B (FC efectiva = {cap:.0f} mm)", f"fig_13_{nom}_bloqueB.png")
    for ep, (a, b) in EPISODIOS.items():
        panel(s.loc[a:b], cap, f"{nom}: {ep}", f"fig_13_{nom}_{ep.split()[0]}.png")
        for r in balance(s, a, b):
            filas.append({"modelo": nom, "episodio": ep, **r})
    if nom == "M2":
        p = s.loc["1998":"2025"]
        cm = p.groupby(p.index.month)[["P", "ETp", "E", "q"]].mean() * 30.44
        cm["E_sobre_ETp"] = cm.E / cm.ETp
        cm.index.name = "mes"
        cm.round(3).to_csv(RAIZ / "resultados/ciclo_mensual_M2.csv")
        print(cm.round(2).to_string())
T = pd.DataFrame(filas)
T.round(4).to_csv(RAIZ / "resultados/balance_episodios.csv", index=False)
print(T.round(2).to_string())
print("residual maximo absoluto:", float(T.residual.abs().max()))
