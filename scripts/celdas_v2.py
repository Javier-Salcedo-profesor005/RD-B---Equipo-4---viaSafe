C = []
def md(t): C.append(('md', t.strip('\n')))
def co(t): C.append(('code', t.strip('\n')))

md('''
# VIALIS · Datos reales de seguridad vial en República Dominicana
**Qué es esto:** un análisis de cuatro archivos reales (DIGESETT, zonas de siniestros, seguridad ciudadana e intervenciones de carreteras), comparado con cifras oficiales publicadas.

**Cómo ejecutarlo en VS Code:** abre la carpeta del repositorio, elige un kernel de Python y presiona **Run All**. El cuaderno busca la carpeta `data/` tanto desde la raíz como desde `notebooks/`.

**Qué no hace:** no prueba causas de los siniestros ni compara zonas de distinto tamaño. Describe los archivos entregados.
''')

md('''
# 1. Contexto: cifras oficiales publicadas
**Qué muestra:** datos de referencia que encontramos en fuentes oficiales o de prensa basada en datos oficiales. Sirven para saber si nuestros archivos tienen sentido frente al panorama nacional.
**Cómo leerla:** cada dato trae su fuente. Donde dos fuentes no coinciden, se deja escrito. No se mezclan cifras de distintas definiciones.
''')
co('''
import pandas as pd
contexto = pd.read_csv(next(p for p in ["data/contexto_fuentes.csv", "../data/contexto_fuentes.csv"] if __import__("os").path.exists(p)))
pd.set_option("display.max_colwidth", 70)
print(contexto[["dato", "valor", "año", "fuente"]].to_string(index=False))
''')

md('''
# 2. Diccionario de columnas (original → español)
**Qué muestra:** cómo se llamaba cada columna en el archivo original de la DIGESETT o de la institución, y el nombre que usamos aquí.
**Cómo leerla:** la primera columna es la que viene en el Excel; la segunda, la que usa el cuaderno. Los nombres en español son sin tildes, para que sirvan en código.
''')
co('''
diccionario = pd.DataFrame([
    ("asistencias_digeset", "ASISTENCIAS", "tipo_asistencia", "Tipo de asistencia vial"),
    ("asistencias_digeset", "AÑO", "anio", "Año"),
    ("asistencias_digeset", "Enero…Diciembre (columnas)", "mes / mes_num / cantidad", "Mes en texto, número de mes y total de asistencias"),
    ("siniestros_zonas", "Zonas", "zona", "Zona o corredor"),
    ("siniestros_zonas", "Mes / Año", "mes / anio", "Mes y año del reporte"),
    ("siniestros_zonas", "Siniestros Viales", "siniestros_viales", "Total de siniestros viales"),
    ("siniestros_zonas", "Ambulancia de  Rescate", "ambulancia_rescate", "Servicios de ambulancia de rescate"),
    ("siniestros_zonas", "Heridos / Fallecidos", "heridos / fallecidos", "Personas heridas y fallecidas (solo 2026)"),
    ("seguridad_ciudadana", "ACTIVIDADES", "actividad", "Nombre del servicio de seguridad"),
    ("seguridad_ciudadana", "CANTIDAD", "cantidad", "Número de servicios"),
    ("seguridad_ciudadana", "(derivada)", "categoria", "Grupo del servicio: puestos fijos, patrullas, etc."),
    ("intervenciones_carreteras", "Día (M/D/Y)", "fecha", "Fecha de la intervención"),
    ("intervenciones_carreteras", "Servicio", "servicio", "Tipo de intervención"),
    ("intervenciones_carreteras", "Calle / Sector / Municipio / Provincia", "calle / sector / municipio / provincia", "Ubicación"),
    ("intervenciones_carreteras", "Longitud (M)", "longitud_m", "Longitud intervenida en metros"),
    ("intervenciones_carreteras", "Área Intervenida (M²)", "area_m2", "Área en metros cuadrados"),
    ("intervenciones_carreteras", "Volumen de H.A.C. M³", "volumen_hac_m3", "Volumen de hormigón asfáltico en metros cúbicos"),
    ("intervenciones_carreteras", "Cantidad de Camiones / Brigada / Supervisores", "camiones / brigada / supervisores", "Recursos usados"),
], columns=["archivo", "columna_original", "columna_nueva", "significado"])
print(diccionario.to_string(index=False))
''')

