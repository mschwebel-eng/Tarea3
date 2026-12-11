"""
10_firmas.py - Guia 6.1: firmas hidrologicas de los modelos calibrados en V1 (bloques iguales, rangos Chicama), en el bloque
de validacion B (2012-2025), solo en dias con caudal observado (mascara comun).

Firmas: Q5, Q50, Q95 (probabilidad de excedencia), coeficiente de escorrentia, ciclo mensual, curva de duracion, maximo
diario anual medio, constante de recesion (mediana de -dln q/dt en dias de recesion de la epoca seca, may-oct), indice de
flujo base (BFI) con el filtro de Lyne-Hollick (alfa = 0.925, 3 pasadas; Ladson et al., 2013). En los modelos con deposito
lento se compara el BFI observado con la fraccion qb/q simulada; la separacion por filtro NO es una observacion directa del
flujo subterraneo.
Salidas: resultados/firmas.csv, figuras/fig_12_firmas.png
"""
from pathlib import Path
import sys

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, str(Path(__file__).resolve().parent))
import calibracion as C

RAIZ = C.RAIZ
MODELOS = {"M1": "V1_M1_chicama_iguales", "M2": "V1_M2_chicama_iguales", "M2 KGE": "V1_M2_chicama_iguales_KGE",
           "M2 + Nash": "V1_M2_nash", "M4a": "V1_M4a_chicama_iguales", "M4b": "V1_M4b_chicama_iguales"}
COL = {"observado": "k", "M1": "#9a7d0a", "M2": "#1d6680", "M2 KGE": "#c0392b", "M2 + Nash": "#7d3c98", "M4a": "#1e8449", "M4b": "#d35400"}


def lyne_hollick(q, a=0.925, pasadas=3):
    """Flujo base por filtro digital de Lyne-Hollick (adelante, atras, adelante). q sin huecos."""
    b = q.copy()
    for k in range(pasadas):
        x = b if k == 0 else b
        y = x[::-1] if k % 2 else x
        f = np.zeros_like(y)
        for t in range(1, len(y)):
            f[t] = a * f[t - 1] + (1 + a) / 2 * (y[t] - y[t - 1])
            f[t] = min(max(f[t], 0.0), y[t])
        bb = y - f
        b = bb[::-1] if k % 2 else bb
    return b


def recesion(q, idx):
    s = pd.Series(q, index=idx)
    d = np.log(s.clip(lower=1e-4)).diff()
    sel = (d < 0) & (d.shift(1) < 0) & s.index.month.isin([5, 6, 7, 8, 9, 10])
    return float(np.median(-d[sel])) if sel.sum() > 10 else np.nan


F = C.cargar_forzamientos(); m = C.mascaras(F, "iguales")["B"]
idx = F.index[m]
series = {"observado": F.q_obs.values[m]}
qb_frac = {}
for nom, i in MODELOS.items():
    f = RAIZ / f"resultados/series/{i}.csv.gz"
    if not f.exists():
        print("falta", f.name); continue
    s = pd.read_csv(f, parse_dates=[0], index_col=0)
    col = "q_con_nash" if "q_con_nash" in s.columns else "q"
    series[nom] = s[col].values[m]
    if "qb" in s.columns and col == "q":
        qb_frac[nom] = s.qb.values[m].sum() / s.q.values[m].sum()
    elif col == "q_con_nash":
        qb_frac[nom] = s.qb.values[m].sum() / s.q_con_nash.values[m].sum()
P = F.P.values[m]
# BFI observado: el filtro necesita serie continua -> se aplica por tramos continuos de >= 60 dias
qo = pd.Series(F.q_obs.values, index=F.index).loc["2012":"2025"]
bfi_num = bfi_den = 0.0
for _, g in qo.groupby(qo.isna().cumsum()):
    g = g.dropna()
    if len(g) >= 60:
        b = lyne_hollick(g.values); bfi_num += b.sum(); bfi_den += g.values.sum()
filas = []
for nom, q in series.items():
    an = pd.Series(q, index=idx).groupby(idx.year).max()
    filas.append({"serie": nom, "q_medio_mm_d": q.mean(), "Q5": np.quantile(q, .95), "Q50": np.quantile(q, .5), "Q95": np.quantile(q, .05),
                  "C_escorrentia": q.sum() / P.sum(), "max_diario_anual_medio": an.mean(), "k_recesion_seca": recesion(q, idx),
                  "BFI_LyneHollick": (bfi_num / bfi_den) if nom == "observado" else float(np.sum(lyne_hollick(q)) / q.sum()),
                  "fraccion_qb_simulada": qb_frac.get(nom, np.nan)})
T = pd.DataFrame(filas)
T.round(4).to_csv(RAIZ / "resultados/firmas.csv", index=False)

fig, ax = plt.subplots(1, 2, figsize=(12, 4.5))
for nom, q in series.items():
    qs = np.sort(q)[::-1]; pe = np.arange(1, len(qs) + 1) / (len(qs) + 1) * 100
    ax[0].plot(pe, qs, color=COL[nom], lw=1.6 if nom == "observado" else 1, label=nom)
    ax[1].plot(range(1, 13), pd.Series(q, index=idx).groupby(idx.month).mean().values, color=COL[nom], lw=1.6 if nom == "observado" else 1, marker="o", ms=3, label=nom)
ax[0].set_yscale("log"); ax[0].set_xlabel("probabilidad de excedencia (%)"); ax[0].set_ylabel("q (mm/día)")
ax[0].set_title("Curva de duración, bloque B (validación)", loc="left", fontsize=10)
ax[1].set_xticks(range(1, 13)); ax[1].set_xlabel("mes"); ax[1].set_ylabel("q medio (mm/día)")
ax[1].set_title("Ciclo mensual, bloque B", loc="left", fontsize=10)
for a in ax: a.grid(alpha=.3); a.legend(fontsize=8)
fig.tight_layout(); fig.savefig(RAIZ / "figuras/fig_12_firmas.png", dpi=150)
pd.set_option("display.width", 200)
print(T.round(3).to_string())
