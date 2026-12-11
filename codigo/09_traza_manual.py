"""
09_traza_manual.py - Guia 3A.5: seguimiento manual de dos dias consecutivos de M2 (uno lluvioso y otro seco).

Dias: 17 de marzo de 2003 (P = 12.0 mm, lluvioso) y 18 de marzo de 2003 (P = 0.4 mm, seco), bloque A, parametros de
V1_M2_chicama_iguales. El dia 17 activa el limite de percolacion (D = PERC), por eso se eligio.

Uso:
  python codigo/09_traza_manual.py              -> imprime SOLO los datos de entrada (estados del 16 de marzo, P, ETp, parametros)
  python codigo/09_traza_manual.py --verificar  -> imprime ademas cada flujo y estado que calcula el codigo, para comparar
La traza a mano la hace la autora ANTES de usar --verificar (guia 3A.5 y 3B.1).
"""
from pathlib import Path
import json
import sys

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from modelos import paso_m2

RAIZ = Path(__file__).resolve().parents[1]
DIAS = ["2003-03-17", "2003-03-18"]
par = json.loads((RAIZ / "parametros/soluciones/V1_M2_chicama_iguales.json").read_text(encoding="utf-8"))["parametros"]
s = pd.read_csv(RAIZ / "resultados/series/V1_M2_chicama_iguales.csv.gz", parse_dates=[0], index_col=0)
prev = s.loc[pd.Timestamp(DIAS[0]) - pd.Timedelta(days=1)]

print("Parametros:", {k: round(v, 4) for k, v in par.items()})
print(f"Estados al final del 2003-03-16:  SM = {prev.SM:.4f}   U = {prev.U:.4f}   L = {prev.L:.4f}  (mm)")
for d in DIAS:
    print(f"{d}:  P = {s.loc[d, 'P']:.4f} mm   ETp = {s.loc[d, 'ETp']:.4f} mm")

if "--verificar" in sys.argv:
    SM, U, L = prev.SM, prev.U, prev.L
    for d in DIAS:
        SM0, U0, L0 = SM, U, L
        SM, U, L, f = paso_m2(SM, U, L, s.loc[d, "P"], s.loc[d, "ETp"], **par)
        P = s.loc[d, "P"]
        bal = P - f["E"] - f["q"] - ((SM - SM0) + (U - U0) + (L - L0))
        print(f"\n{d} (codigo):  " + "  ".join(f"{k} = {v:.4f}" for k, v in f.items()))
        print(f"   estados finales: SM = {SM:.4f}  U = {U:.4f}  L = {L:.4f}   |  balance P - E - q - dS = {bal:.2e} mm")
        assert abs(SM - s.loc[d, "SM"]) < 1e-3 and abs(U - s.loc[d, "U"]) < 1e-3, "no coincide con la serie guardada"
