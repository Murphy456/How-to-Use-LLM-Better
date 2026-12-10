"""Verify the 16 authored chapters against the agreed material coverage."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import unquote,urlsplit
import json,re,sys
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'scripts'))
from build_series import load_series,lesson_route

F='courses/ai-foundations/materials/'
B='courses/ai-collaboration-basics/materials/'
EXPECTED={
 ('ai-foundations','how-ai-works'):[F+'读书交流连续便签.md'],
 ('ai-foundations','models-and-tools'):[F+'读书交流连续便签.md'],
 ('ai-foundations','choose-an-entry'):[F+'读书交流连续便签.md'],
 ('ai-foundations','inputs-and-dialogue'):[F+'读书交流连续便签.md'],
 ('ai-foundations','files-and-checks'):[B+'B01_旧书交换海报/海报工作台.html'],
 ('ai-foundations','first-practice'):[F+'起步练习与自检.md'],
 ('ai-collaboration-basics','method'):[B+'B02_排查与改稿/01_问题与用途变化.md',B+'B02_排查与改稿/02_参考诊断.md',B+'B02_排查与改稿/调整后.png'],
 ('ai-collaboration-basics','writing'):[B+'W01_一页说明/01_原资料与任务.md',B+'W01_一页说明/02_事实表与示范.md',B+'W01_一页说明/参考成果/活动到场说明_教学错误样例.pdf',B+'W01_一页说明/参考成果/活动到场说明_参考定稿.pdf'],
 ('ai-collaboration-basics','teaching'):[B+'W02_教师组卷/01_任务资料.md',B+'W02_教师组卷/02_来源索引.md',B+'W02_教师组卷/参考成果/一元一次方程_练习卷.pdf',B+'W02_教师组卷/参考成果/第6题_错误与修订.pdf',B+'W02_教师组卷/参考成果/一元一次方程_答案与解析.pdf'],
 ('ai-collaboration-basics','data'):[B+'D01_报名数据分析/原始报名表.csv',B+'D01_报名数据分析/参考成果/渠道净收图.png',B+'D01_报名数据分析/04_错误与修订.md'],
 ('ai-collaboration-basics','presentation'):[B+'P01_客服试行汇报/01_原始资料与任务.md',B+'P01_客服试行汇报/计时记录.csv',B+'P01_客服试行汇报/参考成果/客服试行汇报.pdf',B+'P01_客服试行汇报/参考成果/修改前_第2页.png',B+'P01_客服试行汇报/参考成果/修改后_第2页.png'],
 ('ai-collaboration-basics','image'):[B+'I01_烘焙店宣传图/素材/候选A_暖色含杯.jpg',B+'I01_烘焙店宣传图/素材/候选B_冷色俯拍.jpg',B+'I01_烘焙店宣传图/素材/选定素材_移除杯子.jpg',B+'I01_烘焙店宣传图/参考成果/竖版_修改前.jpg',B+'I01_烘焙店宣传图/参考成果/横版_门店屏.jpg'],
 ('ai-collaboration-basics','video'):[B+'V01_烘焙店短视频/02_脚本与分镜.md',B+'V01_烘焙店短视频/参考成果/sample.mp4',B+'V01_烘焙店短视频/参考成果/bakery.mp4',B+'V01_烘焙店短视频/素材/轻音乐.ogg',B+'V01_烘焙店短视频/参考成果/修改前_17秒.png',B+'V01_烘焙店短视频/参考成果/修改后_17秒.png'],
 ('ai-collaboration-basics','agent'):[B+'A01_活动资料整理/过程/03_摘要_补读前.md',B+'A01_活动资料整理/过程/02_读取覆盖_补读前.csv',B+'A01_活动资料整理/input/03_外来便签.md',B+'A01_活动资料整理/过程/04_读取覆盖_补读后.csv'],
 ('ai-collaboration-basics','api'):[B+'A02_读书会API/GPT模拟任务说明.md',*[B+'A02_读书会API/证据/模拟_'+n+'.json' for n in ('01','02','03','04','05','06')]],
 ('ai-collaboration-basics','practice'):[B+'X01_独立迁移/01_新任务资料.md',B+'X01_独立迁移/02_本人记录.md',B+'X01_独立迁移/03_完成后核验.md',B+'X01_独立迁移/新原始数据.csv']
}

class Page(HTMLParser):
 def __init__(self,text):
  super().__init__();self.links=[];self.details=[];self.closed=0;self.embeds=[];self.feed(text)
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if tag=='details':
   opened='open' in a;self.details.append(opened)
   if not opened:self.closed+=1
  for key in ('href','src','data'):
   if a.get(key):self.links.append(a[key])
  if tag in ('img','video','audio','object','iframe'):
   self.embeds.append({'tag':tag,'closed_reference':any(not opened for opened in self.details),'source':a.get('src') or a.get('data'),'autoplay':'autoplay' in a,'preload':a.get('preload')})
 def handle_endtag(self,tag):
  if tag=='details' and self.details:self.details.pop()


def check():
 series,courses=load_series(ROOT);rows=[];errors=[];out=ROOT/'dist'
 registered={r['source']:r['route'] for c in courses for r in c['resources_data']}
 for course in courses:
  for unit in course['modules']:
   key=(course['slug'],unit['slug'])
   if key not in EXPECTED:continue
   source=ROOT/unit['source'];raw=source.read_text();refs=[]
   for match in re.finditer(r'\{\{include:([^\n}]+)\}\}|!\[[^\n\]]*\]\(([^\n)]+)\)',raw):
    value=match[1] or match[2];path=(source.parent/unquote(urlsplit(value).path)).resolve()
    if not path.is_relative_to(ROOT):continue
    headings=re.findall(r'^## (.+)$',raw[:match.start()],re.M)
    refs.append({'source':path.relative_to(ROOT).as_posix(),'fragment':unquote(urlsplit(value).fragment),'step':headings[-1] if headings else '章首'})
   missing=set(EXPECTED[key])-{ref['source'] for ref in refs}
   if missing:errors.append(unit['title']+'缺少随文资料：'+','.join(sorted(missing)))
   page_info=[]
   for deck in (False,True):
    route=lesson_route(course,unit,deck);path=out/route;text=path.read_text();parsed=Page(text)
    destinations=set()
    for link in parsed.links:
     value=urlsplit(link)
     if not value.scheme and not value.netloc:destinations.add((path.parent/unquote(value.path)).resolve())
    for origin in EXPECTED[key]:
     if (out/registered[origin]).resolve() not in destinations:errors.append(route+'缺少实际资料入口：'+origin)
    if '{{include:' in text:errors.append(route+'引用未展开')
    for item in parsed.embeds:
     if item['tag'] in ('video','audio') and (item['autoplay'] or item['preload']!='none'):errors.append(route+'音视频不应自动播放或整片预载')
    page_info.append({'route':route,'folded_reference_count':parsed.closed,'embedded_media':parsed.embeds})
   rows.append({'course':course['title'],'chapter':unit['title'],'number':unit['number'],'source':unit['source'],'in_place_sources_and_steps':refs,'pages':page_info})
 if len(rows)!=16:errors.append('应覆盖16章，实际'+str(len(rows)))
 report={'chapters_checked':len(rows),'chapters':rows,'errors':errors,'scope':'逐章来源与步骤、静态展开、正文/课件和媒体属性检查；不代替浏览器操作或真人学习效果验证'}
 target=ROOT/'docs/verification/inline-rollout/coverage.json';target.parent.mkdir(parents=True,exist_ok=True);target.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
 return report

if __name__=='__main__':
 r=check();print(json.dumps({'chapters_checked':r['chapters_checked'],'errors':r['errors'],'scope':r['scope']},ensure_ascii=False));raise SystemExit(bool(r['errors']))
