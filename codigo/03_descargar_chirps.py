"""
03_descargar_chirps.py - Descarga CHIRPS v2.0 diario (0.05 grados) recortado a la cuenca, ano por ano, desde la IRI Data Library.

Fuente: Funk et al. (2015), CHIRPS v2.0, servido por IRI/LDEO (SOURCES/.UCSB/.CHIRPS/.v2p0/.daily-improved/.global/.0p05/.prcp).
Recuadro: 78.95-78.15 O, 8.05-7.30 S (contiene la cuenca). Los archivos ya bajados se omiten; las fallas se registran en el log y no
se reemplazan con datos sinteticos. Registra la suma SHA-256 de cada archivo en datos/forzamientos/chirps/MANIFIESTO_chirps.csv.
Uso: python codigo/03_descargar_chirps.py
"""
from pathlib import Path
from datetime import datetime
import hashlib
import time
import urllib.request

RAIZ = Path(__file__).resolve().parents[1]
DEST = RAIZ / "datos/forzamientos/chirps"
DEST.mkdir(parents=True, exist_ok=True)
BASE = ("https://iridl.ldeo.columbia.edu/SOURCES/.UCSB/.CHIRPS/.v2p0/.daily-improved/.global/.0p05/.prcp/"
        "X/-78.95/-78.15/RANGEEDGES/Y/-8.05/-7.30/RANGEEDGES/T/(1%20Jan%20{a})/(31%20Dec%20{a})/RANGEEDGES/data.nc")
LOG = DEST / "log_descarga.txt"


def log(msg):
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(f"{datetime.now():%Y-%m-%d %H:%M:%S}  {msg}\n")
    print(msg, flush=True)


filas = []
for a in range(1981, 2026):
    ruta = DEST / f"chirps_v2_diario_chicama_{a}.nc"
    if not (ruta.exists() and ruta.stat().st_size > 1000):
        for intento in range(1, 4):
            try:
                with urllib.request.urlopen(BASE.format(a=a), timeout=300) as r:
                    datos = r.read()
                if not datos.startswith(b"\x89HDF") and not datos.startswith(b"CDF"):
                    raise ValueError(f"respuesta que no es netCDF ({datos[:60]!r})")
                ruta.write_bytes(datos)
                log(f"OK {a} ({len(datos)} bytes, intento {intento})")
                break
            except Exception as e:
                log(f"FALLO {a} intento {intento}: {e}")
                time.sleep(10)
    if ruta.exists():
        filas.append(f"{ruta.name},{ruta.stat().st_size},{hashlib.sha256(ruta.read_bytes()).hexdigest()}")
(DEST / "MANIFIESTO_chirps.csv").write_text("archivo,bytes,sha256\n" + "\n".join(filas) + "\n", encoding="utf-8")
print(f"{len(filas)} de 45 anos descargados")