md('''
# 3. Carga de datos
**Qué muestra:** carga los cuatro archivos desde la carpeta `data/` y confirma el número de filas.
**Cómo leerla:** las columnas terminadas en `_original` guardan el nombre antes de la normalización. Sirven para auditar qué cambió.
''')
co('''
from pathlib import Path
import os
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

DATA = next(p for p in [Path("data"), Path("../data")] if (p / "asistencias_digeset.csv").exists())
IMG = DATA.parent / "img"
IMG.mkdir(exist_ok=True)
MESES = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"]
AZUL, NARANJA, GRIS, VERDE, ROJO, MORADO, ARENA, TEAL = "#1f4e79", "#e07a1f", "#8c8c8c", "#3a7d44", "#b23a3a", "#6b4c9a", "#d9c8a9", "#2a9d8f"
PALETA = [AZUL, NARANJA, VERDE, MORADO, TEAL, ROJO, ARENA, GRIS]

plt.rcParams.update({"figure.dpi": 110, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.alpha": 0.25, "grid.linestyle": "-", "axes.titleweight": "bold",
                     "axes.titlesize": 12, "axes.titlepad": 12, "font.size": 9, "axes.edgecolor": "#555"})

def fuente(texto):
    plt.figtext(0.01, -0.04, "Fuente: " + texto, fontsize=7, color="#666", ha="left")

def miles(x, _):
    return f"{x/1e3:,.0f} mil"

asis = pd.read_csv(DATA / "asistencias_digeset.csv")
zonas = pd.read_csv(DATA / "siniestros_zonas.csv")
seg = pd.read_csv(DATA / "seguridad_ciudadana.csv")
carr = pd.read_csv(DATA / "intervenciones_carreteras.csv", parse_dates=["fecha"])
carr["provincia"] = carr["provincia"].fillna("Sin provincia")

print("Carpeta de datos:", DATA.resolve())
for nombre, tabla in [("asistencias", asis), ("siniestros por zona", zonas), ("seguridad ciudadana", seg), ("carreteras intervenidas", carr)]:
    print(f"{nombre:<24} {len(tabla):>6} filas, {tabla.shape[1]} columnas")
''')

md('''
# 4. Revisión de calidad de datos
**Qué muestra:** por cada archivo: filas, vacíos, duplicados, años cubiertos y cuántos nombres se unificaron.
**Cómo leerla:** `✓` significa sin problemas que cambien las conclusiones. `✗` significa que hay un problema que hay que tener en cuenta. Ver la observación de cada fila.
''')
co('''
import itertools
vista_zona = zonas.assign(ym=zonas.anio.astype(int).astype(str) + "-" + zonas.mes).groupby(["ym", "zona"])["siniestros_viales"].sum().unstack("zona")
copias_sospechosas = set()
for a, b in itertools.combinations(vista_zona.index, 2):
    x, y = vista_zona.loc[a], vista_zona.loc[b]
    comunes = x.notna() & y.notna()
    if comunes.sum() >= 10 and (x[comunes] == y[comunes]).all():
        copias_sospechosas.update([a, b])
print("Meses con valores idénticos zona por zona (posible copia):", ", ".join(sorted(copias_sospechosas)) or "ninguno")
meses_zonas = zonas.pivot_table(index="anio", columns="mes", values="siniestros_viales", aggfunc="count").reindex(columns=MESES)
faltan_zonas = int(meses_zonas.reindex(index=range(int(zonas.anio.min()), int(zonas.anio.max()) + 1)).isna().sum().sum())
otros_seg = (seg["categoria"] == "Otros servicios").mean() * 100

tabla_calidad = pd.DataFrame([
    {"Archivo": "asistencias_digeset", "Filas": len(asis), "Vacíos": int(asis.isna().sum().sum()),
     "Duplicados": int(asis.duplicated().sum()), "Años": f"{asis.anio.min()}–{asis.anio.max()}",
     "Nombres antes → después": "—", "Estado": "✓",
     "Observación": "2026: sólo meses con dato; oct–dic sin dato se excluyen"},
    {"Archivo": "siniestros_zonas", "Filas": len(zonas), "Vacíos": int(zonas.isna().sum().sum()),
     "Duplicados": int(zonas.duplicated().sum()), "Años": f"{zonas.anio.min()}–{zonas.anio.max()}",
     "Nombres antes → después": f"{zonas.zona_original.nunique()} → {zonas.zona.nunique()}",
     "Estado": "✗" if faltan_zonas > 0 else "✓",
     "Observación": f"{faltan_zonas} combinaciones año-mes sin registros; {len(copias_sospechosas)} meses con totales idénticos (posible copia)"},
    {"Archivo": "seguridad_ciudadana", "Filas": len(seg), "Vacíos": int(seg.isna().sum().sum()),
     "Duplicados": int(seg.duplicated().sum()), "Años": f"{seg.anio.min()}–{seg.anio.max()}",
     "Nombres antes → después": f"{seg.actividad_original.nunique()} → {seg.actividad.nunique()}",
     "Estado": "✗" if otros_seg > 20 else "✓",
     "Observación": f"{otros_seg:.0f} % de filas en 'Otros servicios' (no clasificadas)"},
    {"Archivo": "intervenciones_carreteras", "Filas": len(carr), "Vacíos": int(carr.isna().sum().sum()),
     "Duplicados": int(carr.duplicated().sum()), "Años": f"{carr.fecha.min().date()} a {carr.fecha.max().date()}",
     "Nombres antes → después": f"{carr.provincia_original.nunique()} → {carr.provincia.nunique()}",
     "Estado": "✗" if carr.duplicated().sum() > 0 else "✓",
     "Observación": f"{int(carr.area_m2.isna().sum())} filas sin área; {int(carr.duplicated().sum())} duplicados exactos"},
])
display(tabla_calidad)
''')

