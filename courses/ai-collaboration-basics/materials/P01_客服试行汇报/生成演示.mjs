// 课程开发复现。学员使用PPTX和原资料，不要求运行代码。
import fs from 'node:fs/promises';
import path from 'node:path';
import assert from 'node:assert/strict';
import {pathToFileURL} from 'node:url';
import {FileBlob,Presentation,PresentationFile} from '@oai/artifact-tool';

const sourceDir=process.env.P01_SOURCE_DIR,workspaceDir=process.env.P01_WORKSPACE;
if(!sourceDir||!workspaceDir)throw new Error('设置P01_SOURCE_DIR与P01_WORKSPACE。');
const outputDir=path.join(workspaceDir,'output'),stageDir=path.join(workspaceDir,'draft');
await fs.mkdir(outputDir,{recursive:true});await fs.mkdir(stageDir,{recursive:true});
const data=JSON.parse(await fs.readFile(path.join(sourceDir,'案例数据.json'),'utf8')).reference;
assert.equal(data.direct+data.modified+data.discarded,data.consultations);
assert.equal(data.reasons.reduce((sum,row)=>sum+row[1],0),data.discarded);
const font='Noto Sans CJK SC',ink='#20344F',muted='#52657A',accent='#416C94';
const ppt=Presentation.create({slideSize:{width:1280,height:720}});
const notes=note=>'本页全部业务数字来自课程自制模拟资料。'+note;

function text(slide,name,value,left,top,width,height,size='22pt',bold=false,color=ink){
 const shape=slide.shapes.add({geometry:'textbox',name,position:{left,top,width,height},fill:'none',line:{style:'solid',fill:'none',width:0}});
 shape.text=value;shape.text.style={typeface:font,fontSize:size,bold,color,alignment:'left',verticalAlignment:'middle',insets:0,autoFit:'none'};
 return shape;
}
function slide(title,index){
 const page=ppt.slides.add();page.background.fill='#FFFFFF';
 text(page,'headline',title,72,54,1136,88,'32pt',true);
 text(page,'simulation-note',`教学模拟资料  ${index} / 5`,72,660,1136,30,'13pt',false,muted);
 return page;
}
async function imageBytes(filename){const value=await fs.readFile(filename);return value.buffer.slice(value.byteOffset,value.byteOffset+value.byteLength);}

const cover=ppt.slides.add();cover.background.fill='#FFFFFF';
cover.images.add({blob:await imageBytes(path.join(sourceDir,'素材/办公桌示意.jpg')),contentType:'image/jpeg',fit:'cover',position:{left:760,top:0,width:520,height:720}});
text(cover,'cover-title','客服知识库\n内部试行复盘',72,182,620,182,'40pt',true);
text(cover,'cover-scope',`${data.staff}名客服，${data.days}天，${data.consultations}条咨询`,72,404,620,64,'22pt');
text(cover,'cover-period',data.period,72,490,620,42,'18pt',false,muted);
text(cover,'cover-note','教学模拟资料，封面为AI示意图',72,652,620,32,'13pt',false,muted);
cover.speakerNotes.text=notes('来源F-P01-A：试行范围与日期。封面为本次生成的静物示意，不是试行现场照片。');

const outcomes=slide(`${data.direct}条建议回答可以直接使用`,2);
text(outcomes,'outcome-scope',`${data.consultations}条咨询，均经客服逐条确认`,72,151,1136,48,'21pt',false,muted);
const chart=outcomes.charts.add('bar',{
 position:{left:72,top:228,width:720,height:368},
 categories:['直接可用','修改后使用','弃用'],
 series:[{name:'咨询条数',values:[data.direct,data.modified,data.discarded],fill:accent}],
 barOptions:{direction:'column',grouping:'clustered',gapWidth:125},hasLegend:false,
 dataLabels:{showValue:true,position:'outEnd',textStyle:{typeface:font,fontSize:'22pt',bold:true,fill:ink}},
 xAxis:{textStyle:{typeface:font,fontSize:'17pt',fill:ink}},
 yAxis:{min:0,max:40,majorUnit:10,numberFormatCode:'0',textStyle:{typeface:font,fontSize:'17pt',fill:muted},majorGridlines:{style:'solid',fill:'#DCE4EC',width:1}},
 chartLine:{style:'solid',fill:'none',width:0},plotAreaLine:{style:'solid',fill:'none',width:0}
});
const ratio=(100*data.direct/data.consultations).toFixed(1);
text(outcomes,'direct-ratio',ratio+'%',884,264,320,104,'48pt',true,accent);
text(outcomes,'ratio-definition','直接可用比例',884,376,320,58,'22pt');
text(outcomes,'ratio-denominator',`${data.direct} / ${data.consultations}条咨询`,884,449,320,52,'18pt',false,muted);
outcomes.speakerNotes.text=notes('来源F-P01-A：38+16+6=60，38/60约63.3%。直接可用指客服确认后无需修改，不代表自动对外发送。图表为可编辑原生对象。');

