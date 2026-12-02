"""Genera el cuaderno y el script a partir de las celdas, ejecuta todo y guarda las gráficas en img/."""
import base64, contextlib, io, json, pathlib, sys, traceback
import pandas as pd

RAIZ = pathlib.Path(sys.argv[1])          # carpeta del repositorio
sys.path.insert(0, str(RAIZ / 'scripts'))
import celdas_v2 as ce                    # celdas del análisis (ver scripts/celdas_v2.py)

CONTEXTO = [
    ('Accidentes de tránsito 2021 a 2025 (promedio)', '81,075 accidentes; unos 44 por día', '2021-2025', 'Digesett, citado por elDinero', 'https://eldinero.com.do/?p=369632', 'Cifra de prensa con datos de la Digesett; verificar en la fuente oficial.'),
    ('Accidentes, lesionados y fallecidos 2023', '14,337 accidentes; 16,814 lesionados; 1,862 fallecidos', '2023', 'Memoria institucional DIGESETT 2023', 'https://digesett.panel-dev-pys.ogtic.gob.do/wp-content/uploads/2025/08/MEMORIA-2023.pdf', 'Dato oficial de la memoria.'),
    ('Fallecidos 2024 según Digesett', '2,150; de ellos 1,513 en motocicletas (70.3 %)', '2024', 'Digesett, citado por elDinero', 'https://eldinero.com.do/331148/motocicletas-encabezan-la-siniestralidad-vial-en-rd/', 'Otra fuente da 2,971 para el mismo año; definiciones distintas.'),
    ('Fallecidos 2024 según otra fuente', '2,971; tasa de 27.0 por 100,000 habitantes', '2024', 'Acento (cifras de instituciones públicas)', 'https://acento.com.do/economia/accidentes-de-transito-en-rd-una-crisis-de-seguridad-vial-con-alto-costo-humano-y-economico-9594292.html', 'No coincide con la cifra de la Digesett.'),
    ('Víctimas al 31 de diciembre de 2025', '1,993; reducción de 33 %', '2025', 'Acento (ONE, Salud Pública, Policía, 911)', 'https://acento.com.do/economia/accidentes-de-transito-en-rd-una-crisis-de-seguridad-vial-con-alto-costo-humano-y-economico-9594292.html', 'El año de comparación no aparece completo en la fuente.'),
    ('Divergencia entre fuentes de fallecidos', 'Opsevi 3,024 frente a Digesett 2,075', '2019', 'elCaribe (Opsevi)', 'https://www.elcaribe.com.do/panorama/pais/opsevi-laboratorio-cientifico-de-los-accidentes-viales-2/', 'Muestra que cada institución cuenta distinto.'),
    ('Asistencias viales publicadas', '806,090 asistencias viales', 'No indicado en el extracto', 'Memoria institucional (MINPRE)', 'https://memorias.minpre.gob.do/api/documents/4176/download/', 'El archivo entregado suma 927,495 para 2024. Confirmar el año.'),
    ('Motociclistas multados por no usar casco', '573,078', '2024', 'Diario Libre', 'https://diariolibre.com/actualidad/nacional/2026/01/13/muertes-y-heridos-por-accidentes-de-transito-se-redujeron-en-2025/3402456', 'Dato de sanciones, no de siniestros.'),
    ('Infografía de seguridad vial 2025', 'Publicación de la ONE', '2025', 'ONE', 'https://www.one.gob.do/publicaciones/2025/infografia-seguridad-vial-republica-dominicana-actualizacion-2025/', 'Útil para contrastar las cifras de este cuaderno.'),
]
pd.DataFrame(CONTEXTO, columns=['dato', 'valor', 'año', 'fuente', 'url', 'nota']).to_csv(RAIZ / 'data' / 'contexto_fuentes.csv', index=False)

def salida_texto(t):
    return {'output_type': 'stream', 'name': 'stdout', 'text': t.splitlines(True)}

ns = {}
cuaderno, script = [], []
img = RAIZ / 'img'
img.mkdir(exist_ok=True)
for n, (tipo, texto) in enumerate(ce.C):
    if tipo == 'md':
        cuaderno.append({'cell_type': 'markdown', 'metadata': {}, 'source': texto.splitlines(True)})
        continue
    if n == 2:  # respaldo de display fuera de Jupyter
        texto = 'try:\n    display\nexcept NameError:\n    display = print\n' + texto
    buf = io.StringIO()
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    try:
        with contextlib.redirect_stdout(buf):
            exec(compile(texto, f'celda{n}', 'exec'), ns)
    except Exception:
        print('ERROR en celda', n)
        print(texto[:300])
        traceback.print_exc()
        sys.exit(1)
    outs = []
    if buf.getvalue():
        outs.append(salida_texto(buf.getvalue()))
    for k, num in enumerate(plt.get_fignums()):
        f = plt.figure(num)
        ruta = img / f'fig_{n:02d}_{k}.png'
        f.savefig(ruta, dpi=120, facecolor='white', bbox_inches='tight')
        png = io.BytesIO()
        f.savefig(png, format='png', dpi=110, facecolor='white', bbox_inches='tight')
        outs.append({'output_type': 'display_data', 'metadata': {},
                     'data': {'image/png': base64.b64encode(png.getvalue()).decode(), 'text/plain': ['<Figure>']}})
    plt.close('all')
    cuaderno.append({'cell_type': 'code', 'execution_count': None, 'metadata': {},
                     'source': texto.splitlines(True), 'outputs': outs})
    script.append(texto)

nb = {'cells': cuaderno, 'metadata': {'kernelspec': {'display_name': 'Python 3', 'language': 'python', 'name': 'python3'},
      'language_info': {'name': 'python'}}, 'nbformat': 4, 'nbformat_minor': 5}
(RAIZ / 'notebooks' / 'VIALIS_datos_reales.ipynb').write_text(json.dumps(nb, ensure_ascii=False, indent=1), encoding='utf-8')
encabezado = '"""Análisis de datos reales de seguridad vial. Ejecutar desde la raíz del repositorio: python scripts/analisis.py"""\n'
(RAIZ / 'scripts' / 'analisis.py').write_text(encabezado + '\n\n'.join(script) + '\n', encoding='utf-8')
print('OK celdas de código:', len(script), '| gráficas:', len(list(img.glob('fig_*.png'))))
