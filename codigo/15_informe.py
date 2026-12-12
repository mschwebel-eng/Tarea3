"""
15_informe.py - Arma el informe (guia 7.1) en HTML a partir de los resultados guardados, y lo exporta a DOCX y PDF con
Microsoft Word (si esta disponible). No recalcula nada: lee resultados/, parametros/, hipotesis/ y auditoria/.
Los recuadros "Interpretacion de la autora" los completa la autora en el DOCX antes de exportar el PDF final.
Uso: python codigo/15_informe.py [--sin-word]
Salidas: informe/T3_202602_G02_informe.html, .docx y .pdf ; figuras/fig_00_esquemas.png
"""
from pathlib import Path
import html
import json
import re
import subprocess
import sys

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

RAIZ = Path(__file__).resolve().parents[1]
OUT = RAIZ / "informe"; OUT.mkdir(exist_ok=True)
BASE = "T3_202602_G02_informe"
R = lambda p: RAIZ / p
J = lambda p: json.loads(R(p).read_text(encoding="utf-8"))
f2 = lambda v, d=3: "—" if v is None or (isinstance(v, float) and not np.isfinite(v)) else f"{v:.{d}f}".replace(".", ",")


# ------------------------------------------------------------------ figura de esquemas
def esquemas():
    fig, ax = plt.subplots(1, 3, figsize=(13, 4.2))
    def caja(a, x, y, w, h, t, c):
        a.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02", fc=c, ec="k", lw=1)); a.text(x + w / 2, y + h / 2, t, ha="center", va="center", fontsize=9)
    def fl(a, x1, y1, x2, y2, t="", dx=0, dy=0):
        a.annotate("", (x2, y2), (x1, y1), arrowprops=dict(arrowstyle="->", lw=1.2)); a.text((x1 + x2) / 2 + dx, (y1 + y2) / 2 + dy, t, fontsize=8)
    a = ax[0]; caja(a, .3, .4, .4, .25, "S\n(almacenamiento\núnico)", "#f4eadf"); fl(a, .5, .95, .5, .66, "P", .02); fl(a, .7, .6, .9, .85, "E", .02); fl(a, .5, .39, .5, .1, "q = k(W−E)", .02)
    a.set_title("M1: un almacenamiento", fontsize=10)
    a = ax[1]; caja(a, .05, .62, .4, .22, "SM (suelo)\ncapacidad FC", "#f4eadf"); caja(a, .35, .32, .3, .18, "U (rápido)", "#e1eef3"); caja(a, .35, .03, .3, .18, "L (lento)", "#e1eef3")
    fl(a, .25, .99, .25, .85, "P", .02); fl(a, .45, .8, .62, .95, "E", .02); fl(a, .3, .61, .42, .51, "R + X", -.12)
    fl(a, .5, .31, .5, .22, "D ≤ PERC", .03); fl(a, .66, .41, .9, .41, "qr = k₁(U*−D)", -.08, .03); fl(a, .66, .12, .9, .12, "qb = k₂L*", -.06, .03)
    a.set_title("M2: HBV simplificado (guía 3.2)", fontsize=10)
    a = ax[2]
    for i, (z, c) in enumerate([("B4 3500–4317 m", .78), ("B3 2500–3500 m", .56), ("B2 1500–2500 m", .34), ("B1 678–1500 m", .12)]):
        caja(a, .05, c, .5, .16, f"M2 · {z}", "#e2f1ea"); fl(a, .56, c + .08, .78, .5)
    caja(a, .78, .4, .2, .2, "q = Σ wᵢ qᵢ", "#e1eef3")
    a.set_title("M4a/M4b: M2 por bandas, ponderado por área", fontsize=10)
    for a in ax: a.set_xlim(0, 1); a.set_ylim(0, 1); a.axis("off")
    fig.tight_layout(); fig.savefig(R("figuras/fig_00_esquemas.png"), dpi=150); plt.close(fig)


def md(txt):
    """Markdown minimo -> HTML (titulos, citas, listas, negrita, codigo, tablas simples)."""
    out, lista, tabla = [], None, []
    def flush_tabla():
        if tabla:
            filas = [[c.strip() for c in l.strip().strip("|").split("|")] for l in tabla if not re.match(r"^\|?\s*-", l.strip().strip("|").strip() + "-") or "---" not in l]
            filas = [f for f in filas if not all(re.fullmatch(r":?-+:?", c) for c in f)]
            out.append("<table><tr>" + "".join(f"<th>{inl(c)}</th>" for c in filas[0]) + "</tr>" + "".join("<tr>" + "".join(f"<td>{inl(c)}</td>" for c in f) + "</tr>" for f in filas[1:]) + "</table>")
            tabla.clear()
    def inl(s):
        s = html.escape(s)
        s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s); s = re.sub(r"`(.+?)`", r"<code>\1</code>", s)
        return s
    for l in txt.splitlines():
        if l.strip().startswith("|"):
            tabla.append(l); continue
        flush_tabla()
        if lista and not re.match(r"^\s*([-*]|\d+\.)\s", l):
            out.append(f"</{lista}>"); lista = None
        if l.startswith("#"):
            n = min(len(l) - len(l.lstrip("#")) + 2, 5); out.append(f"<h{n}>{inl(l.lstrip('#').strip())}</h{n}>")
        elif l.startswith(">"):
            out.append(f"<blockquote>{inl(l.lstrip('> ').strip())}</blockquote>")
        elif re.match(r"^\s*([-*]|\d+\.)\s", l):
            t = "ol" if re.match(r"^\s*\d+\.", l) else "ul"
            if not lista: out.append(f"<{t}>"); lista = t
            out.append(f"<li>{inl(re.sub(r'^\s*([-*]|\d+\.)\s', '', l))}</li>")
        elif l.strip():
            out.append(f"<p>{inl(l)}</p>")
    flush_tabla()
    if lista: out.append(f"</{lista}>")
    return "\n".join(out)


