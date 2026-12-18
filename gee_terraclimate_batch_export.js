/**
 * ==============================================================================
 * Script Name   : gee_terraclimate_batch_export.js
 * Category      : 02_gee_cloud_exporters (Google Earth Engine 云端遥感提取 - JS 网页版)
 * Universality  : ★★★ 100% 通用级 (内置 14 个官方波段缩放系数与累计量/状态量智能聚合方式)
 * Summary       : 基于研究区矢量边界批量导出全球高分辨率气候数据集 TerraClimate
 *                 (IDAHO_EPSCOR/TERRACLIMATE, ~4km) 任意年份区间的逐年或逐月 GeoTIFF 至 Google Drive。
 *                 内置官方波段缩放因子字典 (自动还原真实物理单位 °C / mm / W/m² / kPa)，
 *                 并针对降水/蒸散发自动匹配年度求和 (sum)、针对气温/辐射自动匹配年度均值 (mean)。
 * Usage         : 复制本脚本粘贴至 https://code.earthengine.google.com/ 点击 Run，随后在右侧 Tasks 点击 RUN。
 *                 若不想手动点击几十次 RUN，请使用同目录下的 Python 自动提交版 `gee_terraclimate_batch_export.py`。
 * ==============================================================================
 */

// ==================== 【用户参数配置区】（修改此处即可直接复用） ====================
var ROI_ASSET_ID   = 'users/your_gee_username/study_area_boundary'; // 研究区矢量 Asset ID（若在地图手绘了 geometry 多边形则优先使用手绘范围）
var START_YEAR     = 1990;
var END_YEAR       = 2023;
var TARGET_VAR     = 'pr';       // 可选波段: 'pr'(降水), 'tmmx'(最高温), 'tmmn'(最低温), 'pet'(潜在蒸散), 'aet'(实际蒸散), 'def', 'srad', 'vpd', 'pdsi', 'soil', 'vs'
var RUN_MODE       = 'annual';   // 可选模式: 'annual' (逐年导出), 'monthly' (逐月导出), 'multivar' (单年多变量打包测试)
var ANNUAL_REDUCER = 'auto';     // 'auto' (降水/蒸散自动按年累加 sum，气温/辐射/PDSI自动按年求均值 mean), 亦可强制填 'mean' 或 'sum'
var EXPORT_CRS     = 'EPSG:4326';
var EXPORT_SCALE   = 4638.3;     // TerraClimate 原生分辨率 (~1/24°, 约 4.6km)
var DRIVE_FOLDER   = 'GEE_TerraClimate_Exports';
// ====================================================================================

// TerraClimate 官方全部核心波段量纲缩放系数与默认年度聚合方式
var VAR_CONFIG = {
  'pr':   {desc: 'Precipitation (mm)',              scale: 1.0,  agg: 'sum',  min: 0,    max: 1500},
  'pet':  {desc: 'Potential Evapotranspiration(mm)',scale: 0.1,  agg: 'sum',  min: 0,    max: 2000},
  'aet':  {desc: 'Actual Evapotranspiration (mm)',  scale: 0.1,  agg: 'sum',  min: 0,    max: 1500},
  'def':  {desc: 'Climate Water Deficit (mm)',      scale: 0.1,  agg: 'sum',  min: 0,    max: 1500},
  'ro':   {desc: 'Runoff (mm)',                     scale: 1.0,  agg: 'sum',  min: 0,    max: 1000},
  'tmmx': {desc: 'Max Temperature (°C)',            scale: 0.1,  agg: 'mean', min: -15,  max: 40},
  'tmmn': {desc: 'Min Temperature (°C)',            scale: 0.1,  agg: 'mean', min: -30,  max: 25},
  'srad': {desc: 'Downward Shortwave Rad (W/m²)',   scale: 0.1,  agg: 'mean', min: 50,   max: 300},
  'vpd':  {desc: 'Vapor Pressure Deficit (kPa)',    scale: 0.01, agg: 'mean', min: 0,    max: 3},
  'pdsi': {desc: 'Palmer Drought Severity Index',   scale: 0.01, agg: 'mean', min: -5,   max: 5},
  'soil': {desc: 'Soil Moisture (mm)',              scale: 0.1,  agg: 'mean', min: 0,    max: 300},
  'vs':   {desc: 'Wind Speed at 10m (m/s)',         scale: 0.01, agg: 'mean', min: 0,    max: 10}
};

