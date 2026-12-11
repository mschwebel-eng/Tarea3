"""
16_presentacion.py - Presentacion de la sustentacion (10 minutos, 14 diapositivas + reserva) en .pptx y PDF.
Mismo estilo que la Tarea 2 (Arial, apta para Google Presentaciones). Lee figuras/ y resultados/; no recalcula nada.
Uso: python codigo/16_presentacion.py [--sin-pdf]
Salidas: informe/T3_202602_G02_presentacion.pptx y .pdf (PDF via PowerPoint, si esta instalado)
"""
from pathlib import Path
import json
import subprocess
import sys

import pandas as pd
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

RAIZ = Path(__file__).resolve().parents[1]
FIG = RAIZ / "figuras"; OUT = RAIZ / "informe"; OUT.mkdir(exist_ok=True)
BASE = "T3_202602_G02_presentacion"
OSCURO, ACENTO, PIZARRA, TINTE, BLANCO, TEXTO = (RGBColor(0x0F, 0x3D, 0x4C), RGBColor(0xC2, 0x45, 0x2A), RGBColor(0x5B, 0x64, 0x75),
                                               RGBColor(0xEC, 0xF2, 0xF4), RGBColor(0xFF, 0xFF, 0xFF), RGBColor(0x1F, 0x29, 0x33))
CLARO = RGBColor(0x9C, 0xC9, 0xD6)
FUENTE = "Arial"; W, H = 13.333, 7.5
prs = Presentation(); prs.slide_width, prs.slide_height = Inches(W), Inches(H)
VACIA = prs.slide_layouts[6]
coma = lambda v, d=2: f"{v:.{d}f}".replace(".", ",")


def texto(sl, x, y, w, h, parrafos, size=16, color=TEXTO, bold=False, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP):
    tb = sl.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame; tf.word_wrap = True; tf.vertical_anchor = anchor
    for k, par in enumerate([parrafos] if isinstance(parrafos, str) else parrafos):
        p = tf.paragraphs[0] if k == 0 else tf.add_paragraph(); p.alignment = align; p.space_after = Pt(6)
        r = p.add_run(); r.text = par; f = r.font; f.name = FUENTE; f.size = Pt(size); f.bold = bold; f.color.rgb = color
    return tb


def titulo(sl, t, sub=None):
    texto(sl, 0.6, 0.35, W - 1.2, 0.8, t, size=28 if len(t) <= 52 else 24, bold=True, color=OSCURO)
    if sub: texto(sl, 0.6, 1.05, W - 1.2, 0.4, sub, size=15, color=PIZARRA)


def figura(sl, nombre, x, y, w_max, h_max):
    ruta = FIG / nombre; iw, ih = Image.open(ruta).size; r = iw / ih
    w = min(w_max, h_max * r); h = w / r
    sl.shapes.add_picture(str(ruta), Inches(x + (w_max - w) / 2), Inches(y), Inches(w), Inches(h))


def tarjeta(sl, x, y, w, h, cifra, etiqueta):
    s = sl.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    s.adjustments[0] = 0.12; s.fill.solid(); s.fill.fore_color.rgb = TINTE; s.line.fill.background(); s.shadow.inherit = False
    texto(sl, x + 0.15, y + 0.08, w - 0.3, 0.6, cifra, size=24, bold=True, color=ACENTO)
    texto(sl, x + 0.15, y + 0.66, w - 0.3, h - 0.72, etiqueta, size=12.5)


def pie(sl, t): texto(sl, 0.6, H - 0.42, W - 1.2, 0.3, t, size=10, color=PIZARRA)
def notas(sl, t): sl.notes_slide.notes_text_frame.text = t


def estandar(t, sub, fig, items, fuente, nota):
    sl = prs.slides.add_slide(VACIA); titulo(sl, t, sub); figura(sl, fig, 0.6, 1.55, W - 1.2, 3.85)
    n = len(items); gap = 0.3; w = (W - 1.2 - gap * (n - 1)) / n
    for k, (c, e) in enumerate(items): tarjeta(sl, 0.6 + k * (w + gap), 5.55, w, 1.45, c, e)
    pie(sl, fuente); notas(sl, nota)


