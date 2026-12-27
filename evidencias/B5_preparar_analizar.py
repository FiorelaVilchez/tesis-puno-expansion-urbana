import subprocess
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

RAIZ = Path(__file__).resolve().parent.parent
CRUDOS = RAIZ / 'datos' / 'crudos'
PROCESADOS = RAIZ / 'datos' / 'procesados'
EVID = RAIZ / 'evidencias'

SEMILLA = 42
REMUESTREOS = 5000
MIN_MESES = 9
MIN_ESCENAS = 15
U_MAX = 0.05
Z_ATIPICO = 3.5

bitacora = []


def registrar(paso, regla, afectados, justificacion):
    bitacora.append({'paso': paso, 'regla': regla, 'registros_afectados': afectados,
                     'justificacion': justificacion})


def z_robusto(x):
    mediana = np.median(x)
    mad = np.median(np.abs(x - mediana))
    return 0.6745 * (x - mediana) / mad


def commit():
    try:
        return subprocess.check_output(['git', '-C', str(RAIZ), 'rev-parse', '--short', 'HEAD'],
                                       text=True, stderr=subprocess.DEVNULL).strip()
    except Exception:
        return 'sin_git'


def preparar():
    sup = pd.read_csv(CRUDOS / 'superficie_por_clase.csv')
    ghsl = pd.read_csv(CRUDOS / 'ghsl_construido.csv')
    franja = pd.read_csv(CRUDOS / 'franja_riberena_ndvi_2000_2026.csv')
    anillo = pd.read_csv(CRUDOS / 'urbano_franja_anillo.csv')
    dah = pd.read_csv(CRUDOS / 'dahiti_181.csv', sep=';', parse_dates=['datetime'])
    franja['anio'] = franja['anio'].astype(int)

    registrar('lectura', 'Se leen solo archivos de datos/crudos/, sin modificarlos', len(dah) + len(sup) + len(franja),
              'Los datos crudos no se editan; toda correccion ocurre en datos/procesados/')

    filas = []

    def agregar(df, columnas, unidad, fuente):
        largo = df.melt(id_vars='anio', value_vars=columnas, var_name='variable', value_name='valor')
        largo['unidad'] = unidad
        largo['fuente'] = fuente
        filas.append(largo)

    agregar(sup, ['urbano_ha', 'vegetacion_ha', 'agua_ha', 'suelo_ha'], 'ha', 'clasificacion Random Forest (GEE)')
    agregar(anillo, ['urbano_franja_ha', 'urbano_anillo_ha'], 'ha', 'clasificacion Random Forest (GEE)')
    agregar(ghsl.rename(columns={'ghsl_ha': 'ghsl_construido_ha'}), ['ghsl_construido_ha'], 'ha', 'GHS-BUILT-S R2023A')
    agregar(franja, ['ndvi_medio'], 'adimensional', 'Landsat, compuesto de epoca seca')
    agregar(franja, ['frac_vegetada', 'frac_agua'], 'fraccion', 'Landsat, compuesto de epoca seca')

    dah['anio'] = dah['datetime'].dt.year
    dah['mes'] = dah['datetime'].dt.month
    mensual = dah.groupby(['anio', 'mes'])['wse'].mean().reset_index()
    nivel = mensual.groupby('anio').agg(valor=('wse', 'mean'), meses=('mes', 'count')).reset_index()
    nivel = nivel[(nivel['anio'] >= 2002) & (nivel['anio'] <= 2026)].reset_index(drop=True)
    nivel['variable'] = 'nivel_lago_m'
    nivel['unidad'] = 'm s.n.m.'
    nivel['fuente'] = 'DAHITI id 181'
    filas.append(nivel[['anio', 'variable', 'valor', 'unidad', 'fuente']])

    largo = pd.concat(filas, ignore_index=True)
    largo['bandera'] = 'ok'
    largo['motivo'] = ''

    pocas = franja.loc[franja['escenas'] < MIN_ESCENAS, 'anio']
    mascara = largo['variable'].isin(['ndvi_medio', 'frac_vegetada', 'frac_agua']) & largo['anio'].isin(pocas)
    largo.loc[mascara, ['bandera', 'motivo']] = ['marcado', f'menos de {MIN_ESCENAS} escenas en el compuesto']
    registrar('anomalias', f'Franja: anios con menos de {MIN_ESCENAS} escenas se marcan, no se borran',
              int(mascara.sum()), 'La mediana se apoya en pocas observaciones; la regla se fijo antes de ver los resultados')

    cortas = nivel.loc[nivel['meses'] < MIN_MESES, 'anio']
    mascara = (largo['variable'] == 'nivel_lago_m') & largo['anio'].isin(cortas)
    largo.loc[mascara, ['bandera', 'motivo']] = ['marcado', f'menos de {MIN_MESES} meses con dato de nivel']
    registrar('anomalias', f'Nivel: anios con menos de {MIN_MESES} meses se marcan, no se borran', int(mascara.sum()),
              'El promedio anual de un anio incompleto es sensible a la estacionalidad del lago')

    for var in ['ndvi_medio', 'frac_vegetada']:
        sub = largo[largo['variable'] == var]
        z = z_robusto(sub['valor'].to_numpy())
        idx = sub.index[np.abs(z) > Z_ATIPICO]
        largo.loc[idx, 'bandera'] = 'marcado'
        largo.loc[idx, 'motivo'] = largo.loc[idx, 'motivo'].where(largo.loc[idx, 'motivo'] != '', '') + \
            f'valor atipico (z robusto MAD > {Z_ATIPICO})'
        registrar('anomalias', f'{var}: z robusto MAD > {Z_ATIPICO}', len(idx),
                  'Criterio resistente a valores extremos; se marca para la sensibilidad, no se excluye')

    alta = int((dah['wse_u'] > U_MAX).sum())
    registrar('anomalias', f'Observaciones DAHITI con incertidumbre > {U_MAX} m', alta,
              'Se cuentan como referencia; se conservan porque el promedio mensual las atenua')

    registrar('exclusiones', 'Nivel anual limitado a 2002-2026', len(dah[(dah['anio'] < 2002) | (dah['anio'] > 2026)]),
              'Periodo cubierto por DAHITI para este lago')
    registrar('formato', 'Dataset ordenado en formato largo (tidy): una fila por variable y anio', len(largo),
              'Facilita filtrar y agrupar sin reestructurar')

    wide = largo.pivot(index='anio', columns='variable', values='valor').reset_index()
    meses = nivel.set_index('anio')['meses']
    wide['meses_nivel'] = wide['anio'].map(meses)
    wide['escenas'] = wide['anio'].map(franja.set_index('anio')['escenas'])
    return largo, wide


