# Ficha de recoleccion

Todas las exportaciones de Google Earth Engine se realizaron el 24 de diciembre de 2026 desde la cuenta de la estudiante (captura de la pestaña Tasks en B3_tasks_gee.png; el script usado es https://code.earthengine.google.com/d5340499b4fd52c73d46c83fbbfe0f40). La estudiante volvio a ejecutar los scripts antes del 27-12-2026 y comprobo que los resultados coinciden con los de la version del informe del 19-12-2026.

| Archivo | Fuente | Como se obtuvo | Cuando | Quien | Version |
| --- | --- | --- | --- | --- | --- |
| superficie_por_clase.csv | Clasificacion propia, Google Earth Engine | Exportacion del script 05_Fase2_correcciones finales | 2026-12-24 | Fiorela Maryori Vilchez Copa | Corrida final con cierre morfologico del area urbana |
| urbano_franja_anillo.csv | Clasificacion propia, Google Earth Engine | Exportacion del mismo script | 2026-12-24 | Fiorela Maryori Vilchez Copa | 7 cortes (2000-2026) |
| transiciones_a_urbano_franja.csv | Clasificacion propia, Google Earth Engine | Exportacion del mismo script | 2026-12-24 | Fiorela Maryori Vilchez Copa | Transiciones 2000-2026 |
| franja_riberena_ndvi_2000_2026.csv | Landsat, compuestos de epoca seca | Exportacion del mismo script | 2026-12-24 | Fiorela Maryori Vilchez Copa | 27 anios |
| control_escenas_cobertura.csv | Google Earth Engine | Exportacion de control de escenas | 2026-12-24 | Fiorela Maryori Vilchez Copa | 27 anios |
| ghsl_construido.csv | GHS-BUILT-S R2023A (JRC), via GEE | Suma de superficie construida dentro del buffer | 2026-12-24 | Fiorela Maryori Vilchez Copa | R2023A |
| lista_escenas_landsat.csv | Colecciones Landsat C02 T1_L2 de GEE | Script 07_evidencias_examen (filtros del script de clasificacion) | 2026-12-24 | Fiorela Maryori Vilchez Copa (ejecutado con ayuda de la IA, ver B8_declaracion_IA.md) | 615 escenas |
| puntos_muestreo.csv | Puntos de referencia propios | Script 07_evidencias_examen | 2026-12-24 | Idem | 1539 puntos |
| area_estudio.geojson | Perimetro urbano y buffer de 5 km | Script 07_evidencias_examen | 2026-12-24 | Idem | 2 poligonos |
| dahiti_181.csv | DAHITI (DGFI-TUM), objetivo 181 | Descarga con la API v2 desde Colab | 2026-12-19 (ultima descarga); ultima observacion del 2026-11-30 | Fiorela Maryori Vilchez Copa | 539 observaciones |

## Conteo de escenas

El informe del 19-12-2026 reporta 608 escenas (L5 107, L7 286, L8 159, L9 56). La lista del 24-12-2026 da 615 (L5 107, L7 288, L8 160, L9 60). La diferencia de siete escenas se debe a que el catalogo de GEE incorporo escenas nuevas; no cambia ningun resultado, porque las areas y el NDVI de la franja son identicos entre ambas corridas (diferencias menores a 1e-8). La diferencia no se verifico escena por escena contra la version anterior, que no se conserva.

## Pendiente declarado

La ultima descarga del conjunto de DAHITI se realizo el 2026-12-19, segun lo declarado por la estudiante.
