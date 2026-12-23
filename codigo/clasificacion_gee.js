// CONFIGURACIÓN DE LA CORRIDA
var ARMONIZAR = false;            // llevar Landsat 5 y 7 a la escala de Landsat 8 y 9 (Roy et al., 2016)
var USAR_TERRENO = true;          // agregar elevación y pendiente (SRTM) a las variables
var USAR_TEXTURA = false;         // agregar la desviación local del NDBI (3x3) para separar techos y calles del suelo
var VALIDACION_ESPACIAL = true;   // partición por bloques de ~2 km en vez de al azar
var FILTRO = true;                // filtro de moda 3x3 sobre la clasificación final
var CERRAR_URBANO = true;         // cierre morfológico de la clase urbana
var RADIO_CIERRE = 2;             // en píxeles de 30 m
var MES_INI = 5;                  // época seca: mayo a setiembre
var MES_FIN = 9;

// 1. ÁREA DE ESTUDIO
var areaEstudio = urbano.buffer(5000);
Map.centerObject(areaEstudio, 11);
Map.addLayer(ee.FeatureCollection([ee.Feature(urbano)]).style({color: 'FF0000', fillColor: '00000000', width: 2}), {}, 'Perímetro urbano');

// Agua permanente (JRC): se usa para no enmascarar agua oscura como sombra y para la franja ribereña
var gsw90 = ee.Image('JRC/GSW1_4/GlobalSurfaceWater').select('occurrence').gte(90).unmask(0);

// 2. PREPARACIÓN DE IMÁGENES
var bandasTM  = ['SR_B1','SR_B2','SR_B3','SR_B4','SR_B5','SR_B7'];  // Landsat 5 y 7
var bandasOLI = ['SR_B2','SR_B3','SR_B4','SR_B5','SR_B6','SR_B7'];  // Landsat 8 y 9
var nombres   = ['AZUL','VERDE','ROJO','NIR','SWIR1','SWIR2'];

// Coeficientes TM/ETM+ -> OLI (Roy et al., 2016)
var pend  = ee.Image.constant([0.8474, 0.8483, 0.9047, 0.8462, 0.8937, 0.9071]);
var inter = ee.Image.constant([0.0003, 0.0088, 0.0061, 0.0412, 0.0254, 0.0172]);

function preparar(bandasOrigen, armonizar) {
  return function(img) {
    var qa = img.select('QA_PIXEL');
    var mascara = qa.bitwiseAnd(1 << 1).eq(0)
      .and(qa.bitwiseAnd(1 << 2).eq(0))
      .and(qa.bitwiseAnd(1 << 3).eq(0))
      .and(qa.bitwiseAnd(1 << 4).eq(0).or(gsw90));   // la sombra no se aplica sobre agua permanente
    var sr = img.select(bandasOrigen, nombres).multiply(0.0000275).add(-0.2);
    if (armonizar) sr = sr.multiply(pend).add(inter).rename(nombres);
    return sr.updateMask(mascara).copyProperties(img, ['system:time_start']);
  };
}

// 3. COLECCIONES LANDSAT (2000-2026, nubosidad < 20 %)
function coleccion(id, bandasOrigen, armonizar) {
  return ee.ImageCollection(id)
    .filterBounds(areaEstudio)
    .filterDate('2000-01-01', '2026-12-31')
    .filter(ee.Filter.lt('CLOUD_COVER', 20))
    .map(preparar(bandasOrigen, armonizar));
}
var l5 = coleccion('LANDSAT/LT05/C02/T1_L2', bandasTM, ARMONIZAR);
var l7 = coleccion('LANDSAT/LE07/C02/T1_L2', bandasTM, ARMONIZAR);
var l8 = coleccion('LANDSAT/LC08/C02/T1_L2', bandasOLI, false);
var l9 = coleccion('LANDSAT/LC09/C02/T1_L2', bandasOLI, false);
var todas = l5.merge(l7).merge(l8).merge(l9);

print('Escenas de todo el año. L5:', l5.size(), 'L7:', l7.size(), 'L8:', l8.size(), 'L9:', l9.size());