md('''
# 5. Asistencias viales por año
**Qué muestra:** el total de asistencias de la DIGESETT por año, de 2018 a 2026.
**Cómo leerla:** la barra de 2026 es más clara y tiene rayado porque el año sigue en curso. Compara 2023 con 2024: ese salto es el más grande de la serie y conviene verificarlo antes de interpretarlo.
''')
co('''
por_anio = asis.groupby("anio")["cantidad"].sum()
meses_2026 = int(asis.loc[asis.anio == 2026, "mes_num"].max())
fig, ax = plt.subplots(figsize=(10, 4.2))
barras = ax.bar(por_anio.index.astype(str), por_anio.values, color=AZUL, width=0.65)
for b, (anio, v) in zip(barras, por_anio.items()):
    if anio == 2026:
        b.set_hatch("//"); b.set_alpha(0.55)
    ax.text(b.get_x() + b.get_width() / 2, v, f"{v/1e3:,.0f} mil", ha="center", va="bottom", fontsize=8)
ax.yaxis.set_major_formatter(FuncFormatter(miles))
ax.set_title("Asistencias viales por año (DIGESETT)")
ax.set_ylabel("Asistencias")
ax.set_xlabel(f"2026: datos hasta {MESES[meses_2026 - 1]} (barra rayada)")
fuente("asistencias_digeset.csv, archivo DIGESETT 2018-2026.")
plt.tight_layout()
print((por_anio.map("{:,.0f}".format)).to_string())
''')

md('''
# 6. Composición por tipo de asistencia (participación en el total)
**Qué muestra:** qué porcentaje del total corresponde a cada tipo de asistencia, por año.
**Cómo leerla:** cada barra suma 100 %. Un bloque que crece mucho de un año a otro cambia la composición del total, no solo su tamaño.
''')
co('''
por_tipo = asis.pivot_table(index="anio", columns="tipo_asistencia", values="cantidad", aggfunc="sum", fill_value=0)
participacion = por_tipo.div(por_tipo.sum(axis=1), axis=0) * 100
participacion = participacion[participacion.index >= 2018]
orden = participacion.mean().sort_values(ascending=False).index
fig, ax = plt.subplots(figsize=(10, 4.8))
base = np.zeros(len(participacion))
for color, tipo in zip(PALETA, orden):
    ax.bar(participacion.index.astype(str), participacion[tipo], bottom=base, color=color, label=tipo, width=0.7)
    base += participacion[tipo].values
ax.set_ylim(0, 100)
ax.set_ylabel("% del total anual")
ax.set_title("Composición de las asistencias por tipo")
ax.legend(bbox_to_anchor=(1.01, 1), loc="upper left", fontsize=7, frameon=False)
fuente("asistencias_digeset.csv. 2026 incluye sólo los meses con dato.")
plt.tight_layout()
print(participacion.round(1).to_string())
''')

