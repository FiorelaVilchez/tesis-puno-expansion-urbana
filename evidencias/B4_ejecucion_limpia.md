# Ejecución en entorno limpio

Fecha: 2026-12-23. Commit probado: 824fbd0.

## Procedimiento

```
git clone tesis-puno-expansion-urbana limpio
cd limpio
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
bash run_all.sh
```

Entorno: Python 3.13.18, numpy 2.5.3, pandas 3.0.5, scipy 1.18.1, matplotlib 3.11.2 (las versiones de requirements.txt). Semilla fija: 42 (5000 remuestreos).

## Qué se ejecutó

- B5_preparar_analizar.py: terminó sin errores y escribió B5_datos_procesados.csv, B5_bitacora.csv, B5_superficies.csv, B5_resultados.csv, B5_sensibilidad.csv y B4_resultados_brutos.csv.
- B6_generar_figuras.py: terminó sin errores y escribió B6_fig1.png y B6_fig2.png.

## Qué se comparó

- Las tablas B5 de la copia limpia son idénticas, byte a byte, a las de la copia de trabajo (git no las marcó como modificadas).
- B4_resultados_brutos.csv cambia solo en las columnas ejecutado_en y commit; los valores numéricos coinciden. Esta versión es la de la copia limpia.
- Las dos figuras difieren a nivel de píxeles respecto a las de la copia de trabajo (tamaño de archivo distinto), con los mismos valores y la misma composición; se atribuye al renderizado de matplotlib en cada entorno y no se investigó más.

## Qué no se pudo ejecutar

- codigo/clasificacion_gee.js necesita una cuenta de Google Earth Engine y no se corrió en esta prueba. La reproducibilidad demostrada cubre desde las exportaciones en datos/crudos/ hasta las tablas y figuras, no la clasificación.
- Faltan en datos/crudos/ las exportaciones finales de urbano en la franja y el anillo y de transiciones a urbano (véase B3_ficha_recoleccion.md); los resultados que dependen de ellas no se calculan en este repositorio.