// 4. COMPUESTO ANUAL, ÍNDICES Y TERRENO
var srtm = ee.Image('USGS/SRTMGL1_003');
var terreno = srtm.rename('ELEV').addBands(ee.Terrain.slope(srtm).rename('PEND')).clip(areaEstudio);

// Compuesto de época seca; los huecos se rellenan con el compuesto de todo el año
function compuesto(anio) {
  var delAnio = todas.filter(ee.Filter.calendarRange(anio, anio, 'year'));
  var seca = delAnio.filter(ee.Filter.calendarRange(MES_INI, MES_FIN, 'month')).median();
  var anual = delAnio.median();
  return ee.ImageCollection([anual, seca]).mosaic().clip(areaEstudio).set('anio', anio);
}
function conIndices(img) {
  var ndvi = img.normalizedDifference(['NIR','ROJO']).rename('NDVI');
  var ndwi = img.normalizedDifference(['VERDE','NIR']).rename('NDWI');
  var ndbi = img.normalizedDifference(['SWIR1','NIR']).rename('NDBI');
  var tex = ndbi.reduceNeighborhood({reducer: ee.Reducer.stdDev(), kernel: ee.Kernel.square(1)})
    .rename('TEX_NDBI');
  return img.addBands([ndvi, ndwi, ndbi, terreno, tex]);
}
var bandas = ['AZUL','VERDE','ROJO','NIR','SWIR1','SWIR2','NDVI','NDWI','NDBI'];
if (USAR_TERRENO) bandas = bandas.concat(['ELEV','PEND']);
if (USAR_TEXTURA) bandas = bandas.concat(['TEX_NDBI']);

// Control: escenas del año y fracción de píxeles con dato (se exporta, no se imprime)
var control = ee.FeatureCollection(ee.List.sequence(2000, 2026).map(function(a) {
  a = ee.Number(a);
  var n = todas.filter(ee.Filter.calendarRange(a, a, 'year')).size();
  var valido = compuesto(a).select('ROJO').mask().reduceRegion({
    reducer: ee.Reducer.mean(), geometry: areaEstudio, scale: 30, maxPixels: 1e9, tileScale: 4}).get('ROJO');
  return ee.Feature(null, {anio: a, escenas: n, fraccion_con_dato: valido});
}));
Export.table.toDrive({
  collection: control, description: 'control_escenas_cobertura', fileFormat: 'CSV',
  selectors: ['anio', 'escenas', 'fraccion_con_dato']
});

// 5. FASE II: CLASIFICACIÓN SUPERVISADA
var img25 = conIndices(compuesto(2025)).select(bandas);
var img26 = conIndices(compuesto(2026)).select(bandas);
var paleta = ['FF0000', '00AA00', '0000FF', 'FFAA00'];
var nombresClase = ['urbano', 'vegetacion', 'agua', 'suelo'];

// Bloques de ~2 km (0,02 grados): cada bloque va entero a entrenamiento o a validación
function azarEspacial(f) {
  var c = ee.List(f.geometry().coordinates());
  var ix = ee.Number(c.get(0)).divide(0.02).floor();
  var iy = ee.Number(c.get(1)).divide(0.02).floor();
  var h = ix.multiply(7).add(iy.multiply(13)).abs().mod(10);
  return f.set('azar', h.divide(10));
}
function etiquetar(fc, cod) {
  var pts = fc.randomColumn('azar', 7 + cod);
  if (VALIDACION_ESPACIAL) pts = pts.map(azarEspacial);
  return pts.map(function(f) { return f.set('clase', cod); });
}
function muestrear(img, urb, veg, agu, sue) {
  var pts = etiquetar(urb, 0).merge(etiquetar(veg, 1))
    .merge(etiquetar(agu, 2)).merge(etiquetar(sue, 3));
  return img.sampleRegions({collection: pts, properties: ['clase', 'azar'], scale: 30, tileScale: 4});
}
function evaluar(nombre, val, clasificador) {
  var m = val.classify(clasificador).errorMatrix('clase', 'classification');
  print(nombre + ' - matriz de confusión', m);
  print(nombre + ' - exactitud global', m.accuracy());
  print(nombre + ' - Kappa', m.kappa());
  return m;
}