def tendencia(x, y, nombre, unidad):
    x = np.asarray(x, float)
    y = np.asarray(y, float)
    tau, p = stats.kendalltau(x, y)
    pend, orig, bajo, alto = stats.theilslopes(y, x, 0.95)
    residuos = y - (orig + pend * x)
    shapiro = stats.shapiro(residuos).pvalue if len(x) >= 3 else np.nan
    ac1 = np.corrcoef(residuos[:-1], residuos[1:])[0, 1] if len(x) > 3 else np.nan
    return {'analisis': nombre, 'n': len(x), 'periodo': f'{int(x.min())}-{int(x.max())}', 'tau_kendall': tau,
            'p': p, 'pendiente_theil_sen': pend, 'ic95_inf': bajo, 'ic95_sup': alto,
            'cambio_total_estimado': pend * (x.max() - x.min()), 'unidad_pendiente': unidad + '/anio',
            'shapiro_p_residuos': shapiro, 'autocorrelacion_lag1_residuos': ac1}


def spearman(a, b, nombre, rng):
    a = np.asarray(a, float)
    b = np.asarray(b, float)
    rho, p = stats.spearmanr(a, b)
    n = len(a)
    reps = np.empty(REMUESTREOS)
    for i in range(REMUESTREOS):
        k = rng.integers(0, n, n)
        reps[i] = stats.spearmanr(a[k], b[k])[0]
    inf, sup = np.nanpercentile(reps, [2.5, 97.5])
    return {'analisis': nombre, 'n': n, 'rho_spearman': rho, 'p': p, 'ic95_inf': inf, 'ic95_sup': sup,
            'magnitud': 'grande' if abs(rho) >= 0.5 else 'mediana' if abs(rho) >= 0.3 else 'pequena'}


