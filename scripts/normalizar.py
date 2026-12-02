"""Normaliza los CSV limpios: quita acentos repetidos, corrige errores de escritura
y agrupa servicios de seguridad en categorías. Lee ../reales (CSV limpios v1) y escribe ../data."""
import re, unicodedata, sys, pathlib
import pandas as pd

ORIGEN = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path('.')
DESTINO = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else pathlib.Path('../data')
DESTINO.mkdir(parents=True, exist_ok=True)

def sin_acentos(s):
    return ''.join(c for c in unicodedata.normalize('NFKD', s) if not unicodedata.combining(c))

def quitar_repeticion(s):
    # "americas tramo 1 americas tramo 1" -> "americas tramo 1"
    m = re.fullmatch(r'(.+?)\s+\1', s)
    return m.group(1) if m else s

REEMPLAZOS_ZONA = [
    (r'cidadana', 'ciudadana'), (r'vistor', 'víctor'), (r'sur este tramo i$', 'sur este tramo 1'),
    (r'tramo -2', 'tramo 2'), (r'noroeste-1', 'noroeste tramo 1'), (r'noroeste-2', 'noroeste tramo 2'),
    (r'^americas', 'américas'), (r'^atlantico', 'atlántico'), (r'^samana$', 'samaná'), (r'^cotui$', 'cotuí'),
    (r'^luperon$', 'luperón'), (r'san jose de ocoa', 'san josé de ocoa'),
    (r'circ\. (santo domingo de|santo domingo|santo d|sto\.? ?dgo\.?)', 'circunvalación santo domingo'), (r'circ\. bani', 'circunvalación baní'),
    (r'circ\. baní', 'circunvalación baní'), (r'circ\. azua', 'circunvalación azua'), (r'circ\. norte', 'circunvalación norte'),
    (r'corredor metropolitano de$', 'corredor metropolitano'), (r'corredor metropolitano (de )?santiago$', 'corredor metropolitano santiago'),
    (r'corredor metropolitano desa$', 'corredor metropolitano'), (r'corredor metropolitano$', 'corredor metropolitano santiago'),
    (r'\s+', ' '),
]

def norm_zona(s):
    s = quitar_repeticion(str(s).strip().lower())
    for patron, nuevo in REEMPLAZOS_ZONA:
        s = re.sub(patron, nuevo, s)
    return s.strip().capitalize()

ALIAS_PROV = {'santiago de los caballeros': 'santiago', 'san pedro de macoris': 'san pedro de macorís',
              'san jose de ocoa': 'san josé de ocoa'}

def norm_prov(s):
    if pd.isna(s):
        return None
    k = sin_acentos(str(s).strip().lower())
    k = ALIAS_PROV.get(k, k)
    nombre = s.strip().lower()
    nombre = ALIAS_PROV.get(sin_acentos(nombre), nombre)
    return nombre.title().replace(' De ', ' de ').replace(' Y ', ' y ')

CATEGORIAS_SEG = [
    ('Puestos fijos', r'puestos fijos'),
    ('Puntos mixtos y destacamentos', r'puntos mixtos|destacamento'),
    ('Patrullas', r'patrulla'),
    ('Plazas y supermercados (URO)', r'plaza|uro|mall|super|mega|sirena|farolito'),
    ('Servicios institucionales', r'dispensario|proyecto habitacional|prado|solares|haina|retenes|dgm|oficiales|regimen|mide|cocom|policia|bancos|despacho|dgm'),
]

def categoria_seg(s):
    t = sin_acentos(str(s).lower())
    for nombre, patron in CATEGORIAS_SEG:
        if re.search(patron, t):
            return nombre
    return 'Otros servicios'

def cargar(nombre):
    return pd.read_csv(ORIGEN / nombre)

# Zonas
z = cargar('siniestros_zonas.csv')
z['zona_original'] = z['zona']
z['zona'] = z['zona'].map(norm_zona)
z.to_csv(DESTINO / 'siniestros_zonas.csv', index=False)

# Provincias
c = cargar('intervenciones_carreteras.csv')
c['provincia_original'] = c['provincia']
c['provincia'] = c['provincia'].map(norm_prov).fillna('Sin provincia')
c.to_csv(DESTINO / 'intervenciones_carreteras.csv', index=False)

# Seguridad ciudadana
s = cargar('seguridad_ciudadana.csv')
s['actividad_original'] = s['actividad']
s['actividad'] = s['actividad'].map(lambda x: re.sub(r'\s+', ' ', str(x)).strip())
s['categoria'] = s['actividad'].map(categoria_seg)
s.to_csv(DESTINO / 'seguridad_ciudadana.csv', index=False)

# Asistencias: sin cambios de contenido
cargar('asistencias_digeset.csv').to_csv(DESTINO / 'asistencias_digeset.csv', index=False)

print('zonas originales:', z.zona_original.nunique(), '-> normalizadas:', z.zona.nunique())
print('provincias originales:', c.provincia_original.nunique(), '-> normalizadas:', c.provincia.nunique())
print('actividades originales:', s.actividad_original.str.lower().nunique(), '-> normalizadas:', s.actividad.str.lower().map(sin_acentos).nunique())
print(s.categoria.value_counts().to_string())
