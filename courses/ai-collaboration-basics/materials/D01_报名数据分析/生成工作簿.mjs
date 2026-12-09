// 课程开发复现脚本。学员使用实际工作簿与资料，不需要运行代码。
import fs from 'node:fs/promises';
import path from 'node:path';
import assert from 'node:assert/strict';
import {FileBlob, Workbook, SpreadsheetFile} from '@oai/artifact-tool';

const sourceDir = process.env.D01_SOURCE_DIR;
const outputDir = process.env.D01_OUTPUT_DIR;
if (!sourceDir || !outputDir) throw new Error('设置D01_SOURCE_DIR与D01_OUTPUT_DIR后运行。');
await fs.mkdir(outputDir, {recursive:true});
const input = JSON.parse(await fs.readFile(path.join(sourceDir,'案例数据.json'),'utf8'));
const records = input.reference.rows;
const last = records.length + 5;
if(process.env.D01_VERIFY_NATIVE){
  const native=await SpreadsheetFile.importXlsx(await FileBlob.load(process.env.D01_VERIFY_NATIVE));
  native.recalculate();
  assert.deepEqual(native.worksheets.getItem('汇总').getRange('B12:F12').values,[[16,1835,148,1687,1]]);
  for(const [sheetName,range,file] of [['汇总','A1:L25','最终_汇总'],['数据与处理',`A1:I${last}`,'最终_原始字段'],['数据与处理',`J5:M${last}`,'最终_处理列'],['汇总','H5:L17','最终_图表']]){
    const image=await native.render({sheetName,range,scale:1.5,format:'png'});
    await fs.writeFile(path.join(outputDir,file+'.png'),new Uint8Array(await image.arrayBuffer()));
  }
  console.log('本机引擎重存后的工作簿：重新导入、重算与两页签渲染完成。');
  process.exit(0);
}
const wb = Workbook.create();
const summary = wb.worksheets.add('汇总');
const detail = wb.worksheets.add('数据与处理');
const font = 'Noto Sans CJK SC';

for (const sheet of [summary,detail]) {
  sheet.showGridLines = false;
  sheet.getRange(sheet===summary?'A1:L25':`A1:M${last}`).format.font = {name:font,size:10,color:'#253448'};
  sheet.getRange(sheet===summary?'A1:L25':`A1:M${last}`).format.verticalAlignment='center';
  sheet.getRange(sheet===summary?'A1:L25':`A1:M${last}`).format.rowHeight=25;
}
summary.tabColor='#29476A';
summary.getRange('A2').values=[['报名款按渠道汇总']];
summary.getRange('A2').format.font={name:font,size:16,bold:true};
summary.getRange('A2:L2').format.borders={bottom:{style:'thin',color:'#AAB8C7'}};
summary.getRange('A3').values=[['按订单日期统计，金额单位：元；缺失金额不计入已知净收']];
summary.getRange('A4').values=[['开始日期']];
summary.getRange('B4').values=[[new Date(input.reference.start+'T00:00:00Z')]];
summary.getRange('D4').values=[['结束日期']];
summary.getRange('E4').values=[[new Date(input.reference.end+'T00:00:00Z')]];
for(const address of ['B4','E4']){
  summary.getRange(address).setNumberFormat('yyyy-mm-dd');
  summary.getRange(address).format.fill='#FFF1CA';
}
summary.getRange('A7:F7').values=[['渠道','金额完整订单','实收金额','退款金额','已知净收','待核金额订单']];
summary.getRange('A8:A12').values=[['社群'],['小红书'],['线下推荐'],['未记录'],['合计']];
const widths=[110,112,105,105,120,130,26,100,100,100,100,100];
for(let col=0;col<widths.length;col++) summary.getRangeByIndexes(0,col,25,1).format.columnWidthPx=widths[col];

