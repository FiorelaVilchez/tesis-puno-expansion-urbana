# Ficha de recoleccion

| Archivo | Fuente | Como se obtuvo | Cuando | Quien | Version |
| --- | --- | --- | --- | --- | --- |
| superficie_por_clase.csv | Clasificacion propia, Google Earth Engine | Exportacion a CSV del script de clasificacion (Anexo A de la tesis, codigo/clasificacion_gee.js) | Diciembre de 2026; fecha exacta en el historial de Tasks de GEE (pendiente de confirmar) | Fiorela Maryori Vilchez Copa | Corrida final con cierre morfologico del area urbana |
| franja_riberena_ndvi_2000_2026.csv | Landsat, compuestos de epoca seca, Google Earth Engine | Exportacion a CSV desde GEE | Diciembre de 2026 (pendiente de confirmar) | Fiorela Maryori Vilchez Copa | 27 anios, 2000-2026 |
| control_escenas_cobertura.csv | Google Earth Engine | Exportacion de control de escenas | Diciembre de 2026 (pendiente de confirmar) | Fiorela Maryori Vilchez Copa | 27 anios |
| ghsl_construido.csv | GHS-BUILT-S R2023A (JRC), via Google Earth Engine | Suma de superficie construida dentro del buffer | Diciembre de 2026 (pendiente de confirmar) | Fiorela Maryori Vilchez Copa | R2023A |
| dahiti_181.csv | DAHITI (DGFI-TUM), objetivo 181 | Descarga con la API v2 desde un cuaderno de Colab | Diciembre de 2026; ultima observacion del 2026-11-30 | Fiorela Maryori Vilchez Copa | 539 observaciones |

## Pendiente declarado

Los CSV de urbano en la franja y el anillo, y de transiciones a urbano en la franja, que se usaron en la tesis, no estan en esta carpeta: la copia disponible durante el examen era de una corrida anterior y daba resultados distintos a los de la tesis (por eso se retiro y no se uso en ningun analisis). Deben copiarse desde el Drive de la estudiante a datos/crudos/ y su hash agregarse a B3_hashes_crudos.txt.