md('''
# 7. Asistencias mensuales: 2025 contra 2026
**Qué muestra:** el total de asistencias de cada mes en 2025 y 2026.
**Cómo leerla:** sirve para ver la temporada. Los meses sin línea no tienen dato todavía.
''')
co('''
mensual = asis[asis.anio.isin([2025, 2026])].groupby(["anio", "mes_num"])["cantidad"].sum().unstack("anio")
fig, ax = plt.subplots(figsize=(10, 4))
for anio, color in zip([2025, 2026], [GRIS, AZUL]):
    serie = mensual[anio].dropna()
    ax.plot(serie.index, serie.values, marker="o", color=color, linewidth=2.2, label=str(anio))
ax.set_xticks(range(1, 13), [m[:3] for m in MESES])
ax.yaxis.set_major_formatter(FuncFormatter(miles))
ax.set_title("Asistencias mensuales: 2025 contra 2026")
ax.set_ylabel("Asistencias por mes")
ax.legend(frameon=False)
fuente("asistencias_digeset.csv.")
plt.tight_layout()
''')

md('''
# 8. Siniestros viales por zona
**Qué muestra:** las diez zonas con más siniestros viales, sumados todos los años y meses del archivo.
**Cómo leerla:** después de unificar nombres, `Américas`, `Atlántico` y `Circunvalación` aparecen una sola vez por tramo. `Sur este tramo I` se tomó como tramo 1 (supuesto, ver limitaciones).
''')
co('''
total_zonas = zonas.groupby("zona")["siniestros_viales"].sum().sort_values(ascending=False)
top = total_zonas.head(10)
fig, ax = plt.subplots(figsize=(9, 5))
ax.barh(top.index, top.values, color=NARANJA, height=0.65)
for y, v in enumerate(top.values):
    ax.text(v, y, f"  {v:,.0f}  ({v / total_zonas.sum() * 100:.1f} %)", va="center", fontsize=8)
ax.invert_yaxis()
ax.set_xlim(0, top.max() * 1.25)
ax.set_title("Diez zonas con más siniestros viales")
ax.set_xlabel("Siniestros viales registrados")
fuente("siniestros_zonas.csv, archivo de asistencia vial por zona.")
plt.tight_layout()
print(top.map("{:,.0f}".format).to_string())
''')

md('''
# 9. Mapa de calor: siniestros por año y mes
**Qué muestra:** cuántos siniestros se registraron en cada mes y año.
**Cómo leerla:** el gris significa **sin dato** (el mes no está en el archivo). Un número bajo con color claro no es lo mismo que un mes sin reporte. Esa diferencia es el punto principal de este gráfico.
''')
co('''
calor = zonas.pivot_table(index="anio", columns="mes", values="siniestros_viales", aggfunc="sum")
calor = calor.reindex(index=range(int(zonas.anio.min()), int(zonas.anio.max()) + 1), columns=MESES)
cmap = plt.cm.YlOrRd.copy()
cmap.set_bad("#e6e6e6")
fig, ax = plt.subplots(figsize=(12, 4.6))
im = ax.imshow(np.ma.masked_invalid(calor.values), cmap=cmap, aspect="auto")
for i in range(calor.shape[0]):
    for j in range(calor.shape[1]):
        v = calor.values[i, j]
        if f"{int(calor.index[i])}-{MESES[j]}" in copias_sospechosas:
            ax.text(j, i, "posible\\ncopia", ha="center", va="center", fontsize=6, color="white")
        elif np.isnan(v):
            ax.text(j, i, "sin dato", ha="center", va="center", fontsize=6, color="#777")
        else:
            color_txt = "white" if v > np.nanmax(calor.values) * 0.6 else "#222"
            ax.text(j, i, f"{v:,.0f}", ha="center", va="center", fontsize=7, color=color_txt)
ax.set_xticks(range(12), [m[:3] for m in MESES])
ax.set_yticks(range(calor.shape[0]), [str(a) for a in calor.index])
ax.grid(False)
ax.set_title("Siniestros viales por año y mes (gris = sin dato)")
cb = fig.colorbar(im, ax=ax, fraction=0.03)
cb.set_label("Siniestros")
fuente("siniestros_zonas.csv. Cifras sumadas de todas las zonas.")
plt.tight_layout()
''')

