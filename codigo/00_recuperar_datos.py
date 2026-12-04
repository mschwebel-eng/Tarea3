"""
00_recuperar_datos.py - Recupera los datos de las Tareas 1 y 2 para la Tarea 3 y registra su procedencia.

Copia (si existe la carpeta de la Tarea 2 al lado de esta) los archivos de entrada a datos/ y escribe datos/MANIFIESTO.csv con
fuente, archivo de origen, fecha de copia y suma SHA-256 de cada archivo (auditoria 3B.3: "Registren fuente, fecha y suma de
verificacion (hash) de cada archivo"). No modifica ni rellena ningun dato.

Uso: python codigo/00_recuperar_datos.py
"""
from pathlib import Path
from datetime import date
import hashlib
import shutil

import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
T2 = RAIZ.parent / "tarea2"
ARCHIVOS = [
    # (origen relativo a tarea2, destino relativo a tarea3, fuente)
    ("datos/punto1/tarea1/PE_47E0A2A8.csv", "datos/cuenca/PE_47E0A2A8.csv",
     "CAMELS-PE v1.0.1 (Zenodo 10.5281/zenodo.21195425): serie diaria de la cuenca (prec = PISCOp v2.1, flow_obs, pet = PISCOeo_pm), mm/dia"),
    ("datos/punto1/tarea1/PE_47E0A2A8_atributos.csv", "datos/cuenca/PE_47E0A2A8_atributos.csv", "CAMELS-PE v1.0.1: atributos de la cuenca"),
    ("datos/punto1/tarea1/camels_PROCEDENCIA.json", "datos/cuenca/camels_PROCEDENCIA.json", "Tarea 1: procedencia y md5 del archivo CAMELS-PE"),
    ("datos/punto1/tarea1/camels_README.md", "datos/cuenca/camels_README.md", "CAMELS-PE v1.0.1: documentacion (unidades y fuentes)"),
    ("datos/punto1/tarea1/camels_data_dictionary.csv", "datos/cuenca/camels_data_dictionary.csv", "CAMELS-PE v1.0.1: diccionario de datos"),
    ("datos/punto1/tarea1/cuenca_el_tambo_glo30_wgs84.geojson", "datos/cuenca/cuenca_el_tambo_wgs84.geojson", "Tarea 1: delimitacion de la cuenca (Copernicus GLO-30)"),
    ("datos/punto1/tarea1/pesos_era5land_cuenca.csv", "datos/cuenca/pesos_era5land_cuenca.csv", "Tarea 1: celdas ERA5-Land y su area dentro de la cuenca"),
    ("productos/punto1/eto_diaria_cuenca.csv", "datos/forzamientos/eto_diaria_cuenca_tarea2.csv",
     "Tarea 2 (1.1.a): ETo FAO-56 Penman-Monteith diaria de la cuenca con ERA5-Land horario, hora local UTC-5, mm/dia"),
    ("datos/punto1/dem/Copernicus_DSM_COG_30_S08_00_W079_00_DEM.tif", "datos/cuenca/dem/Copernicus_DSM_COG_30_S08_00_W079_00_DEM.tif", "Copernicus DEM GLO-90"),
    ("datos/punto1/dem/Copernicus_DSM_COG_30_S09_00_W079_00_DEM.tif", "datos/cuenca/dem/Copernicus_DSM_COG_30_S09_00_W079_00_DEM.tif", "Copernicus DEM GLO-90"),
]


def sha256(ruta):
    h = hashlib.sha256()
    with open(ruta, "rb") as f:
        for bloque in iter(lambda: f.read(1 << 20), b""):
            h.update(bloque)
    return h.hexdigest()


filas = []
for origen, destino, fuente in ARCHIVOS:
    src, dst = T2 / origen, RAIZ / destino
    if src.exists():
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
    if not dst.exists():
        raise FileNotFoundError(f"falta {destino} y no se encontro su origen {src}")
    filas.append({"archivo": destino, "fuente": fuente, "origen": f"tarea2/{origen}", "fecha_copia": date.today().isoformat(),
                  "bytes": dst.stat().st_size, "sha256": sha256(dst)})
M = pd.DataFrame(filas)
M.to_csv(RAIZ / "datos/MANIFIESTO.csv", index=False)
print(M[["archivo", "bytes", "sha256"]].assign(sha256=M.sha256.str[:12]).to_string(index=False))
