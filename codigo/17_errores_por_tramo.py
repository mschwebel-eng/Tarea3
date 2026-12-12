"""
17_errores_por_tramo.py - Errores de los modelos calibrados en V1 por tramos de percentil del caudal observado,
en el bloque de validacion B (2012-2025), solo en dias con caudal observado.

Tramos (percentiles de NO excedencia del caudal observado en B): < P5, P5-P25, P25-P50, P50-P75, P75-P95, > P95.
Ojo con la notacion de la guia: Q95 (excedido el 95 % del tiempo, estiaje) = P5; Q5 (excedido el 5 %, crecientes) = P95.

Por tramo y modelo: n, q_obs y q_sim medios, error medio (sim - obs), PBIAS = 100*sum(sim-obs)/sum(obs), MAE, y como
diagnostico fisico (solo lo que muestran las series): SM medio, U medio, L medio, fraccion qb/q y qr/q simuladas, lluvia del
dia y de los 5 dias previos. Ademas: percentil exacto (rango empirico del q_obs) del dia con mayor error absoluto y del dia
con mayor error relativo, y el percentil (en 100 tramos de 1 %) con mayor MAE y con mayor |PBIAS|. Q5, Q50, Q95 de la curva de
duracion simulada frente a la observada.
Salidas: resultados/errores_por_tramo.csv, errores_extremos.csv, errores_cuantiles.csv, errores_calendario_minimos.csv,
         figuras/fig_17_errores_por_tramo.png
"""
from pathlib import Path
import sys

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

RAIZ = Path(__file__).resolve().parents[1]
MODELOS = {"M1": "V1_M1_chicama_iguales", "M2": "V1_M2_chicama_iguales", "M2 KGE": "V1_M2_chicama_iguales_KGE",
           "M2 + Nash": "V1_M2_nash", "M4a": "V1_M4a_chicama_iguales", "M4b": "V1_M4b_chicama_iguales"}
COL = {"M1": "#9a7d0a", "M2": "#1d6680", "M2 KGE": "#c0392b", "M2 + Nash": "#7d3c98", "M4a": "#1e8449", "M4b": "#d35400"}
CORTES = [5, 25, 50, 75, 95]
NOMBRES = ["< P5", "P5–P25", "P25–P50", "P50–P75", "P75–P95", "> P95"]

base = pd.read_csv(RAIZ / "resultados/series/V1_M2_chicama_iguales.csv.gz", parse_dates=[0], index_col=0)
B = base.loc["2012-01-01":"2025-12-31"]
m = B.q_obs.notna().values
qo = B.q_obs.values[m]
P = B.P.values[m]
P5d = base.P.rolling(5).sum().shift(1).loc[B.index].values[m]          # lluvia de los 5 dias previos
lim = np.percentile(qo, CORTES)
tramo = np.digitize(qo, lim)                                            # 0..5
rango = (pd.Series(qo).rank(method="average").values - 0.5) / len(qo) * 100   # percentil empirico de cada dia
assert len(qo) > 1000 and np.all(np.diff(lim) > 0)

