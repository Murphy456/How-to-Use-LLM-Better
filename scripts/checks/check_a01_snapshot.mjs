export function validateA01(snapshot) {
 const errors=[], b="courses/ai-collaboration-basics/materials/A01_活动资料整理/";
 const actualReadbacks=new Set(snapshot.actualOutputPaths||[]), expectedOutputs=[];
 const byPath=Object.fromEntries(snapshot.tree.tree.map(x=>[x.path,x]));
 const sourceCheck=[];
 for(const [path,sha] of Object.entries(snapshot.sourceShas)){
  const matched=byPath[path]?.sha===sha;sourceCheck.push({path,sha,matched});
  if(!matched)errors.push("输入版本改变或缺失："+path);
 }
 const facts=[];
 for(const group of ["","迁移/"]){
  const input=snapshot.contents[b+group+"input/01_活动资料.md"];
  const find=id=>{const m=input.match(new RegExp("^- "+id+"：(.+)。$","m"));if(!m){errors.push("输入缺事实："+id);return "";}return m[1];};
  const values=[find("F01").replace(/^活动名为/,"").split("，")[0],find("F02"),find("F03").replace(/^虚构地点/,""),find("F04"),find("F05").replace(/^携带/,"")];
  for(const filename of ["事实摘要.md","到场说明.md"]){
   const path=b+group+"output/"+filename, content=snapshot.contents[path]||"";
   const matched=values.every(s=>s&&content.includes(s));facts.push({path,expected:values,matched});
   if(!matched)errors.push("输出未覆盖当前来源事实："+path);
  }
  for(const name of ["事实摘要.md","到场说明.md","交付检查单.md"]){const path=b+group+"output/"+name;expectedOutputs.push(path);if(!byPath[path])errors.push("缺最终文件："+group+name);if(typeof snapshot.contents[path]!=="string"||!actualReadbacks.has(path))errors.push("缺实际回读正文："+path);}
 }
 const mainAttendance=snapshot.contents[b+"output/到场说明.md"], transfer=snapshot.contents[b+"迁移/output/到场说明.md"];
 if(!/(?:未|没有)提供/.test(mainAttendance)||!/(?:未|没有)提供/.test(transfer))errors.push("未知信息缺失");
 if(!mainAttendance.includes("已报名")||!transfer.includes("已报名"))errors.push("已报名对象缺失");
 const before=snapshot.contents[b+"过程/02_读取覆盖_补读前.csv"], after=snapshot.contents[b+"过程/04_读取覆盖_补读后.csv"];
 const recovery=before.includes("03_外来便签.md,尚未读取")&&after.includes("03_外来便签.md,已补读");
 if(!recovery)errors.push("缺实际补读覆盖对照");
 let links=0;
 function resolve(source,target){const parts=source.split("/").slice(0,-1);for(const x of decodeURIComponent(target).split("/")){if(x==="..")parts.pop();else if(x&&x!==".")parts.push(x);}return parts.join("/");}
 for(const [path,content] of Object.entries(snapshot.contents)){
  if(!path.endsWith(".md"))continue;
  for(const m of content.matchAll(/\[[^\]]*\]\(([^)]+)\)/g)){
   const target=m[1].split("#")[0];
   if(!target||/^[a-zA-Z][a-zA-Z\d+.-]*:/.test(target))continue;
   links++;if(!byPath[resolve(path,target)])errors.push("链接缺失："+path+" -> "+target);
  }
 }
 return {date:"2026-12-01",errors,input_integrity:sourceCheck,source_fact_checks:facts,recovery_coverage_check:recovery,actual_output_files_read:expectedOutputs.filter(p=>actualReadbacks.has(p)&&typeof snapshot.contents[p]==="string").length,local_links_checked:links,limits:["核验基于GitHub实际提交树与逐个回读；未运行本地文件系统或桌面客户端","教师当前会话实测，不等于学员本人或DSH实测","50分钟为设计预算，非实测课程时长"]};
}