// 2025: comparación de clasificadores
var datos = muestrear(img25, urbano_pts, vegetacion_pts, agua_pts, suelo_pts);
var entrenamiento = datos.filter(ee.Filter.lt('azar', 0.7));
var validacion = datos.filter(ee.Filter.gte('azar', 0.7));
print('Entrenamiento 2025 por clase', entrenamiento.aggregate_histogram('clase'));
print('Validación 2025 por clase', validacion.aggregate_histogram('clase'));

var rf = ee.Classifier.smileRandomForest(200).train(entrenamiento, 'clase', bandas);
var cart = ee.Classifier.smileCart().train(entrenamiento, 'clase', bandas);
var svm = ee.Classifier.libsvm({kernelType: 'RBF', gamma: 0.5, cost: 10})
  .train(entrenamiento, 'clase', bandas);
evaluar('Random Forest 2025', validacion, rf);
evaluar('CART 2025', validacion, cart);
evaluar('SVM 2025', validacion, svm);

// Era OLI (2015, 2020, 2025): un modelo conjunto. 2026 se clasifica con el mismo modelo.
var img20 = conIndices(compuesto(2020)).select(bandas);
var img15 = conIndices(compuesto(2015)).select(bandas);
var datos20 = muestrear(img20, urbano20, vegetacion20, agua20, suelo20);
var datos15 = muestrear(img15, urbano15, vegetacion15, agua15, suelo15);

var poolO = datos.map(function(f) { return f.set('anio', 2025); })
  .merge(datos20.map(function(f) { return f.set('anio', 2020); }))
  .merge(datos15.map(function(f) { return f.set('anio', 2015); }));
var entO = poolO.filter(ee.Filter.lt('azar', 0.7));
var valO = poolO.filter(ee.Filter.gte('azar', 0.7));
print('Entrenamiento era OLI por clase', entO.aggregate_histogram('clase'));
print('Validación era OLI por clase', valO.aggregate_histogram('clase'));

var rfO = ee.Classifier.smileRandomForest(200).train(entO, 'clase', bandas);
evaluar('Era OLI', valO, rfO);
[2015, 2020, 2025].forEach(function(a) {
  var v = valO.filter(ee.Filter.eq('anio', a)).classify(rfO).errorMatrix('clase', 'classification');
  print('Exactitud global OLI ' + a, v.accuracy());
  print('Kappa OLI ' + a, v.kappa());
});

// Era TM/ETM+ (2000, 2005, 2010): modelo propio por año
var indicesBase = img25.select(['NDVI', 'NDWI', 'NDBI']);
var puntos25 = etiquetar(urbano_pts, 0).merge(etiquetar(vegetacion_pts, 1))
  .merge(etiquetar(agua_pts, 2)).merge(etiquetar(suelo_pts, 3));

function modeloPropio(anio, urb, veg, agu, sue) {
  var img = conIndices(compuesto(anio)).select(bandas);
  var dif = img.select(['NDVI', 'NDWI', 'NDBI']).subtract(indicesBase).abs();
  var estable = dif.reduce(ee.Reducer.max()).lt(0.15).rename('estable');
  var viejos = img.addBands(estable).sampleRegions({
    collection: puntos25, properties: ['clase', 'azar'], scale: 30, tileScale: 4
  }).filter(ee.Filter.eq('estable', 1)).filter(ee.Filter.neq('clase', 0))
    .filter(ee.Filter.lt('azar', 0.4));
  var nuevos = muestrear(img, urb, veg, agu, sue);
  var ent = viejos.merge(nuevos.filter(ee.Filter.lt('azar', 0.7)));
  var val = nuevos.filter(ee.Filter.gte('azar', 0.7));
  print('Entrenamiento por clase, ' + anio, ent.aggregate_histogram('clase'));
  print('Validación por clase, ' + anio, val.aggregate_histogram('clase'));
  var modelo = ee.Classifier.smileRandomForest(200).train(ent, 'clase', bandas);
  evaluar('Modelo propio ' + anio, val, modelo);
  return img.classify(modelo);
}
var clasif10 = modeloPropio(2010, urbano10, vegetacion10, agua10, suelo10);
var clasif05 = modeloPropio(2005, urbano05, vegetacion05, agua05, suelo05);
var clasif00 = modeloPropio(2000, urbano00, vegetacion00, agua00, suelo00);