md('''
# 10. Estacionalidad: promedio mensual de siniestros (2021 a 2025)
**Qué muestra:** el promedio de siniestros por mes, usando sólo los años con datos.
**Cómo leerla:** el número sobre cada barra es cuántos años entraron en el promedio. Si es menor que 5, el promedio es menos estable.
''')
co('''
mensual_sin = zonas[zonas.anio.between(2021, 2025)].groupby(["anio", "mes"])["siniestros_viales"].sum().unstack("mes").reindex(columns=MESES)
for ym in copias_sospechosas:
    a, m = ym.split("-")
    if int(a) in mensual_sin.index and m in mensual_sin.columns:
        mensual_sin.loc[int(a), m] = np.nan
prom = mensual_sin.mean()
n_anios = mensual_sin.notna().sum()
fig, ax = plt.subplots(figsize=(10, 4.2))
barras = ax.bar([m[:3] for m in MESES], prom.values, color=TEAL, width=0.7)
for b, v, n in zip(barras, prom.values, n_anios.values):
    if np.isnan(v):
        ax.text(b.get_x() + b.get_width() / 2, 0, "sin dato", ha="center", va="bottom", fontsize=7, color="#777")
    else:
        ax.text(b.get_x() + b.get_width() / 2, v, f"{v:,.0f}\\n(n={n})", ha="center", va="bottom", fontsize=7)
ax.set_title("Promedio mensual de siniestros viales, 2021 a 2025")
ax.set_ylabel("Siniestros por mes (promedio)")
fuente("siniestros_zonas.csv. n = años con dato en ese mes.")
plt.tight_layout()
''')

md('''
# 11. Seguridad ciudadana: servicios por categoría y año
**Qué muestra:** los servicios de seguridad ciudadana agrupados por tipo: puestos fijos, patrullas, puntos mixtos, plazas, servicios institucionales y otros.
**Cómo leerla:** el año 2026 tiene menos meses con dato (ver el número en el eje). Un crecimiento en 2021 a 2023 puede reflejar más registro, no solo más servicios.
''')
co('''
pivot_seg = seg.pivot_table(index="anio", columns="categoria", values="cantidad", aggfunc="sum", fill_value=0)
pivot_seg = pivot_seg[pivot_seg.index >= 2018]
orden_seg = pivot_seg.sum().sort_values(ascending=False).index
meses_seg = seg.groupby("anio")["mes"].nunique()
fig, ax = plt.subplots(figsize=(10, 4.8))
base = np.zeros(len(pivot_seg))
for color, cat in zip(PALETA, orden_seg):
    ax.bar(pivot_seg.index.astype(str), pivot_seg[cat], bottom=base, color=color, label=cat, width=0.7)
    base += pivot_seg[cat].values
etiquetas = [f"{a}\\n({meses_seg[a]} m)" for a in pivot_seg.index]
ax.set_xticks(range(len(pivot_seg)), etiquetas)
ax.yaxis.set_major_formatter(FuncFormatter(miles))
ax.set_title("Servicios de seguridad ciudadana por categoría y año")
ax.set_ylabel("Servicios registrados")
ax.legend(bbox_to_anchor=(1.01, 1), loc="upper left", fontsize=7, frameon=False)
fuente("seguridad_ciudadana.csv. (m) = meses con dato en ese año.")
plt.tight_layout()
print(pivot_seg.loc[:, orden_seg].map("{:,.0f}".format).to_string())
''')

md('''
# 12. Carreteras intervenidas por mes
**Qué muestra:** cuántas intervenciones se registraron cada mes de octubre de 2025 a septiembre de 2026.
**Cómo leerla:** el nombre del archivo dice `Jul_Sep_2026`, pero las fechas cubren de octubre de 2025 a septiembre de 2026. Usamos las fechas, no el nombre.
''')
co('''
mensual_carr = carr.groupby(carr["fecha"].dt.to_period("M")).size()
etiquetas = [f"{MESES[p.month - 1][:3]} {p.year}" for p in mensual_carr.index]
fig, ax = plt.subplots(figsize=(10, 4))
barras = ax.bar(etiquetas, mensual_carr.values, color=AZUL, width=0.7)
for b, v in zip(barras, mensual_carr.values):
    ax.text(b.get_x() + b.get_width() / 2, v, f"{v:,}", ha="center", va="bottom", fontsize=7)
ax.set_title("Intervenciones en carreteras por mes")
ax.set_ylabel("Intervenciones")
ax.tick_params(axis="x", rotation=45)
fuente("intervenciones_carreteras.csv, columna fecha (formato D/M/A corregido).")
plt.tight_layout()
''')