def tabla(df, cols=None, nombres=None):
    df = df[cols] if cols else df
    nombres = nombres or list(df.columns)
    cab = "".join(f"<th>{html.escape(str(n))}</th>" for n in nombres)
    cuerpo = ""
    for _, r in df.iterrows():
        cuerpo += "<tr>" + "".join(f"<td>{html.escape(f2(v) if isinstance(v, (float, np.floating)) else str(v))}</td>" for v in r.values) + "</tr>"
    return f"<table><tr>{cab}</tr>{cuerpo}</table>"


nfig = [0]
def fig(archivo, pie, ancho=16):
    nfig[0] += 1
    return f'<p class="fig"><img src="../figuras/{archivo}" style="width:{ancho}cm"></p><p class="pie"><b>Figura {nfig[0]}.</b> {pie}</p>'


def autora(h):
    return (f'<table class="autora"><tr><td><b>Interpretación de la autora ({h}).</b> '
            f'[Escribir aquí, con palabras propias, una o dos frases sobre por qué el resultado coincide o no con la predicción.]</td></tr></table>')


def contraste(filas):
    return "<table><tr><th>Predicción registrada</th><th>Resultado</th><th>¿Se cumple?</th></tr>" + "".join(
        f"<tr><td>{p}</td><td>{r}</td><td>{v}</td></tr>" for p, r, v in filas) + "</table>"


# ------------------------------------------------------------------ datos
esquemas()
bal = pd.read_csv(R("resultados/balance_largo_plazo.csv"), index_col=0).valor
sols = {p.stem: json.loads(p.read_text(encoding="utf-8")) for p in sorted(R("parametros/soluciones").glob("*.json"))}
filas_cal = []
for i, s in sols.items():
    v = s["validacion"]
    filas_cal.append({"Experimento": i.replace("_chicama", " · Chicama").replace("_guia", " · guía").replace("_iguales", " · iguales").replace("_quiebre2005", " · 2005").replace("_terciles", " · terciles").replace("_KGE", " · KGE"),
                      "Calibra": s["calibracion"], "Objetivo": s["funcion_objetivo"], "Óptimo": s["objetivo_optimo"],
                      "NSE val": s["metricas"][v]["NSE"], "KGE val": s["metricas"][v]["KGE"], "NSE log val": s["metricas"][v]["NSE_log"],
                      "PBIAS val (%)": s["metricas"][v]["PBIAS_%"],
                      "Parámetros": ", ".join(f"{k} {f2(x, 3)}" for k, x in s["parametros"].items())})
CAL = pd.DataFrame(filas_cal)
nash = J("resultados/nash.json"); eq = J("resultados/equifinalidad_resumen.json")
sens = pd.read_csv(R("resultados/sensibilidad.csv")); ant = pd.read_csv(R("resultados/sensibilidad_antecedente.csv"))
fir = pd.read_csv(R("resultados/firmas.csv")); comp = pd.read_csv(R("resultados/comparacion_modelos.csv"))
smb = pd.read_csv(R("resultados/comparacion_sm_bandas.csv")); un = pd.read_csv(R("parametros/unidades_m4.csv"))
awc = pd.read_csv(R("resultados/suelos_awc_incertidumbre.csv")); a4 = pd.read_csv(R("resultados/suelos_actividad4.csv"))
bep = pd.read_csv(R("resultados/balance_episodios.csv")); cm = pd.read_csv(R("resultados/ciclo_mensual_M2.csv"))
aud = pd.read_csv(R("auditoria/auditoria_3B3.csv")); pf = pd.read_csv(R("auditoria/pruebas_fisicas.csv"))
kge = pd.read_csv(R("resultados/comparacion_nse_kge.csv"))
p2 = sols["V1_M2_chicama_iguales"]["parametros"]

# ------------------------------------------------------------------ texto
H = []
H.append(f"""
<h1 class="titulo">Tarea 3 · Modelación hidrológica de la cuenca del río Chicama hasta El Tambo</h1>
<p class="sub">Hidrología 202602 · Universidad Nacional de Colombia, sede Medellín · Prof. Carlos David Hoyos<br>
Marlin Julie Schwebel · Grupo G02 · equipo de una persona (núcleo, sin módulos) · 13 de diciembre de 2026</p>

<h2>1. Introducción</h2>
<p>La cuenca del río Chicama hasta la estación El Tambo (CAMELS-PE PE_47E0A2A8; 2 171,6 km², de 678 a 4 317 m) drena la vertiente pacífica de los Andes del norte del Perú. Recibe en promedio {f2(bal['P_mm'],0)} mm/año de lluvia, casi toda entre enero y abril; el río lleva {f2(bal['q_mm'],0)} mm/año (coeficiente de escorrentía {f2(bal['C'],2)}) y la demanda evaporativa de referencia es de {f2(bal['ETp_mm'],0)} mm/año, de modo que la cuenca está limitada por agua (φ = ETp/P = {f2(bal['phi_ETp_P'],2)}). En las Tareas 1 y 2 la autora estudió la inversión térmica costera, la evapotranspiración y el balance de Budyko de esta misma cuenca; aquí se modela la transformación diaria de lluvia en caudal siguiendo el agua por sus almacenamientos.</p>
<p><b>Preguntas.</b> ¿De qué almacenamiento vive el río en la época seca? ¿Se transfieren los parámetros entre períodos y climas contrastantes? ¿Qué aportan la complejidad de procesos (M1–M2), la heterogeneidad del forzamiento (M2–M4a), la información de suelos (M4a–M4b) y el tránsito (Nash)? ¿Qué tan identificables son los parámetros y la ET con solo el caudal?</p>
<p><b>Hipótesis.</b> La autora registró diez hipótesis en <code>hipotesis/</code>, cada una en un commit anterior al de su resultado (Anexo A): H01 estacionalidad y flujo base; H02 rangos; H03 bloques con quiebre en 2005; H04 distribuciones de extremos; H05 V3–V4; H06 KGE; H07 Nash; H08 sensibilidad; H09 equifinalidad; H10 comparación de modelos.</p>
<p><b>Alcance.</b> Equipo de una persona: solo el núcleo, sin módulos de profundización. H04 (distribuciones y análisis regional por L-momentos) quedó como trabajo futuro, por decisión de la autora, porque no forma parte del núcleo. Los cambios respecto a la guía se resumen en la Tabla 1.</p>
""")
cam = pd.DataFrame([
    ("Lluvia por unidad (3.4)", "CHIRPS v2.0 solo para el reparto espacial mensual; total diario de PISCOp", "Sí: «otro producto en malla, corregido con la lluvia local»"),
    ("Bloques de duración comparable (5.1)", "Iguales (principal) y quiebre 2005 (adicional)", "La versión principal cumple"),
    ("Rangos orientativos", "Guía y Chicama; se usa Chicama", "Sí, con justificación física"),
    ("No rellenar caudales", "Serie CAMELS-PE sin rellenar (la de la Tarea 1 interpolaba)", "Sí"),
    ("Calentamiento ≥ 365 días", "17 años (1981–1997)", "Sí"),
    ("Nieve y regulación", "Nieve despreciable; 1 embalse minero sin volumen declarado, no modelado", "Sí, declarado"),
    ("k₂ < k₁", "Restricción lineal del optimizador", "Sí"),
    ("NSE logarítmico", "Desplazamiento ε = 0,01 mm/d", "Sí"),
], columns=["Guía", "Lo que se hizo", "¿Lo permite?"])
H.append("<p class='pie'><b>Tabla 1.</b> Adaptaciones respecto a la guía (detalle en <code>docs/cambios_respecto_guia.md</code>).</p>" + tabla(cam))