def lateral(t, sub, fig, items, fuente, nota):
    sl = prs.slides.add_slide(VACIA); titulo(sl, t, sub); figura(sl, fig, 0.6, 1.6, 7.9, 5.3)
    for k, (c, e) in enumerate(items): tarjeta(sl, 8.85, 1.6 + k * 1.72, 3.9, 1.52, c, e)
    pie(sl, fuente); notas(sl, nota)


def tabla(sl, filas, x, y, w, anchos, size=13):
    t = sl.shapes.add_table(len(filas), len(filas[0]), Inches(x), Inches(y), Inches(w), Inches(0.4 * len(filas))).table
    for j, a in enumerate(anchos): t.columns[j].width = Inches(a)
    for i, f in enumerate(filas):
        for j, v in enumerate(f):
            c = t.cell(i, j); c.text = str(v); p = c.text_frame.paragraphs[0]; p.font.size = Pt(size); p.font.name = FUENTE
            p.font.bold = i == 0; p.font.color.rgb = BLANCO if i == 0 else TEXTO
            c.fill.solid(); c.fill.fore_color.rgb = OSCURO if i == 0 else (TINTE if i % 2 else BLANCO)


S = {p.stem: json.loads(p.read_text(encoding="utf-8")) for p in (RAIZ / "parametros/soluciones").glob("*.json")}
m = lambda i, b, k="NSE": S[i]["metricas"][b][k]
eq = json.loads((RAIZ / "resultados/equifinalidad_resumen.json").read_text(encoding="utf-8"))
nash = json.loads((RAIZ / "resultados/nash.json").read_text(encoding="utf-8"))

# 1 portada
sl = prs.slides.add_slide(VACIA); sl.background.fill.solid(); sl.background.fill.fore_color.rgb = OSCURO
texto(sl, 0.8, 1.5, 11.5, 0.5, "TAREA 3 · HIDROLOGÍA 202602 · G02", size=14, bold=True, color=CLARO)
texto(sl, 0.8, 2.0, 11.5, 1.4, "¿De qué balde vive el río en la época seca?", size=42, bold=True, color=BLANCO)
texto(sl, 0.8, 3.4, 11.5, 1.0, "Modelación hidrológica diaria de la cuenca del río Chicama hasta El Tambo (Perú) con M1, M2 (HBV), M4a y M4b", size=18, color=BLANCO)
texto(sl, 0.8, 5.6, 11.5, 0.9, ["Marlin Julie Schwebel", "Universidad Nacional de Colombia, sede Medellín · Prof. Carlos David Hoyos"], size=14, color=CLARO)
notas(sl, "20 s. Pregunta central: el río sigue llevando agua en agosto, cuando casi no llueve. ¿De dónde sale? Lo respondo siguiendo el agua por los almacenamientos de cuatro modelos.")

# 2 cuenca
estandar("Una cuenca limitada por agua, con lluvias de enero a abril", "Chicama hasta El Tambo · 2 172 km² · 678–4 317 m · balance 1999–2025",
         "fig_01_ciclo_anual.png",
         [("834 mm/año", "lluvia (PISCOp), casi toda entre enero y abril"), ("349 mm/año", "caudal: coeficiente de escorrentía 0,42"),
          ("φ = 1,46", "ETp/P > 1: limitada por agua; P − q = 485 mm/año")],
         "PISCOp v2.1, CAMELS-PE (sin rellenar), ETo FAO-56 de la Tarea 2 · codigo/01_balance.py",
         "40 s. Llueve 834 mm, el río lleva 349, la atmósfera pide 1 220. Como pide más de lo que llueve, la ET está limitada por agua. Hipótesis H01: en la época seca el caudal sale del almacenamiento lento.")