md('''
# 13. Carreteras: tipo de servicio y provincia
**Qué muestra:** cuántas intervenciones hubo por servicio, y las diez provincias con más intervenciones.
**Cómo leerla:** el servicio `Recapeo` tiene muy pocos casos; casi todo es bacheo técnico o carpeta asfáltica.
''')
co('''
fig, axes = plt.subplots(1, 2, figsize=(14, 4.8), gridspec_kw={"width_ratios": [1, 1.6]})
servicios = carr["servicio"].value_counts()
axes[0].bar(servicios.index, servicios.values, color=PALETA[:len(servicios)])
for i, v in enumerate(servicios.values):
    axes[0].text(i, v, f"{v:,}", ha="center", va="bottom", fontsize=8)
axes[0].set_title("Por tipo de servicio")
axes[0].tick_params(axis="x", rotation=12)
prov = carr[carr["provincia"] != "Sin provincia"]["provincia"].value_counts().head(10)
axes[1].barh(prov.index, prov.values, color=AZUL, height=0.65)
for y, v in enumerate(prov.values):
    axes[1].text(v, y, f"  {v:,}", va="center", fontsize=8)
axes[1].invert_yaxis()
axes[1].set_xlim(0, prov.max() * 1.15)
axes[1].set_title("Diez provincias con más intervenciones")
fuente("intervenciones_carreteras.csv. Se excluyen 6 filas sin provincia.")
plt.tight_layout()
print(servicios.to_string())
''')

md('''
# 14. Mapa ilustrativo: intervenciones por provincia
**Qué muestra:** una silueta simplificada de la República Dominicana con una burbuja por provincia. El tamaño de la burbuja es el número de intervenciones.
**Cómo leerla:** la ubicación de cada burbuja es **aproximada** (el centro de la provincia). La silueta es un dibujo simplificado, no un mapa oficial. Para un mapa oficial hace falta un archivo de límites provinciales del ONE o del IGN.
''')
co('''
COORD = {
    "Azua": (-70.73, 18.45), "Bahoruco": (-71.40, 18.40), "Barahona": (-71.10, 18.20), "Dajabón": (-71.70, 19.55),
    "Distrito Nacional": (-69.93, 18.48), "Duarte": (-70.15, 19.20), "El Seibo": (-69.05, 18.75),
    "Espaillat": (-70.35, 19.50), "Hato Mayor": (-69.25, 18.75), "Hermanas Mirabal": (-70.35, 19.30),
    "Independencia": (-71.60, 18.35), "La Altagracia": (-68.60, 18.60), "La Romana": (-68.97, 18.43),
    "La Vega": (-70.50, 19.20), "María Trinidad Sánchez": (-69.80, 19.40), "Monseñor Nouel": (-70.20, 18.90),
    "Monte Plata": (-69.80, 18.80), "Montecristi": (-71.65, 19.85), "Peravia": (-70.40, 18.30),
    "Puerto Plata": (-70.70, 19.80), "Samaná": (-69.35, 19.20), "San Cristóbal": (-70.10, 18.42),
    "San José de Ocoa": (-70.50, 18.55), "San Juan": (-71.20, 18.80), "San Pedro de Macorís": (-69.30, 18.45),
    "Santiago": (-70.70, 19.45), "Santiago Rodríguez": (-71.35, 19.45), "Santo Domingo": (-69.90, 18.60),
    "Sánchez Ramírez": (-70.05, 19.05), "Valverde": (-71.08, 19.58),
}
CONTORNO = [(-71.70, 19.70), (-71.65, 19.90), (-70.95, 19.95), (-70.70, 19.80), (-70.20, 19.70), (-69.80, 19.40),
            (-69.25, 19.28), (-69.30, 19.05), (-69.10, 18.90), (-68.75, 18.65), (-68.35, 18.58), (-68.70, 18.38),
            (-69.10, 18.30), (-69.50, 18.40), (-69.85, 18.42), (-70.20, 18.25), (-70.75, 18.30), (-71.10, 18.18),
            (-71.50, 17.95), (-71.70, 17.90), (-71.75, 18.60), (-71.70, 19.00), (-71.70, 19.55)]

prov_total = carr[carr["provincia"] != "Sin provincia"]["provincia"].value_counts()
faltantes = [p for p in prov_total.index if p not in COORD]
fig, ax = plt.subplots(figsize=(8, 5.2))
xs, ys = zip(*CONTORNO)
ax.fill(xs, ys, color="#f1efe8", edgecolor="#8a8a8a", linewidth=1)
ax.scatter([COORD[p][0] for p in prov_total.index if p in COORD],
           [COORD[p][1] for p in prov_total.index if p in COORD],
           s=[v / prov_total.max() * 1500 for p, v in prov_total.items() if p in COORD],
           color=NARANJA, alpha=0.55, edgecolor="#7a3e0a", linewidth=0.8, zorder=3)
for p, v in prov_total.head(8).items():
    if p in COORD:
        x, y = COORD[p]
        ax.annotate(f"{p}: {v:,}", (x, y), xytext=(8, 8), textcoords="offset points", fontsize=8, zorder=4)
ax.set_xlim(-72.1, -68.2)
ax.set_ylim(17.7, 20.1)
ax.set_aspect(1 / np.cos(np.radians(18.9)))
ax.axis("off")
ax.set_title("Intervenciones en carreteras por provincia (ilustración aproximada)")
fuente("intervenciones_carreteras.csv. Ubicación aproximada, no son límites oficiales.")
plt.tight_layout()
print("Provincias sin coordenada en el mapa:", faltantes or "ninguna")
''')

