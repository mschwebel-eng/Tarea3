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
coma = lambda v, d=2: f"{v:.{d}f}".replace(".", ",").replace("-", "−")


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
fir = pd.read_csv(RAIZ / "resultados/firmas.csv", index_col=0)
et = pd.read_csv(RAIZ / "resultados/errores_por_tramo.csv").set_index(["modelo", "tramo"])
M2 = S["V1_M2_chicama_iguales"]["parametros"]; MK = S["V1_M2_chicama_iguales_KGE"]


def lista(sl, x, y, w, h, items, size=15, titulo_lista=None):
    pars = ([titulo_lista] if titulo_lista else []) + [f"• {t}" for t in items]
    tb = texto(sl, x, y, w, h, pars, size=size)
    if titulo_lista:
        r = tb.text_frame.paragraphs[0].runs[0]; r.font.bold = True; r.font.color.rgb = OSCURO
    return tb


# 1 portada
sl = prs.slides.add_slide(VACIA); sl.background.fill.solid(); sl.background.fill.fore_color.rgb = OSCURO
texto(sl, 0.8, 1.4, 11.5, 0.5, "TAREA 3 · HIDROLOGÍA 202602 · G02", size=14, bold=True, color=CLARO)
texto(sl, 0.8, 1.9, 11.7, 1.8, "¿Qué almacenamiento sostiene el caudal del río Chicama en estiaje?", size=40, bold=True, color=BLANCO)
texto(sl, 0.8, 3.75, 11.5, 1.0, "Modelación hidrológica diaria hasta El Tambo con M1, M2 (HBV), M4a, M4b y cascada de Nash", size=18, color=BLANCO)
texto(sl, 0.8, 5.6, 11.5, 0.9, ["Marlin Julie Schwebel · trabajo individual (núcleo)", "Universidad Nacional de Colombia, sede Medellín · Prof. Carlos David Hoyos"], size=14, color=CLARO)
notas(sl, "20 s. «En la época seca casi no llueve en la cuenca del Chicama, pero el río sigue llevando caudal en El Tambo. "
          "La pregunta del trabajo es qué almacenamiento sostiene ese flujo base y qué tan bien lo representan los modelos. "
          "Para responderla sigo la precipitación por los almacenamientos del suelo, de respuesta rápida y de respuesta lenta, "
          "y compruebo en cada paso el balance de masa.»")

# 2 cuenca
estandar("Cuenca limitada por agua, con lluvias de enero a abril", "Chicama hasta El Tambo · 2 172 km² · 678–4 317 m · balance 1999–2025",
         "fig_01_ciclo_anual.png",
         [("834 mm/año", "precipitación media (PISCOp), concentrada entre enero y abril"),
          ("349 mm/año", "caudal medio; coeficiente de escorrentía 0,42"),
          ("φ = 1,46", "ETp/P > 1: la ET real está limitada por agua; P − q = 485 mm/año")],
         "PISCOp v2.1, CAMELS-PE (sin rellenar), ETo FAO-56 de la Tarea 2 · codigo/01_datos_balance.py",
         "40 s. «La precipitación media es de 834 mm al año y el caudal de 349 mm: el 42 % de la lluvia sale por el río. "
         "La evapotranspiración potencial es 1,46 veces la precipitación, de modo que la cuenca está limitada por agua y la "
         "evapotranspiración real depende de la humedad del suelo. La diferencia P − q, 485 mm al año, es la evapotranspiración "
         "real de largo plazo, y la uso después para contrastar los modelos. La serie de caudal tiene 6 523 días sin dato que "
         "no rellené: quedan fuera de las métricas.»")

