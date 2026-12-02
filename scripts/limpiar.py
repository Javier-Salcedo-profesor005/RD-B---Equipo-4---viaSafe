import re, unicodedata
import pandas as pd

ORIG = '/mnt/user-data/uploads/'
MESES = ['Enero','Febrero','Marzo','Abril','Mayo','Junio','Julio','Agosto','Septiembre','Octubre','Noviembre','Diciembre']

def limpiar_texto(s):
    if pd.isna(s): return None
    s = re.sub(r'\s+', ' ', str(s)).strip()
    return s if s and s.upper() not in ('N/A', 'NA', '-') else None

def a_numero(s):
    s = limpiar_texto(s)
    if s is None: return None
    try: return float(s.replace(',', ''))
    except ValueError: return None

def texto_a_filas(archivo):
    d = pd.read_excel(ORIG + archivo, header=None, dtype=str)
    return [str(v).split(';') for v in d[0].dropna()]

# 1) Asistencias DIGESETT 2018-2026 (formato ancho -> largo)
asis = pd.read_excel(ORIG + '2949fbf5-Asistencias-Viales-de-Transito-DIGESETT-2018-2026-4.xlsx')
asis.columns = [c.strip() for c in asis.columns]
largo = asis.melt(id_vars=['ASISTENCIAS', 'AÑO'], value_vars=[m.upper() for m in MESES], var_name='mes', value_name='cantidad')
largo['tipo_asistencia'] = largo['ASISTENCIAS'].str.strip().str.capitalize()
largo['mes'] = largo['mes'].str.capitalize()
largo['anio'] = largo['AÑO'].astype(int)
largo['mes_num'] = largo['mes'].map({m: i + 1 for i, m in enumerate(MESES)})
largo['cantidad'] = largo['cantidad'].astype(float)
# En 2026, octubre a diciembre aún no tienen dato: se marcan como vacíos, no como cero
pendientes = (largo.anio == 2026) & (largo.mes_num >= 10) & (largo.cantidad == 0)
largo.loc[pendientes, 'cantidad'] = None
asistencias = largo[['anio', 'mes', 'mes_num', 'tipo_asistencia', 'cantidad']].dropna(subset=['cantidad'])
asistencias.to_csv('asistencias_digeset.csv', index=False)

# 2) Siniestros y asistencias por zona (archivo de texto con ';')
e = texto_a_filas('35798f25-asistencia_vial_octubre_2026_58fa95195d_2.xlsx')
cab = [c.strip() for c in e[0]]
filas = [r for r in e[1:] if len(r) == len(cab)]
zonas = pd.DataFrame(filas, columns=cab)
zonas['Zonas'] = (zonas['Zonas'].map(limpiar_texto).str.lower()
    .str.replace(r'\s*tramo\s*', ' tramo ', regex=True)
    .str.replace('tramo -1', 'tramo 1', regex=False).str.replace(r'\s+', ' ', regex=True).str.strip())
zonas['Mes'] = zonas['Mes'].map(limpiar_texto).str.capitalize()
zonas['Año'] = zonas['Año'].map(a_numero)
numericas = [c for c in cab if c not in ('Zonas', 'Mes', 'Año')]
for c in numericas:
    zonas[c] = zonas[c].map(a_numero)
zonas = zonas.rename(columns={'Zonas': 'zona', 'Mes': 'mes', 'Año': 'anio', 'Siniestros Viales': 'siniestros_viales',
    'Seguridad': 'seguridad', 'Neumaticos': 'neumaticos', 'Combustible': 'combustible', 'Mecanica': 'mecanica',
    'Gruas': 'gruas', 'Ambulancia': 'ambulancia', 'Talleres': 'talleres', 'Ambulancia de  Rescate': 'ambulancia_rescate',
    'Choque': 'choque', 'Deslizamiento': 'deslizamiento', 'Eléctrica': 'electrica', 'Calentamiento': 'calentamiento',
    'Volcaduras': 'volcaduras', 'Atropellamientos': 'atropellamientos', 'Heridos': 'heridos', 'Fallecidos': 'fallecidos'})
zonas.to_csv('siniestros_zonas.csv', index=False)

# 3) Seguridad ciudadana (servicios por mes)
seg = pd.read_excel(ORIG + '7224bcab-E212A27D-6AB3-4F96-922D-435868771B44-export.xlsx')
seg.columns = [c.strip() for c in seg.columns]
seg['ACTIVIDADES'] = seg['ACTIVIDADES'].map(limpiar_texto)
seg['MES'] = seg['MES'].map(limpiar_texto).str.capitalize()
seg['AÑO'] = pd.to_numeric(seg['AÑO'], errors='coerce')
seg_limpio = seg[seg['AÑO'].between(2000, 2026)].copy()
seg_limpio = seg_limpio.rename(columns={'ACTIVIDADES': 'actividad', 'CANTIDAD': 'cantidad', 'MES': 'mes', 'AÑO': 'anio'})
seg_limpio['anio'] = seg_limpio['anio'].astype(int)
seg_limpio.to_csv('seguridad_ciudadana.csv', index=False)

# 4) Carreteras intervenidas
e4 = texto_a_filas('d4064e27-Carreteras_intervenidas_Jul_Sep_2026_9156bfb655_2.xlsx')
cab4 = [c.strip() for c in e4[0]]
c4 = pd.DataFrame([r for r in e4[1:] if len(r) == 13], columns=cab4)
# Las fechas vienen como D/M/Y en la mayoría de filas (el encabezado dice M/D/Y)
c4['fecha'] = pd.to_datetime(c4['Día (M/D/Y)'].str.strip(), dayfirst=True, errors='coerce')
c4['servicio'] = c4['Servicio'].map(limpiar_texto).str.capitalize()
c4['servicio'] = c4['servicio'].replace({'Bacheo técnico': 'Bacheo técnico'})
for origen, destino in {'Longitud (M)': 'longitud_m', 'Área Intervenida (M²)': 'area_m2',
                        'Cantidad de Camiones': 'camiones', 'Volumen de H.A.C. M³': 'volumen_hac_m3',
                        'Brigada': 'brigada', 'Supervisores': 'supervisores'}.items():
    c4[destino] = c4[origen].map(a_numero)
c4['calle'] = c4['Calle'].map(limpiar_texto)
c4['sector'] = c4['Sector'].map(limpiar_texto)
c4['municipio'] = c4['Municipio'].map(limpiar_texto)
c4['provincia'] = c4['Provincia'].map(limpiar_texto)
c4['suministro'] = c4['Suministro de H.A.C'].map(limpiar_texto)
carreteras = c4[['fecha', 'servicio', 'calle', 'sector', 'municipio', 'provincia', 'longitud_m', 'area_m2',
                 'camiones', 'volumen_hac_m3', 'brigada', 'supervisores', 'suministro']]
carreteras.to_csv('intervenciones_carreteras.csv', index=False)

print('asistencias', len(asistencias), '| zonas', len(zonas), '| seguridad', len(seg_limpio),
      '| carreteras', len(carreteras), 'fecha min/max', carreteras.fecha.min(), carreteras.fecha.max(),
      'sin fecha', carreteras.fecha.isna().sum())
