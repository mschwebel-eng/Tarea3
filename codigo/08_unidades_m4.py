"""
08_unidades_m4.py - Guia 3.4 y 6.0A (actividad 1): unidades de M4 (4 bandas de altura), P y ETp por banda, AWC por banda.

Bandas (decision de la autora: unidades por altura): 678-1500, 1500-2500, 2500-3500, 3500-4317 m (DEM Copernicus GLO-30).

Lluvia por banda (protocolo, 4 dic 2026): CHIRPS v2.0 solo aporta el REPARTO espacial mensual. Para cada mes,
  r_b(mes) = P_CHIRPS_banda(mes) / P_CHIRPS_cuenca(mes)     y     P_b(dia) = P_PISCOp(dia) * r_b(mes)
de modo que el promedio ponderado por area de las bandas es exactamente la lluvia PISCOp diaria que usan M1 y M2
(misma lluvia total y mismo ritmo diario; solo cambia la distribucion espacial). Si P_CHIRPS_cuenca(mes) = 0, r_b = 1.

ETp por banda: ETo de la Tarea 2 repartida con el factor de temperatura de Hargreaves (T + 17.8), con
  T_b = T_cuenca - 0.0065 * (z_b - z_cuenca)   (gradiente de 6.5 K/km; T_cuenca = tmean diaria de CAMELS-PE)
y renormalizada cada dia para que el promedio ponderado por area sea la ETo de la cuenca. Aproximacion: ignora diferencias
de radiacion, nubosidad y viento entre bandas; se declara.

AWC (actividad 1 de suelos): SoilGrids 2.0 (Poggio et al., 2021), contenido volumetrico de agua a 33 kPa (capacidad de
campo) y 1500 kPa (punto de marchitez), 10^-3 cm3/cm3. AWC = sum_capas (theta_33 - theta_1500) * espesor, de 0 a 100 cm
(profundidad radicular propuesta; ver protocolo). Tambien se reporta 0-60 cm y 0-200 cm, y el agua total retenida a 33 kPa
(almacenamiento total, distinto del agua disponible).
Salidas: datos/forzamientos/m4_bandas_diario.csv, parametros/unidades_m4.csv, figuras/fig_11_unidades_awc.png
"""
from pathlib import Path
import glob
import json

import numpy as np
import pandas as pd
import rasterio
from rasterio.merge import merge
from rasterio.mask import mask as rmask
from shapely.geometry import shape, Point
from shapely.prepared import prep
import netCDF4
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

RAIZ = Path(__file__).resolve().parents[1]
BORDES = [600, 1500, 2500, 3500, 4500]
NB = 4
NOMB = ["B1 678–1500 m", "B2 1500–2500 m", "B3 2500–3500 m", "B4 3500–4317 m"]

geo = json.loads((RAIZ / "datos/cuenca/cuenca_el_tambo_wgs84.geojson").read_text(encoding="utf-8"))
geom = shape(geo["features"][0]["geometry"]) if "features" in geo else shape(geo)
pg = prep(geom)

# ---------------- DEM y bandas
srcs = [rasterio.open(f) for f in sorted(glob.glob(str(RAIZ / "datos/cuenca/dem/*.tif")))]
dem, tr = merge(srcs)
meta = srcs[0].meta.copy(); meta.update(height=dem.shape[1], width=dem.shape[2], transform=tr)
with rasterio.MemoryFile() as mf:
    with mf.open(**meta) as ds:
        ds.write(dem)
        z, trc = rmask(ds, [geom.__geo_interface__], crop=True, nodata=-9999, filled=True)
z = z[0].astype(float); z[z == -9999] = np.nan
filas, cols = np.indices(z.shape)
lon = trc.c + (cols + 0.5) * trc.a
lat = trc.f + (filas + 0.5) * trc.e
area_px = (abs(trc.a) * 111.32 * np.cos(np.radians(lat))) * (abs(trc.e) * 110.57)   # km2 por pixel
ok = np.isfinite(z)
banda = np.digitize(z, BORDES) - 1
area_b = np.array([area_px[ok & (banda == b)].sum() for b in range(NB)])
z_b = np.array([np.average(z[ok & (banda == b)], weights=area_px[ok & (banda == b)]) for b in range(NB)])
z_cuenca = np.average(z[ok], weights=area_px[ok])
print("area por banda (km2):", area_b.round(1), "total", area_b.sum().round(1), "| z medio banda:", z_b.round(0), "| z cuenca", round(z_cuenca))

