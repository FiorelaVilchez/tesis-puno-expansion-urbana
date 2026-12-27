# Validez y confiabilidad

El instrumento de medicion de este trabajo no es un cuestionario sino una cadena de procesamiento: imagenes Landsat, indices espectrales, un clasificador Random Forest y una serie de nivel de lago obtenida por altimetria satelital.

## Que midio

- Cobertura del suelo en cuatro clases (urbano, vegetacion, agua y suelo) dentro de un buffer de 5 km de Puno, en siete cortes entre 2000 y 2026.
- Vegetacion de una franja de 500 m desde la orilla (NDVI medio y fraccion vegetada, anual de 2000 a 2026).
- Nivel anual del lago Titicaca (DAHITI), de 2002 a 2026.

## Como se comprobo que mide lo que dice

| Evidencia | Resultado | Archivo |
| --- | --- | --- |
| Validacion con puntos de referencia no usados en el entrenamiento, particion por bloques espaciales de unos 2 km | Exactitud global de 0,903 a 0,976 y Kappa de 0,869 a 0,966 segun el anio | B4_exactitud_transcrita.csv y capturas B4_consola_gee_*.png |
| Comparacion con una fuente independiente (GHS-BUILT-S R2023A) | Misma direccion de crecimiento; el area propia es de 1,6 a 2,9 veces la de GHSL | datos/crudos/ghsl_construido.csv y datos/crudos/superficie_por_clase.csv |
| Los tres indices (vegetacion, agua, construido) siguen la definicion estandar y se usaron en estudios previos | Coherente con Aslam et al. (2024) | B1_matriz_antecedentes.csv |
| Estabilidad de la serie de nivel al excluir los anios con menos de 9 meses | Pendiente de -0,072 m por anio frente a -0,078 | B5_sensibilidad.csv |

## Confiabilidad

- Reproducibilidad del analisis: el script B5 se ejecuta desde datos/crudos/ con semilla fija (42) y da los mismos resultados en un entorno limpio (ver B4_ejecucion_limpia.md).
- La particion de puntos en GEE usa una semilla derivada del codigo del anio; el clasificador usa la semilla por defecto de GEE, por lo que dos corridas en GEE pueden variar levemente.
- La incertidumbre de DAHITI se publica por observacion (columna wse_u).

## Que falta

1. Una muestra ciega independiente etiquetada a mano (2020 y 2025) con exactitud ponderada por area, segun Olofsson et al. (2014). Los archivos de apoyo (clave_mapa y puntos_para_etiquetar) existen en el Drive de la estudiante, pero la etiqueta no se completo.
2. Los puntos de validacion son puros (lejos de bordes), lo que favorece la exactitud.
3. No hay verificacion en campo.
4. No se armonizaron radiometricamente Landsat 5 y 7 con 8 y 9.
5. Las exactitudes se transcribieron de la consola de GEE; las capturas estan en B4_consola_gee_1.png a B4_consola_gee_4.png (27-12-2026), pero la IA no pudo reproducir la clasificacion por su cuenta.
6. Los puntos de validacion son pocos en 2000, 2005 y 2010 (44, 41 y 43), por lo que las exactitudes de esos cortes tienen mas incertidumbre.
