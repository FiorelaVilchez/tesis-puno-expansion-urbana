# Diseno experimental

## Pregunta e hipotesis

- H1: los compuestos de epoca seca y tres indices espectrales, con elevacion y pendiente, distinguen cuatro coberturas con exactitud alta.
- H2: el clasificador alcanza una exactitud adecuada y el area urbana crece de forma sostenida entre 2000 y 2026.
- H3: existe asociacion estadisticamente significativa entre la expansion urbana, el nivel del lago y la vegetacion de la franja ribereña.

## Variables

| Tipo | Variable |
| --- | --- |
| Dependientes | Area urbana (ha); NDVI medio y fraccion vegetada de la franja; exactitud global y Kappa |
| Independientes | Anio (tiempo); nivel anual del lago (m); algoritmo y estrategia de entrenamiento |
| De control | Epoca seca (mayo a septiembre); buffer de 5 km; franja de 500 m; 11 variables predictoras |

## Condiciones comparadas

1. Random Forest frente a CART y SVM, solo en 2025, como referencia del algoritmo.
2. Modelo por anio para 2000-2010 (Landsat 5 y 7) frente a modelo conjunto para 2015-2025 (Landsat 8 y 9).
3. En el analisis estadistico: todos los datos frente a decisiones alternativas de depuracion (B5_sensibilidad.csv).

## Repeticiones y por que

- Clasificacion: una corrida por anio y modelo, porque la particion usa semilla fija y el costo de cada corrida en GEE es alto; la variabilidad se aproxima con la validacion por bloques.
- Intervalos de confianza de Spearman: 5000 remuestreos con semilla 42, porque con n entre 24 y 25 el intervalo asintotico no es confiable.
- Tendencias: intervalo de Theil-Sen exacto de scipy (no requiere repeticiones).

## Amenazas a la validez

| Tipo | Amenaza | Control o declaracion |
| --- | --- | --- |
| Interna | El cambio de sensor entre Landsat 5/7 y 8/9 puede producir saltos que parecen cambio real | Modelo propio por era; no hay armonizacion radiometrica y se declara como limitacion |
| Interna | La estrategia de entrenamiento se eligio observando la coherencia temporal de los resultados | Se declara; las alternativas probadas se describen en la tesis |
| Externa | Un solo lago y una sola ciudad; resolucion de 30 m | No se generaliza; se pide replicar en otras ciudades del Titicaca |
| De constructo | El NDVI mide verdor y no distingue tipos de vegetacion ribereña; la clase urbana incluye superficie intervenida | Se contrasta con GHSL y se declara la diferencia de definicion |
| De conclusion | Pocos cortes (7) y autocorrelacion de los residuos del nivel (lag 1 de 0,50); varias pruebas sin ajuste por comparaciones multiples | Se reportan intervalos, tamanos de efecto y sensibilidad; la tendencia urbana pierde significancia sin 2026 (p = 0,056) |
| De conclusion | Los puntos de validacion son puros y no hay muestra ciega independiente | Se declara; la exactitud puede estar sobrestimada |