# ---------------- CHIRPS: pesos celda-banda
ncs = sorted(glob.glob(str(RAIZ / "datos/forzamientos/chirps/chirps_v2_diario_chicama_*.nc")))
with netCDF4.Dataset(ncs[0]) as d:
    X, Y = d["X"][:].astype(float), d["Y"][:].astype(float)
dx, dy = abs(X[1] - X[0]), abs(Y[1] - Y[0])
ix = np.clip(np.round((lon - X.min()) / dx).astype(int), 0, len(X) - 1)
iy = np.clip(np.round((lat - Y.min()) / dy).astype(int), 0, len(Y) - 1)
ix_n = np.round((X - X.min()) / dx).astype(int); iy_n = np.round((Y - Y.min()) / dy).astype(int)
W = np.zeros((NB, len(Y), len(X)))
for b in range(NB):
    s = ok & (banda == b)
    np.add.at(W[b], (np.searchsorted(iy_n, iy[s]) if Y[0] < Y[-1] else len(Y) - 1 - np.searchsorted(np.sort(iy_n), iy[s]),
                     np.searchsorted(ix_n, ix[s])), area_px[s])
W = W / W.reshape(NB, -1).sum(axis=1)[:, None, None]

partes = []
for f in ncs:
    with netCDF4.Dataset(f) as d:
        pr = np.ma.filled(d["prcp"][:].astype(float), np.nan)          # (T, Y, X), mm/dia
        nt = len(d["T"][:])
    a = int(Path(f).stem.split("_")[-1])                              # un archivo por ano (1 ene - 31 dic); IRI usa dias julianos
    fechas = pd.date_range(f"{a}-01-01", periods=nt, freq="D")
    assert fechas[-1] == pd.Timestamp(f"{a}-12-31"), (f, nt)
    pb = np.stack([np.nansum(pr * W[b][None], axis=(1, 2)) for b in range(NB)], axis=1)
    partes.append(pd.DataFrame(pb, index=fechas, columns=[f"Pch_b{b+1}" for b in range(NB)]))
CH = pd.concat(partes).sort_index()
CH = CH[~CH.index.duplicated()]

# ---------------- ajuste a PISCOp
Fz = pd.read_csv(RAIZ / "datos/forzamientos/forzamientos_diarios.csv", parse_dates=["fecha"]).set_index("fecha")
cam = pd.read_csv(RAIZ / "datos/cuenca/PE_47E0A2A8.csv", parse_dates=["date"]).set_index("date")
fr = area_b / area_b.sum()
CHm = CH.resample("MS").sum()
cuenca_m = (CHm.values * fr).sum(axis=1)
r = CHm.values / np.where(cuenca_m > 0, cuenca_m, np.nan)[:, None]
r = np.where(np.isfinite(r), r, 1.0)
R = pd.DataFrame(r, index=CHm.index, columns=[f"r_b{b+1}" for b in range(NB)])
ym = Fz.index.to_period("M").to_timestamp()
Rd = R.reindex(ym).to_numpy(copy=True)
faltan = np.isnan(Rd).any(axis=1)
Rd[faltan] = 1.0                                   # meses sin CHIRPS (si los hay): lluvia uniforme, se reporta
out = pd.DataFrame(index=Fz.index)
for b in range(NB):
    out[f"P_b{b+1}"] = Fz.P.values * Rd[:, b]
T = cam.tmean.reindex(Fz.index).interpolate(limit=5).values
fac = np.stack([(T - 0.0065 * (z_b[b] - z_cuenca) + 17.8) for b in range(NB)], axis=1)
fac = np.clip(fac, 0.1, None)
fac = fac / (fac * fr).sum(axis=1, keepdims=True)
fac = np.where(np.isfinite(fac), fac, 1.0)
for b in range(NB):
    out[f"ETp_b{b+1}"] = Fz.ETp.values * fac[:, b]
chk_P = np.nanmax(np.abs((out[[f"P_b{b+1}" for b in range(NB)]].values * fr).sum(axis=1) - Fz.P.values))
chk_E = np.nanmax(np.abs((out[[f"ETp_b{b+1}" for b in range(NB)]].values * fr).sum(axis=1) - Fz.ETp.values))
assert chk_P < 1e-9 and chk_E < 1e-9, (chk_P, chk_E)
out.round(6).to_csv(RAIZ / "datos/forzamientos/m4_bandas_diario.csv")