H.append(f"""
<h2>2. Datos y métodos</h2>
<h3>2.1 Datos y control de calidad</h3>
<p>Se reutilizan los datos de las Tareas 1 y 2 (<code>datos/MANIFIESTO.csv</code>, con fuente, fecha y SHA-256 de cada archivo): lluvia PISCOp v2.1 y caudal de CAMELS-PE (1981–2025), y la ETo FAO-56 Penman–Monteith de la Tarea 2 como ETp. El caudal se convierte a lámina con q = 86,4·Q/A (comprobado a mano: 86,4 × 144,778 / 2 171,585 = 5,7602 mm/d). De 16 435 días, 6 523 no tienen caudal y no se rellenan: quedan fuera de las métricas mediante una máscara común. Para M4 se usan CHIRPS v2.0 diario a 0,05° (45 archivos con SHA-256), el DEM Copernicus GLO-30 y SoilGrids 2.0 (contenido de agua a 33 y 1 500 kPa, arena y arcilla, con cuantiles 5 % y 95 %).</p>
<h3>2.2 Modelos</h3>
{fig('fig_00_esquemas.png', 'Esquemas de compartimentos de M1, M2 y M4.')}
<p><b>M1</b> (guía 3.1): W = S + P; E = min[W, ETp·min(1, W/Sc)]; q = k(W − E); S′ = W − E − q. <b>M2</b> (guía 3.2, en este orden): R = P(SM/FC)^β; W = SM + P − R; X = max(0, W − FC), W = min(W, FC); E = min[W, ETp·min(1, W/(LP·FC))]; SM′ = W − E; U* = U + R + X; D = min(PERC, U*); qr = k₁(U* − D); U′ = U* − D − qr; L* = L + D; qb = k₂L*; L′ = L* − qb; q = qr + qb. <b>M4</b> reutiliza la función diaria de M2 en cada una de 4 bandas de altura y suma los flujos ponderados por área (q = Σ wᵢqᵢ). M4a comparte los seis parámetros; en M4b, FCᵢ = λ·AWCᵢ con el AWC de SoilGrids de cada banda. <b>Nash</b> (4.1) convoluciona solo el flujo rápido qr con pesos diarios integrados de una cascada gamma(n, k), cola truncada a 10⁻⁶ y normalizada; el flujo base no se modifica. La tabla proceso–ecuación–código está en el Anexo C.</p>
<p><b>Unidades de M4.</b> Bandas de 678–1 500, 1 500–2 500, 2 500–3 500 y 3 500–4 317 m (Tabla 2). La lluvia de cada banda es P_PISCOp(día)·r_b(mes), con r_b la razón mensual entre la lluvia CHIRPS de la banda y la de la cuenca; así el promedio ponderado es exactamente la lluvia de M2 y la comparación M2–M4a aísla el reparto espacial. La ETp se reparte con el factor de temperatura de Hargreaves (T + 17,8) y un gradiente de 6,5 K/km, conservando la ETo de la cuenca.</p>
""")
H.append("<p class='pie'><b>Tabla 2.</b> Unidades de M4: área, lluvia y ETp medias 1998–2025 y agua disponible (AWC) de SoilGrids.</p>" +
         tabla(un, ["banda", "area_km2", "fraccion_area", "z_media_m", "P_media_mm_ano", "ETp_media_mm_ano", "AWC_0_60cm_mm", "AWC_0_100cm_mm", "AWC_0_200cm_mm"],
               ["Banda", "Área (km²)", "Fracción", "z media (m)", "P (mm/año)", "ETp (mm/año)", "AWC 0–60 (mm)", "AWC 0–100 (mm)", "AWC 0–200 (mm)"]))