var roi = (typeof geometry !== 'undefined')
  ? geometry
  : ee.FeatureCollection(ROI_ASSET_ID).geometry().bounds();

Map.centerObject(roi, 4);
var terraclimate = ee.ImageCollection('IDAHO_EPSCOR/TERRACLIMATE');

function exportAnnualSeries(variable, startYear, endYear) {
  var cfg = VAR_CONFIG[variable] || {desc: variable, scale: 1.0, agg: 'mean', min: 0, max: 500};
  var mode = (ANNUAL_REDUCER === 'auto') ? cfg.agg : ANNUAL_REDUCER;
  print('=== TerraClimate 年度导出 === 变量:', variable, '| 物理含义:', cfg.desc, '| 年度聚合:', mode);

  for (var year = startYear; year <= endYear; year++) {
    var colYr = terraclimate
      .filterDate(year + '-01-01', (year + 1) + '-01-01')
      .select(variable);

    var reduced = (mode === 'sum') ? colYr.sum() : colYr.mean();
    var outImg = reduced
      .multiply(cfg.scale)
      .toFloat()
      .clip(roi)
      .rename(variable + '_' + year);

    if (year === endYear) {
      Map.addLayer(outImg, {min: cfg.min, max: cfg.max, palette: ['blue', 'cyan', 'green', 'yellow', 'red']}, variable + '_' + year);
    }

    var fileName = variable + '_Annual_' + mode + '_' + year;
    Export.image.toDrive({
      image: outImg,
      description: fileName,
      fileNamePrefix: fileName,
      folder: DRIVE_FOLDER,
      scale: EXPORT_SCALE,
      region: roi,
      maxPixels: 1e13,
      crs: EXPORT_CRS,
      fileFormat: 'GeoTIFF'
    });
  }
  print('已创建 ' + (endYear - startYear + 1) + ' 个导出任务，请在右侧 Tasks 面板点击 RUN。');
}

function exportMonthlySeries(variable, startYear, endYear) {
  var cfg = VAR_CONFIG[variable] || {scale: 1.0};
  var dataset = terraclimate
    .filterDate(startYear + '-01-01', (endYear + 1) + '-01-01')
    .select(variable);

  dataset.reduceColumns(ee.Reducer.toList(), ['system:index']).get('list').evaluate(function(indices) {
    print('正在创建 ' + indices.length + ' 个逐月导出任务...');
    for (var i = 0; i < indices.length; i++) {
      var idx = indices[i];
      var img = dataset
        .filter(ee.Filter.eq('system:index', idx))
        .first()
        .multiply(cfg.scale)
        .toFloat()
        .clip(roi)
        .rename(variable + '_' + idx);

      Export.image.toDrive({
        image: img,
        description: variable + '_' + idx,
        fileNamePrefix: variable + '_' + idx,
        folder: DRIVE_FOLDER + '_Monthly',
        scale: EXPORT_SCALE,
        region: roi,
        maxPixels: 1e13,
        crs: EXPORT_CRS,
        fileFormat: 'GeoTIFF'
      });
    }
  });
}

function exportMultiVarSingleYear(targetYear) {
  var keys = ['pr', 'tmmx', 'tmmn', 'pet', 'srad', 'pdsi'];
  for (var i = 0; i < keys.length; i++) {
    var v = keys[i];
    var cfg = VAR_CONFIG[v];
    var colYr = terraclimate.filterDate(targetYear + '-01-01', (targetYear + 1) + '-01-01').select(v);
    var reduced = (cfg.agg === 'sum') ? colYr.sum() : colYr.mean();
    var outImg = reduced.multiply(cfg.scale).toFloat().clip(roi).rename(v + '_' + targetYear);

    Export.image.toDrive({
      image: outImg,
      description: v + '_' + targetYear,
      fileNamePrefix: v + '_' + targetYear,
      folder: DRIVE_FOLDER + '_MultiVar_' + targetYear,
      scale: EXPORT_SCALE,
      region: roi,
      maxPixels: 1e13,
      crs: EXPORT_CRS,
      fileFormat: 'GeoTIFF'
    });
  }
}

if (RUN_MODE === 'monthly') {
  exportMonthlySeries(TARGET_VAR, START_YEAR, END_YEAR);
} else if (RUN_MODE === 'multivar') {
  exportMultiVarSingleYear(END_YEAR);
} else {
  exportAnnualSeries(TARGET_VAR, START_YEAR, END_YEAR);
}