const issues=slide(`${data.discarded}条弃用集中在三类问题`,3);
const table=issues.tables.add({rows:4,columns:3,left:72,top:220,width:1136,height:320,columnWidths:[350,150,636],values:[['问题','条数','建议处理'],...data.reasons]});
table.borders.assign({style:'solid',fill:'#D9E1E9',width:1});
for(let row=0;row<4;row++)for(let col=0;col<3;col++){
 const cell=table.getCell(row,col);cell.fill=row===0?ink:'#FFFFFF';
 cell.text.style={typeface:font,fontSize:'22pt',color:row===0?'#FFFFFF':ink,bold:row===0,alignment:col===1?'center':'left',verticalAlignment:'middle'};
}
text(issues,'issue-scope','处理办法是下一轮建议，尚未执行',72,578,1136,50,'20pt',false,muted);
issues.speakerNotes.text=notes('来源F-P01-B：弃用原因3、2、1条，合计6。建议处理由本次汇报提出，不写成已经完成的结果。');

const timing=slide(`${data.timed_samples}条计时样本平均少用${data.before_minutes-data.after_minutes}分钟`,4);
text(timing,'timing-context','单条咨询平均用时',72,167,1136,52,'22pt',false,muted);
text(timing,'before-label','原方式',72,272,450,56,'22pt');
text(timing,'before-time',`${data.before_minutes}分钟`,72,343,450,118,'60pt',true);
text(timing,'after-label','建议辅助后',680,272,450,56,'22pt');
text(timing,'after-time',`${data.after_minutes}分钟`,680,343,450,118,'60pt',true,accent);
text(timing,'timing-limit',`${data.consultations}条咨询没有全量计时，尚不能推算团队总节省`,72,551,1136,70,'21pt',false,muted);
timing.speakerNotes.text=notes('来源F-P01-A计时补充：单独计时8条，平均8分钟降到5分钟，平均差3分钟。样本不足以推算全部60条或团队总工时。');

const proposal=slide('建议先修订条款，再试行一周',5);
const hours=data.reviewers*data.hours_each;
text(proposal,'request-hours',`申请${hours}个工时`,72,205,1136,112,'44pt',true,accent);
text(proposal,'hours-detail',`${data.reviewers}位同事各${data.hours_each}小时核对内容`,72,341,1136,64,'24pt');
text(proposal,'trial-boundary',`范围仍为${data.staff}名客服，所有回复人工确认`,72,440,1136,68,'24pt');
text(proposal,'next-record','下一轮逐条记录可用性，并补齐计时样本',72,548,1136,68,'21pt',false,muted);
proposal.speakerNotes.text=notes('来源F-P01-C：申请2位同事各2小时，共4工时，建议继续一周内部试行。待负责人确认，不是已经获准的安排。');

// 保留清楚标注的教学错误图，再恢复正确图表后导出完整参考。
chart.series.getItemAt(0).values=[data.direct,data.modified,8];
const label=outcomes.shapes.items.find(s=>s.name==='simulation-note');
label.text='教学错误样例，供核对原始资料';
await fs.writeFile(path.join(stageDir,'修改前_第2页.png'),new Uint8Array(await (await ppt.export({slide:outcomes,format:'png',scale:1})).arrayBuffer()));
chart.series.getItemAt(0).values=[data.direct,data.modified,data.discarded];
label.text='教学模拟资料  2 / 5';
for(let i=0;i<ppt.slides.items.length;i++){
 const png=await ppt.export({slide:ppt.slides.items[i],format:'png',scale:1});
 await fs.writeFile(path.join(stageDir,`slide-${i+1}.png`),new Uint8Array(await png.arrayBuffer()));
}
const candidatePath=path.join(stageDir,'candidate.pptx');
await (await PresentationFile.exportPptx(ppt)).save(candidatePath);
const skillDir='/home/agent/.codex/skills/builtins/presentations';
const {finalizePresentation}=await import(pathToFileURL(path.join(skillDir,'container_tools/artifact_tool_utils.mjs')).href);
const finalPath=path.join(outputDir,process.env.P01_FINAL_NAME||'客服试行汇报_v1.pptx');
const finalized=await finalizePresentation({
 workspaceDir,candidatePath,finalPath,pythonExecutable:process.env.CODEX_PRIMARY_RUNTIME_PYTHON,
 integrityValidatorPath:path.join(skillDir,'container_tools/inspect_presentation_package_integrity.py'),
 layoutValidatorPath:path.join(skillDir,'container_tools/inspect_presentation_layout_geometry.py'),
 layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-bullet-geometry','--validate-heading-fit','--require-native-table-slide','3'],
 explicitTotalSlideCount:5,requiredNativeTableOwnerSlides:[3],requiredNativeChartOwnerSlides:[2],
 materializeLiteralChartWorkbooks:true,fontPolicy:{basis:'design',families:[font]},verifyArtifactToolImport:true,
 receiptPath:path.join(workspaceDir,'validation.json')
});
// 从实际定稿重开，改一个数字并另存试改副本，不把临时值交成业务定稿。
const reopened=await PresentationFile.importPptx(await FileBlob.load(finalPath));
const hoursShape=reopened.slides.items[4].shapes.items.find(s=>s.name==='request-hours');
assert.ok(hoursShape,'实际PPTX中的可编辑工时文字存在');
hoursShape.text.replace('申请4个工时','申请6个工时');
const testPath=path.join(stageDir,'数字试改_仅验证编辑性.pptx');
await (await PresentationFile.exportPptx(reopened)).save(testPath);
const checked=await PresentationFile.importPptx(await FileBlob.load(testPath));
assert.ok(checked.slides.items[4].shapes.items.some(s=>s.text.toString().includes('申请6个工时')));
console.log(JSON.stringify({finalPath,ratio,editRoundtrip:'实际PPTX改4为6，另存并重开验证；定稿仍为4',validation:finalized}));