H.append(fig("fig_11_unidades_awc.png", "Bandas de altura de M4 y agua disponible (AWC 0–100 cm) de SoilGrids 2.0.", 15))
H.append(f"""
<h3>2.3 Protocolo de calibración y validación</h3>
<p>Simulación continua desde 1981; calentamiento 1981–1997 sin usar caudal; bloques A = 1998–2011 y B = 2012–2025 (versión principal) y A = 1998–2004 / B = 2005–2025 (quiebre de la tendencia de la radiación y la ETo, H03). V3 y V4 usan terciles de la lluvia anual de los 25 años con ≥ 90 % de días con caudal (límites 718,7 y 949,8 mm); el tercil medio se simula pero no entra en las métricas. Rangos: versión «Chicama» de <code>parametros/rangos.csv</code>, fijada antes de calibrar; la versión «guía» solo se usa para H02. Optimizador: evolución diferencial de SciPy, semilla 42, popsize 15, maxiter 100, tol 10⁻⁴, sin pulido; k₂ &lt; k₁ como restricción lineal. Objetivo NSE; además M2 con KGE en A. Métricas: NSE, KGE (r, α, β), NSE logarítmico (ε = 0,01 mm/d), PBIAS (positivo = sobreestimación) y MAE.</p>
<h3>2.4 Pruebas y auditoría</h3>
<p>Las 11 pruebas físicas de 3A.4 pasan (Anexo B). El balance de masa se calcula de forma independiente desde las series guardadas, por compartimento y total, con tolerancia 10⁻⁹ mm: el residual máximo es 1·10⁻¹³ mm. Las 10 pruebas de auditoría de 3B.3 pasan (Tabla 3). La traza manual de dos días de HBV (17 y 18 de marzo de 2003) está en el Anexo D.</p>
""")
H.append("<p class='pie'><b>Tabla 3.</b> Auditoría del agente (guía 3B.3), <code>codigo/12_auditoria.py</code>.</p>" + tabla(aud, ["n", "riesgo", "valor", "pasa"], ["#", "Riesgo", "Resultado", "Pasa"]))

H.append(f"""
<h2>3. Resultados y discusión</h2>
<h3>3.1 Balance de largo plazo</h3>
<p>En 1999–2025 (25 años con ≥ 90 % de días válidos; 2019 y 2020 excluidos por huecos): P = {f2(bal['P_mm'],1)} mm/año, q = {f2(bal['q_mm'],1)} mm/año, P − q = {f2(bal['P_menos_q_mm'],1)} mm/año (E/P = {f2(bal['ET_P'],2)}), con φ = {f2(bal['phi_ETp_P'],2)}, coherente con la curva de Budyko–Fu de la Tarea 2. El coeficiente de escorrentía anual varía de 0,21 (2004) a 0,87 (2017, Niño costero). Las ET reales simuladas en V1 (M2: 491 mm/año) son coherentes con P − q.</p>
{fig('fig_01_ciclo_anual.png', 'Ciclo anual medio de P, ETp y q observados.', 14)}
<h3>3.2 Calibración y validación (V1–V4 y KGE)</h3>
""")
H.append("<p class='pie'><b>Tabla 4.</b> Todas las calibraciones (semilla 42). «val» es el bloque de validación de cada experimento.</p>" + tabla(CAL))
H.append(contraste([
    ("H02: los rangos del Chicama validan mejor que los de la guía", "Iguales: 0,390 vs 0,387 (igual). Quiebre 2005: guía β = 0,79 y NSE val 0,270; Chicama 0,309", "Sí"),
    ("H03: un modelo calibrado antes de 2005 valida peor después", "NSE val 0,309 (A de 7 años) vs 0,390 con bloques iguales; quiebre no significativo (F = 2,0–2,5)", "En parte"),
    ("H05: V3 valida peor que V4 y sobreestima los años secos; β y FC bajos en años húmedos", "V3 val (secos) NSE 0,691, PBIAS −10 %; V4 val (húmedos) 0,498. Pérdida frente a calibrar en los mismos años: 0,03 (V3) y 0,01 (V4). β 2,12 y FC 219 mm en húmedos vs 1,78 y 132 mm en secos; k₂ 0,027 vs 0,030", "No (salvo la pérdida algo mayor de V3)"),
]))
H.append(autora("H02, H03 y H05"))
H.append(f"<p><b>M2 con KGE (H06).</b> Con KGE el óptimo cambia de estructura: FC baja de 211 a 84 mm y PERC de 4,1 a 0,21 mm/d; el flujo lento pasa de 296 a 49 mm/año y el rápido de 59 a 379 mm/año. En A el volumen queda equilibrado (β_KGE 1,02, PBIAS +1,9 %; α sube de 0,59 a 0,70), pero en B sobra 21 % de agua, el NSE cae a 0,03, el KGE de validación es menor que el del modelo calibrado con NSE (0,472 vs 0,575) y el NSE logarítmico pasa a −0,54.</p>")
H.append(fig("fig_06_nse_vs_kge.png", "M2 calibrado con NSE y con KGE: caudal, SM/FC, U y L en sep 2012 – ago 2014 (validación)."))
H.append(contraste([
    ("Con KGE, α y β_KGE más cerca de 1; |PBIAS| menor", "Calibración: sí (α 0,70, β 1,02). Validación: α 0,99 pero β 1,21 (PBIAS +21 %)", "En parte"),
    ("NSE más alto calibrando con NSE", "0,607 vs 0,536 (A); 0,390 vs 0,027 (B)", "Sí"),
    ("Cambian los parámetros", "FC −60 %, PERC −95 %, k₂ +65 %", "Sí"),
    ("Cambia el reparto entre SM, U y L", "qb/q pasa de 0,86 a 0,12; L casi vacío", "Sí"),
]))
H.append(autora("H06"))

H.append(f"""
<h3>3.3 Análisis profundo de los almacenamientos (M2 y M4b)</h3>
<p>Las series sincronizadas del bloque B y de tres episodios están en las Figuras 6 a 13; los balances por compartimento y episodio en la Tabla 5 (residual &lt; 2·10⁻⁴ mm, debido solo al redondeo de las series guardadas a 5 decimales). En la creciente de 2017 el suelo sube de SM/FC ≈ 0,57 a 0,9 y U recibe 412 mm, de los cuales {f2(bep.query("modelo=='M2' and episodio=='creciente 2017' and compartimento=='L'").entradas.iloc[0],0)} mm percolan a L; en la recesión de 2018 U permanece vacío, SM pierde 83 mm por ET y el río sale casi por completo de L, que se vacía de 30 a 1 mm; en la transición 2013–14 el suelo se rellena primero (SM de 34 a 92 mm) y solo después aparece recarga hacia U y L.</p>
""")
for mod in ("M2", "M4b"):
    H.append(fig(f"fig_13_{mod}_bloqueB.png", f"{mod}: series sincronizadas (P, ETp y E, SM/FC, U y L, flujos internos y caudal) en el bloque de validación B."))
    for ep, n in (("creciente", "creciente feb–abr 2017"), ("recesion", "recesión may–oct 2018"), ("transicion", "transición seca–húmeda sep 2013 – ene 2014")):
        H.append(fig(f"fig_13_{mod}_{ep}.png", f"{mod}: {n}.", 14))
