/**
 * ==============================================================================
 * Script Name   : gee_cropland_mrainland_annual_export.js
 * Category      : 02_gee_cloud_exporters (Google Earth Engine 云端遥感提取 - JS 网页版)
 * Universality  : ★★★ 100% 通用级 (支持任意公开或私有 ImageCollection 逐年按波段 30m/自定义分辨率导出)
 * Summary       : GEE 任意年度分类或连续影像集合 (ImageCollection) 逐年合成与分波段批量导出模板。
 *                 兼容两类 GEE 数据集时间组织方式：
 *                 1. `FILTER_MODE = 'DATE'`     : 按标准时间戳 `filterDate('YYYY-01-01', 'YYYY+1-01-01')` 筛选（如 MODIS/Dynamic World/JRC 水体）；
 *                 2. `FILTER_MODE = 'PROPERTY'` : 按自定义年份属性 `filterMetadata(YEAR_PROPERTY, 'equals', year)` 筛选（如社区共享耕地/CLCD/GLC 集合）。
 *                 自动检测每年影像波段数，逐波段裁剪并创建 Google Drive GeoTIFF 导出任务。
 * ==============================================================================
 */

// ==================== 【用户参数配置区】（修改此处即可导出任意 GEE 影像集） ====================
var COLLECTION_ID   = 'users/your_gee_username/Your_ImageCollection'; // 目标 GEE ImageCollection ID (公开或私有均可)
var ROI_ASSET_ID    = 'users/your_gee_username/study_area_boundary';  // 研究区边界 Asset ID (若画布手绘了 geometry 则优先用手绘框)

var FILTER_MODE     = 'PROPERTY';   // 'PROPERTY' (按整数年份属性筛选) 或 'DATE' (按标准系统日期区间 filterDate 筛选)
var YEAR_PROPERTY   = 'time';       // 当 FILTER_MODE === 'PROPERTY' 时的年份字段名 (常见如 'time' 或 'year')
var COMPOSITE_MODE  = 'max';        // 年内多景合成方式: 'max' (分类最大值/MVC), 'mode' (分类众数), 'mean' (连续均值), 'first'

var START_YEAR      = 1990;
var END_YEAR        = 2020;
var FILE_PREFIX     = 'AnnualExport'; // 导出文件名前缀 -> 生成 <FILE_PREFIX>_<year>_<band>.tif
var EXPORT_SCALE    = 30;             // 导出分辨率 (米，如 Landsat/CLCD 为 30m，MODIS 为 250m/500m)
var EXPORT_CRS      = 'EPSG:4326';
var DRIVE_FOLDER    = 'GEE_Annual_Collection_Exports';
// ============================================================================================

var imgCol = ee.ImageCollection(COLLECTION_ID);
var roi = (typeof geometry !== 'undefined')
  ? geometry
  : ee.FeatureCollection(ROI_ASSET_ID).geometry().bounds();

function getYearlyComposite(year) {
  var sub = (FILTER_MODE === 'DATE')
    ? imgCol.filterDate(year + '-01-01', (year + 1) + '-01-01')
    : imgCol.filterMetadata(YEAR_PROPERTY, 'equals', year);

  var comp;
  if (COMPOSITE_MODE === 'mode') {
    comp = sub.mode();
  } else if (COMPOSITE_MODE === 'mean') {
    comp = sub.mean();
  } else if (COMPOSITE_MODE === 'first') {
    comp = sub.first();
  } else {
    comp = sub.max();
  }

  return comp.set({
    'system:time_start': ee.Date.fromYMD(year, 1, 1).millis(),
    'year': year
  });
}

function exportImageByBands(image, year) {
  var bandNames = image.bandNames();
  var bandCount = bandNames.size().getInfo();
  if (bandCount === 0) {
    print('[跳过] ' + year + ' 年无有效影像波段');
    return;
  }

  for (var b = 0; b < bandCount; b++) {
    var bandName = bandNames.get(b).getInfo();
    var outImg = image.select([bandName]).clip(roi);
    var fileName = FILE_PREFIX + '_' + year + '_' + bandName;

    Export.image.toDrive({
      image: outImg,
      description: fileName,
      folder: DRIVE_FOLDER,
      fileNamePrefix: fileName,
      region: roi,
      scale: EXPORT_SCALE,
      crs: EXPORT_CRS,
      maxPixels: 1e13,
      fileFormat: 'GeoTIFF'
    });
    print('  -> 已创建导出任务: ' + fileName);
  }
}

for (var year = START_YEAR; year <= END_YEAR; year++) {
  try {
    var yearlyImg = getYearlyComposite(year);
    exportImageByBands(yearlyImg, year);
  } catch (err) {
    print('[错误] 年份 ' + year + ': ' + err.toString());
  }
}

Map.centerObject(roi, 5);
print('=== 全部年份 (' + START_YEAR + '-' + END_YEAR + ') 任务已创建，请在右侧 Tasks 标签页运行 ===');