detail.getRange('A1').values=[['模拟原始记录与逐行处理']];
detail.getRange('A1').format.font={name:font,size:14,bold:true};
detail.getRange('A2').values=[['来源：课程自制模拟数据，2026-12-01生成，无真实人员信息。']];
detail.getRange('A3').values=[['A:I保留原始字段，J:M为公式；重复订单先核对业务字段一致，再保留首条。']];
detail.getRange('A4').values=[['金额空白为未知，0为确认零值；微信群按给定规则并入社群，空渠道记未记录。']];
detail.getRange('A5:M5').values=[[...input.columns,'渠道归并','首条记录','处理结果','已知净收（元）']];
const typed = records.map(row=>row.map((value,i)=>i===2?new Date(value+'T00:00:00Z'):value));
detail.getRange(`A6:I${last}`).values=typed;
detail.getRange(`C6:C${last}`).setNumberFormat('yyyy-mm-dd');
detail.getRange(`F6:G${last}`).setNumberFormat('#,##0');
detail.getRange(`M6:M${last}`).setNumberFormat('#,##0');
detail.getRange(`F6:G${last}`).format.horizontalAlignment='right';
detail.getRange(`M6:M${last}`).format.horizontalAlignment='right';
detail.getRange(`K6:K${last}`).format.horizontalAlignment='center';
const detailWidths=[85,85,110,105,105,115,115,100,260,100,90,125,130];
for(let col=0;col<detailWidths.length;col++) detail.getRangeByIndexes(0,col,last,1).format.columnWidthPx=detailWidths[col];
detail.freezePanes.freezeRows(5);
detail.freezePanes.freezeColumns(2);
detail.getRange('J6:M6').formulas=[[
  '=IF(D6="","未记录",IF(D6="微信群","社群",D6))',
  '=COUNTIFS($B$6:B6,B6)=1',
  '=IF(K6=FALSE,"重复",IF(OR(C6<汇总!$B$4,C6>汇总!$E$4),"期间外",IF(H6="已取消","取消",IF(NOT(OR(H6="已支付",H6="已退款",H6="部分退款")),"状态待核",IF(OR(NOT(ISNUMBER(F6)),NOT(ISNUMBER(G6))),"金额缺失",IF(OR(F6<0,G6<0,G6>F6),"金额待核","纳入"))))))',
  '=IF(L6="纳入",F6-G6,"")'
]];
detail.getRange(`J6:M${last}`).fillDown();
detail.getRange(`L6:L${last}`).conditionalFormats.add('containsText',{text:'金额缺失',format:{fill:'#FCE5D7',font:{color:'#8C351E',bold:true}}});
detail.getRange(`L6:L${last}`).conditionalFormats.add('containsText',{text:'待核',format:{fill:'#FCE5D7',font:{color:'#8C351E',bold:true}}});

const channel=`'数据与处理'!$J$6:$J$${last}`;
const status=`'数据与处理'!$L$6:$L$${last}`;
summary.getRange('B8:F8').formulas=[[
  `=COUNTIFS(${channel},$A8,${status},"纳入")`,
  `=SUMIFS('数据与处理'!$F$6:$F$${last},${channel},$A8,${status},"纳入")`,
  `=SUMIFS('数据与处理'!$G$6:$G$${last},${channel},$A8,${status},"纳入")`,
  `=SUMIFS('数据与处理'!$M$6:$M$${last},${channel},$A8,${status},"纳入")`,
  `=COUNTIFS(${channel},$A8,${status},"金额缺失")+COUNTIFS(${channel},$A8,${status},"*待核")`
]];
summary.getRange('B8:F11').fillDown();
summary.getRange('B12:F12').formulas=[['=SUM(B8:B11)','=SUM(C8:C11)','=SUM(D8:D11)','=SUM(E8:E11)','=SUM(F8:F11)']];
summary.getRange('B8:F12').setNumberFormat('#,##0');
summary.getRange('B8:F12').format.horizontalAlignment='right';
summary.getRange('A12:F12').format.font={name:font,size:10,bold:true};
summary.getRange('A12:F12').format.borders={top:{style:'thin',color:'#AAB8C7'}};
summary.getRange('A15:B17').values=[['原始记录',null],['期间外',null],['金额缺失',null]];
summary.getRange('D15:E17').values=[['重复记录',null],['已取消',null],['已纳入',null]];
summary.getRange('B15').formulas=[[`=COUNTA('数据与处理'!A6:A${last})`]];
summary.getRange('E15').formulas=[[`=COUNTIFS(${status},"重复")`]];
summary.getRange('B16').formulas=[[`=COUNTIFS(${status},"期间外")`]];
summary.getRange('E16').formulas=[[`=COUNTIFS(${status},"取消")`]];
summary.getRange('B17').formulas=[[`=COUNTIFS(${status},"金额缺失")`]];
summary.getRange('E17').formulas=[[`=COUNTIFS(${status},"纳入")`]];
summary.getRange('A18').values=[['金额完整订单包含全额退款与零元体验；金额缺失订单单独保留待核。']];
summary.getRange('A19').values=[['本表没有渠道曝光量与投入成本，不能计算转化率或投放回报。']];
summary.getRange('A21').values=[['结论与下一步']];
summary.getRange('A21').format.font={name:font,size:12,bold:true};
summary.getRange('A22').formulas=[['="本期已知净收"&E12&"元，金额完整订单"&B12&"笔，待核金额订单"&F12&"笔。"']];
summary.getRange('A23').formulas=[['="社群已知净收"&E8&"元，小红书"&E9&"元，线下推荐"&E10&"元，未记录渠道"&E11&"元。"']];
summary.getRange('A24').formulas=[['=IF(F12>0,"待核金额见明细的金额缺失或待核记录。","金额缺失及待核记录已处理。")&IF(B11>0,"仍有未记录渠道订单。","已纳入订单渠道均已记录。")']];
for(const range of [summary.getRange('A7:F7'),detail.getRange('A5:I5'),detail.getRange('J5:M5')]){
  range.format.fill='#29476A';range.format.font={name:font,size:10,bold:true,color:'#FFFFFF'};
  range.format.horizontalAlignment='center';range.format.rowHeight=30;
  range.format.borders={insideVertical:{style:'thin',color:'#FFFFFF'}};
}
detail.getRange('J5:M5').format.fill='#456C60';
const chart=summary.charts.add('bar',[summary.getRange('A7:A11'),summary.getRange('E7:E11')]);
chart.title='已知净收按渠道比较（元）';chart.titleTextStyle.fontSize=14;chart.titleTextStyle.typeface=font;
chart.hasLegend=false;chart.series.items[0].fill='#43699B';
chart.xAxis={axisType:'textAxis',textStyle:{typeface:font,fontSize:12}};
chart.yAxis={numberFormatCode:'0',numberFormatSourceLinked:false,textStyle:{typeface:font,fontSize:11}};
chart.setPosition('H5','L17');