H.append("<p class='pie'><b>Tabla 5.</b> Balance por compartimento y episodio (mm).</p>" + tabla(bep.round(2)))
H.append("<p class='pie'><b>Tabla 6.</b> Ciclo mensual de M2 (1998–2025, mm/mes).</p>" + tabla(cm.round(2)))
H.append(contraste([
    ("En la época seca el caudal sale sobre todo de L", "En la recesión 2018 U = 0: q = qb; en V1 qb/q = 0,86", "Sí"),
    ("La ET baja menos (en %) que el caudal en la época seca", "Mar → sep: q −99 %, E −75 %; ETp mayor en ago–nov (109–118 mm/mes) que en mar (91)", "Sí"),
    ("La heterogeneidad espacial de la lluvia hará difícil el ajuste", "M4a valida igual que M2 (ver 3.9)", "No"),
]))
H.append(autora("H01"))

H.append(f"""
<h3>3.4 Física de suelos (actividades 1 y 4)</h3>
<p><b>Actividad 1.</b> SoilGrids da suelos francos en toda la cuenca, con algo más de arcilla en profundidad (Figura 14). El AWC 0–100 cm crece con la altura, de 130 mm (B1) a 161 mm (B4), con variabilidad espacial de 13–16 mm dentro de cada banda; el agua total retenida a 33 kPa es el doble (280–330 mm): solo 40–50 % es agua disponible. La envolvente con los cuantiles 5 % y 95 % de SoilGrids va de 0 a 410–440 mm: la incertidumbre del producto es mayor que las diferencias entre bandas (Tabla 7).</p>
""")
H.append(fig("fig_14_perfiles_suelo.png", "Perfiles de arcilla, arena y agua disponible por banda (SoilGrids 2.0, media de la banda).", 15))
H.append("<p class='pie'><b>Tabla 7.</b> AWC 0–100 cm por banda y su incertidumbre (mm).</p>" + tabla(awc))
H.append(f"<p><b>Actividad 4.</b> Dos suelos con λ = 1,52 (FC_M2 / AWC medio): somero (FC = λ·AWC 0–60 = 128 mm, PERC 4,1 mm/d) y profundo (FC = λ·AWC 0–200 = 419 mm, PERC 2,05 mm/d), con la misma lluvia, ETp y SM/FC inicial (sep 2016 – ago 2017). Las cuatro combinaciones separan los efectos: FC controla el volumen (con FC grande, E +101 mm y q −87 mm), mientras PERC solo reparte el agua entre qr y qb (q total igual, qb −110 mm). PERC es un parámetro conceptual de transferencia diaria y k₂ una constante de recesión: no equivalen a Ks ni a una conductividad.</p>")
H.append(tabla(a4.round(2)))
H.append(fig("fig_15_actividad4.png", "Actividad 4: SM/FC, L y caudal para los dos suelos y sus combinaciones."))
H.append(autora("física de suelos"))

H.append("<h3>3.5 Firmas hidrológicas</h3><p>Bloque B, días con caudal observado. El índice de flujo base observado (Lyne–Hollick, α = 0,925, 3 pasadas) es 0,53; la fracción de flujo lento simulada por M2 es 0,86. Esta comparación es solo indicativa: la separación por filtro no es una observación del flujo subterráneo. Todos los modelos subestiman Q95 (0,012–0,014 frente a 0,056 mm/d) y el máximo diario anual medio (5,1–5,4 frente a 7,7 mm/d), salvo M2 con KGE.</p>")
H.append(tabla(fir.round(3)))
H.append(fig("fig_12_firmas.png", "Curvas de duración y ciclo mensual en el bloque B."))

e8 = sens.set_index(["factor", "cambio_%"])
et = pd.read_csv(R("resultados/errores_por_tramo.csv"))
pv = et.pivot(index="tramo", columns="modelo", values="PBIAS_%").reindex(["< P5", "P5–P25", "P25–P50", "P50–P75", "P75–P95", "> P95"])
H.append("<p><b>Errores por tramo de caudal observado.</b> En B, M2 casi no tiene sesgo entre P5 y P50 (−4 a +2 %), donde el caudal simulado es casi solo descarga lenta (qb/q = 0,97–1,00). Sobreestima entre P50 y P95 (+13 a +14 %) y subestima las crecientes por encima de P95 (−28 %), que concentran el 32 % del error absoluto con el 5 % de los días. El mayor error absoluto ocurre el 16 de abril de 2017 (percentil 99,9; 24,2 frente a 3,9 mm/d) y el mayor error relativo el 12–13 de diciembre de 2020 (percentil 1,7; 0,034 frente a 1,0 mm/d). Los mínimos simulados ocurren en agosto–septiembre, cuando L baja a 0,3 mm, y los observados en septiembre–diciembre: por eso M2 sobreestima los días observados por debajo de P5 (+156 %) aunque su Q95 de la curva de duración subestima (−79 %). Interpretación (no verificada): el k₁ lineal limita los picos a unos 8 mm/d, un único almacenamiento lento con vida media de 15 días no sostiene el estiaje profundo, y al inicio de las lluvias el suelo real retiene más que SM. M1 y M2 KGE sobreestiman todo el estiaje porque no tienen, o casi vacían, el almacenamiento lento. Detalle en <code>docs/errores_por_tramo.md</code>.</p>")
H.append("<p class='pie'><b>Tabla.</b> PBIAS (%) por tramo de percentil del caudal observado, bloque B.</p>" + tabla(pv.reset_index().rename(columns={"tramo": "Tramo"}).round(1)))
H.append(fig("fig_17_errores_por_tramo.png", "PBIAS y MAE por tramo de percentil del caudal observado, bloque B."))
H.append(f"""<h3>3.6 Sensibilidad (H08)</h3>
<p>Con M2 calibrado y repitiendo el calentamiento en cada perturbación permanente: ε_P = 1,63–1,76 (1,65–1,81 en lluvias, 1,38–1,41 en la época seca) y ε_ETp = −0,49 a −0,61. −20 % de lluvia reduce el caudal medio 33 %; +20 % de ETp lo reduce 10 % y aumenta la ET real 7 %. Q95 responde sobre todo a k₂ (−50 %: +374 %; +50 %: −57 %), pero también a FC (±50 %: +59/−41 %) y a la ETp (−20 %: +52 %); PERC y k₁ casi no cambian el volumen. k₁ −50 % no es admisible (k₂ &gt; k₁). Con un mismo evento (marzo de 2023, 323 mm en 30 días), el caudal del evento pasa de 112 mm con SM₀ = 10 % de FC a 229 mm con 90 %.</p>
""")
H.append(tabla(sens[["factor", "cambio_%", "d_q_medio_mm_d_%", "d_Q5_mm_d_%", "d_Q95_mm_d_%", "d_E_mm_ano_%", "d_SM_medio_mm_%", "elasticidad"]].round(2),
               None, ["Factor", "Cambio (%)", "Δq medio (%)", "ΔQ5 (%)", "ΔQ95 (%)", "ΔE (%)", "ΔSM (%)", "Elasticidad"]))