# 3 modelos
estandar("Tres maneras de seguir el agua", "M1: un balde · M2: HBV con suelo, balde rápido y balde lento · M4: M2 en 4 bandas de altura",
         "fig_00_esquemas.png",
         [("2 parámetros", "M1: Sc y k; la ET y la descarga salen del mismo balde"), ("6 parámetros", "M2: FC, β, LP, PERC, k₁, k₂ (k₂ < k₁)"),
          ("4 bandas", "M4a comparte parámetros; M4b usa FCᵢ = λ·AWCᵢ de SoilGrids")],
         "Ecuaciones de la guía 3.1–3.2 · codigo/modelos.py",
         "60 s. Explicar el orden de M2: recarga R = P(SM/FC)^β, exceso X, ET limitada por LP·FC, percolación limitada por PERC, qr = k1(U*−D), qb = k2 L*. Estar lista para cambiar el orden ET/descarga en vivo.")

# 4 verificacion
sl = prs.slides.add_slide(VACIA); titulo(sl, "Antes de calibrar: comprobar que el código conserva el agua", "Traza manual, pruebas físicas y auditoría del agente")
for k, (c, e) in enumerate([("10⁻¹³ mm", "residual máximo del balance calculado aparte, desde las series guardadas"),
                             ("11 / 11", "pruebas físicas de 3A.4 (lluvia cero, suelo seco, FC enorme, k = 0…)"),
                             ("10 / 10", "pruebas de auditoría de 3B.3 con todas las soluciones"),
                             ("2 días", "traza manual de HBV (17 y 18 mar 2003) comparada con el código")]):
    tarjeta(sl, 0.6 + (k % 2) * 6.15, 1.7 + (k // 2) * 2.2, 5.9, 1.9, c, e)
texto(sl, 0.6, 6.15, W - 1.2, 0.8, "Errores del agente detectados: caudales interpolados de la Tarea 1 (391 frente a 349 mm/año) y conversión de fin de línea que cambiaba las sumas SHA-256.", size=14, color=PIZARRA)
pie(sl, "codigo/balance.py, 03_pruebas_fisicas.py, 09_traza_manual.py, 12_auditoria.py · auditoria/errores_agente.md")
notas(sl, "40 s. Mostrar la traza del día 17: R = 5,07; E = 1,73; D = 4,11; qb = 1,47. Explicar por qué el balance se calcula fuera del modelo.")

# 5 calibracion
sl = prs.slides.add_slide(VACIA); titulo(sl, "Calibración y validación: pérdida moderada al transferir", "M2 con rangos del Chicama · evolución diferencial, semilla 42 · objetivo NSE")
filas = [["Experimento", "Calibra", "NSE cal.", "NSE val.", "KGE val.", "PBIAS val."]]
for i, n in [("V1_M2_chicama_iguales", "V1 · 1998–2011 → 2012–25"), ("V2_M2_chicama_iguales", "V2 · 2012–25 → 1998–2011"),
             ("V3_M2_chicama_terciles", "V3 · húmedos → secos"), ("V4_M2_chicama_terciles", "V4 · secos → húmedos"),
             ("V1_M2_chicama_quiebre2005", "V1 · quiebre 2005"), ("V1_M2_chicama_iguales_KGE", "V1 · objetivo KGE")]:
    s = S[i]; c, v = s["calibracion"], s["validacion"]
    filas.append([n, c, coma(m(i, c)), coma(m(i, v)), coma(m(i, v, "KGE")), coma(m(i, v, "PBIAS_%"), 1) + " %"])
tabla(sl, filas, 0.6, 1.65, W - 1.2, [4.1, 1.4, 1.6, 1.6, 1.6, 1.83], 15)
texto(sl, 0.6, 5.0, W - 1.2, 1.9, ["H05 (no se cumplió): calibrar en años húmedos no sobreestima los secos; V3 valida mejor (PBIAS −10 %).",
                                    "H06: con KGE, FC baja de 211 a 84 mm y PERC de 4,1 a 0,2 mm/d; el balde lento casi desaparece y la validación empeora."], size=15)
pie(sl, "parametros/soluciones/*.json · codigo/02_calibrar.py, 04_comparar_nse_kge.py")
notas(sl, "70 s. Terciles de lluvia anual: límites 718,7 y 949,8 mm. Contrastar con lo que yo predije en H05 y H06.")

# 6-7 almacenamientos
lateral("Recesión 2018: todo el caudal sale del balde lento", "M2 · may–oct 2018 · U vacío, L se vacía de 30 a 1 mm", "fig_13_M2_recesion.png",
        [("86 %", "del caudal simulado es flujo base (qb/q, V1)"), ("−99 %", "caída del caudal de marzo a septiembre"), ("−75 %", "caída de la ET real: el suelo sigue evaporando")],
        "codigo/11_almacenamientos.py · resultados/balance_episodios.csv", "60 s. H01 se cumple. El suelo pierde 83 mm por ET, U = 0, q = qb.")
lateral("Creciente 2017 y transición 2013–14: primero se llena el suelo", "M2 · Niño costero feb–abr 2017", "fig_13_M2_creciente.png",
        [("0,57 → 0,9", "SM/FC en la creciente"), ("412 mm", "entran a U; el exceso percola a L"), ("34 → 92 mm", "SM en la transición antes de que haya recarga")],
        "codigo/11_almacenamientos.py", "45 s. La recarga R = P(SM/FC)^β depende de la humedad: con suelo seco casi toda la lluvia se queda en SM.")

# 8 suelos
lateral("Suelos: FC controla cuánta agua sale; PERC solo por dónde", "Actividad 4 · suelo somero (FC 128 mm) frente a profundo (419 mm), λ = 1,52", "fig_15_actividad4.png",
        [("130–161 mm", "AWC 0–100 cm de SoilGrids, crece con la altura"), ("−87 mm", "caudal con FC grande (+101 mm de ET)"), ("PERC ≠ Ks", "PERC y k₂ son parámetros conceptuales, no conductividades")],
        "SoilGrids 2.0 · codigo/13_suelos.py", "50 s. Solo 40–50 % del agua retenida a 33 kPa es disponible. La incertidumbre de SoilGrids es mayor que las diferencias entre bandas.")

# 9 sensibilidad
lateral("La lluvia pesa tres veces más que la demanda", "Sensibilidad de M2 calibrado (H08)", "fig_08_sensibilidad.png",
        [("ε_P ≈ 1,7", "−20 % de lluvia → −33 % de caudal"), ("ε_ETp ≈ −0,5", "+20 % de ETp → −10 % de caudal"), ("112 → 229 mm", "mismo evento con SM₀ = 10 % y 90 % de FC")],
        "codigo/06_sensibilidad.py", "50 s. Q95 depende sobre todo de k2 (+374 % con −50 %) pero también de FC y ETp: H08 en parte.")

# 10 equifinalidad
lateral(f"Equifinalidad: {eq['aceptables']} conjuntos igual de buenos", "2 000 muestras LHS · aceptables con NSE en A ≥ 0,557 (H09)", "fig_10_envolventes.png",
        [("FC 54–471 mm", "rango de los aceptables: casi todo el espacio"), ("433–686 mm", "ET anual de los aceptables en B"), ("ρ FC–LP = +0,49", "la compensación fuerte no es FC–β")],
        "codigo/07_equifinalidad.py", "50 s. El caudal solo no identifica la ET. P − q ≈ 485 mm/año de la Tarea 2 descarta parte de los conjuntos.")

# 11 Nash
lateral("Nash ayuda poco: el flujo rápido es pequeño", f"n = {coma(nash['n'])}, k = {coma(nash['k_dias'])} d sobre qr de M2 (H07)", "fig_07_nash.png",
        [("0,39 → 0,41", "NSE en validación"), ("−0,82 %", "PBIAS igual: el tránsito conserva el agua"), ("14–17 %", "del caudal pasa por el flujo rápido")],
        "codigo/05_nash.py", "40 s. Predije que el NSE bajaría; subió un poco.")

# 12 comparacion
estandar("Más procesos ayudan; más detalle espacial no", "V1 · validación 2012–2025 (H10)", "fig_16_comparacion.png",
         [("0,44 vs −0,18", "NSE log: M2 supera a M1 en caudales bajos"), ("0,39 = 0,39", "M4a y M4b validan igual que M2"), ("633–1 023 mm", "lluvia por banda; el caudal por banda va de 188 a 501 mm")],
         "codigo/14_comparacion_modelos.py · resultados/firmas.csv",
         "50 s. Todos subestiman Q95 (0,012 frente a 0,056 mm/d). M4 cuesta 4 veces más por simulación.")

# 13 conclusiones
sl = prs.slides.add_slide(VACIA); titulo(sl, "Conclusiones")
texto(sl, 0.6, 1.4, W - 1.2, 5.6, [
    "1. En la época seca el río vive del balde lento: 86 % del caudal simulado es flujo base.",
    "2. Los parámetros se transfieren entre períodos y climas con pérdida moderada; mi predicción para años secos no se cumplió.",
    "3. La función objetivo cambia la estructura interna más que el ajuste: con KGE el balde lento casi desaparece.",
    "4. Más procesos (M2) mejoran los caudales bajos; bandas, suelos y Nash cambian poco el ajuste diario.",
    "5. El caudal solo no identifica la cuenca por dentro: ET de 433 a 686 mm/año entre conjuntos aceptables.",
    "6. Cuenca muy sensible a la lluvia (ε ≈ 1,7) y moderadamente a la demanda (ε ≈ −0,5)."], size=19)
notas(sl, "40 s.")

# 14 IA
sl = prs.slides.add_slide(VACIA); titulo(sl, "Uso de IA y reproducibilidad")
texto(sl, 0.6, 1.4, W - 1.2, 5.6, [
    "Claude Code (Claude Opus 5.5): descarga de datos, código, calibración, auditoría y borradores.",
    "La autora: hipótesis H01–H10 registradas antes de cada experimento (commits en Git), decisiones de método, traza manual, revisión de la auditoría e interpretación.",
    "Propuestas corregidas: caudales interpolados de la Tarea 1, fin de línea en SHA-256, k₁ −50 % no admisible.",
    "Todo corre desde cero: python codigo/00_… a 16_… (semilla 42); datos con SHA-256 en datos/MANIFIESTO.csv."], size=18)
pie(sl, "ia/declaracion_ia.md · auditoria/errores_agente.md · README.md")
notas(sl, "20 s.")

# reserva
lateral("Reserva: M2 con NSE frente a KGE", "Validación sep 2012 – ago 2014", "fig_06_nse_vs_kge.png",
        [("84 mm", "FC con KGE (211 con NSE)"), ("0,86 → 0,12", "fracción de flujo base"), ("+21 %", "PBIAS en validación con KGE")],
        "codigo/04_comparar_nse_kge.py", "Reserva para preguntas sobre H06.")

pp = OUT / f"{BASE}.pptx"; prs.save(pp); print("PPTX:", pp, len(prs.slides), "diapositivas")
if "--sin-pdf" not in sys.argv:
    ps = f"""
$ya = @(Get-Process POWERPNT -ErrorAction SilentlyContinue).Count -gt 0
$a = New-Object -ComObject PowerPoint.Application
$p = $a.Presentations.Open('{pp}', $true, $false, $false)
$p.SaveAs('{OUT / (BASE + '.pdf')}', 32); $p.Close()
if (-not $ya) {{ $a.Quit() }}
"""
    r = subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, text=True); print(r.stdout, r.stderr[-800:])
