# Expansión urbana de Puno y vegetación ribereña (2000-2026)

Repositorio del examen final integrador SIS233 (2026-II), de Fiorela Maryori Vilchez Copa, basado en su tesis de Ingeniería de Sistemas (UNA Puno).

## Objetivo

Cuantificar la expansión urbana de Puno entre 2000 y 2026 y analizar su asociación con la vegetación de una franja ribereña de 500 m y con el nivel del lago Titicaca.

## Estructura

| Carpeta o archivo | Contenido |
| --- | --- |
| datos/crudos/ | Exportaciones originales del 24-12-2026 (Google Earth Engine, GHSL y DAHITI), la lista de escenas, los puntos de muestreo y el área de estudio. No se editan |
| datos/procesados/ | Salida del script de preparación |
| codigo/clasificacion_gee.js | Clasificación en Google Earth Engine (requiere cuenta; no se ejecuta aquí) |
| evidencias/ | Archivos B1 a B9 del examen y los scripts B5 y B6 |
| requirements.txt | Versiones exactas de las librerías |
| run_all.sh | Comando único de ejecución |
| manifest.py | Genera el manifiesto de evidencias con hashes |

## Ejecución en entorno limpio

```
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
bash run_all.sh
```

Con Python 3.13. Regenera los datos procesados, las tablas de resultados (tendencias, franja y anillo, transiciones, escenas por sensor), la sensibilidad y las dos figuras. La semilla es 42.

## Alcance

La clasificación de imágenes se hizo en Google Earth Engine y no se reproduce con este comando; lo que se reproduce es el análisis estadístico y las figuras a partir de las exportaciones en datos/crudos/.

## Licencia

Código bajo licencia MIT (archivo LICENSE). Los datos derivados se publican bajo CC BY 4.0 y deben citar a DAHITI (Schwatke et al., 2015), GHSL (Pesaresi y Politis, 2023) y Landsat (USGS/NASA).