H.append(fig("fig_08_sensibilidad.png", "Sensibilidad del caudal medio y de Q95, y efecto de la humedad antecedente en un mismo evento."))
H.append(contraste([
    ("ε_P &gt; 1, mayor en lluvias", "1,63–1,76; 1,65–1,81 en lluvias y 1,38–1,41 en seca", "Sí"),
    ("−20 % de P afecta mucho más que +20 % de ETp", "−33 % frente a −10 %", "Sí"),
    ("Q95 cambia casi solo con k₂", "k₂ es el factor más fuerte, pero FC y ETp también lo mueven mucho", "En parte"),
]))
H.append(autora("H08"))

H.append(f"""<h3>3.7 Equifinalidad (H09)</h3>
<p>2 000 conjuntos por hipercubo latino (semilla 42; 4 000 puntos filtrados por k₂ &lt; k₁) dentro de los rangos del Chicama. Con el umbral de la autora (NSE en A ≥ 0,557) se aceptan {eq['aceptables']}. Sus rangos cubren casi todo el espacio (FC 54–471 mm, β 1,0–5,0, LP 0,31–1,0) y su NSE en B va de {f2(eq['NSE_B_aceptables'][0],2)} a {f2(eq['NSE_B_aceptables'][1],2)}. La correlación de Spearman más fuerte es FC–LP (+0,49); FC–β es débil (−0,16). En validación, el ancho relativo de la envolvente 5–95 % es 0,99 para q, 0,65 para la ET y 2,19 para SM; la ET anual de los aceptables va de {f2(eq['E_mm_ano_B_aceptables'][0],0)} a {f2(eq['E_mm_ano_B_aceptables'][1],0)} mm/año. Las envolventes no son intervalos probabilísticos calibrados.</p>
""")
H.append(fig("fig_09_dotty.png", "Gráficas de puntos: NSE en A de las 2 000 muestras; en rojo, las aceptables."))
H.append(fig("fig_10_envolventes.png", "Envolventes 5–95 % de q, ET y SM de los conjuntos aceptables en 2016–2018 (validación)."))
H.append(contraste([
    ("Varias combinaciones pasan NSE ≥ 0,557", f"{eq['aceptables']} de 2 000", "Sí"),
    ("Correlación positiva clara FC–β", "ρ = −0,16; la compensación fuerte es FC–LP (+0,49)", "No"),
    ("LP pegado en 1,0", "LP de 0,31 a 1,0 (mediana 0,77)", "No"),
    ("Envolvente más ancha para SM y ET que para q", "SM 2,19 &gt; q 0,99 &gt; ET 0,65 (relativo)", "En parte"),
]))
H.append(autora("H09"))

H.append(f"""<h3>3.8 Hidrograma de Nash sobre M2 (H07)</h3>
<p>Calibrando solo n y k en A con HBV fijo: n = {f2(nash['n'],2)} (en el límite superior del rango) y k = {f2(nash['k_dias'],2)} días (tp = {f2(nash['tp_dias'],1)} d, tiempo medio = {f2(nash['tiempo_medio_dias'],1)} d). El NSE sube de 0,607 a 0,614 en A y de 0,390 a 0,414 en B; el PBIAS no cambia (−0,82 %) y el agua que entra al tránsito es la que sale (residual 5·10⁻¹³ mm). Como en este M2 el flujo rápido es solo el 14–17 % del caudal, el tránsito tiene poco que modificar.</p>
""")
H.append(fig("fig_07_nash.png", "Pesos de Nash y caudal con y sin tránsito en el Niño costero de 2017."))
H.append(contraste([
    ("El NSE baja", "Sube: 0,607 → 0,614 (A); 0,390 → 0,414 (B)", "No"),
    ("Picos más tardíos y bajos (Q5 menor)", "Q5 en B sube de 3,89 a 4,00 mm/d", "No"),
    ("PBIAS igual", "−0,82 % en ambos", "Sí"),
    ("k &lt; 1 día; tránsito redundante con U", "k = 0,56 d, pero n·k = 3,3 d mejora el ajuste", "En parte"),
]))
H.append(autora("H07"))

H.append("<h3>3.9 Comparación de modelos (H10)</h3>")
H.append(tabla(comp[["configuracion", "NSE_A", "NSE_B", "KGE_B", "NSE_log_B", "PBIAS_%_B", "evaluaciones", "segundos_calibracion", "residual_max_mm"]],
               None, ["Configuración", "NSE A", "NSE B", "KGE B", "NSE log B", "PBIAS B (%)", "Evaluaciones", "Segundos", "Residual (mm)"]))
