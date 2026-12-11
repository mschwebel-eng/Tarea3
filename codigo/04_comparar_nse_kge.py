"""
04_comparar_nse_kge.py - H06: compara M2 calibrado con NSE y con KGE (rangos Chicama, bloques iguales, calibracion en A).
Lee las soluciones y series guardadas por 02_calibrar.py; no recalibra.
Salidas: resultados/comparacion_nse_kge.csv, figuras/fig_06_nse_vs_kge.png
"""
from pathlib import Path
import json

import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

RAIZ = Path(__file__).resolve().parents[1]
IDS = {"NSE": "V1_M2_chicama_iguales", "KGE": "V1_M2_chicama_iguales_KGE"}
COL = {"NSE": "#1d6680", "KGE": "#c0392b"}

filas, series = [], {}
for f, i in IDS.items():
    sol = json.loads((RAIZ / f"parametros/soluciones/{i}.json").read_text(encoding="utf-8"))
    s = pd.read_csv(RAIZ / f"resultados/series/{i}.csv.gz", parse_dates=[0], index_col=0)
    series[f] = (s, sol["parametros"])
    p = s.loc["1998":"2025"]
    fila = {"funcion_objetivo": f, **{k: round(v, 4) for k, v in sol["parametros"].items()}}
    for b in ("A", "B"):
        fila.update({f"{k}_{b}": round(v, 3) for k, v in sol["metricas"][b].items()})
    fila.update({"E_mm_ano": round(p.E.mean() * 365.25), "q_mm_ano": round(p.q.mean() * 365.25),
                 "qr_mm_ano": round(p.qr.mean() * 365.25), "qb_mm_ano": round(p.qb.mean() * 365.25),
                 "SM_medio_mm": round(p.SM.mean(), 1), "U_medio_mm": round(p.U.mean(), 1), "L_medio_mm": round(p.L.mean(), 1)})
    filas.append(fila)
pd.DataFrame(filas).to_csv(RAIZ / "resultados/comparacion_nse_kge.csv", index=False)

ini, fin = "2012-09-01", "2014-08-31"          # dos anos hidrologicos del bloque de validacion B
fig, ax = plt.subplots(4, 1, figsize=(10, 10), sharex=True)
s0 = series["NSE"][0].loc[ini:fin]
ax[0].plot(s0.index, s0.q_obs, color="k", lw=1.2, label="observado")
for f, (s, par) in series.items():
    s = s.loc[ini:fin]
    ax[0].plot(s.index, s.q, color=COL[f], lw=1, label=f"M2 calibrado con {f}")
    ax[1].plot(s.index, s.SM / par["FC"], color=COL[f], lw=1, label=f"{f} (FC = {par['FC']:.0f} mm)")
    ax[2].plot(s.index, s.U, color=COL[f], lw=1, label=f)
    ax[3].plot(s.index, s.L, color=COL[f], lw=1, label=f)
ax[0].set_yscale("log"); ax[0].set_ylabel("q (mm/día, log)")
ax[1].set_ylabel("SM / FC (–)"); ax[2].set_ylabel("U, balde rápido (mm)"); ax[3].set_ylabel("L, balde lento (mm)")
ax[0].set_title("H06 · M2 calibrado con NSE y con KGE en el bloque A; validación en B (sep 2012 – ago 2014)", loc="left", fontsize=10)
for a in ax:
    a.legend(fontsize=8, loc="upper right"); a.grid(alpha=.3)
fig.tight_layout()
fig.savefig(RAIZ / "figuras/fig_06_nse_vs_kge.png", dpi=150)
print(pd.DataFrame(filas).T)
