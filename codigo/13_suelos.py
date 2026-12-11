"""
13_suelos.py - Guia 6.0A, actividades 1 y 4 (nucleo).

Actividad 1: perfiles por banda de altura de textura (arena, arcilla, limo = 100 - arena - arcilla; g/kg -> %) y de agua
retenida a 33 kPa (capacidad de campo) y 1500 kPa (marchitez), SoilGrids 2.0 (Poggio et al., 2021), 6 capas hasta 200 cm.
AWC por capa = (theta_33 - theta_1500) * espesor. Incertidumbre: (a) variabilidad espacial dentro de la banda (desviacion);
(b) envolvente con los cuantiles 5 % y 95 % de SoilGrids: AWC_bajo = sum(theta33_Q05 - theta1500_Q95)*e y
AWC_alto = sum(theta33_Q95 - theta1500_Q05)*e (0-100 cm). La envolvente es conservadora y NO es un intervalo de confianza.
Se distingue agua disponible (AWC) de almacenamiento total a 33 kPa.

Actividad 4: dos parametrizaciones de M2 motivadas por los suelos, con identica lluvia, ETp y SM/FC inicial (0.5), U = L = 0,
ano hidrologico sep 2016 - ago 2017 (incluye el Nino costero). lambda = FC_M2 / AWC_0-100 medio de la cuenca.
  Suelo somero  : FC = lambda * AWC(0-60 cm)    PERC = 4.11 mm/d (valor calibrado; roca fracturada bajo un suelo delgado)
  Suelo profundo: FC = lambda * AWC(0-200 cm)   PERC = 2.05 mm/d (la mitad; mas arcilla en profundidad)
Para separar FC y PERC se corren las 4 combinaciones (perturbaciones individuales). Los demas parametros son los de M2 (V1).
PERC es un parametro conceptual de transferencia diaria (mm/d) y k2 una constante de recesion: no son Ks ni conductividad.
Salidas: resultados/suelos_perfiles.csv, resultados/suelos_awc_incertidumbre.csv, resultados/suelos_actividad4.csv,
         figuras/fig_14_perfiles_suelo.png, figuras/fig_15_actividad4.png
"""
from pathlib import Path
import json
import sys

import numpy as np
import pandas as pd
import rasterio
from shapely.geometry import shape, Point
from shapely.prepared import prep
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, str(Path(__file__).resolve().parent))
import calibracion as C
from modelos import simular_m2

RAIZ = C.RAIZ
SG = RAIZ / "datos/suelos/soilgrids"
CAPAS = [("0-5cm", 50, 2.5), ("5-15cm", 100, 10), ("15-30cm", 150, 22.5), ("30-60cm", 300, 45), ("60-100cm", 400, 80), ("100-200cm", 1000, 150)]
BORDES = [600, 1500, 2500, 3500, 4500]
NOMB = ["B1 678–1500 m", "B2 1500–2500 m", "B3 2500–3500 m", "B4 3500–4317 m"]


def leer(nombre):
    with rasterio.open(SG / f"{nombre}.tif") as s:
        a = s.read(1).astype(float); t = s.transform; nd = s.nodata
    if nd is not None: a[a == nd] = np.nan
    a[a <= 0] = np.nan
    return a, t


geo = json.loads((RAIZ / "datos/cuenca/cuenca_el_tambo_wgs84.geojson").read_text(encoding="utf-8"))
geom = shape(geo["features"][0]["geometry"]) if "features" in geo else shape(geo)
pg = prep(geom)
a0, ts = leer("wv0033_0-5cm_mean")
rr, cc = np.indices(a0.shape)
lon = ts.c + (cc + 0.5) * ts.a; lat = ts.f + (rr + 0.5) * ts.e
dentro = np.array([pg.contains(Point(x, y)) for x, y in zip(lon.ravel(), lat.ravel())]).reshape(a0.shape)
import glob
from rasterio.merge import merge
srcs = [rasterio.open(f) for f in sorted(glob.glob(str(RAIZ / "datos/cuenca/dem/*.tif")))]
dem, tr = merge(srcs)
meta = srcs[0].meta.copy(); meta.update(height=dem.shape[1], width=dem.shape[2], transform=tr)
with rasterio.MemoryFile() as mf:
    with mf.open(**meta) as ds:
        ds.write(dem)
        z = np.array([v[0] for v in ds.sample(zip(lon[dentro], lat[dentro]))], float)
banda = np.digitize(z, BORDES) - 1

# ---------------- actividad 1: perfiles
fil = []
for c, e, zc in CAPAS:
    sand = leer(f"sand_{c}_mean")[0][dentro] / 10; clay = leer(f"clay_{c}_mean")[0][dentro] / 10
    t33 = leer(f"wv0033_{c}_mean")[0][dentro] / 1000; t15 = leer(f"wv1500_{c}_mean")[0][dentro] / 1000
    for b in range(4):
        s = banda == b
        fil.append({"banda": NOMB[b], "capa": c, "profundidad_media_cm": zc, "espesor_mm": e,
                    "arena_%": np.nanmean(sand[s]), "arcilla_%": np.nanmean(clay[s]), "limo_%": 100 - np.nanmean(sand[s]) - np.nanmean(clay[s]),
                    "theta_33kPa": np.nanmean(t33[s]), "theta_1500kPa": np.nanmean(t15[s]),
                    "AWC_capa_mm": np.nanmean((t33[s] - t15[s]) * e), "AWC_capa_desv_mm": np.nanstd((t33[s] - t15[s]) * e)})
Pf = pd.DataFrame(fil)
Pf.round(4).to_csv(RAIZ / "resultados/suelos_perfiles.csv", index=False)