H.append(fig("fig_16_comparacion.png", "NSE, KGE y NSE logarítmico de M1, M2, M4a y M4b en V1."))
H.append("<p>M2 supera a M1 en caudales bajos (NSE log en B 0,44 frente a −0,18) y en la recesión de la época seca (k = 0,047 frente a 0,099; observado 0,038), aunque ambos subestiman Q95. M4a y M4b validan igual que M2 (NSE 0,39), tanto recalibrados como con los parámetros de M2 transferidos; la versión física de M4b (FCᵢ de 197 a 246 mm) y la homogénea (FC = 211 mm) dan prácticamente el mismo caudal. La lluvia sí cambia mucho con la altura (633 a 1 023 mm/año) y el caudal generado por banda va de 188 a 501 mm/año (Tabla 8). M4a y M4b cuestan unas 4 veces más por simulación.</p>")
H.append("<p class='pie'><b>Tabla 8.</b> Humedad del suelo, ET y caudal por banda en el bloque B.</p>" + tabla(smb.round(2)))
H.append(contraste([
    ("M2 supera a M1 en NSE log y curva de duración", "NSE log 0,44 vs −0,18; recesión mejor; Q95 igual de subestimado", "En parte"),
    ("M4a supera a M2 en NSE, KGE y PBIAS", "0,390 vs 0,390; 0,573 vs 0,575; −1,0 vs −0,8 %", "No"),
    ("M4b supera a M4a y reduce la compensación", "0,389 vs 0,390; λ y los demás parámetros casi iguales a M2", "No"),
]))
H.append(autora("H10"))

H.append(f"""
<h2>4. Conclusiones</h2>
<ul>
<li>El caudal de la época seca sale del almacenamiento lento: en M2 calibrado con NSE el 86 % del caudal simulado es flujo base, y en la recesión de 2018 todo el caudal viene de L.</li>
<li>Los parámetros se transfieren entre bloques con pérdida moderada (NSE 0,61 → 0,39), y entre años húmedos y secos con poca pérdida adicional; la predicción de sobreestimación en años secos no se cumplió.</li>
<li>La función objetivo cambia la estructura interna del modelo más que su ajuste: con KGE el almacenamiento lento L casi se vacía (PERC = 0,21 mm/d) y la validación empeora en todas las métricas.</li>
<li>La complejidad de procesos ayuda en los caudales bajos (M2 frente a M1); la heterogeneidad del forzamiento y de los suelos (M4a, M4b) y el tránsito (Nash) cambian poco el ajuste diario.</li>
<li>El caudal solo no identifica la cuenca por dentro: 161 conjuntos aceptables, con ET de 433 a 686 mm/año. La referencia independiente P − q ≈ 485 mm/año de la Tarea 2 permite descartar parte de ellos.</li>
<li>La cuenca es muy sensible a la lluvia (ε_P ≈ 1,7) y moderadamente a la ETp (ε ≈ −0,5).</li>
</ul>
<h2>5. Uso de IA</h2>
<p>Se usó Claude Code (Claude Opus 5.5) para descargar datos, programar, calibrar, auditar y redactar borradores. La autora escribió las hipótesis H01–H10 antes de cada experimento, tomó las decisiones de método, hizo la traza manual de HBV, revisó la auditoría y escribió la interpretación. Se detectaron y corrigieron cuatro errores o propuestas del agente (<code>auditoria/errores_agente.md</code>), entre ellos los caudales interpolados de la Tarea 1 y la conversión de fin de línea que cambiaba las sumas SHA-256. La declaración completa y los dos ejemplos de razonamiento de 3A.6 están en <code>ia/declaracion_ia.md</code> (Anexo E).</p>
""")

# ------------------------------------------------------------------ anexos
H.append("<h2 class='salto'>Anexo A. Hipótesis registradas</h2>")
for f in sorted(R("hipotesis").glob("H*.md")):
    H.append(md(f.read_text(encoding="utf-8")))
