"""
06_sensibilidad.py - Guia 6.2 (H08): experimentos controlados con M2 calibrado (V1_M2_chicama_iguales), sin recalibrar.

* Perturbaciones permanentes (FC, P, ETp, PERC, k1, k2): se repite la simulacion completa desde 1981, es decir, se repite el
  calentamiento. Indicadores sobre 1998-2025 (todos los dias simulados): caudal medio, Q5 y Q95 (probabilidad de excedencia),
  ET real, SM medio y L medio. Elasticidades (dq/q)/(dX/X) para P y ETp, total, en epoca de lluvias (ene-abr) y seca (jun-sep).
* k1 -50 % violaria k2 < k1 (0.046 < 0.047): no es admisible y se reporta como tal.
* Humedad antecedente: un evento real (la mayor lluvia de 5 dias de 2012-2025), 30 dias desde SM0 = 10, 50 y 90 % de FC,
  con U y L iguales a los de la simulacion base ese dia; sin nuevo calentamiento.
Salidas: resultados/sensibilidad.csv, resultados/sensibilidad_antecedente.csv, figuras/fig_08_sensibilidad.png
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
from modelos import simular_m2

RAIZ = C.RAIZ
sol = json.loads((RAIZ / "parametros/soluciones/V1_M2_chicama_iguales.json").read_text(encoding="utf-8"))
PAR = sol["parametros"]
F = C.cargar_forzamientos()
P0, E0 = F.P.values, F.ETp.values
per = (F.index >= "1998-01-01")
lluv = per & F.index.month.isin([1, 2, 3, 4])
seca = per & F.index.month.isin([6, 7, 8, 9])


def indicadores(df):
    q = df.q.values
    return {"q_medio_mm_d": q[per].mean(), "q_lluvias": q[lluv].mean(), "q_seca": q[seca].mean(),
            "Q5_mm_d": np.quantile(q[per], 0.95), "Q95_mm_d": np.quantile(q[per], 0.05),
            "E_mm_ano": df.E.values[per].mean() * 365.25, "SM_medio_mm": df.SM.values[per].mean(), "L_medio_mm": df.L.values[per].mean()}


base = indicadores(simular_m2(P0, E0, PAR))
filas = [{"factor": "base", "cambio_%": 0, **base}]
casos = [("FC", c) for c in (-50, -25, 25, 50)] + [("P", c) for c in (-20, -10, 10, 20)] + [("ETp", c) for c in (-20, -10, 10, 20)] \
    + [(p, c) for p in ("PERC", "k1", "k2") for c in (-50, 50)]
for fac, c in casos:
    par, P, E = dict(PAR), P0, E0
    if fac == "P":
        P = P0 * (1 + c / 100)
    elif fac == "ETp":
        E = E0 * (1 + c / 100)
    else:
        par[fac] = PAR[fac] * (1 + c / 100)
    if not par["k2"] < par["k1"]:
        filas.append({"factor": fac, "cambio_%": c, "nota": f"no admisible: k2 = {par['k2']:.3f} >= k1 = {par['k1']:.3f}"})
        continue
    filas.append({"factor": fac, "cambio_%": c, **indicadores(simular_m2(P, E, par))})
T = pd.DataFrame(filas)
for col in ("q_medio_mm_d", "q_lluvias", "q_seca", "Q5_mm_d", "Q95_mm_d", "E_mm_ano", "SM_medio_mm", "L_medio_mm"):
    T[f"d_{col}_%"] = 100 * (T[col] / base[col] - 1)
for col, nom in (("q_medio_mm_d", "elasticidad"), ("q_lluvias", "elasticidad_lluvias"), ("q_seca", "elasticidad_seca")):
    T[nom] = np.where(T.factor.isin(["P", "ETp"]), T[f"d_{col}_%"] / T["cambio_%"].replace(0, np.nan), np.nan)
T.round(4).to_csv(RAIZ / "resultados/sensibilidad.csv", index=False)

# --- humedad antecedente: evento controlado
Fb = F.loc["2012-01-01":]
p5 = Fb.P.rolling(5).sum()
fin_ev = p5.idxmax(); ini = fin_ev - pd.Timedelta(days=4)
i0 = F.index.get_loc(ini)
bse = simular_m2(P0, E0, PAR)
U0, L0 = bse.U.values[i0 - 1], bse.L.values[i0 - 1]
ev = []
fig, ax = plt.subplots(1, 2, figsize=(11, 4))
for frac in (0.1, 0.5, 0.9):
    d = simular_m2(P0[i0:i0 + 30], E0[i0:i0 + 30], PAR, SM0=frac * PAR["FC"], U0=U0, L0=L0)
    ev.append({"SM0_fraccion_FC": frac, "inicio": str(ini.date()), "P_30d_mm": d.P.sum(), "R_mas_X_mm": (d.R + d.X).sum(),
               "q_30d_mm": d.q.sum(), "q_pico_mm_d": d.q.max(), "E_30d_mm": d.E.sum(), "SM_final_mm": d.SM.iloc[-1]})
    ax[1].plot(np.arange(1, 31), d.q, label=f"SM0 = {int(frac*100)} % FC")
pd.DataFrame(ev).round(3).to_csv(RAIZ / "resultados/sensibilidad_antecedente.csv", index=False)
ax[1].set_xlabel(f"día desde {ini.date()}"); ax[1].set_ylabel("q (mm/día)"); ax[1].legend(fontsize=8)
ax[1].set_title("Humedad antecedente, mismo evento", loc="left", fontsize=10)
Tp = T.dropna(subset=["q_medio_mm_d"])
Tp = Tp[Tp.factor != "base"]
etq = Tp.factor + " " + Tp["cambio_%"].map(lambda v: f"{v:+d} %")
ax[0].barh(etq, Tp["d_q_medio_mm_d_%"], color="#1d6680", label="caudal medio")
ax[0].barh(etq, Tp["d_Q95_mm_d_%"], color="#c0392b", alpha=.45, label="Q95 (estiaje)")
ax[0].axvline(0, color="k", lw=.8); ax[0].set_xlabel("cambio respecto a la base (%)"); ax[0].legend(fontsize=8)
ax[0].set_title("Perturbaciones permanentes (1998–2025)", loc="left", fontsize=10); ax[0].tick_params(axis="y", labelsize=7)
for a in ax: a.grid(alpha=.3)
fig.tight_layout(); fig.savefig(RAIZ / "figuras/fig_08_sensibilidad.png", dpi=150)
pd.set_option("display.width", 200)
print(T[["factor", "cambio_%", "d_q_medio_mm_d_%", "d_Q5_mm_d_%", "d_Q95_mm_d_%", "d_E_mm_ano_%", "d_SM_medio_mm_%", "elasticidad", "elasticidad_lluvias", "elasticidad_seca"]].round(2).to_string())
print(pd.DataFrame(ev).round(2).to_string())
