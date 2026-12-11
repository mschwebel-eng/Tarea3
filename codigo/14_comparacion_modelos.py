"""
14_comparacion_modelos.py - Guia 6.4 (H10): comparacion M1-M2-M4a-M4b en V1 (calibracion A, validacion B, NSE,
rangos Chicama, bloques iguales), mas dos experimentos sin recalibrar:
 * M2 -> M4a: parametros de M2 transferidos a M4a (aisla el efecto de repartir la lluvia y la ETp por bandas).
 * M4b fisico vs homogeneo: con los demas parametros de M2, FC_i = lambda*AWC_i con lambda = FC_M2 / sum(w_i AWC_i),
   frente a la version homogenea cuya FC es el promedio ponderado de esas FC_i (= FC_M2, igual a la transferencia M2 -> M4a).
Reporta metricas en A y B, parametros, costo computacional (evaluaciones y segundos), residual de masa y la humedad media
del suelo por banda.
Salidas: resultados/comparacion_modelos.csv, resultados/comparacion_sm_bandas.csv, figuras/fig_16_comparacion.png
"""
from pathlib import Path
import json
import sys
import time

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, str(Path(__file__).resolve().parent))
import calibracion as C
import metricas as Mt
from modelos import simular_m4
from balance import balance_m1, balance_m2

RAIZ = C.RAIZ
F = C.cargar_forzamientos(); m = C.mascaras(F, "iguales")
obs = F.q_obs.values
d4 = C.datos_m4()
sols = {k: json.loads((RAIZ / f"parametros/soluciones/V1_{k}_chicama_iguales.json").read_text(encoding="utf-8")) for k in ("M1", "M2", "M4a", "M4b")}


def fila(nombre, q, extra):
    r = {"configuracion": nombre, **extra}
    for b in ("A", "B"):
        r.update({f"{k}_{b}": v for k, v in Mt.todas(obs[m[b]], q[m[b]]).items()})
    return r


def residual(modelo, df, partes=None):
    if modelo == "M1":
        return float(balance_m1(df, 0.0).max_abs_mm.max())
    if partes is None:
        return float(balance_m2(df, df.attrs["iniciales"]).max_abs_mm.max())
    return float(max(balance_m2(p, p.attrs["iniciales"]).max_abs_mm.max() for p in partes))


filas, sm_b = [], []
for k, s in sols.items():
    x = [s["parametros"][p] for p in C.NOMBRES[k]]
    t0 = time.time()
    if k in ("M4a", "M4b"):
        ag, partes = simular_m4(d4["P"], d4["ETp"], d4["areas"], C.par_unidades(k, x))
        q, res = ag.q.values, residual(k, ag, partes)
        for i, p in enumerate(partes):
            fc = C.par_unidades(k, x)[i]["FC"]
            sm_b.append({"configuracion": f"{k} calibrado", "banda": i + 1, "FC_mm": fc, "SM_medio_mm": p.SM.values[m["B"]].mean(),
                         "SM_FC_medio": p.SM.values[m["B"]].mean() / fc, "E_mm_ano": p.E.values[m["B"]].mean() * 365.25,
                         "q_mm_ano": p.q.values[m["B"]].mean() * 365.25})
    else:
        df = C.simular(k, F, x); q, res = df.q.values, residual(k, df)
    seg_sim = time.time() - t0
    filas.append(fila(f"{k} calibrado (V1)", q, {"parametros": json.dumps({a: round(b, 4) for a, b in s["parametros"].items()}),
                                                  "evaluaciones": s["evaluaciones"], "segundos_calibracion": s["segundos"],
                                                  "segundos_una_simulacion": round(seg_sim, 3), "residual_max_mm": res}))

# --- transferencia M2 -> M4a (sin recalibrar) = version homogenea
p2 = sols["M2"]["parametros"]; x2 = [p2[n] for n in C.NOMBRES["M2"]]
ag, partes = simular_m4(d4["P"], d4["ETp"], d4["areas"], C.par_unidades("M4a", x2))
filas.append(fila("M2 -> M4a sin recalibrar (FC homogenea = FC_M2)", ag.q.values, {"residual_max_mm": residual("M4a", ag, partes)}))
for i, p in enumerate(partes):
    sm_b.append({"configuracion": "M4 homogeneo (parametros M2)", "banda": i + 1, "FC_mm": p2["FC"], "SM_medio_mm": p.SM.values[m["B"]].mean(),
                 "SM_FC_medio": p.SM.values[m["B"]].mean() / p2["FC"], "E_mm_ano": p.E.values[m["B"]].mean() * 365.25,
                 "q_mm_ano": p.q.values[m["B"]].mean() * 365.25})
# --- M4b fisico sin recalibrar
w = d4["areas"] / d4["areas"].sum()
lam = p2["FC"] / float((w * d4["AWC"]).sum())
xb = [lam] + x2[1:]
ag, partes = simular_m4(d4["P"], d4["ETp"], d4["areas"], C.par_unidades("M4b", xb))
filas.append(fila(f"M4b fisico sin recalibrar (lambda = {lam:.3f}, parametros M2)", ag.q.values, {"residual_max_mm": residual("M4b", ag, partes)}))
for i, p in enumerate(partes):
    fc = lam * d4["AWC"][i]
    sm_b.append({"configuracion": "M4b fisico (parametros M2)", "banda": i + 1, "FC_mm": fc, "SM_medio_mm": p.SM.values[m["B"]].mean(),
                 "SM_FC_medio": p.SM.values[m["B"]].mean() / fc, "E_mm_ano": p.E.values[m["B"]].mean() * 365.25,
                 "q_mm_ano": p.q.values[m["B"]].mean() * 365.25})

T = pd.DataFrame(filas); S = pd.DataFrame(sm_b)
T.to_csv(RAIZ / "resultados/comparacion_modelos.csv", index=False)
S.round(3).to_csv(RAIZ / "resultados/comparacion_sm_bandas.csv", index=False)
pd.set_option("display.width", 250)
print(T[["configuracion", "NSE_A", "NSE_B", "KGE_B", "NSE_log_B", "PBIAS_%_B", "residual_max_mm"]].round(3).to_string())
print(S.round(2).to_string())

fig, ax = plt.subplots(1, 3, figsize=(13, 4))
etq = ["M1", "M2", "M4a", "M4b"]
for j, (met, nom) in enumerate((("NSE", "NSE"), ("KGE", "KGE"), ("NSE_log", "NSE log"))):
    a = [T.loc[i, f"{met}_A"] for i in range(4)]; b = [T.loc[i, f"{met}_B"] for i in range(4)]
    xx = np.arange(4)
    ax[j].bar(xx - .2, a, .4, label="A (calibración)", color="#9aa7ae"); ax[j].bar(xx + .2, b, .4, label="B (validación)", color="#1d6680")
    ax[j].set_xticks(xx); ax[j].set_xticklabels(etq); ax[j].set_title(nom, loc="left", fontsize=10); ax[j].grid(alpha=.3, axis="y")
    ax[j].axhline(0, color="k", lw=.6)
ax[0].legend(fontsize=8)
fig.suptitle("V1: M1, M2, M4a y M4b calibrados en A y validados en B", fontsize=10)
fig.tight_layout(); fig.savefig(RAIZ / "figuras/fig_16_comparacion.png", dpi=150)
