# Bitacora de busqueda

## Estado de esta bitacora

Las ecuaciones de las semanas 3 y 4 se recuperaron de la matriz de antecedentes que la estudiante elaboro en la Semana 3 del curso (B1_matriz_semana3.pdf, seccion 2). Las cadenas se transcriben tal como figuran en ese documento, sin modificarlas. La fecha de ejecucion que consta en el PDF es 21/09/2026. Los recuentos que ese documento deja en blanco (B3, B4, B5) quedan como pendiente declarado.

## Conceptos clave y sinonimos (B1_matriz_semana3.pdf, seccion 1)

| N. | Concepto | Sinonimos en ingles / truncamiento |
| --- | --- | --- |
| C1 | Expansion urbana | "urban expansion", "urban growth", "urban sprawl", "built-up area", urbani* |
| C2 | Uso y cobertura del suelo | "land use", "land cover", "land use land cover", LULC, "land cover change" |
| C3 | Teledeteccion y clasificacion automatica | "remote sensing", Landsat, "Google Earth Engine", "random forest", "machine learning", "supervised classification" |
| C4 | Ecosistema ribereno lacustre | riparian, wetland, lakeshore, "riparian vegetation", "Lake Titicaca", "Andean lake" |

## Busquedas por base de datos (21/09/2026)

| N. | Base | Cadena exacta ejecutada | Filtros | Resultados | Seleccionados |
| --- | --- | --- | --- | --- | --- |
| B1 | Scopus (acceso institucional UNAP) | TITLE-ABS-KEY(("urban expansion" OR "urban growth" OR "urban sprawl" OR "built-up area") AND ("land use" OR "land cover" OR LULC) AND (Landsat OR "Google Earth Engine" OR "random forest" OR "remote sensing") AND (riparian OR wetland OR lakeshore OR "Lake Titicaca")) AND PUBYEAR > 2020 AND (LIMIT-TO(DOCTYPE,"ar") OR LIMIT-TO(DOCTYPE,"cp")) AND (LIMIT-TO(LANGUAGE,"English") OR LIMIT-TO(LANGUAGE,"Spanish")) | 2021-2026; ingles y espanol; articulo de revista y de conferencia | 82 | 2 |
| B2 | IEEE Xplore | ("All Metadata":"urban expansion" OR "All Metadata":"urban growth") AND ("All Metadata":"land cover" OR "All Metadata":"land use") AND ("All Metadata":"Google Earth Engine" OR "All Metadata":"random forest") AND ("All Metadata":riparian OR "All Metadata":wetland OR "All Metadata":lake) | Rango 2021-2026; Journals y Conferences | 8 | 1 |
| B3 | SciELO (regional, busqueda principal) | (ab:("expansion urbana" OR "crecimiento urbano")) AND (ab:("cobertura del suelo" OR "uso del suelo")) AND (ab:(teledeteccion OR Landsat OR "random forest")) | Coleccion regional completa; espanol y portugues; articulo original | pendiente | pendiente |
| B4 | SciELO (regional, busqueda ampliada) | (ab:("expansion urbana" OR "crecimiento urbano" OR urbanizacion)) AND (ab:(ribereno OR ribereña OR humedal OR lago OR Titicaca OR altiplano)) | Sin restriccion de anio, por el bajo volumen de produccion regional indexada | pendiente | pendiente |
| B5 | ALICIA-CONCYTEC y Repositorio Institucional UNAP (complementaria) | "expansion urbana" AND Puno; "crecimiento urbano" AND "lago Titicaca"; "cobertura vegetal" AND ribereña | Tesis y articulos; ambito Peru; se prioriza produccion de la region Puno | pendiente | pendiente |

Las cadenas de B3 y B4 conservan los acentos del original en el PDF; aqui se muestran sin ellos por la codificacion del archivo.

Los campos "N. de resultados" y "N. seleccionados" de B3, B4 y B5 estan en blanco en el documento original. No se completan aqui para no inventar cifras.

## Metodo declarado en el Proyecto

PRISMA 2020 (Page et al., 2021) para el tamizaje y ProKnow-C (Ensslin et al., 2010) para organizar los articulos, priorizando revistas indexadas en Scopus o Web of Science. El documento de la Semana 3 cita ademas Rethlefsen et al. (2021), PRISMA-S, como guia para reportar las busquedas.

## Metodo declarado en el Proyecto

PRISMA 2020 (Page et al., 2021) para el tamizaje y ProKnow-C (Ensslin et al., 2010) para organizar los articulos, priorizando revistas indexadas en Scopus o Web of Science.

## Busquedas ejecutadas el 2026-12-23 (verificacion de fuentes)

| Fecha | Base o buscador | Ecuacion o consulta | Resultado |
| --- | --- | --- | --- |
| 2026-12-23 | Buscador web | Amini Saber Rabiei-Dastjerdi Homayouni Urban Land Use and Land Cover Change Analysis Using Random Forest Classification of Landsat Time Series Remote Sensing 2022 | Se localizo la pagina del editor (MDPI) y se leyo |
| 2026-12-23 | Buscador web | Sharma Khanal Assessing Land-Cover Change and Urbanization Impact on Riparian Zones in South Carolina Land 2024 | Se localizo la pagina del editor (MDPI) y se leyo |
| 2026-12-23 | Buscador web | Baltodano Agramont Reusen Van Griensven Land Cover Change and Water Quality Lake Titicaca Basin Water 2022 | Se localizo la pagina del editor (MDPI) y se leyo |
| 2026-12-23 | Buscador web | MDPI Remote Sensing journal instructions for authors open access Scopus Web of Science indexing | Se localizaron las paginas oficiales de la revista (Bloque 8) |

## Pendiente

- Numero de resultados y seleccionados de B3, B4 y B5 (en blanco en el documento original).
- La busqueda ampliada de la matriz reune 25 fuentes; esta evidencia analiza 12 de ellas en B1_matriz_antecedentes.csv. Las restantes figuran en B1_matriz_semana3.pdf.
- Las ecuaciones de la semana 4, si fueron distintas de las de la semana 3, no estan en el repositorio.

## Verificacion en vivo (2026-12-27)

La estudiante abrio en su navegador las paginas del editor de Amini et al. (2022), Baltodano et al. (2022) y Sharma y Khanal (2024), con DOI https://doi.org/10.3390/rs14112654, https://doi.org/10.3390/w14071021 y https://doi.org/10.3390/land13122232. En las tres, el titulo, los autores, la revista y el DOI coinciden con la matriz. La captura con fecha y hora esta en B1_verificacion.png.