def diferencias(wide, var, solo_control=False, sin_anios=()):
    d = wide[wide['anio'] >= 2002].sort_values('anio').reset_index(drop=True)
    cambio_x = d['nivel_lago_m'].diff()
    cambio_y = d[var].diff()
    ok = cambio_x.notna() & cambio_y.notna()
    if solo_control:
        previo = d['meses_nivel'].shift(1)
        ok &= (d['meses_nivel'] >= MIN_MESES) & (previo >= MIN_MESES)
    if sin_anios:
        ok &= ~d['anio'].isin(sin_anios) & ~d['anio'].shift(1).isin(sin_anios)
    return cambio_x[ok].to_numpy(), cambio_y[ok].to_numpy()


def analizar(wide):
    rng = np.random.default_rng(SEMILLA)
    ur = wide.dropna(subset=['urbano_ha']).sort_values('anio')
    gh = wide.dropna(subset=['ghsl_construido_ha']).sort_values('anio')
    nv = wide.dropna(subset=['nivel_lago_m']).sort_values('anio')
    nd = wide.dropna(subset=['ndvi_medio']).sort_values('anio')
    fr = wide.dropna(subset=['urbano_franja_ha']).sort_values('anio')

    tend = [
        tendencia(ur['anio'], ur['urbano_ha'], 'area urbana clasificada', 'ha'),
        tendencia(gh['anio'], gh['ghsl_construido_ha'], 'area construida GHSL', 'ha'),
        tendencia(fr['anio'], fr['urbano_franja_ha'], 'area urbana en la franja de 500 m', 'ha'),
        tendencia(fr['anio'], fr['urbano_anillo_ha'], 'area urbana en el anillo de 500 a 1000 m', 'ha'),
        tendencia(nv['anio'], nv['nivel_lago_m'], 'nivel del lago', 'm'),
        tendencia(nd['anio'], nd['ndvi_medio'], 'NDVI medio de la franja', 'indice'),
        tendencia(nd['anio'], nd['frac_vegetada'], 'fraccion vegetada de la franja', 'fraccion'),
    ]
    resultados_t = pd.DataFrame(tend)

    asoc = []
    n2 = wide[wide['anio'] >= 2002].dropna(subset=['nivel_lago_m', 'ndvi_medio'])
    asoc.append(spearman(n2['nivel_lago_m'], n2['ndvi_medio'], 'NDVI vs nivel (valores anuales)', rng))
    asoc.append(spearman(n2['nivel_lago_m'], n2['frac_vegetada'], 'fraccion vegetada vs nivel (valores anuales)', rng))
    cx, cy = diferencias(wide, 'ndvi_medio')
    asoc.append(spearman(cx, cy, 'cambio de NDVI vs cambio de nivel', rng))
    cx, cy = diferencias(wide, 'frac_vegetada')
    asoc.append(spearman(cx, cy, 'cambio de fraccion vegetada vs cambio de nivel', rng))
    resultados_a = pd.DataFrame(asoc)

    sens = []

    def fila(analisis, decision, r, base_sig, base_signo, tipo):
        sig = r['p'] < 0.05
        signo = np.sign(r['tau_kendall'] if tipo == 't' else r['rho_spearman'])
        est = r['pendiente_theil_sen'] if tipo == 't' else r['rho_spearman']
        sens.append({'analisis': analisis, 'decision': decision, 'n': r['n'], 'estimacion': est,
                     'ic95_inf': r['ic95_inf'], 'ic95_sup': r['ic95_sup'], 'p': r['p'],
                     'conclusion_cambia': 'si' if (sig != base_sig or signo != base_signo) else 'no'})

    def con_base(analisis, base, alternativas, tipo):
        bsig = base['p'] < 0.05
        bsig_signo = np.sign(base['tau_kendall'] if tipo == 't' else base['rho_spearman'])
        fila(analisis, 'base (todos los datos)', base, bsig, bsig_signo, tipo)
        for decision, r in alternativas:
            fila(analisis, decision, r, bsig, bsig_signo, tipo)

    base = tend[0]
    alt = [('sin el corte 2026', tendencia(ur[ur['anio'] <= 2025]['anio'], ur[ur['anio'] <= 2025]['urbano_ha'], '', 'ha')),
           ('sin 2015 ni 2025 (cortes con descenso)',
            tendencia(ur[~ur['anio'].isin([2015, 2025])]['anio'], ur[~ur['anio'].isin([2015, 2025])]['urbano_ha'], '', 'ha'))]
    con_base('area urbana clasificada', base, alt, 't')

    f26 = fr[fr['anio'] <= 2025]
    con_base('area urbana en la franja de 500 m', tend[2],
             [('sin el corte 2026', tendencia(f26['anio'], f26['urbano_franja_ha'], '', 'ha'))], 't')
    con_base('area urbana en el anillo de 500 a 1000 m', tend[3],
             [('sin el corte 2026', tendencia(f26['anio'], f26['urbano_anillo_ha'], '', 'ha'))], 't')

    nv_ok = nv[nv['meses_nivel'] >= MIN_MESES]
    con_base('nivel del lago', tend[4], [('solo anios con 9 o mas meses', tendencia(nv_ok['anio'], nv_ok['nivel_lago_m'], '', 'm'))], 't')

    base_s = asoc[2]
    cx1, cy1 = diferencias(wide, 'ndvi_medio', solo_control=True)
    cx2, cy2 = diferencias(wide, 'ndvi_medio', sin_anios=(2025,))
    alt = [('solo pares de anios con 9 o mas meses', spearman(cx1, cy1, '', rng)),
           ('sin los cambios que involucran 2025', spearman(cx2, cy2, '', rng))]
    con_base('cambio de NDVI vs cambio de nivel', base_s, alt, 's')

    return resultados_t, resultados_a, pd.DataFrame(sens)