H.append("<h2 class='salto'>Anexo B. Pruebas físicas (3A.4)</h2>" + tabla(pf))
H.append("<h2 class='salto'>Anexo C. Tabla proceso–ecuación–código</h2>")
pec = pd.DataFrame([
    ("ET real limitada por agua (M1)", "E = min[W, ETp·min(1, W/Sc)]", "E", "modelos.paso_m1", "mm/d"),
    ("Descarga lineal (M1)", "q = k(W − E)", "q", "modelos.paso_m1", "mm/d"),
    ("Recarga no lineal", "R = P(SM/FC)^β", "R", "modelos.paso_m2", "mm/d"),
    ("Exceso por saturación", "X = max(0, W − FC)", "X", "modelos.paso_m2", "mm/d"),
    ("ET real (M2)", "E = min[W, ETp·min(1, W/(LP·FC))]", "E", "modelos.paso_m2", "mm/d"),
    ("Percolación", "D = min(PERC, U*)", "D", "modelos.paso_m2", "mm/d"),
    ("Flujo rápido", "qr = k₁(U* − D)", "qr", "modelos.paso_m2", "mm/d"),
    ("Flujo base", "qb = k₂L*", "qb", "modelos.paso_m2", "mm/d"),
    ("Agregación por área (M4)", "q = Σ wᵢqᵢ", "agregado", "modelos.simular_m4", "mm/d"),
    ("FC por suelos (M4b)", "FCᵢ = λ·AWCᵢ", "par_unidades", "calibracion.par_unidades", "mm"),
    ("Tránsito de Nash", "q_r,out(t) = Σ wⱼ qr(t − j)", "qr_t", "05_nash.transitar", "mm/d"),
    ("Balance independiente", "ΔS − (Σ entradas − Σ salidas)", "residual", "balance.balance_m2", "mm"),
], columns=["Proceso", "Ecuación", "Variable", "Función", "Unidades"])
H.append(tabla(pec))
H.append("""<h2 class='salto'>Anexo D. Traza manual de dos días de HBV</h2>
<p>Días 17 de marzo de 2003 (P = 12,04 mm, ETp = 2,68 mm) y 18 de marzo de 2003 (P = 0,41 mm, ETp = 2,69 mm), desde SM = 129,2479, U = 0, L = 27,1802 mm, con los parámetros de V1 (FC 211,2419; β 1,7581; LP 1,0; PERC 4,1078; k₁ 0,0911; k₂ 0,0470). Procedimiento en <code>docs/traza_manual_hbv.html</code>; comparación con <code>python codigo/09_traza_manual.py --verificar</code>.</p>
<table class="autora"><tr><td><b>[La autora inserta aquí su tabla hecha a mano (o el escaneo), los valores del código y el balance de cada día.]</b></td></tr></table>
<h2 class='salto'>Anexo E. Declaración de uso de IA</h2>""")
H.append(md(R("ia/declaracion_ia.md").read_text(encoding="utf-8")))
H.append("<h2>Anexo F. Errores del agente detectados</h2>" + md(R("auditoria/errores_agente.md").read_text(encoding="utf-8")))
H.append("""<h2 class='salto'>Anexo G. Cuaderno de predicciones</h2>
<table class="autora"><tr><td><b>[La autora anexa aquí el cuaderno de predicciones exportado desde la página de la guía.]</b></td></tr></table>
<h2>Referencias</h2>
<ul>
<li>Allen, R. G., Pereira, L. S., Raes, D. y Smith, M. (1998). Crop evapotranspiration. FAO Irrigation and Drainage Paper 56.</li>
<li>Beven, K. y Freer, J. (2001). Equifinality, data assimilation, and uncertainty estimation in mechanistic modelling of complex environmental systems using the GLUE methodology. Journal of Hydrology, 249, 11–29.</li>
<li>Coron, L. et al. (2012). Crash testing hydrological models in contrasted climate conditions. Water Resources Research, 48, W05552.</li>
<li>Funk, C. et al. (2015). The climate hazards infrared precipitation with stations. Scientific Data, 2, 150066.</li>
<li>Gupta, H. V., Kling, H., Yilmaz, K. K. y Martínez, G. F. (2009). Decomposition of the mean squared error and NSE performance criteria. Journal of Hydrology, 377, 80–91.</li>
<li>Hargreaves, G. H. y Samani, Z. A. (1985). Reference crop evapotranspiration from temperature. Applied Engineering in Agriculture, 1(2), 96–99.</li>
<li>Klemeš, V. (1986). Operational testing of hydrological simulation models. Hydrological Sciences Journal, 31(1), 13–24.</li>
<li>Ladson, A. R. et al. (2013). A standard approach to baseflow separation using the Lyne and Hollick filter. Australasian Journal of Water Resources, 17(1), 25–34.</li>
<li>Nash, J. E. (1957). The form of the instantaneous unit hydrograph. IASH publicación 45, 114–121.</li>
<li>Nash, J. E. y Sutcliffe, J. V. (1970). River flow forecasting through conceptual models part I. Journal of Hydrology, 10(3), 282–290.</li>
<li>Poggio, L. et al. (2021). SoilGrids 2.0: producing soil information for the globe with quantified spatial uncertainty. SOIL, 7, 217–240.</li>
<li>Sankarasubramanian, A., Vogel, R. M. y Limbrunner, J. F. (2001). Climate elasticity of streamflow in the United States. Water Resources Research, 37(6), 1771–1781.</li>
<li>Vaze, J. et al. (2010). Climate non-stationarity – Validity of calibrated rainfall–runoff models for use in climate change studies. Journal of Hydrology, 394, 447–457.</li>
</ul>""")

css = """body{font-family:Calibri,Arial,sans-serif;font-size:11pt;line-height:1.35}
h1.titulo{font-size:20pt;color:#1d4e63;margin-bottom:4pt}p.sub{color:#444;font-size:10pt}
h2{font-size:15pt;color:#1d4e63;margin-top:16pt;border-bottom:1px solid #1d4e63}h3{font-size:12.5pt;color:#1d4e63;margin-top:12pt}
h4,h5{font-size:11pt;color:#333}
table{border-collapse:collapse;width:100%;font-size:8.5pt;margin:6pt 0}th,td{border:1px solid #9aa7ae;padding:2pt 4pt;vertical-align:top}
th{background:#e1eef3}table.autora td{background:#fff4d6;border:1.5px dashed #b07a1a;font-size:10pt;padding:6pt}
p.fig{text-align:center;margin:6pt 0 0}p.pie{font-size:9pt;color:#333;margin:2pt 0 8pt}
blockquote{margin:4pt 16pt;font-style:italic;color:#333}code{font-family:Consolas,monospace;font-size:9pt}
h2.salto{page-break-before:always}"""
doc = f"<!DOCTYPE html><html lang='es'><head><meta charset='utf-8'><title>{BASE}</title><style>{css}</style></head><body>{''.join(H)}</body></html>"
(OUT / f"{BASE}.html").write_text(doc, encoding="utf-8")
print("HTML:", OUT / f"{BASE}.html", f"({nfig[0]} figuras)")

if "--sin-word" not in sys.argv:
    ps = f"""
$w = New-Object -ComObject Word.Application; $w.Visible = $false
try {{
  $d = $w.Documents.Open('{OUT / (BASE + '.html')}')
  $d.PageSetup.TopMargin = 56; $d.PageSetup.BottomMargin = 56; $d.PageSetup.LeftMargin = 56; $d.PageSetup.RightMargin = 56
  foreach ($s in $d.InlineShapes) {{ if ($s.Width -gt 470) {{ $r = 470 / $s.Width; $s.Width = 470; $s.Height = $s.Height * $r }} }}
  $d.Fields.Unlink() | Out-Null
  foreach ($s in @($d.InlineShapes)) {{ if ($s.LinkFormat) {{ $s.LinkFormat.SavePictureWithDocument = $true; $s.LinkFormat.BreakLink() }} }}
  $d.SaveAs2('{OUT / (BASE + '.docx')}', 16)
  $d.SaveAs2('{OUT / (BASE + '.pdf')}', 17)
  "paginas: " + $d.ComputeStatistics(2)
  $d.Close($false)
}} finally {{ $w.Quit() }}
"""
    r = subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, text=True)
    print(r.stdout, r.stderr[-1500:])