wb.recalculate();
assert.deepEqual(summary.getRange('B12:F12').values,[[16,1835,148,1687,1]]);
assert.deepEqual(summary.getRange('E8:E11').values,[[595],[547],[446],[99]]);
// 在内存中改原始值并恢复：验证真实重算，且最终原始字段完全恢复。
const checks=[];
detail.getRange('F6').values=[[109]];wb.recalculate();
assert.equal(summary.getRange('E12').values[0][0],1697);checks.push('金额99改109，汇总增加10');
detail.getRange('F6').values=[[99]];
detail.getRange('F17').values=[[0]];wb.recalculate();
assert.deepEqual(summary.getRange('B12:F12').values,[[17,1835,148,1687,0]]);checks.push('缺失金额补真实0，待核变0、完整订单加1、净收不变');
detail.getRange('F17').values=[[null]];
detail.getRange('C23').values=[[new Date('2026-12-07T00:00:00Z')]];wb.recalculate();
assert.equal(summary.getRange('E12').values[0][0],1836);checks.push('12月8日记录改到结束日7日，纳入149元');
detail.getRange('C23').values=[[new Date('2026-12-08T00:00:00Z')]];
wb.recalculate();
assert.deepEqual(summary.getRange('B12:F12').values,[[16,1835,148,1687,1]]);
assert.equal(detail.getRange('F17').values[0][0],null);
const scan=await wb.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A|#NUM!|#NULL!|#SPILL!|#CALC!',options:{useRegex:true,maxResults:30},summary:'D01公式错误扫描'});
await fs.writeFile(path.join(outputDir,'公式扫描.ndjson'),scan.ndjson);
const inspected=await wb.inspect({kind:'table',range:'汇总!A7:F16',include:'values,formulas',tableMaxRows:10,tableMaxCols:6,maxChars:6500});
await fs.writeFile(path.join(outputDir,'汇总检查.ndjson'),inspected.ndjson);
for(const [sheetName,range,file] of [['汇总','A1:L25','汇总预览'],['数据与处理',`A1:I${last}`,'原始字段预览'],['数据与处理',`J5:M${last}`,'处理列预览'],['汇总','H5:L17','渠道净收图']]){
  const preview=await wb.render({sheetName,range,scale:1.5,format:'png'});
  await fs.writeFile(path.join(outputDir,file+'.png'),new Uint8Array(await preview.arrayBuffer()));
}
const output=await SpreadsheetFile.exportXlsx(wb);
await output.save(path.join(outputDir,'报名数据分析.xlsx'));
await fs.writeFile(path.join(outputDir,'计算验证.json'),JSON.stringify({date:'2026-12-01',checks,summary:summary.getRange('A8:F12').values,chartBindings:chart.series.items.map(s=>({values:s.formula,categories:s.categoryFormula})),limits:['图表与公式由本次计算引擎重算，Excel和学员编辑器界面另验']},null,2)+'\n');
const csvLine=row=>row.map(value=>value===null?'':/[",\n]/.test(String(value))?'"'+String(value).replaceAll('"','""')+'"':String(value)).join(',');
for(const [key,label] of [['reference','原始报名表'],['transfer','换周原始报名表']]){
  await fs.writeFile(path.join(sourceDir,label+'.csv'),'\uFEFF'+[input.columns,...input[key].rows].map(csvLine).join('\n')+'\n');
}
console.log(JSON.stringify({outputDir,summary:summary.getRange('B12:F12').values,checks}));
