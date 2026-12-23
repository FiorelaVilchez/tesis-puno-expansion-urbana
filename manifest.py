import hashlib
import sys
from pathlib import Path

ESPERADOS = """B1_matriz_antecedentes.csv B1_bitacora_busqueda.md B1_estado_del_arte.md B1_verificacion.png
B2_diccionario_datos.csv B2_validez_confiabilidad.md B2_ficha_FAIR.md
B3_hashes_crudos.txt B3_ficha_recoleccion.md B3_plan_proteccion_datos.md
B4_ejecucion_limpia.md B4_diseno_experimental.md B4_resultados_brutos.csv
B5_preparar_analizar.py B5_datos_procesados.csv B5_bitacora.csv B5_resultados.csv B5_sensibilidad.csv
B6_fig1.png B6_fig2.png B6_generar_figuras.py B6_interpretacion.md B6_trazabilidad.csv
B7_matriz_objetivo_hallazgo.csv B7_discusion_conclusiones.md
B8_resumen_abstract.md B8_revista_objetivo.md B8_metodos.md B8_declaracion_IA.md
B9_autoevaluacion_CTA.csv B9_sustentacion.md""".split()


def sha256(ruta):
    h = hashlib.sha256()
    with open(ruta, 'rb') as f:
        for bloque in iter(lambda: f.read(65536), b''):
            h.update(bloque)
    return h.hexdigest()


carpeta = Path(sys.argv[1] if len(sys.argv) > 1 else 'evidencias')
if not carpeta.is_dir():
    sys.exit(f'No existe la carpeta {carpeta}')

lineas = []
for ruta in sorted(p for p in carpeta.iterdir() if p.is_file() and p.name != 'manifest.txt'):
    lineas.append(f'{sha256(ruta)}  {ruta.name}  {ruta.stat().st_size}')

faltan = [n for n in ESPERADOS if not (carpeta / n).exists()]
lineas.append('')
lineas.append('Archivos esperados que faltan: ' + (', '.join(faltan) if faltan else 'ninguno'))
(carpeta / 'manifest.txt').write_text('\n'.join(lineas) + '\n', encoding='utf-8')
print('\n'.join(lineas))