// 6. POSPROCESAMIENTO: filtro de moda, cierre de la clase urbana y agua permanente (JRC)
function cerrarUrbano(clase) {
  var cerrado = clase.eq(0)
    .focalMax({radius: RADIO_CIERRE, kernelType: 'square', units: 'pixels'})
    .focalMin({radius: RADIO_CIERRE, kernelType: 'square', units: 'pixels'});
  return clase.where(cerrado.and(clase.neq(2)), 0);
}
function limpiar(c) {
  var r = FILTRO ? c.focalMode({radius: 1, kernelType: 'square', units: 'pixels'}) : c;
  if (CERRAR_URBANO) r = cerrarUrbano(r);
  return r.where(gsw90, 2).rename('classification').clip(areaEstudio);
}

var finales = [
  [2000, limpiar(clasif00)], [2005, limpiar(clasif05)], [2010, limpiar(clasif10)],
  [2015, limpiar(img15.classify(rfO))], [2020, limpiar(img20.classify(rfO))],
  [2025, limpiar(img25.classify(rfO))], [2026, limpiar(img26.classify(rfO))]
];
finales.forEach(function(p) {
  Map.addLayer(p[1], {min: 0, max: 3, palette: paleta}, 'Clasificación ' + p[0], false);
});

function opc(reductor) {
  return {reducer: reductor, geometry: areaEstudio, crs: 'EPSG:32719',
    scale: 30, maxPixels: 1e9, tileScale: 4};
}
var haPixel = ee.Image.pixelArea().divide(10000);

// Superficie por clase (ha) en los siete cortes
var superficies = ee.FeatureCollection(finales.map(function(p) {
  var props = {anio: p[0]};
  [0, 1, 2, 3].forEach(function(k) {
    props[nombresClase[k] + '_ha'] = haPixel.updateMask(p[1].eq(k))
      .reduceRegion(opc(ee.Reducer.sum())).get('area');
  });
  props.con_dato_ha = haPixel.updateMask(p[1].mask())
    .reduceRegion(opc(ee.Reducer.sum())).get('area');
  return ee.Feature(null, props);
}));
Export.table.toDrive({
  collection: superficies, description: 'superficie_por_clase', fileFormat: 'CSV',
  selectors: ['anio', 'urbano_ha', 'vegetacion_ha', 'agua_ha', 'suelo_ha', 'con_dato_ha']
});

// GHSL como referencia externa (épocas de 5 años hasta 2025)
var ghsl = ee.ImageCollection('JRC/GHSL/P2023A/GHS_BUILT_S').select('built_surface');
var serieGhsl = ee.FeatureCollection([2000, 2005, 2010, 2015, 2020, 2025].map(function(a) {
  var img = ghsl.filter(ee.Filter.calendarRange(a, a, 'year')).first();
  var m2 = img.reduceRegion({reducer: ee.Reducer.sum(), geometry: areaEstudio,
    scale: 100, maxPixels: 1e9}).get('built_surface');
  return ee.Feature(null, {anio: a, ghsl_ha: ee.Number(m2).divide(10000)});
}));
Export.table.toDrive({
  collection: serieGhsl, description: 'ghsl_construido', fileFormat: 'CSV',
  selectors: ['anio', 'ghsl_ha']
});

// 7. FASE III: VEGETACIÓN RIBEREÑA EN UNA FRANJA DE 500 M DESDE LA ORILLA DE REFERENCIA
var franja = gsw90.focalMax({radius: 500, units: 'meters'})
  .subtract(gsw90).eq(1).selfMask().clip(areaEstudio);