filas, ext, cua = [], [], []
cuant = lambda x, p: np.percentile(x, 100 - p)                         # Qp = caudal excedido el p % del tiempo
for nom, arch in MODELOS.items():
    s = pd.read_csv(RAIZ / f"resultados/series/{arch}.csv.gz", parse_dates=[0], index_col=0).loc[B.index]
    assert s.index.equals(B.index) and np.allclose(s.q_obs.values[m], qo)
    if nom == "M2 + Nash":
        e2 = pd.read_csv(RAIZ / "resultados/series/V1_M2_chicama_iguales.csv.gz", parse_dates=[0], index_col=0).loc[B.index]
        qs = s.q_con_nash.values[m]; qr = s.qr_transitado.values[m]; qb = s.qb.values[m]
        SM, U, L = e2.SM.values[m], e2.U.values[m], e2.L.values[m]
    else:
        qs = s.q.values[m]
        qr = s.qr.values[m] if "qr" in s else np.full(len(qs), np.nan)
        qb = s.qb.values[m] if "qb" in s else np.full(len(qs), np.nan)
        SM = s.SM.values[m] if "SM" in s else s.S.values[m]
        U = s.U.values[m] if "U" in s else np.full(len(qs), np.nan)
        L = s.L.values[m] if "L" in s else np.full(len(qs), np.nan)
    e = qs - qo; ae = np.abs(e)
    for t, nt in enumerate(NOMBRES):
        k = tramo == t
        filas.append({"modelo": nom, "tramo": nt, "q_obs_min": qo[k].min(), "q_obs_max": qo[k].max(), "n_dias": int(k.sum()),
                      "q_obs_medio": qo[k].mean(), "q_sim_medio": qs[k].mean(), "error_medio": e[k].mean(),
                      "PBIAS_%": 100 * e[k].sum() / qo[k].sum(), "MAE": ae[k].mean(),
                      "fraccion_del_error_abs_total_%": 100 * ae[k].sum() / ae.sum(),
                      "SM_o_S_medio_mm": SM[k].mean(), "U_medio_mm": U[k].mean(), "L_medio_mm": L[k].mean(),
                      "qb_sobre_q": qb[k].sum() / qs[k].sum(), "qr_sobre_q": qr[k].sum() / qs[k].sum(),
                      "P_dia_mm": P[k].mean(), "P_5dias_previos_mm": P5d[k].mean()})
    # extremos por dia
    i = int(np.argmax(ae))
    pos = qo > 0                                                        # 3 dias con q_obs = 0 (ene 2019): error relativo infinito
    rel = np.where(pos, e / np.where(pos, qo, 1), np.nan); j = int(np.nanargmax(rel)); jn = int(np.nanargmin(rel))
    # extremos en 100 tramos de 1 %
    r1 = np.minimum((rango // 1).astype(int), 99)
    mae1 = np.array([ae[r1 == p].mean() for p in range(100)])
    pb1 = np.array([100 * e[r1 == p].sum() / qo[r1 == p].sum() for p in range(100)])
    ext.append({"modelo": nom,
                "dia_max_error_abs": B.index[m][i].date(), "percentil_dia_max_error_abs": rango[i], "q_obs": qo[i], "q_sim": qs[i], "error": e[i],
                "dia_max_error_rel": B.index[m][j].date(), "percentil_dia_max_error_rel": rango[j], "q_obs_rel": qo[j], "q_sim_rel": qs[j], "error_rel_%": 100 * rel[j],
                "dia_max_subestimacion_rel": B.index[m][jn].date(), "percentil_dia_max_subest": rango[jn], "q_obs_sub": qo[jn], "q_sim_sub": qs[jn], "error_rel_sub_%": 100 * rel[jn],
                "dias_q_obs_cero": int((~pos).sum()),
                "percentil_1%_max_MAE": f"P{np.argmax(mae1)}–P{np.argmax(mae1) + 1}", "MAE_max": mae1.max(),
                "percentil_1%_max_abs_PBIAS": f"P{np.nanargmax(np.abs(pb1))}–P{np.nanargmax(np.abs(pb1)) + 1}", "PBIAS_en_ese_tramo_%": pb1[np.nanargmax(np.abs(pb1))]})
    for p in (5, 50, 95):
        cua.append({"modelo": nom, "cuantil": f"Q{p}", "observado": cuant(qo, p), "simulado": cuant(qs, p),
                    "error_rel_%": 100 * (cuant(qs, p) - cuant(qo, p)) / cuant(qo, p)})
    if nom == "M2":
        MAE1_M2, PB1_M2 = mae1, pb1
    globals().setdefault("CURVAS", {})[nom] = (mae1, pb1)

T = pd.DataFrame(filas); X = pd.DataFrame(ext); Q = pd.DataFrame(cua)
T.round(4).to_csv(RAIZ / "resultados/errores_por_tramo.csv", index=False)
X.round(4).to_csv(RAIZ / "resultados/errores_extremos.csv", index=False)
Q.round(4).to_csv(RAIZ / "resultados/errores_cuantiles.csv", index=False)

# figura
fig, ax = plt.subplots(2, 2, figsize=(13, 8))
x = np.arange(len(NOMBRES)); w = 0.13
for k, nom in enumerate(MODELOS):
    t = T[T.modelo == nom]
    ax[0, 0].bar(x + (k - 2.5) * w, t["PBIAS_%"], w, color=COL[nom], label=nom)
    for xi, v in zip(x + (k - 2.5) * w, t["PBIAS_%"]):
        if v > 700: ax[0, 0].text(xi, 690, f"{v:.0f}", rotation=90, ha="center", va="top", fontsize=7, color="w")
    ax[0, 1].bar(x + (k - 2.5) * w, t["MAE"], w, color=COL[nom], label=nom)
    mae1, pb1 = CURVAS[nom]
    ax[1, 0].plot(np.arange(100) + 0.5, pb1, color=COL[nom], lw=1.2, label=nom)
    ax[1, 1].plot(np.arange(100) + 0.5, mae1, color=COL[nom], lw=1.2, label=nom)
for a, tt, yl in ((ax[0, 0], "PBIAS por tramo (positivo = sobreestima)", "PBIAS (%)"), (ax[0, 1], "Error absoluto medio por tramo", "MAE (mm/d)")):
    a.set_xticks(x); a.set_xticklabels([f"{n}\n{T.q_obs_min.iloc[i]:.2f}–{T.q_obs_max.iloc[i]:.2f}" for i, n in enumerate(NOMBRES)], fontsize=8)
    a.set_title(tt, loc="left", fontsize=10); a.set_ylabel(yl); a.axhline(0, color="k", lw=.6); a.grid(axis="y", alpha=.3)
ax[0, 0].set_ylim(-150, 700); ax[0, 0].legend(fontsize=8, ncol=3)
ax[1, 0].set_ylim(-150, 700)
for a, tt, yl in ((ax[1, 0], "PBIAS en tramos de 1 % del caudal observado", "PBIAS (%)"), (ax[1, 1], "MAE en tramos de 1 % del caudal observado", "MAE (mm/d)")):
    a.set_title(tt, loc="left", fontsize=10); a.set_ylabel(yl); a.set_xlabel("percentil de no excedencia de q_obs en B"); a.axhline(0, color="k", lw=.6)
    for c in CORTES: a.axvline(c, color="0.7", lw=.6, ls="--")
    a.grid(alpha=.3)
ax[1, 1].set_yscale("log")
fig.suptitle("Errores por tramo de caudal observado · validación 2012–2025 (V1)", fontsize=11)
fig.tight_layout(); fig.savefig(RAIZ / "figuras/fig_17_errores_por_tramo.png", dpi=150); plt.close(fig)

# cuando ocurren los minimos: dias con q_obs < P5 frente a dias con q_sim(M2) < su propio P5
s2 = base.loc[B.index][m]; qs2 = s2.q.values
cal = pd.DataFrame({"mes": range(1, 13),
                    "dias_q_obs_bajo_P5_obs": [int(((qo < lim[0]) & (s2.index.month == k)).sum()) for k in range(1, 13)],
                    "dias_q_sim_M2_bajo_P5_sim": [int(((qs2 < np.percentile(qs2, 5)) & (s2.index.month == k)).sum()) for k in range(1, 13)],
                    "q_obs_medio": [qo[s2.index.month == k].mean() for k in range(1, 13)],
                    "q_sim_M2_medio": [qs2[s2.index.month == k].mean() for k in range(1, 13)],
                    "L_M2_medio": [s2.L.values[s2.index.month == k].mean() for k in range(1, 13)]})
cal.round(4).to_csv(RAIZ / "resultados/errores_calendario_minimos.csv", index=False)
print(cal.round(3).to_string(index=False))
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30)
print("limites P5,P25,P50,P75,P95 (mm/d):", np.round(lim, 4), "dias:", len(qo))
print(T[["modelo", "tramo", "n_dias", "q_obs_medio", "q_sim_medio", "error_medio", "PBIAS_%", "MAE", "fraccion_del_error_abs_total_%"]].round(3).to_string(index=False))
print(T[["modelo", "tramo", "SM_o_S_medio_mm", "U_medio_mm", "L_medio_mm", "qb_sobre_q", "qr_sobre_q", "P_dia_mm", "P_5dias_previos_mm"]].round(3).to_string(index=False))
print(X.round(3).to_string(index=False)); print(Q.round(3).to_string(index=False))