md('''
# 15. Distribución de área y volumen por intervención
**Qué muestra:** cómo se reparten el área (m²) y el volumen de H.A.C. (m³) por intervención, con escala logarítmica.
**Cómo leerla:** en una escala normal casi todas las barras quedarían pegadas a la izquierda. La escala logarítmica muestra el rango completo: cada marca es diez veces más que la anterior.
''')
co('''
area = carr["area_m2"].dropna()
area = area[area > 0]
volumen = carr["volumen_hac_m3"].dropna()
volumen = volumen[volumen > 0]
fig, axes = plt.subplots(1, 2, figsize=(12, 4.2))
for ax, datos, color, titulo, unidad in [(axes[0], area, AZUL, "Área intervenida", "m²"), (axes[1], volumen, MORADO, "Volumen de H.A.C.", "m³")]:
    bins = np.logspace(np.log10(datos.min()), np.log10(datos.max()), 32)
    ax.hist(datos, bins=bins, color=color, edgecolor="white")
    ax.set_xscale("log")
    ax.set_title(f"{titulo} ({unidad})")
    ax.set_ylabel("Intervenciones")
    mediana = datos.median()
    ax.axvline(mediana, color=NARANJA, linestyle="--", linewidth=1.5)
    ax.text(mediana, ax.get_ylim()[1] * 0.92, f" mediana {mediana:,.0f}", color=NARANJA, fontsize=8)
fuente("intervenciones_carreteras.csv. Se excluyen filas sin área o con valor cero.")
plt.tight_layout()
''')

md('''
# 16. Tabla resumen por provincia
**Qué muestra:** para las diez provincias principales, cuántas intervenciones hubo, el área total y el volumen de H.A.C.
**Cómo leerla:** la columna `% del total` compara cada provincia contra todas las intervenciones con provincia conocida.
''')
co('''
resumen = (carr[carr["provincia"] != "Sin provincia"].groupby("provincia")
           .agg(Intervenciones=("servicio", "count"), area_m2=("area_m2", "sum"), volumen_m3=("volumen_hac_m3", "sum"))
           .sort_values("Intervenciones", ascending=False).head(10))
resumen["% del total"] = (resumen["Intervenciones"] / carr[carr["provincia"] != "Sin provincia"].shape[0] * 100).round(1)
resumen = resumen.rename(columns={"area_m2": "Área total (m²)", "volumen_m3": "Volumen H.A.C. (m³)"})
resumen["Área total (m²)"] = resumen["Área total (m²)"].round(0)
resumen["Volumen H.A.C. (m³)"] = resumen["Volumen H.A.C. (m³)"].round(0)
display(resumen)
''')

md('''
# 17. Comparación con cifras oficiales publicadas
**Qué muestra:** una comparación entre un dato de nuestro archivo y una cifra publicada por la institución.
**Cómo leerla:** las dos cifras no siempre miden lo mismo. Si la diferencia es grande, primero hay que confirmar la definición antes de decir que un dato está mal.
''')
co('''
archivo_2024 = int(por_anio.loc[2024])
memoria_2024 = 806090
dif = (archivo_2024 - memoria_2024) / memoria_2024 * 100
comparacion = pd.DataFrame([
    {"Concepto": "Asistencias viales 2024", "Este archivo": archivo_2024, "Cifra publicada": memoria_2024,
     "Diferencia %": round(dif, 1), "Nota": "La memoria 2024 publica esta cifra; confirmar el periodo exacto."},
])
display(comparacion)
''')