inc = []
for b in range(4):
    s = banda == b
    med = lo = hi = tot = 0.0
    for c, e, _ in CAPAS[:5]:
        t33 = leer(f"wv0033_{c}_mean")[0][dentro][s] / 1000; t15 = leer(f"wv1500_{c}_mean")[0][dentro][s] / 1000
        q33l = leer(f"wv0033_{c}_Q0.05")[0][dentro][s] / 1000; q33h = leer(f"wv0033_{c}_Q0.95")[0][dentro][s] / 1000
        q15l = leer(f"wv1500_{c}_Q0.05")[0][dentro][s] / 1000; q15h = leer(f"wv1500_{c}_Q0.95")[0][dentro][s] / 1000
        med += np.nanmean(t33 - t15) * e; tot += np.nanmean(t33) * e
        lo += np.nanmean(np.clip(q33l - q15h, 0, None)) * e; hi += np.nanmean(q33h - q15l) * e
    inc.append({"banda": NOMB[b], "AWC_0_100_media_mm": med, "AWC_0_100_envolvente_baja_mm": lo, "AWC_0_100_envolvente_alta_mm": hi,
                "agua_total_33kPa_0_100_mm": tot, "fraccion_disponible_del_total": med / tot})
Inc = pd.DataFrame(inc)
Inc.round(1).to_csv(RAIZ / "resultados/suelos_awc_incertidumbre.csv", index=False)
print(Inc.round(1).to_string())

fig, ax = plt.subplots(1, 3, figsize=(12, 5), sharey=True)
for b in range(4):
    d = Pf[Pf.banda == NOMB[b]]
    ax[0].plot(d["arcilla_%"], d.profundidad_media_cm, marker="o", label=NOMB[b])
    ax[1].plot(d["arena_%"], d.profundidad_media_cm, marker="o", label=NOMB[b])
    ax[2].plot(d.AWC_capa_mm / d.espesor_mm * 1000, d.profundidad_media_cm, marker="o", label=NOMB[b])
ax[0].set_xlabel("arcilla (%)"); ax[1].set_xlabel("arena (%)"); ax[2].set_xlabel("θ33 − θ1500 (mm de agua por m de suelo)")
ax[0].set_ylabel("profundidad (cm)"); ax[0].invert_yaxis()
for a in ax: a.grid(alpha=.3)
ax[2].legend(fontsize=8); fig.suptitle("Perfiles de suelo por banda de altura, SoilGrids 2.0 (media de la banda)", fontsize=10)
fig.tight_layout(); fig.savefig(RAIZ / "figuras/fig_14_perfiles_suelo.png", dpi=150); plt.close(fig)

# ---------------- actividad 4
sol = json.loads((RAIZ / "parametros/soluciones/V1_M2_chicama_iguales.json").read_text(encoding="utf-8"))
par0 = sol["parametros"]
U = pd.read_csv(RAIZ / "parametros/unidades_m4.csv")
w = U.fraccion_area.values
lam = par0["FC"] / float((w * U.AWC_0_100cm_mm).sum())
FC_som = lam * float((w * U.AWC_0_60cm_mm).sum()); FC_pro = lam * float((w * U.AWC_0_200cm_mm).sum())
PERC_som, PERC_pro = par0["PERC"], par0["PERC"] / 2
F = C.cargar_forzamientos().loc["2016-09-01":"2017-08-31"]
combos = {"somero (FC chico, PERC alto)": (FC_som, PERC_som), "solo FC profundo": (FC_pro, PERC_som),
          "solo PERC profundo": (FC_som, PERC_pro), "profundo (FC grande, PERC bajo)": (FC_pro, PERC_pro)}
fa, sims = [], {}
for nom, (fc, pc) in combos.items():
    p = {**par0, "FC": fc, "PERC": pc}
    d = simular_m2(F.P.values, F.ETp.values, p, SM0=0.5 * fc, U0=0.0, L0=0.0)
    d.index = F.index; sims[nom] = (d, fc)
    fa.append({"parametrizacion": nom, "FC_mm": fc, "PERC_mm_d": pc, "P_mm": d.P.sum(), "R_mas_X_mm": (d.R + d.X).sum(), "D_mm": d.D.sum(),
               "E_mm": d.E.sum(), "q_mm": d.q.sum(), "qr_mm": d.qr.sum(), "qb_mm": d.qb.sum(), "q_pico_mm_d": d.q.max(),
               "SM_FC_medio": (d.SM / fc).mean(), "U_max_mm": d.U.max(), "L_max_mm": d.L.max(),
               "q_ago_2017_mm_d": d.q.loc["2017-08"].mean()})
A4 = pd.DataFrame(fa)
A4.round(3).to_csv(RAIZ / "resultados/suelos_actividad4.csv", index=False)
print(f"lambda = {lam:.3f}"); print(A4.round(2).to_string())
fig, ax = plt.subplots(3, 1, figsize=(10, 8), sharex=True)
for nom, (d, fc) in sims.items():
    ax[0].plot(d.index, d.SM / fc, lw=1, label=nom); ax[1].plot(d.index, d.L, lw=1); ax[2].plot(d.index, d.q, lw=1)
ax[0].set_ylabel("SM/FC"); ax[1].set_ylabel("L (mm)"); ax[2].set_ylabel("q (mm/d)"); ax[2].set_yscale("log")
ax[0].legend(fontsize=8); ax[0].set_title("Actividad 4: dos suelos y sus combinaciones, misma lluvia y SM/FC inicial (sep 2016 – ago 2017)", loc="left", fontsize=10)
for a in ax: a.grid(alpha=.3)
fig.tight_layout(); fig.savefig(RAIZ / "figuras/fig_15_actividad4.png", dpi=150)
