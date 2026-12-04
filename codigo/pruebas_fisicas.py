"""
pruebas_fisicas.py - Pruebas fisicas y de depuracion antes de calibrar (guia 3A.4), con resultado esperado y obtenido.

Cada prueba usa forzamientos sinteticos (no datos de la cuenca) y el balance independiente de balance.py.
Salida: auditoria/pruebas_fisicas.csv y un resumen en pantalla. Termina con error si alguna prueba falla.
Uso: python codigo/pruebas_fisicas.py
"""
from pathlib import Path
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from modelos import simular_m1, simular_m2, simular_m4
from balance import balance_m1, balance_m2, cierra, TOL

RAIZ = Path(__file__).resolve().parents[1]
PAR = {"FC": 200.0, "beta": 2.0, "LP": 0.7, "PERC": 2.0, "k1": 0.2, "k2": 0.02}   # parametros ilustrativos (no calibrados)
N = 120
filas = []


def registrar(prueba, modelo, esperado, obtenido, ok):
    filas.append({"prueba": prueba, "modelo": modelo, "esperado": esperado, "obtenido": obtenido, "pasa": bool(ok)})


cero = np.zeros(N)
# 1) Sin lluvia, sin ET y sin almacenamiento inicial: no aparece agua
m1 = simular_m1(cero, cero, k=0.1, Sc=100.0, S0=0.0)
registrar("1. Sin lluvia, ET ni almacenamiento inicial", "M1", "q = 0 y S = 0 todos los dias",
          f"max q = {m1.q.max():.3g}, max S = {m1.S.max():.3g}", m1.q.max() == 0 and m1.S.max() == 0)
m2 = simular_m2(cero, cero, PAR, SM0=0.0)
registrar("1. Sin lluvia, ET ni almacenamiento inicial", "M2", "q = 0 y SM = U = L = 0",
          f"max q = {m2.q.max():.3g}, max(SM+U+L) = {(m2.SM + m2.U + m2.L).max():.3g}", m2.q.max() == 0 and (m2.SM + m2.U + m2.L).max() == 0)

# 2) Sin lluvia, con almacenamiento inicial y ET nula: el caudal sale de la reduccion del almacenamiento total
m1 = simular_m1(cero, cero, k=0.1, Sc=100.0, S0=50.0)
registrar("2. Sin lluvia, almacenamiento inicial, ET nula", "M1", "suma q = S0 - S_final",
          f"suma q = {m1.q.sum():.6f}; S0 - S_final = {50 - m1.S.iloc[-1]:.6f}", abs(m1.q.sum() - (50 - m1.S.iloc[-1])) < 1e-9)
m2 = simular_m2(cero, cero, PAR, SM0=100.0, U0=20.0, L0=40.0)
S_ini, S_fin = 160.0, (m2.SM + m2.U + m2.L).iloc[-1]
registrar("2. Sin lluvia, almacenamiento inicial, ET nula", "M2", "suma q = S_total inicial - S_total final; puede haber transferencias internas",
          f"suma q = {m2.q.sum():.6f}; dS total = {S_ini - S_fin:.6f}; percolacion U->L = {m2.D.sum():.2f} mm",
          abs(m2.q.sum() - (S_ini - S_fin)) < 1e-9)

# 3) Demanda mayor que el agua disponible: sin almacenamientos negativos ni ET de agua inexistente
P3 = np.where(np.arange(N) % 30 == 0, 5.0, 0.0)
E3 = np.full(N, 50.0)
m1 = simular_m1(P3, E3, k=0.1, Sc=100.0, S0=10.0)
registrar("3. ETp mucho mayor que el agua disponible", "M1", "S >= 0 y E <= S_anterior + P",
          f"min S = {m1.S.min():.3g}; max(E - agua disponible) = {(m1.E - (np.concatenate([[10.0], m1.S.values[:-1]]) + P3)).max():.3g}",
          m1.S.min() >= 0 and (m1.E - (np.concatenate([[10.0], m1.S.values[:-1]]) + P3)).max() <= 1e-12)
m2 = simular_m2(P3, E3, PAR, SM0=30.0, U0=5.0, L0=5.0)
registrar("3. ETp mucho mayor que el agua disponible", "M2", "SM, U, L >= 0",
          f"min SM = {m2.SM.min():.3g}, min U = {m2.U.min():.3g}, min L = {m2.L.min():.3g}", min(m2.SM.min(), m2.U.min(), m2.L.min()) >= 0)