md('''
# 18. Conclusiones
**Qué muestra:** conclusiones calculadas con los datos. Si cambian los archivos, cambian las frases.
**Cómo leerla:** cada punto describe los archivos. No prueba causas ni dice qué zona es más peligrosa en términos de riesgo por vehículo.
''')
co('''
crec_24 = por_anio.loc[2024] / por_anio.loc[2023]
col_orient = [c for c in participacion.columns if c.startswith("Orientaci")][0]
otras_24 = participacion.loc[2024, col_orient]
otras_23 = participacion.loc[2023, col_orient]
print(f"1. Asistencias: el total anual pasó de {por_anio.loc[2018]:,.0f} en 2018 a {por_anio.loc[2025]:,.0f} en 2025. El salto de 2023 a 2024 fue de {crec_24:.1f} veces; conviene confirmar si cambió la forma de registrar antes de interpretarlo.")
print(f"2. Composición: la orientación ciudadana pasó de {otras_23:.0f} % del total en 2023 a {otras_24:.0f} % en 2024. Ese cambio de composición acompaña al salto total de ese año.")
top_zona = total_zonas.index[0]
print(f"3. Siniestros: la zona con más registros es «{top_zona}» ({total_zonas.iloc[0]:,.0f}, {total_zonas.iloc[0] / total_zonas.sum() * 100:.1f} % del total). Los tramos de una misma vía se cuentan por separado.")
med_celdas = np.nanmedian(calor.values)
atipicos = [f"{MESES[m][:3]} {a}: {calor.loc[a, MESES[m]]:,.0f}" for a in calor.index for m in range(12)
            if not np.isnan(calor.loc[a, MESES[m]]) and (calor.loc[a, MESES[m]] > 2.5 * med_celdas or calor.loc[a, MESES[m]] < 0.25 * med_celdas)]
print(f"4. Cobertura y valores atípicos: {faltan_zonas} combinaciones de año y mes no tienen registros. Valores muy distintos de la mediana ({med_celdas:,.0f}): " + "; ".join(atipicos) + ". Revisar estos meses antes de comparar años. Abril, mayo y junio de 2022 tienen totales idénticos y se excluyeron del promedio de estacionalidad.")
clasif = pivot_seg.loc[2025].drop("Otros servicios")
print(f"5. Seguridad: en 2025, {pivot_seg.loc[2025, 'Otros servicios']:,.0f} de {pivot_seg.loc[2025].sum():,.0f} servicios quedaron sin clasificar. Entre los clasificados, la categoría mayor fue «{clasif.idxmax()}» ({clasif.max():,.0f}). Los puestos fijos no aparecen con datos desde 2021: revisar si cambió el registro.")
bache = (carr["servicio"] == "Bacheo técnico").mean() * 100
top_prov = prov_total.index[0]
print(f"6. Carreteras: hubo {len(carr):,} intervenciones entre {carr.fecha.min():%b %Y} y {carr.fecha.max():%b %Y}; {bache:.0f} % fueron bacheo técnico. La provincia con más intervenciones es {top_prov} ({prov_total.iloc[0]:,}).")
print(f"7. Calidad: el archivo de carreteras tiene {int(carr.area_m2.isna().sum())} filas sin área y {int(carr.duplicated().sum())} duplicados exactos. El encabezado dice M/D/Y, pero las fechas están en D/M/Y.")
''')

md('''
# 19. Limitaciones y próximos pasos
**Limitaciones:**
- Los cuatro archivos no tienen la misma definición de cada columna, por eso no se suman entre sí.
- Los nombres de zonas son corredores o tramos, no coordenadas. Por eso no se pueden ubicar exactamente en el mapa.
- `Sur este tramo I` se leyó como tramo 1; `Patrulla seg. cuidadana` y `Seguridad ciudadana` quedaron como zonas separadas.
- La silueta y las ubicaciones del mapa son aproximadas.
- No se puede saber si el crecimiento de asistencias es real o de registro.

**Próximos pasos posibles:**
- Pedir a la DIGESETT o al ONE la definición de cada columna y el periodo exacto de cada archivo.
- Usar un archivo oficial de límites provinciales (GeoJSON) para un mapa real.
- Cruzar siniestros con intervenciones de carreteras solo si existe una clave común, como provincia o fecha.
''')

md('''
# 20. Glosario
- **Asistencia vial:** servicio que la DIGESETT presta en la vía, como orientación, mecánica o eventos críticos.
- **Siniestro vial:** accidente de tránsito registrado.
- **H.A.C.:** hormigón asfáltico en caliente, material que se usa en la carpeta asfáltica.
- **Bacheo técnico:** reparación de baches en la vía.
- **Recapeo:** colocación de una nueva capa de asfalto sobre una vía existente.
- **URO:** unidad de respuesta operativa en plazas comerciales.
- **Mixto:** servicio que combina puestos y patrullas.
''')