var anillo = gsw90.focalMax({radius: 1000, units: 'meters'})
  .subtract(gsw90.focalMax({radius: 500, units: 'meters'})).eq(1)
  .selfMask().clip(areaEstudio);

function metricas(anio) {
  anio = ee.Number(anio);
  var img = conIndices(compuesto(anio));
  var seco = img.select('NDWI').lte(0);
  var ndvi = img.select('NDVI').updateMask(seco).updateMask(franja).rename('ndvi');
  var veg = ndvi.gt(0.3).rename('veg');
  var agua = img.select('NDWI').gt(0).updateMask(franja).rename('agua');
  var s = ndvi.addBands(veg).addBands(agua).reduceRegion(opc(ee.Reducer.mean()));
  var n = ndvi.reduceRegion(opc(ee.Reducer.count())).get('ndvi');
  var escenas = todas.filter(ee.Filter.calendarRange(anio, anio, 'year')).size();
  return ee.Feature(null, {anio: anio, escenas: escenas, px_validos: n,
    ndvi_medio: s.get('ndvi'), frac_vegetada: s.get('veg'), frac_agua: s.get('agua')});
}
Export.table.toDrive({
  collection: ee.FeatureCollection(ee.List.sequence(2000, 2026).map(metricas)),
  description: 'franja_riberena_ndvi_2000_2026', fileFormat: 'CSV',
  selectors: ['anio', 'escenas', 'px_validos', 'ndvi_medio', 'frac_vegetada', 'frac_agua']
});

// Área urbana dentro de la franja y del anillo de 500 a 1000 m
function haUrbano(clase, zona) {
  return haPixel.updateMask(clase.eq(0)).updateMask(zona)
    .reduceRegion(opc(ee.Reducer.sum())).get('area');
}
Export.table.toDrive({
  collection: ee.FeatureCollection(finales.map(function(p) {
    return ee.Feature(null, {anio: p[0],
      urbano_franja_ha: haUrbano(p[1], franja), urbano_anillo_ha: haUrbano(p[1], anillo)});
  })),
  description: 'urbano_franja_anillo', fileFormat: 'CSV',
  selectors: ['anio', 'urbano_franja_ha', 'urbano_anillo_ha']
});

// Transiciones a urbano dentro de la franja, 2000 a 2026
var c00 = finales[0][1];
var c20 = finales[4][1];
var c25 = finales[5][1];
var c26 = finales[6][1];
var haTrans = ee.List([1, 2, 3]).map(function(k) {
  return haPixel.updateMask(c00.eq(ee.Number(k)).and(c26.eq(0))).updateMask(franja)
    .reduceRegion(opc(ee.Reducer.sum())).get('area');
});
Export.table.toDrive({
  collection: ee.FeatureCollection([ee.Feature(null, ee.Dictionary.fromLists(
    ['vegetacion_a_urbano_ha', 'agua_a_urbano_ha', 'suelo_a_urbano_ha'], haTrans))]),
  description: 'transiciones_a_urbano_franja', fileFormat: 'CSV'
});

// 8. CAPAS DE REVISIÓN
Map.addLayer(franja, {palette: ['00FFFF']}, 'Franja ribereña 500 m', false, 0.6);
var nuevoUrbano = c00.neq(0).and(c26.eq(0)).selfMask();
Map.addLayer(nuevoUrbano.updateMask(franja), {palette: ['FF0000']}, 'Nuevo urbano 2000-2026 en la franja', false);
Map.addLayer(nuevoUrbano.updateMask(anillo), {palette: ['FFAA00']}, 'Nuevo urbano 2000-2026 en el anillo', false);
Map.addLayer(c20.eq(0).and(c25.neq(0)).selfMask(), {palette: ['FF00FF']}, 'Urbano 2020 que dejó de serlo en 2025', false);
Map.addLayer(c25.eq(0).and(c26.neq(0)).selfMask(), {palette: ['00FFFF']}, 'Urbano 2025 que dejó de serlo en 2026', false);