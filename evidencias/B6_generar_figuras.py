from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
EVID = RAIZ / 'evidencias'
ancho = pd.read_csv(RAIZ / 'datos' / 'procesados' / 'datos_anuales_ancho.csv')
res = pd.read_csv(EVID / 'B5_resultados.csv')
sens = pd.read_csv(EVID / 'B5_sensibilidad.csv')

AZUL = '#1F6F7A'
AMBAR = '#B8741A'
GRIS = '#555555'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 10, 'axes.spines.top': False,
                     'axes.spines.right': False})

# Figura 1: asociacion entre nivel y vegetacion, con intervalo de confianza
asoc = res[res['familia'] == 'asociacion'].copy().reset_index(drop=True)
asoc['tipo'] = np.where(asoc['analisis'].str.contains('cambio'), 'cambios entre anios consecutivos', 'valores anuales')
etiquetas = ['NDVI', 'fraccion vegetada'] * 2
orden = [2, 3, 0, 1]
fig, ax = plt.subplots(figsize=(8, 4.4), dpi=200)
for pos, i in enumerate(orden):
    fila = asoc.loc[i]
    color = AZUL if fila['tipo'] != 'valores anuales' else AMBAR
    ax.errorbar(fila['rho_spearman'], pos, xerr=[[fila['rho_spearman'] - fila['ic95_inf']],
                [fila['ic95_sup'] - fila['rho_spearman']]], fmt='o', color=color, capsize=4, markersize=7)
    valor_p = 'p < 0.001' if fila['p'] < 0.001 else f"p = {fila['p']:.3f}"
    ax.text(1.02, pos, f"rho = {fila['rho_spearman']:.2f}  ({valor_p})", va='center', fontsize=9, color=GRIS)
ax.axvline(0, color=GRIS, linewidth=0.8)
ax.set_yticks(range(4))
ax.set_yticklabels([f"{etiquetas[i]}\n{asoc.loc[i, 'tipo']}, n = {asoc.loc[i, 'n']}" for i in orden], fontsize=9)
ax.set_xlim(-0.6, 1.0)
ax.set_xlabel('Correlacion de Spearman con el nivel del lago (rho, adimensional) e IC 95 %')
fig.suptitle('La asociacion con el nivel del lago aparece en los cambios entre anios,\nno en los valores anuales',
             fontsize=11, x=0.01, ha='left')
leyenda = [plt.Line2D([], [], marker='o', color=AZUL, linestyle='', label='cambios entre anios consecutivos'),
           plt.Line2D([], [], marker='o', color=AMBAR, linestyle='', label='valores anuales')]
ax.legend(handles=leyenda, loc='upper center', bbox_to_anchor=(0.45, -0.22), ncol=2, frameon=False, fontsize=9)
fig.text(0.01, 0.01, 'Fuente: datos/procesados/B5_datos_procesados.csv; evidencias/B5_resultados.csv; script B6_generar_figuras.py',
         fontsize=7, color=GRIS)
fig.tight_layout(rect=(0, 0.04, 1, 0.9))
fig.savefig(EVID / 'B6_fig1.png')
plt.close(fig)

# Figura 2: distribucion de los datos
nd = ancho.dropna(subset=['ndvi_medio'])['ndvi_medio']
niv = ancho.dropna(subset=['nivel_lago_m']).sort_values('anio')['nivel_lago_m'].diff().dropna()
fig, (a, b) = plt.subplots(1, 2, figsize=(9, 3.8), dpi=200)
a.hist(nd, bins=10, color=AZUL, edgecolor='white')
a.axvline(nd.median(), color=AMBAR, linewidth=2, label=f'mediana = {nd.median():.2f}')
a.set_xlabel('NDVI medio anual de la franja (adimensional)')
a.set_ylabel('Numero de anios')
a.set_title(f'NDVI de la franja, 2000-2026 (n = {len(nd)})', fontsize=10, loc='left')
a.legend(frameon=False, fontsize=9)
b.hist(niv, bins=10, color=AZUL, edgecolor='white')
b.axvline(niv.median(), color=AMBAR, linewidth=2, label=f'mediana = {niv.median():.2f} m')
b.axvline(0, color=GRIS, linewidth=0.8)
b.set_xlabel('Cambio anual del nivel del lago (m)')
b.set_ylabel('Numero de anios')
b.set_title(f'Cambio anual del nivel, 2003-2026 (n = {len(niv)})', fontsize=10, loc='left')
b.legend(frameon=False, fontsize=9)
fig.suptitle('Distribucion del NDVI de la franja y de los cambios anuales del nivel del lago', fontsize=11, x=0.01, ha='left')
fig.text(0.01, 0.01, 'Fuente: datos/procesados/datos_anuales_ancho.csv (de datos/crudos/); script B6_generar_figuras.py',
         fontsize=7, color=GRIS)
fig.tight_layout(rect=(0, 0.04, 1, 0.93))
fig.savefig(EVID / 'B6_fig2.png')
plt.close(fig)
