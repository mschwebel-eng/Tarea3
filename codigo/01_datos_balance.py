"""
01_datos_balance.py - Seccion 2 de la guia: serie diaria de forzamientos y caudal, control de datos y balance de largo plazo.

Entradas (datos/MANIFIESTO.csv): CAMELS-PE diario (P = PISCOp v2.1, q_obs = caudal observado en mm/dia) y la ETo FAO-56 diaria
de la Tarea 2 (ETp del modelo). Reglas: no se rellenan caudales faltantes; se usa una mascara comun de dias validos.
Salidas: datos/forzamientos/forzamientos_diarios.csv, resultados/balance_largo_plazo.csv, resultados/balance_anual.csv,
auditoria/conversion_unidades.csv, figuras/fig_01_ciclo_anual.png
"""
from pathlib import Path
import json

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

RAIZ = Path(__file__).resolve().parents[1]
DAT, RES, FIG, AUD = RAIZ / "datos", RAIZ / "resultados", RAIZ / "figuras", RAIZ / "auditoria"
for d in (RES, FIG, AUD):
    d.mkdir(exist_ok=True)

camels = pd.read_csv(DAT / "cuenca/PE_47E0A2A8.csv", parse_dates=["date"]).set_index("date")
eto = pd.read_csv(DAT / "forzamientos/eto_diaria_cuenca_tarea2.csv", parse_dates=["fecha"]).set_index("fecha").eto
A = float(pd.read_csv(DAT / "cuenca/PE_47E0A2A8_atributos.csv", index_col=0).iloc[:, 0]["area"])   # km2 (CAMELS-PE)

F = pd.DataFrame({"P": camels.prec, "ETp": eto, "q_obs": camels.flow_obs}).loc["1981-01-01":"2025-12-30"]
F.index.name = "fecha"
F.to_csv(DAT / "forzamientos/forzamientos_diarios.csv")

# --- control de datos
falt = {c: int(F[c].isna().sum()) for c in F}
print(f"periodo {F.index.min().date()} a {F.index.max().date()} ({len(F)} dias); faltantes: {falt}")
print(f"caudal observado desde {F.q_obs.first_valid_index().date()}; dias con caudal: {F.q_obs.notna().sum()}")

# --- control de unidades q = 86.4 Q / A con la serie mensual de la Tarea 1 (enero de 1998, calculado a mano)
Q_m3s, q_mmd_t1 = 144.778, 5.7602
q_mano = 86.4 * Q_m3s / A
pd.DataFrame([{"Q_m3_s (Tarea 1, ene-1998)": Q_m3s, "A_km2 (CAMELS-PE)": A, "q = 86.4 Q / A (mm/dia)": round(q_mano, 4),
               "q de la Tarea 1 (mm/dia)": q_mmd_t1, "q medio diario CAMELS ene-1998": round(F.q_obs.loc["1998-01"].mean(), 4),
               "coincide": abs(q_mano - q_mmd_t1) < 1e-3}]).to_csv(AUD / "conversion_unidades.csv", index=False)
print(f"control de unidades: 86.4 x {Q_m3s} / {A:.1f} = {q_mano:.4f} mm/dia (Tarea 1: {q_mmd_t1}; CAMELS: {F.q_obs.loc['1998-01'].mean():.4f})")

# --- balance de largo plazo sobre la mascara comun (P, ETp y q validos) y por ano
valido = F.notna().all(axis=1)
Fv = F[valido]
anual = Fv.groupby(Fv.index.year).agg(dias=("q_obs", "size"), P=("P", "sum"), ETp=("ETp", "sum"), q=("q_obs", "sum"))
anual = anual[anual.dias >= 0.9 * 365]                          # anos con al menos 90 % de dias validos
anual_e = anual[["P", "ETp", "q"]].mul(365.25 / anual.dias, axis=0)   # escalado a ano completo
anual_e["C"] = anual_e.q / anual_e.P
anual_e["P_menos_q"] = anual_e.P - anual_e.q
anual_e["dias"] = anual.dias
anual_e.round(2).to_csv(RES / "balance_anual.csv")
m = anual_e[["P", "ETp", "q", "P_menos_q"]].mean()
res = pd.Series({"anos": len(anual_e), "primer_ano": int(anual_e.index.min()), "ultimo_ano": int(anual_e.index.max()),
                 "P_mm": m.P, "ETp_mm": m.ETp, "q_mm": m.q, "C": m.q / m.P, "P_menos_q_mm": m.P_menos_q,
                 "phi_ETp_P": m.ETp / m.P, "ET_P": m.P_menos_q / m.P})
res.round(3).to_csv(RES / "balance_largo_plazo.csv", header=["valor"])
print("\nbalance de largo plazo:"); print(res.round(3).to_string())

# --- ciclo anual medio (mm/mes)
mens = Fv.groupby(Fv.index.month).mean() * 30.4
fig, ax = plt.subplots(figsize=(8, 4))
x = np.arange(1, 13)
ax.bar(x - 0.2, mens.P, 0.4, color="#1d6f8c", label="P (PISCOp)")
ax.bar(x + 0.2, mens.q_obs, 0.4, color="#c2452a", label="q observado")
ax.plot(x, mens.ETp, "o-", color="#b07a0c", label="ETp = ETo FAO-56 (Tarea 2)")
ax.set_xticks(x, ["E", "F", "M", "A", "M", "J", "J", "A", "S", "O", "N", "D"]); ax.set_ylabel("mm/mes")
ax.set_title(f"Ciclo anual medio, dias con P, ETp y q validos ({res.primer_ano:.0f}-{res.ultimo_ano:.0f})", loc="left", fontsize=10)
ax.legend(frameon=False, fontsize=9); ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout(); fig.savefig(FIG / "fig_01_ciclo_anual.png", dpi=200); plt.close(fig)
print(f"-> {FIG.relative_to(RAIZ) / 'fig_01_ciclo_anual.png'}")