# 3 modelos
sl = prs.slides.add_slide(VACIA); titulo(sl, "Modelos implementados", "Del almacenamiento único a cuatro bandas altitudinales")
figura(sl, "fig_00_esquemas.png", 0.6, 1.4, W - 1.2, 1.85)
tabla(sl, [["Modelo", "Qué representa", "Parámetros"],
           ["M1 · reservorio lineal agregado", "Un solo almacenamiento S: q = k(W − E) y E = min[W, ETp·min(1, W/Sc)]. Respuesta y limitación de la ET en el mismo almacenamiento.", "2: Sc, k"],
           ["M2 · HBV simplificado agregado", "Suelo SM, respuesta rápida U y lenta L. Recarga R = P(SM/FC)^β, exceso por saturación X, percolación D ≤ PERC, qr = k₁(U* − D), qb = k₂L*.", "6: FC, β, LP, PERC, k₁, k₂ (k₂ < k₁)"],
           ["M4a · HBV semidistribuido homogéneo", "M2 en 4 bandas (678–1 500, 1 500–2 500, 2 500–3 500, 3 500–4 317 m), con P y ETp por banda; q = Σ wᵢqᵢ.", "6 compartidos"],
           ["M4b · HBV semidistribuido heterogéneo", "Mismas bandas; capacidad del suelo FCᵢ = λ·AWCᵢ con el agua disponible de SoilGrids.", "6: λ, β, LP, PERC, k₁, k₂"],
           ["Cascada de Nash", "n reservorios lineales sobre el flujo rápido qr de M2; el flujo base qb no se transita.", "+2: n, k"]],
      0.6, 3.35, W - 1.2, [3.1, 6.7, 2.33], 10.5)
texto(sl, 0.6, 6.72, W - 1.2, 0.35, "M3 (Sacramento, módulo A) y M5 (distribuido con tránsito, bono) no forman parte de esta entrega individual.", size=11, color=PIZARRA)
pie(sl, "Ecuaciones de la guía 3.1–3.2 · codigo/modelos.py (paso_m1, paso_m2, simular_m4) · codigo/05_nash.py")
notas(sl, "70 s. «M1 tiene un solo almacenamiento: la misma agua alimenta la evapotranspiración y el caudal, con dos parámetros. "
          "M2 separa tres almacenamientos. La precipitación entra al suelo SM; la recarga hacia la zona de respuesta crece de forma no lineal con la "
          "humedad, R = P por SM sobre FC a la β; si el suelo supera FC hay exceso por saturación X. La evapotranspiración real se reduce cuando SM "
          "baja de LP por FC. Del almacenamiento rápido U percola hasta PERC milímetros por día al almacenamiento lento L; U descarga el flujo rápido "
          "con k1 y L el flujo base con k2, con k2 menor que k1. M4a usa la misma rutina diaria en cuatro bandas de altura con su propia precipitación "
          "y ETp, y suma los caudales ponderados por área. M4b además liga la capacidad del suelo de cada banda al agua disponible de SoilGrids. "
          "La cascada de Nash transita solo el flujo rápido. M3 y M5 no se exigen en una entrega individual.»")

