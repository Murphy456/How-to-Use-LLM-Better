"""Check built learner behavior, provenance, links and migration integrity."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import unquote,urlsplit
import hashlib,json,re
from build_series import ROOT,load_series,lesson_route
from reading import outline

class Document(HTMLParser):
    def __init__(self,text):
        super().__init__();self.ids=set();self.links=[];self.visible=[];self.ignore=0;self.data_depth=0;self.feed(text)
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=='section' and (self.data_depth or 'data-preview' in a.get('class','').split()):self.data_depth+=1
        if a.get('id'):self.ids.add(a['id'])
        for key in ('href','src','poster','xlink:href') + (('data',) if tag=='object' else ()):
            if a.get(key):self.links.append(a[key])
        if tag in ('script','style','pre','code'):self.ignore+=1
        if not self.ignore and not self.data_depth:
            for key in ('aria-label','alt','title'):
                if a.get(key):self.visible.append(a[key])
    def handle_endtag(self,tag):
        if tag=='section' and self.data_depth:self.data_depth-=1
        if tag in ('script','style','pre','code'):self.ignore=max(0,self.ignore-1)
    def handle_data(self,data):
        if not self.ignore and not self.data_depth:self.visible.append(data)

def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()

def check(root=ROOT,output=None):
    root=Path(root).resolve();out=Path(output).resolve() if output else root/'dist'
    errors=[];links=0;anchors=0;series,courses=load_series(root)
    def error(message):errors.append(message)
    manifest_path=out/'build-manifest.json'
    if not manifest_path.exists():return {'errors':['尚未构建系列页面']}
    manifest=json.loads(manifest_path.read_text())
    for path,expected in manifest['sources'].items():
        file=root/path
        if not file.is_file() or digest(file)!=expected:error('来源修改后尚未重建：'+path)
    for path,expected in manifest['outputs'].items():
        file=out/path
        if not file.is_file() or digest(file)!=expected:error('构建产物缺失或已改变：'+path)
    parsed={p.resolve():Document(p.read_text(encoding='utf-8')) for p in out.rglob('*.html')}
    def resolve(path,url):
        u=urlsplit(url)
        if u.scheme or u.netloc:return None,u
        if u.path.startswith('/'):
            base=series.get('base_path','/')
            if not u.path.startswith(base):return out/'__invalid_base_path__',u
            target=out/unquote(u.path[len(base):])
        else:target=(path.parent/unquote(u.path)).resolve() if u.path else path
        if target.is_dir():target=target/'index.html'
        return target,u
    for path,document in parsed.items():
        for url in document.links:
            target,parts=resolve(path,url)
            if target is None:continue
            links+=1
            if not target.is_file():error(str(path.relative_to(out))+': 目标不存在 '+url);continue
            if parts.fragment and target in parsed:
                anchors+=1
                if unquote(parts.fragment) not in parsed[target].ids:error(str(path.relative_to(out))+': 锚点不存在 '+url)
        visible=' '.join(document.visible)
        if re.search(r'(?<![A-Za-z0-9_/])(?:G00|P00|[BWIDPVAXML]\d{2}|T[1-4])(?:\.\d{2})?(?![A-Za-z0-9_/])',visible):
            error(str(path.relative_to(out))+': 可见内部标识')
    reachable=set();pending=[(out/'index.html').resolve()]
    while pending:
        path=pending.pop()
        if path in reachable or path not in parsed:continue
        reachable.add(path)
        for url in parsed[path].links:
            target,_=resolve(path,url)
            if target in parsed:pending.append(target)
    for course in courses:
        if (out/f"courses/{course['slug']}/index.html").resolve() not in reachable:error('课程介绍不可达：'+course['slug'])
        for unit in course['modules']:
            for deck in (False,True):
                page=(out/lesson_route(course,unit,deck)).resolve()
                if page not in reachable:error('正文或课件不可达：'+unit['title'])
            source=root/unit['source'];text=source.read_text()
            if not re.search(r'^# '+re.escape(unit['title'])+'$',text,re.M):error('正文与目录名称不一致：'+unit['title'])
            if unit.get('sections'):
                if [h['title'] for h in outline(text) if h['level']==2]!=[s['title'] for s in unit['sections']]:error('小节不一致：'+unit['title'])
                if sum(s['minutes'] for s in unit['sections'])!=unit['planned_minutes']:error('教学预算不一致：'+unit['title'])
        for resource in course['resources_data']:
            if not (out/resource['route']).is_file():error('公开资料缺失：'+resource['source'])
    compat=json.loads((out/'compatibility.json').read_text()) if (out/'compatibility.json').exists() else []
    count_legacy=0
    for item in compat:
        alias=out/item['old'];destination=out/item['target'].split('#')[0]
        if not alias.is_file() or not destination.is_file():error('兼容入口缺失：'+item['old']);continue
        for anchor in item['anchors']:
            count_legacy+=1
            page=destination if anchor['mode']=='exact' else alias
            if anchor['id'] not in parsed[page.resolve()].ids:error('旧锚点没有去向：'+item['old']+'#'+anchor['id'])
    binary=0
    if series.get('compatibility'):
        baseline=json.loads((root/series['compatibility']).read_text())
        for entry in baseline['entries']:
            if not entry['target'] or entry['batch']=='generated':continue
            target=root/entry['target']
            if not target.exists():error('迁移资源丢失：'+entry['target']);continue
            if target.suffix.lower() in ('.png','.jpg','.jpeg','.pdf','.docx','.pptx','.xlsx','.mp4','.ogg','.wav','.webp'):
                binary+=1
                if digest(target)!=entry['sha256']:error('未计划修改的二进制变化：'+entry['target'])
        expected=sum(len(v) for v in baseline['legacy_anchors'].values())
        if count_legacy!=expected:error(f'旧锚点清单未全部核验：{count_legacy}/{expected}')
    for path in out.rglob('*'):
        rel=path.relative_to(out).parts
        if path.is_file() and (rel[0] in ('docs','tests','scripts') or path.suffix in ('.py','.mjs')):error('维护来源混入发布：'+str(path.relative_to(out)))
    return {'courses':len(courses),'chapters':sum(len(c['modules']) for c in courses),'html_pages':len(parsed),'links_checked':links,'anchors_checked':anchors,'legacy_anchors_checked':count_legacy,'unchanged_binary_files':binary,'errors':errors,'scope':'站点、资源与迁移检查；不代替真人学习效果验证'}

if __name__=='__main__':
    report=check();path=ROOT/'docs/verification/ai-collaboration-basics/series-validation.json';path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');print(json.dumps(report,ensure_ascii=False,indent=2));raise SystemExit(bool(report['errors']))