# 4) Pulso identico sobre suelo seco y humedo: mas respuesta rapida en condiciones humedas
P4 = np.zeros(30); P4[1] = 40.0
seco = simular_m2(P4, np.zeros(30), PAR, SM0=0.2 * PAR["FC"])
humedo = simular_m2(P4, np.zeros(30), PAR, SM0=0.9 * PAR["FC"])
registrar("4. Pulso de 40 mm sobre suelo seco (SM/FC = 20 %) y humedo (90 %)", "M2",
          "recarga R + excedente X mayores con suelo humedo, porque R = P (SM/FC)^beta",
          f"R+X seco = {(seco.R + seco.X).sum():.2f} mm; humedo = {(humedo.R + humedo.X).sum():.2f} mm; pico q seco = {seco.q.max():.2f}, humedo = {humedo.q.max():.2f}",
          (humedo.R + humedo.X).sum() > (seco.R + seco.X).sum() and humedo.q.max() > seco.q.max())

# 5) Percolacion nula: el deposito lento no recibe recarga, pero puede descargar su almacenamiento inicial
P5 = np.where(np.arange(N) % 7 == 0, 20.0, 0.0)
m2 = simular_m2(P5, np.full(N, 3.0), {**PAR, "PERC": 0.0}, SM0=100.0, U0=0.0, L0=30.0)
registrar("5. PERC = 0", "M2", "D = 0 todos los dias; L solo disminuye (descarga su almacenamiento inicial)",
          f"suma D = {m2.D.sum():.3g}; L inicial 30 -> final {m2.L.iloc[-1]:.2f}; L nunca sube: {bool((np.diff(np.concatenate([[30.0], m2.L])) <= 1e-12).all())}",
          m2.D.sum() == 0 and (np.diff(np.concatenate([[30.0], m2.L])) <= 1e-12).all())

# 6) Unidades semidistribuidas identicas: la agregacion reproduce M2
rng = np.random.default_rng(1)
P6 = rng.gamma(0.4, 8.0, size=365); E6 = 3 + 1.5 * np.sin(np.arange(365) / 58)
base = simular_m2(P6, E6, PAR, SM0=0.5 * PAR["FC"])
agr, _ = simular_m4(np.column_stack([P6] * 4), np.column_stack([E6] * 4), [500, 800, 400, 470], [PAR] * 4, SM0_rel=0.5)
dif = float(np.abs(agr.q.values - base.q.values).max())
registrar("6. Cuatro unidades identicas (M4) frente a M2", "M4/M2", "q agregado = q de M2", f"max |diferencia| = {dif:.3g} mm/dia", dif < 1e-9)

# 7) Balance de masa independiente con forzamiento aleatorio de 3 anos
P7 = rng.gamma(0.5, 10.0, size=1095); E7 = 3 + 1.5 * np.sin(2 * np.pi * np.arange(1095) / 365)
m1 = simular_m1(P7, E7, k=0.05, Sc=150.0, S0=20.0)
b1 = balance_m1(m1, 20.0)
m2 = simular_m2(P7, E7, PAR, SM0=80.0, U0=3.0, L0=25.0)
b2 = balance_m2(m2, m2.attrs["iniciales"])
registrar("7. Balance independiente por compartimento, 3 anos aleatorios", "M1", f"|residual diario| <= {TOL} mm",
          f"max |residual| = {b1.max_abs_mm.max():.2e} mm", cierra(b1))
registrar("7. Balance independiente por compartimento, 3 anos aleatorios", "M2", f"|residual diario| <= {TOL} mm en SM, U, L y total",
          "; ".join(f"{r.compartimento}: {r.max_abs_mm:.1e}" for r in b2.itertuples()), cierra(b2))

T = pd.DataFrame(filas)
(RAIZ / "auditoria").mkdir(exist_ok=True)
T.to_csv(RAIZ / "auditoria/pruebas_fisicas.csv", index=False)
pd.set_option("display.max_colwidth", 120)
print(T[["prueba", "modelo", "obtenido", "pasa"]].to_string(index=False))
if not T.pasa.all():
    sys.exit("ALGUNA PRUEBA FALLA")
print(f"\n{len(T)} pruebas, todas pasan.")