def principal():
    PROCESADOS.mkdir(exist_ok=True)
    largo, wide = preparar()
    largo.to_csv(PROCESADOS / 'B5_datos_procesados.csv', index=False)
    wide.to_csv(PROCESADOS / 'datos_anuales_ancho.csv', index=False)
    largo.to_csv(EVID / 'B5_datos_procesados.csv', index=False)

    rt, ra, sens = analizar(wide)
    sup = pd.read_csv(CRUDOS / 'superficie_por_clase.csv')
    for col in ['urbano', 'vegetacion', 'agua', 'suelo']:
        sup[f'{col}_pct'] = sup[f'{col}_ha'] / sup['con_dato_ha'] * 100
    sup['cambio_urbano_vs_2000_pct'] = (sup['urbano_ha'] / sup.loc[0, 'urbano_ha'] - 1) * 100
    sup.round(4).to_csv(EVID / 'B5_superficies.csv', index=False)
    tr = pd.read_csv(CRUDOS / 'transiciones_a_urbano_franja.csv')
    tr = tr[['vegetacion_a_urbano_ha', 'suelo_a_urbano_ha', 'agua_a_urbano_ha']].iloc[0]
    tr_df = pd.DataFrame({'origen': ['vegetacion', 'suelo', 'agua', 'total'],
                          'ha_convertidas_a_urbano': list(tr.values) + [tr.sum()]})
    tr_df['porcentaje'] = tr_df['ha_convertidas_a_urbano'] / tr.sum() * 100
    tr_df.round(4).to_csv(EVID / 'B5_transiciones.csv', index=False)

    esc = pd.read_csv(CRUDOS / 'lista_escenas_landsat.csv')
    por = esc.groupby('coleccion').size().rename('escenas').reset_index()
    por['porcentaje'] = por['escenas'] / len(esc) * 100
    por.loc[len(por)] = ['total', len(esc), 100.0]
    por.round(2).to_csv(EVID / 'B5_escenas_por_sensor.csv', index=False)
    registrar('escenas', 'Conteo de escenas Landsat desde lista_escenas_landsat.csv', len(esc),
              'La tesis reporta 608 en la version del 19-12-2026; el catalogo de GEE devolvio 615 el 24-12-2026')
    pd.DataFrame(bitacora).to_csv(EVID / 'B5_bitacora.csv', index=False)

    sello = {'ejecutado_en': datetime.now().astimezone().isoformat(timespec='seconds'), 'commit': commit()}
    bruto = pd.concat([rt.assign(familia='tendencia'), ra.assign(familia='asociacion')], ignore_index=True)
    for k, v in sello.items():
        bruto[k] = v
    bruto.to_csv(EVID / 'B4_resultados_brutos.csv', index=False)

    pd.concat([rt.assign(familia='tendencia'), ra.assign(familia='asociacion')], ignore_index=True) \
        .round(4).to_csv(EVID / 'B5_resultados.csv', index=False)
    sens.round(4).to_csv(EVID / 'B5_sensibilidad.csv', index=False)
    print(rt.round(4).to_string(index=False))
    print(ra.round(4).to_string(index=False))
    print(sens.round(4).to_string(index=False))


if __name__ == '__main__':
    principal()