# ---------------- AWC por banda (SoilGrids)
capas = [("0-5cm", 50), ("5-15cm", 100), ("15-30cm", 150), ("30-60cm", 300), ("60-100cm", 400), ("100-200cm", 1000)]
def leer(v, c):
    with rasterio.open(RAIZ / f"datos/suelos/soilgrids/{v}_{c}_mean.tif") as s:
        a = s.read(1).astype(float); t = s.transform; nd = s.nodata
    if nd is not None: a[a == nd] = np.nan
    a[a <= 0] = np.nan
    return a / 1000.0, t                                            # cm3/cm3
th33 = {c: leer("wv0033", c)[0] for c, _ in capas}
th15 = {c: leer("wv1500", c)[0] for c, _ in capas}
_, ts = leer("wv0033", "0-5cm")
sh = th33["0-5cm"].shape
rr, cc = np.indices(sh)
slon = ts.c + (cc + 0.5) * ts.a; slat = ts.f + (rr + 0.5) * ts.e
dentro = np.array([pg.contains(Point(a, b)) for a, b in zip(slon.ravel(), slat.ravel())]).reshape(sh)
with rasterio.MemoryFile() as mf:
    with mf.open(**meta) as ds:
        ds.write(dem)
        zs = np.array([v[0] for v in ds.sample(zip(slon[dentro], slat[dentro]))], float)
bs = np.digitize(zs, BORDES) - 1
def awc(hasta_mm, total=False):
    acc, prof = np.zeros(dentro.sum()), 0
    for c, e in capas:
        if prof >= hasta_mm: break
        ee = min(e, hasta_mm - prof)
        v = th33[c][dentro] if total else th33[c][dentro] - th15[c][dentro]
        acc += np.clip(v, 0, None) * ee; prof += e
    return acc
A60, A100, A200, T100 = awc(600), awc(1000), awc(2000), awc(1000, total=True)
U = pd.DataFrame({"banda": NOMB, "z_min_m": BORDES[:-1], "z_max_m": BORDES[1:], "z_media_m": z_b.round(0),
                  "area_km2": area_b.round(1), "fraccion_area": fr.round(4)})
for nom, v in (("AWC_0_60cm_mm", A60), ("AWC_0_100cm_mm", A100), ("AWC_0_200cm_mm", A200), ("agua_total_33kPa_0_100cm_mm", T100)):
    U[nom] = [np.nanmean(v[bs == b]).round(1) for b in range(NB)]
U["AWC_0_100cm_desv_mm"] = [np.nanstd(A100[bs == b]).round(1) for b in range(NB)]
U["P_media_mm_ano"] = [round(out[f"P_b{b+1}"].loc["1998":"2025"].mean() * 365.25, 1) for b in range(NB)]
U["ETp_media_mm_ano"] = [round(out[f"ETp_b{b+1}"].loc["1998":"2025"].mean() * 365.25, 1) for b in range(NB)]
U["meses_sin_chirps"] = int(faltan.sum())
U.to_csv(RAIZ / "parametros/unidades_m4.csv", index=False)
print(U.to_string())

fig, ax = plt.subplots(1, 2, figsize=(11, 5))
bb = np.where(ok, banda + 1, np.nan)
im = ax[0].imshow(bb, extent=[lon.min(), lon.max(), lat.min(), lat.max()], cmap="viridis", interpolation="nearest")
ax[0].set_title("Bandas de altura (M4)", loc="left", fontsize=10); fig.colorbar(im, ax=ax[0], ticks=[1, 2, 3, 4], shrink=.8, label="banda")
grid = np.full(sh, np.nan); grid[dentro] = A100
im2 = ax[1].imshow(grid, extent=[slon.min(), slon.max(), slat.min(), slat.max()], cmap="YlGnBu", interpolation="nearest")
ax[1].set_title("AWC 0–100 cm, SoilGrids 2.0 (mm)", loc="left", fontsize=10); fig.colorbar(im2, ax=ax[1], shrink=.8, label="mm")
for a in ax:
    xg, yg = geom.exterior.xy if geom.geom_type == "Polygon" else max(geom.geoms, key=lambda g: g.area).exterior.xy
    a.plot(xg, yg, "k", lw=.8); a.set_xlabel("longitud"); a.set_ylabel("latitud")
fig.tight_layout(); fig.savefig(RAIZ / "figuras/fig_11_unidades_awc.png", dpi=150)
