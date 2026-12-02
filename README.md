# VIALIS · Datos reales de seguridad vial (República Dominicana)

Análisis de cuatro archivos reales de la DIGESETT y servicios relacionados, con contexto de cifras oficiales publicadas, un mapa ilustrativo y conclusiones calculadas con los datos.

## Contenido

| Carpeta | Qué tiene |
|---|---|
| `notebooks/VIALIS_datos_reales.ipynb` | Cuaderno principal: 20 secciones con tablas, gráficas, explicaciones y conclusiones |
| `data/` | Los CSV limpios y normalizados, más `contexto_fuentes.csv` con cifras oficiales y sus enlaces |
| `scripts/` | `limpiar.py` (de los Excel originales a CSV), `normalizar.py` (unifica nombres), `celdas_v2.py` y `build_notebook.py` (generan el cuaderno), `analisis.py` (mismo análisis como script) |
| `img/` | Gráficas exportadas en PNG, incluido el mapa ilustrativo |

## Cómo ejecutarlo

1. Instala Python 3.10 o superior y las dependencias: `pip install -r requirements.txt`
2. Abre la carpeta del repositorio en VS Code.
3. Abre `notebooks/VIALIS_datos_reales.ipynb`, elige el kernel de Python y presiona **Run All**.
4. Para ejecutar el script: `python scripts/analisis.py` desde la raíz (guarda las gráficas en `img/`).

## Fuentes de los datos

- **asistencias_digeset.csv:** archivo DIGESETT de asistencias viales 2018 a 2026, convertido de formato ancho a largo.
- **siniestros_zonas.csv:** asistencia vial por zona, con siniestros, servicios y, solo en 2026, heridos y fallecidos.
- **seguridad_ciudadana.csv:** servicios de seguridad ciudadana por mes, 2018 a 2026.
- **intervenciones_carreteras.csv:** intervenciones en carreteras, con fechas de octubre de 2025 a septiembre de 2026. El nombre del archivo original dice "Jul_Sep_2026"; se usaron las fechas, no el nombre.
- **contexto_fuentes.csv:** cifras publicadas por la DIGESETT, la ONE, el Opsevi y medios que citan datos oficiales. Cada una trae su enlace. Donde las fuentes no coinciden, se deja la diferencia escrita.

## Qué se corrigió frente a la versión anterior

- Nombres de zonas: 68 nombres se unificaron en 44 (acentos, mayúsculas, duplicados como "americas tramo 1 americas tramo 1" y errores como "cidadana").
- Provincias: 33 nombres se unificaron en 31 (por ejemplo "Santiago de los Caballeros" pasa a "Santiago").
- Servicios de seguridad: se agruparon en categorías (puestos fijos, patrullas, puntos mixtos, plazas, servicios institucionales y otros).
- Gráficas: formato de miles, valores sobre las barras, meses sin dato en gris, escala logarítmica donde los datos son muy dispersos.

## Hallazgos de calidad que hay que conocer

- **Abril, mayo y junio de 2022** tienen valores idénticos en las 34 zonas. Es una copia probable. Se marcan en el cuaderno y se excluyen del promedio de estacionalidad.
- **Agosto de 2022** tiene 9 siniestros, muy por debajo de la mediana. Conviene revisarlo.
- **Noviembre y diciembre de 2026** no tienen datos en el archivo de siniestros. Además, 2020 solo tiene octubre a diciembre.
- **Carreteras:** 92 filas sin área, 4 duplicados exactos, y el encabezado dice M/D/Y pero las fechas están en D/M/Y.
- **Seguridad ciudadana:** cerca de 39 % de las filas quedó en "Otros servicios". Los puestos fijos no aparecen con datos desde 2021.
- **Asistencias 2024:** el archivo suma 927,495, y una memoria institucional publica 806,090. Puede ser una diferencia de definición; confirmar antes de usar la cifra.

## Limitaciones

- Los cuatro archivos no tienen las mismas definiciones, así que no se suman entre sí.
- Las zonas son corredores o tramos, no coordenadas. Por eso no se ubican en el mapa.
- `Sur este tramo I` se leyó como tramo 1. Es un supuesto.
- El mapa es una silueta simplificada y las ubicaciones de las provincias son aproximadas. Para un mapa oficial se necesita un archivo de límites provinciales (GeoJSON) del ONE o del IGN.
- Las conclusiones describen los archivos. No prueban causas de los siniestros.

## Fuentes de contexto

Ver `data/contexto_fuentes.csv`. Las cifras de prensa deben verificarse con el documento oficial antes de citarlas.