# 4 verificacion
sl = prs.slides.add_slide(VACIA); titulo(sl, "Conservación de masa y verificación del código", "Antes de calibrar")
for k, (c, e) in enumerate([("10⁻¹³ mm", "residual máximo del balance por compartimento (SM, U, L) y total, calculado aparte desde las series; tolerancia 10⁻⁹ mm"),
                             ("11 / 11", "pruebas físicas de 3A.4: sin precipitación, suelo seco, FC muy grande, k = 0, entre otras"),
                             ("10 / 10", "pruebas de auditoría de 3B.3 con todas las soluciones calibradas"),
                             ("2 días", "traza manual de HBV (17 y 18 mar 2003), estado por estado, comparada con el código")]):
    tarjeta(sl, 0.6 + (k % 2) * 6.15, 1.6 + (k // 2) * 2.2, 5.9, 1.95, c, e)
texto(sl, 0.6, 5.95, W - 1.2, 0.9, ["Los modelos cierran el balance exactamente. Los datos lo cierran en el largo plazo (P − q = 485 mm/año ≈ ET real), "
                                     "pero no en abril de 2017: el río llevó 538 mm con solo 120 mm de precipitación (PISCOp)."], size=14, color=OSCURO)
pie(sl, "codigo/balance.py, pruebas_fisicas.py, 09_traza_manual.py, 12_auditoria.py · auditoria/errores_agente.md")
notas(sl, "40 s. «El balance de masa no lo calcula el modelo: lo recalculo desde las series guardadas, para cada almacenamiento y para el total: "
          "cambio de almacenamiento menos entradas más salidas. El residual máximo es del orden de 10 a la menos 13 mm, error de redondeo. "
          "En la traza manual del 17 de marzo de 2003: recarga 5,07 mm, evapotranspiración real 1,73 mm, percolación 4,11 mm (limitada por PERC) "
          "y flujo base 1,47 mm; coinciden con el código. Distingo dos preguntas: el modelo conserva la masa siempre; los datos observados "
          "cierran el balance en el largo plazo, pero en el Niño costero de 2017 el caudal de abril supera 4,5 veces la precipitación de PISCOp. "
          "Eso indica que la lluvia del producto en malla subestima el evento o que la curva de descarga sobreestima el caudal en la creciente.»")

# 5 calibracion
sl = prs.slides.add_slide(VACIA); titulo(sl, "Calibración y validación de M2", "Evolución diferencial (SciPy) · semilla 42 · popsize 15 · maxiter 100 · tol 10⁻⁴ · restricción k₂ < k₁ · objetivo NSE (KGE en H06)")
filas = [["Experimento", "Calibra", "NSE cal.", "NSE val.", "KGE val.", "PBIAS val."]]
for i, n in [("V1_M2_chicama_iguales", "V1 · 1998–2011 → 2012–2025"), ("V2_M2_chicama_iguales", "V2 · 2012–2025 → 1998–2011"),
             ("V3_M2_chicama_terciles", "V3 · años húmedos → secos"), ("V4_M2_chicama_terciles", "V4 · años secos → húmedos"),
             ("V1_M2_chicama_quiebre2005", "V1 · quiebre 2005"), ("V1_M2_chicama_iguales_KGE", "V1 · objetivo KGE")]:
    s = S[i]; c, v = s["calibracion"], s["validacion"]
    filas.append([n, c, coma(m(i, c)), coma(m(i, v)), coma(m(i, v, "KGE")), coma(m(i, v, "PBIAS_%"), 1) + " %"])
tabla(sl, filas, 0.6, 1.65, W - 1.2, [4.1, 1.4, 1.6, 1.6, 1.6, 1.83], 15)
lista(sl, 0.6, 4.75, W - 1.2, 2.3, [
    "Métricas: NSE = 1 − Σ(q_sim − q_obs)² / Σ(q_obs − q_media)²;  KGE = 1 − √[(r − 1)² + (α − 1)² + (β_KGE − 1)²], con r correlación, α razón de desviaciones y β_KGE razón de medias.",
    "Los parámetros se transfieren entre bloques con pérdida moderada: NSE 0,61 en calibración y 0,39 en validación (V1).",
    "H05 no se cumplió: calibrar en años húmedos no sobreestima el caudal de los años secos (V3, PBIAS −10 %).",
    f"H06: con KGE, FC baja de 211 a 84 mm y PERC de 4,1 a 0,2 mm/d; casi no hay percolación a L y la validación empeora."], size=13)
pie(sl, "parametros/soluciones/*.json · codigo/02_calibrar.py, 04_comparar_nse_kge.py")
notas(sl, "70 s. «Calibro con evolución diferencial de SciPy, con semilla 42, población 15, máximo 100 generaciones y tolerancia 10 a la menos 4; "
          "k2 menor que k1 es una restricción lineal del optimizador. V1 calibra en 1998–2011 y valida en 2012–2025; V2 al revés. "
          "V3 y V4 separan años húmedos y secos por terciles de la precipitación anual (718,7 y 949,8 mm). "
          "Mi predicción H05 era que calibrar en años húmedos sobreestimaría los secos; no ocurrió: V3 valida con NSE 0,69 y PBIAS −10 %. "
          "Con KGE como función objetivo el optimizador reduce FC y PERC: el almacenamiento lento casi no recibe agua y el modelo pierde el flujo base.»")

# 6 recesion
lateral("Recesión 2018: el estiaje lo sostiene el almacenamiento lento L", "M2 · may–oct 2018 · U vacío, L baja de 30 a 1 mm", "fig_13_M2_recesion.png",
        [("U ≈ 0 → q ≈ qb", f"en estiaje el caudal es descarga lenta qb = k₂L; {coma(100 * fir.loc['M2', 'fraccion_qb_simulada'], 0)} % del caudal simulado es flujo base"),
         (f"k₂ = {coma(M2['k2'], 3)} d⁻¹", f"vida media de L ≈ 15 días; recesión observada más lenta ({coma(fir.loc['observado', 'k_recesion_seca'], 3)} d⁻¹)"),
         (f"Q95: {coma(100 * (fir.loc['M2', 'Q95'] / fir.loc['observado', 'Q95'] - 1), 0)} %", "L se vacía en ago–sep: el estiaje profundo queda subestimado")],
        "codigo/11_almacenamientos.py · resultados/balance_episodios.csv · codigo/10_firmas.py",
        "60 s. «En la recesión de 2018 el almacenamiento rápido U está vacío, así que todo el caudal simulado es flujo base, k2 por L. "
        "El suelo pierde 83 mm por evapotranspiración y no recarga. Esto confirma H01. El límite del modelo aparece al final del estiaje: "
        "con k2 = 0,047 por día, L pierde la mitad de su agua en unos 15 días y en agosto–septiembre baja a 0,3 mm; el río observado decrece más lento, "
        "0,038 por día, y mantiene unos 0,12 mm/d. Por eso Q95 queda subestimado 79 %. Interpreto que el río tiene un almacenamiento subterráneo "
        "más lento que M2 no representa.»")

# 7 crecientes
lateral("Crecientes: la respuesta depende de la humedad antecedente", "M2 · Niño costero feb–abr 2017", "fig_13_M2_creciente.png",
        [("R = P(SM/FC)^β", "SM/FC sube de 0,57 a 0,9: aumentan la recarga y el exceso por saturación X"),
         ("112 → 229 mm", "caudal de un mismo evento con SM₀ = 10 % y 90 % de FC"),
         ("abr 2017: q 538 mm", f"con 120 mm de precipitación; pico 24,2 vs 3,9 mm/d; crecientes > P95: {coma(et.loc[('M2', '> P95'), 'PBIAS_%'], 0)} %")],
        "codigo/11_almacenamientos.py, 06_sensibilidad.py, 17_errores_por_tramo.py",
        "60 s. «Los máximos se forman así: cuando el suelo se humedece, la fracción de la precipitación que pasa a recarga crece con SM/FC a la β; "
        "si el suelo supera FC, el exceso por saturación pasa directo a U, y U descarga el flujo rápido con k1. Por eso la humedad antecedente "
        "controla la respuesta: el mismo evento de marzo de 2023 produce 112 mm de caudal con el suelo al 10 % y 229 mm al 90 %. "
        "El modelo subestima los picos extremos: el 16 de abril de 2017 se observaron 24,2 mm/d y M2 simuló 3,9. Con k1 = 0,091 por día, "
        "aun con U cerca de 50 mm el caudal no supera unos 8 mm/d: es un límite de la descarga lineal calibrada con NSE. "
        "Pero hay algo más importante: en abril de 2017 el río llevó 538 mm y la precipitación de PISCOp fue de 120 mm. "
        "Un modelo que conserva la masa no puede producir más caudal que la lluvia que recibe; el error de ese mes está sobre todo en los datos de entrada.»")

# 8 suelos
lateral("Suelos: FC controla el volumen de escorrentía; PERC su reparto", "Actividad 4 · suelo somero (FC 128 mm) frente a profundo (419 mm), λ = 1,52", "fig_15_actividad4.png",
        [("130–161 mm", "agua disponible (AWC 0–100 cm, SoilGrids); crece con la altitud"),
         ("−87 mm", "de caudal con FC grande, y +101 mm de ET real"),
         ("PERC ≠ Ks", "PERC y k₂ son parámetros conceptuales, no conductividades hidráulicas")],
        "SoilGrids 2.0 · codigo/13_suelos.py",
        "50 s. «Con la misma precipitación y ETp, un suelo con FC grande retiene más agua, la evapotranspiración real sube 101 mm y el caudal baja 87 mm. "
        "PERC no cambia el volumen total: solo reparte el agua entre flujo rápido y flujo base. Solo 40–50 % del agua retenida a 33 kPa es agua disponible, "
        "y la incertidumbre de SoilGrids es mayor que la diferencia entre bandas.»")

# 9 sensibilidad
lateral("Sensibilidad: el caudal responde más a la precipitación que a la ETp", "Elasticidad ε = (Δq/q)/(ΔX/X) con M2 calibrado (H08)", "fig_08_sensibilidad.png",
        [("ε_P = 1,63–1,76", "−20 % de precipitación → −33 % de caudal medio"),
         ("ε_ETp = −0,49 a −0,61", "+20 % de ETp → −10 % de caudal y +7 % de ET real"),
         ("Q95: k₂, FC y ETp", "k₂ −50 % → Q95 +374 %; FC ±50 % → +59/−41 %")],
        "codigo/06_sensibilidad.py",
        "50 s. «La elasticidad es el cambio relativo del caudal dividido por el cambio relativo del forzamiento. Con la precipitación es mayor que 1: "
        "un 20 % menos de lluvia reduce el caudal 33 %, porque la evapotranspiración real casi no baja. Con la ETp es cercana a −0,5, porque la cuenca "
        "está limitada por agua. El caudal de estiaje depende sobre todo de k2, pero también de FC y de la ETp; por eso H08 se cumple solo en parte.»")

# 10 equifinalidad
lateral(f"Equifinalidad: {eq['aceptables']} conjuntos aceptables de 2 000", "Hipercubo latino (semilla 42) · NSE_A ≥ 0,557 · correlación de Spearman · envolventes 5–95 % (H09)", "fig_10_envolventes.png",
        [("FC 54–471 mm", "aceptables en casi todo el rango; ρ(FC, LP) = +0,49 y ρ(FC, β) = −0,16"),
         (f"ET {coma(eq['E_mm_ano_B_aceptables'][0], 0)}–{coma(eq['E_mm_ano_B_aceptables'][1], 0)} mm/año", "caudal parecido, pero SM y ET real muy dispersos"),
         ("P − q ≈ 485 mm/año", "balance de largo plazo para descartar conjuntos")],
        "codigo/07_equifinalidad.py",
        "50 s. «Muestreé 2 000 conjuntos de parámetros por hipercubo latino y acepté los que dan NSE de al menos 0,557 en calibración: son 161. "
        "Dan caudales parecidos en validación, pero la humedad del suelo y la evapotranspiración real varían mucho: la ET anual va de 433 a 686 mm. "
        "La compensación más fuerte es entre FC y LP, no entre FC y β como predije. Con solo el caudal no se identifica la ET; el balance P − q de 485 mm "
        "al año es la información independiente que permite descartar conjuntos. Las envolventes no son intervalos de probabilidad.»")

# 11 Nash
lateral("Cascada de Nash sobre el flujo rápido", f"n = {coma(nash['n'])}, k = {coma(nash['k_dias'])} d · tiempo medio {coma(nash['tiempo_medio_dias'], 1)} d · qb sin tránsito (H07)", "fig_07_nash.png",
        [(f"{coma(nash['sin_nash']['B']['NSE'], 3)} → {coma(nash['con_nash']['B']['NSE'], 3)}", "NSE en validación"),
         (f"PBIAS {coma(nash['con_nash']['B']['PBIAS_%'], 2)} %", "igual con y sin tránsito: el agua que entra es la que sale"),
         ("qr: 14–17 % del caudal", f"la mejora se limita a crecientes (> P95: {coma(et.loc[('M2', '> P95'), 'PBIAS_%'], 1)} → {coma(et.loc[('M2 + Nash', '> P95'), 'PBIAS_%'], 1)} %)")],
        "codigo/05_nash.py · codigo/17_errores_por_tramo.py",
        "40 s. «La cascada de Nash reparte el flujo rápido de cada día en los días siguientes con n reservorios lineales iguales. Calibré solo n y k, con M2 fijo. "
        "El tiempo medio de tránsito es 3,3 días. El NSE sube de 0,390 a 0,414 y el volumen no cambia. Predije que el NSE bajaría; subió un poco. "
        "La mejora es pequeña porque en este M2 el flujo rápido es solo 14–17 % del caudal.»")

# 12 comparacion
sl = prs.slides.add_slide(VACIA); titulo(sl, "M2 calibrado con NSE: la configuración más equilibrada", "Validación 2012–2025 (V1) · H10")
filas = [["Configuración", "NSE", "KGE", "NSE log", "PBIAS", "qb/q", "Q95 (obs 0,056)"]]
for nom, b in [("M1", S["V1_M1_chicama_iguales"]["metricas"]["B"]), ("M2", S["V1_M2_chicama_iguales"]["metricas"]["B"]),
               ("M2 + Nash", nash["con_nash"]["B"]), ("M4a", S["V1_M4a_chicama_iguales"]["metricas"]["B"]),
               ("M4b", S["V1_M4b_chicama_iguales"]["metricas"]["B"]), ("M2 KGE", MK["metricas"]["B"])]:
    qb = fir.loc[nom, "fraccion_qb_simulada"]
    filas.append([nom, coma(b["NSE"], 3), coma(b["KGE"], 3), coma(b["NSE_log"], 3), coma(b["PBIAS_%"], 1) + " %",
                  "—" if pd.isna(qb) else coma(qb), coma(fir.loc[nom, "Q95"], 3)])
tabla(sl, filas, 0.6, 1.5, W - 1.2, [2.6, 1.4, 1.4, 1.5, 1.6, 1.4, 2.23], 13)
lista(sl, 0.6, 4.45, 6.0, 2.6, [
    "M2 frente a M1: separa el suelo SM del almacenamiento lento L; mejora el estiaje (NSE log) y la recesión (0,047 frente a 0,099 d⁻¹; observada 0,038).",
    "M4a y M4b igualan a M2: P de 633 a 1 023 mm/año y AWC de 130 a 161 mm por banda, pero los picos y la recesión los controlan k₁ y k₂, compartidos."],
      size=12.5, titulo_lista="Por qué M2")
lista(sl, 6.85, 4.45, 5.9, 2.6, [
    "M2 + Nash mejora poco (NSE 0,414): solo transita el flujo rápido.",
    "M1: sin almacenamiento lento, sobreestima el estiaje y no sostiene el flujo base tras una creciente.",
    f"M2 KGE: NSE {coma(MK['metricas']['B']['NSE'], 3)}, NSE log {coma(MK['metricas']['B']['NSE_log'], 2)}, PBIAS +{coma(MK['metricas']['B']['PBIAS_%'], 1)} %; L casi vacío (qb/q 0,12)."],
      size=12.5, titulo_lista="Las menos adecuadas")
pie(sl, "codigo/14_comparacion_modelos.py, 10_firmas.py, 05_nash.py · resultados/firmas.csv")
notas(sl, "60 s. «Defiendo M2 calibrado con NSE como la configuración más equilibrada: NSE 0,390, KGE 0,575, NSE logarítmico 0,441 y sesgo de −0,8 % en "
          "validación, y es la que explica el caudal de estiaje con un almacenamiento lento que aporta el 86 % del caudal. Frente a M1, M2 mejora los caudales "
          "bajos porque separa el agua del suelo, que solo sale por evapotranspiración, del agua que drena al río. M4a y M4b validan igual: la precipitación "
          "cambia mucho con la altura, pero el mecanismo que limita los picos y la recesión, k1 y k2, es el mismo en todas las bandas. Nash mejora un poco las "
          "crecientes. Las menos adecuadas son M1, que no tiene flujo base, y M2 con KGE, que vacía el almacenamiento lento: NSE 0,027 y sesgo de +20,6 %. "
          "Todas subestiman Q95.»")

# 13 conclusiones
sl = prs.slides.add_slide(VACIA); titulo(sl, "Conclusiones")
lista(sl, 0.6, 1.3, 6.6, 5.7, [
    "En estiaje el caudal lo sostiene el almacenamiento lento L: 86 % del caudal simulado es flujo base.",
    "Los parámetros se transfieren entre períodos y entre años húmedos y secos con pérdida moderada.",
    "La función objetivo cambia la estructura interna: con KGE casi no hay percolación a L.",
    "M2 mejora los caudales bajos frente a M1; bandas, suelos y Nash cambian poco el ajuste diario.",
    "Con solo el caudal no se identifica la ET real (433–686 mm/año); P − q ≈ 485 mm/año la acota.",
    "Elasticidad a la precipitación ≈ 1,7 y a la ETp ≈ −0,5."], size=18, titulo_lista="Respuestas")
lista(sl, 7.5, 1.3, 5.25, 5.7, [
    "Cuenca limitada por agua (φ = 1,46) y lluvia concentrada en enero–abril.",
    "Crecientes extremas, como el Niño costero de 2017 (24 mm/d), fuera del alcance de la descarga lineal.",
    "Un solo almacenamiento lento: Q95 subestimado 79 %.",
    "6 523 días sin caudal observado, sin rellenar.",
    "Captaciones y regulación no modeladas (un embalse minero sin volumen declarado)."], size=17, titulo_lista="Por qué el ajuste es moderado")
notas(sl, "40 s. «Respondo la pregunta inicial: en estiaje el caudal lo sostiene el almacenamiento lento. El ajuste diario es moderado, NSE 0,39 en validación, "
          "por razones físicas y de datos: la lluvia se concentra en cuatro meses, los eventos extremos superan la capacidad de la descarga lineal, M2 tiene "
          "un solo almacenamiento lento que se vacía antes que el río, faltan 6 523 días de caudal y hay usos del agua que no están en el modelo.»")

# 14 IA
sl = prs.slides.add_slide(VACIA); titulo(sl, "Uso de IA y reproducibilidad")
lista(sl, 0.6, 1.4, W - 1.2, 5.6, [
    "Claude Code (Claude Opus 5.5): descarga de datos, código, calibración, auditoría y borradores.",
    "La autora: hipótesis H01–H10 registradas antes de cada experimento (commits en Git), decisiones de método, traza manual, revisión de la auditoría e interpretación.",
    "Propuestas del agente corregidas: caudales interpolados de la Tarea 1, conversión de fin de línea en SHA-256, k₁ −50 % no admisible.",
    "Todo corre desde cero con los scripts 00 a 17 (semilla 42); los datos tienen SHA-256 en datos/MANIFIESTO.csv."], size=17)
pie(sl, "ia/declaracion_ia.md · auditoria/errores_agente.md · README.md")
notas(sl, "20 s.")

# reserva
lateral("Reserva: M2 calibrado con NSE frente a KGE", "Validación sep 2012 – ago 2014", "fig_06_nse_vs_kge.png",
        [("FC 84 mm", "con KGE (211 mm con NSE); PERC 0,21 frente a 4,1 mm/d"),
         ("qb/q 0,86 → 0,12", "con KGE el caudal pasa a ser casi todo flujo rápido"),
         (f"PBIAS +{coma(MK['metricas']['B']['PBIAS_%'], 1)} %", "en validación con KGE; NSE 0,027")],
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
