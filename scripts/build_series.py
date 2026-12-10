"""Build a registered series from explicit sources; no network or model calls."""
from pathlib import Path
from urllib.parse import urlsplit, unquote, quote
from html.parser import HTMLParser
import html
import hashlib
import json
import os
import re
import shutil
import subprocess
from course_text import visible_names
from terminology import Terminology
from reading import outline, number_headings
from materials import Materials

ROOT=Path(__file__).resolve().parents[1]
H=html.escape

def html_ids(markup):
    class IDs(HTMLParser):
        def __init__(self):super().__init__();self.ids=set()
        def handle_starttag(self,tag,attrs):
            value=dict(attrs).get('id')
            if value:self.ids.add(value)
    parser=IDs();parser.feed(markup)
    return parser.ids

def old_heading(text):
    clean=visible_names(text).strip()
    return re.sub(r'(?<![A-Za-z0-9])(?:[A-Z]\d{2})(?:\.\d{2})?[：: ]*', '', clean)

def read_json(path):
    return json.loads(path.read_text(encoding='utf-8'))

def inside(root,path):
    resolved=(root/path).resolve()
    if not resolved.is_relative_to(root.resolve()):
        raise ValueError('路径超出来源目录：'+str(path))
    return resolved

def load_series(root):
    series=read_json(root/'series.json')
    if series.get('schema_version')!=1:raise ValueError('不支持的系列数据版本')
    courses=[];slugs=set()
    for entry in series['courses']:
        path=inside(root,entry);course=read_json(path)
        slug=course.get('slug','')
        if not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*',slug) or slug in slugs:raise ValueError('课程标识无效或重复：'+slug)
        slugs.add(slug)
        if course.get('status') not in ('published','draft'):raise ValueError('课程状态无效：'+slug)
        if course['status']!='published':continue
        for field in ('title','summary','level','topics','audience','prerequisites','outcomes','updated_at'):
            if not course.get(field):raise ValueError('课程缺少信息：'+field)
        catalog=read_json(inside(root,str(path.parent.relative_to(root)/course['catalog'])))
        if catalog.get('schema_version')!=2:raise ValueError('不支持的章节目录版本')
        units=catalog['modules']
        if catalog.get('titles_from_source'):
            for unit in units:
                headings=outline(inside(root,unit['source']).read_text(encoding='utf-8'))
                titles=[h['title'] for h in headings if h['level']==1]
                if len(titles)!=1:raise ValueError('每章正文需要一个一级标题：'+unit['source'])
                unit['title']=titles[0]
                sections=[h['title'] for h in headings if h['level']==2]
                budgets=unit.get('sections',[])
                if budgets and len(budgets)!=len(sections):raise ValueError('小节数改变，请同步教学预算条目：'+unit['source'])
                for budget,title in zip(budgets,sections):budget['title']=title
        for number,unit in enumerate(units,1):unit['number']=number
        if not units:raise ValueError('已发布课程没有章节')
        ids={u['id'] for u in units};unit_slugs=[u['slug'] for u in units]
        if len(ids)!=len(units) or len(set(unit_slugs))!=len(units):raise ValueError('章节标识重复')
        for unit in units:
            if not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*',unit['slug']):raise ValueError('章节地址无效')
            if any(x not in ids for x in unit.get('prerequisites',[])):raise ValueError('章节前置引用不存在')
            if not inside(root,unit['source']).is_file():raise ValueError('正文来源不存在：'+unit['source'])
        def visit(key,trail):
            if key in trail:raise ValueError('章节前置引用形成循环')
            for prerequisite in next(u for u in units if u['id']==key).get('prerequisites',[]):visit(prerequisite,trail|{key})
        for key in ids:visit(key,set())
        resources=read_json(inside(root,str(path.parent.relative_to(root)/course['resources'])))['resources']
        for resource in resources:
            if not inside(root,resource['source']).is_file():raise ValueError('资料来源不存在：'+resource['source'])
            inside(root,resource['route'])
        published_sources={inside(root,r['source']) for r in resources}
        for unit in units:
            required=([unit['task']] if unit.get('task') else [])+[item['source'] for item in unit.get('supplements',[])]
            for source in required:
                if not inside(root,source).is_file() or inside(root,source) not in published_sources:
                    raise ValueError('必需任务或补充资料没有公开来源：'+source)
        for field in ('start_unit','guide_unit'):
            if course.get(field) and course[field] not in unit_slugs:raise ValueError('课程入口章节不存在：'+field)
        course={**course,'modules':units,'resources_data':resources,'root':path.parent}
        courses.append(course)
    if not courses:raise ValueError('至少需要一门已发布课程')
    if series.get('concept_guide') and not series.get('glossary'):raise ValueError('概念导读需要共享术语库')
    glossary=Terminology(root,series['glossary']) if series.get('glossary') else None
    if glossary:
        sources=[inside(root,u['source']) for c in courses for u in c['modules']]
        sources += [inside(root,r['source']) for c in courses for r in c['resources_data']]
        if series.get('concept_guide'):
            guide=inside(root,series['concept_guide'])
            if not guide.is_file():raise ValueError('概念导读来源不存在')
            sources.append(guide)
        glossary.validate_sources(sources)
    for course in courses:
        guide=course.get('guide_course')
        if guide and (guide==course['slug'] or not any(c['slug']==guide for c in courses)):
            raise ValueError('先导课必须引用另一门已发布课程：'+guide)
    if series.get('foundation_course') and not any(c['slug']==series['foundation_course'] for c in courses):
        raise ValueError('系列先导入口必须引用已发布课程')
    validate_output_routes(root,series,courses)
    return series,courses

def relative(destination,current):
    return Path(os.path.relpath(destination,Path(current).parent)).as_posix()

def render(markdown):
    return subprocess.run(['pandoc','--from=gfm','--to=html5','--wrap=none'],input=markdown,text=True,capture_output=True,check=True).stdout

def lesson_route(course,unit,deck=False):
    return f"courses/{course['slug']}/{'slides' if deck else 'lessons'}/{unit['slug']}/index.html"

def legacy_owner(series,courses):
    slug=series.get('legacy_course_slug')
    owner=next((course for course in courses if course['slug']==slug),None)
    if owner is None:raise ValueError('请明确旧入口所属的已发布课程')
    return owner

def validate_output_routes(root,series,courses):
    destinations={}
    def claim(route,source,shared=False):
        if not route or Path(route).is_absolute() or '..' in Path(route).parts:
            raise ValueError('发布地址必须是站点内相对路径：'+route)
        for known,previous in destinations.items():
            if route==known:
                if shared and previous==source:return
                raise ValueError('发布地址冲突：'+route)
            if Path(route) in Path(known).parents or Path(known) in Path(route).parents:
                raise ValueError('发布文件和目录冲突：'+route)
        destinations[route]=source
    for route in ('index.html','courses/index.html','about/index.html','author/index.html','sitemap.xml','build-manifest.json','compatibility.json','.nojekyll','assets/series.css','assets/series.js'):
        claim(route,'generated:'+route)
    if series.get('glossary'):claim('glossary/index.html','generated:glossary')
    if series.get('concept_guide'):claim('glossary/guide/index.html','generated:concept-guide')
    for course in courses:
        for route in (f"courses/{course['slug']}/index.html",f"courses/{course['slug']}/materials/index.html"):
            claim(route,'generated:'+route)
        for unit in course['modules']:
            for deck in (False,True):
                route=lesson_route(course,unit,deck);claim(route,'generated:'+route)
    if series.get('compatibility'):
        legacy_owner(series,courses)
        baseline=read_json(inside(root,series['compatibility']))
        for route in ['course-map.html']+baseline['old_generated']:
            claim(route,'legacy:'+route)
    source_routes={}
    for course in courses:
        for resource in course['resources_data']:
            source=inside(root,resource['source']);route=resource['route']
            if source in source_routes and source_routes[source]!=route:
                raise ValueError('同一公共来源应使用一个公开地址：'+resource['source'])
            claim(route,source,shared=True);source_routes[source]=route
    legacy=set(baseline['old_generated']) if series.get('compatibility') else set()
    redirects=series.get('redirects',[]);seen=set()
    for redirect in redirects:
        route=redirect['from']
        if route in seen:raise ValueError('迁移地址重复：'+route)
        seen.add(route)
        if route not in legacy:claim(route,'redirect:'+route)
        if redirect.get('source') and not inside(root,redirect['source']).is_file():raise ValueError('迁移来源不存在')
    for redirect in redirects:
        for target in [redirect['to']]+list(redirect.get('anchors',{}).values()):
            if target.split('#')[0] not in destinations or not target.split('#')[0].endswith('.html'):
                raise ValueError('迁移目标未发布：'+target)
            if target.split('#')[0] in seen|legacy:raise ValueError('迁移目标必须直接指向当前内容：'+target)
    if legacy:
        owner=legacy_owner(series,courses)
        known={unit['slug'] for unit in owner['modules']}
        for route in legacy:
            if route.startswith(('learn/','slides/')) and not route.startswith('learn/materials/') and Path(route).stem not in known and route not in seen:
                raise ValueError('旧章节缺少明确迁移目标：'+route)

class Renderer:
    def __init__(self,root,out,series,courses):
        self.root,self.out,self.series,self.courses=root,out,series,courses
        self.routes={};self.pages=[]
        self.redirect_sources={inside(root,r['source']):r for r in series.get('redirects',[]) if r.get('source')}
        for source,redirect in self.redirect_sources.items():self.routes[source]=redirect['to']
        self.glossary=Terminology(root,series['glossary']) if series.get('glossary') else None
        if self.glossary:self.routes[root/'shared/glossary.md']='glossary/index.html'
        if series.get('concept_guide'):self.routes[inside(root,series['concept_guide'])]='glossary/guide/index.html'
        self.baseline=read_json(inside(root,series['compatibility'])) if series.get('compatibility') else None
        self.moves={e['source']:e['target'] for e in self.baseline['entries'] if e['target']} if self.baseline else {}
        for course in courses:
            self.routes[course['root']/'README.md']=f"courses/{course['slug']}/index.html"
            for resource in course['resources_data']:
                self.routes[inside(root,resource['source'])]=resource['route']

            for unit in course['modules']:
                self.routes[inside(root,unit['source'])]=lesson_route(course,unit)

                for old in unit.get('legacy_sources',[]):
                    self.routes[inside(root,old)]=lesson_route(course,unit)
        if self.baseline:
            first=legacy_owner(series,courses);intro=f"courses/{first['slug']}/index.html"
            for old,new in self.moves.items():
                new_source=inside(root,new)
                known=self.routes.get(new_source) or self.routes.get(inside(root,old))
                if known:
                    self.routes[inside(root,old)]=known
                    self.routes[new_source]=known
                elif old.endswith('.md'):
                    self.routes[inside(root,old)]=intro
                    self.routes[new_source]=intro
        self.routes[root/'README.md']='index.html'
        self.materials=Materials(root,self.routes,self.resolve,lambda text,source,output:render(text),self.prepare_markdown)
    def write(self,route,text):
        path=inside(self.out,route);path.parent.mkdir(parents=True,exist_ok=True);path.write_text(text,encoding='utf-8')
        if path.suffix=='.html':self.pages.append(route)
    def resolve(self,url,source,output):
        parsed=urlsplit(url)
        if parsed.scheme=='term':
            if not self.glossary:raise ValueError('术语链接缺少术语库')
            return self.glossary.destination(parsed.path,output)
        if parsed.scheme or parsed.netloc or not parsed.path or url.startswith('/'):
            return url
        destination=(source.parent/unquote(parsed.path)).resolve()
        if destination in self.redirect_sources:
            redirect=self.redirect_sources[destination]
            target=redirect.get('anchors',{}).get(unquote(parsed.fragment),redirect['to'])
            route,separator,fragment=target.partition('#')
            return relative(route,output)+(('#'+fragment) if separator else '')
        route=self.routes.get(destination)
        if route is None:
            if destination.is_relative_to(self.root):
                rel=destination.relative_to(self.root).as_posix()
                # Production sources remain available in the public repository.
                return 'https://github.com/Murphy456/How-to-Use-LLM-Better/blob/main/'+rel+(('#'+parsed.fragment) if parsed.fragment else '')
            return url
        result=relative(route,output)
        if parsed.query:result+='?'+parsed.query
        if parsed.fragment:result+='#'+parsed.fragment
        return result
    def prepare_markdown(self,text,source,output):
        had_newline=text.endswith('\n')
        text=visible_names(text)
        if not had_newline:text=text.removesuffix('\n')
        text=re.sub(r'\[([^\]]*)\]\(([^\n)]+)\)',lambda m:'['+m[1]+']('+self.resolve(m[2],source,output)+')',text)
        return text
    def markdown(self,source,output):
        text=self.materials.expand(source.read_text(encoding='utf-8'),source,output)
        result=render(text)
        return self.glossary.annotate(result,output) if self.glossary else result
    def validate_materials(self):
        for course in self.courses:
            sources=[(inside(self.root,u['source']),lesson_route(course,u)) for u in course['modules']]
            sources += [(inside(self.root,r['source']),r['route']) for r in course['resources_data'] if r['source'].endswith('.md')]
            for source,route in sources:
                self.materials.expand(source.read_text(encoding='utf-8'),source,route)
    def validate_redirect_fragments(self):
        sources={};decks=set();cache={}
        for course in self.courses:
            for unit in course['modules']:
                for deck in (False,True):
                    route=lesson_route(course,unit,deck);sources[route]=inside(self.root,unit['source'])
                    if deck:decks.add(route)
            for resource in course['resources_data']:sources[resource['route']]=inside(self.root,resource['source'])
        if self.series.get('concept_guide'):sources['glossary/guide/index.html']=inside(self.root,self.series['concept_guide'])
        for redirect in self.series.get('redirects',[]):
            for target in [redirect['to']]+list(redirect.get('anchors',{}).values()):
                route,_,fragment=target.partition('#')
                if not fragment:continue
                if route not in cache:
                    ids={'main'}
                    if route in sources:
                        source=sources[route];markup=self.markdown(source,route) if source.suffix=='.md' else source.read_text(encoding='utf-8')
                        if route in decks:
                            ids.update('slide-'+str(i+1) for i,_ in enumerate([p for p in re.split(r'(?=<h2\b)',markup) if p.strip()]))
                            ids.update(('previous','next','counter'))
                        elif '/lessons/' in route:markup=re.sub(r'^<h1[^>]*>.*?</h1>','',markup,count=1,flags=re.S)
                        ids.update(html_ids(markup))
                    elif route=='glossary/index.html' and self.glossary:ids.update(html_ids(self.glossary.index_html()))
                    elif any(route==f"courses/{course['slug']}/index.html" for course in self.courses):ids.add('curriculum')
                    cache[route]=ids
                if unquote(fragment) not in cache[route]:raise ValueError('迁移目标锚点不存在：'+target)
    def layout(self,title,body,route,course=None,unit=None,deck=False):
        url=lambda r:H(relative(r,route),quote=True)
        sidebar='';toc=''
        crumbs=f'<a href="{url("index.html")}">首页</a>'
        if course:
            intro=f"courses/{course['slug']}/index.html"
            crumbs+=f' / <a href="{url("courses/index.html")}">课程</a> / <a href="{url(intro)}">{H(course["title"])}</a>'
        if unit:
            crumbs+=f' / 第{unit["number"]}章 '+H(unit['title'])
            links=''.join(f'<a {"aria-current=page" if u["id"]==unit["id"] else ""} href="{url(lesson_route(course,u))}"><span class="chapter-number">{u["number"]}</span><span><small>{H(u["stage"])}</small>{H(u["title"])}</span></a>' for u in course['modules'])
            sidebar=f'<aside class="chapters"><details open><summary>课程目录 · 共{len(course["modules"])}章</summary><nav aria-label="课程目录">{links}</nav></details></aside>'
            headings=re.findall(r'<h([23]) id="([^"]+)"[^>]*>(.*?)</h[23]>',body,re.S)
            toc='<aside class="toc"><details open><summary>本章目录</summary><nav aria-label="本章目录">'+''.join(f'<a href="#{H(i)}">{re.sub("<[^>]+>","",t)}</a>' for _,i,t in headings)+'</nav></details></aside>'
        description=course['summary'] if course else '学习与AI协作，把方法用在真实任务中。'
        return f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="description" content="{H(description,quote=True)}"><title>{H(title)}｜{H(self.series['name'])}</title><link rel="stylesheet" href="{url('assets/series.css')}"><script defer src="{url('assets/series.js')}"></script></head><body class="{'deck' if deck else 'reader' if unit else 'page'}"><a class="skip" href="#main">跳到正文</a><header class="site-header"><div class="header-inner"><a class="brand" href="{url('index.html')}"><span class="brand-mark" aria-hidden="true">协</span>{H(self.series['name'])}</a><nav aria-label="主导航"><a href="{url('courses/index.html')}">全部课程</a><a href="{url('glossary/index.html')}">术语库</a><a href="{url('about/index.html')}">关于</a></nav></div></header><div class="container"><div class="breadcrumbs" aria-label="当前位置">{crumbs}</div><div class="{'reading-layout' if unit else 'content-layout'}">{sidebar}<main id="main">{body}</main>{toc}</div></div><footer><div class="container"><strong>{H(self.series['name'])}</strong><p>从具体任务开始，把判断和检查带到自己的工作里。</p><a href="{url('courses/index.html')}">全部课程</a> · <a href="{url('help/index.html')}">操作帮助</a> · <a href="{url('glossary/index.html')}">概念速查</a> · <a href="{url('author/index.html')}">作者改稿</a></div></footer></body></html>'''
    def card(self,course,route):
        target=relative(f"courses/{course['slug']}/index.html",route)
        tags=''.join('<span class="tag">'+H(t)+'</span>' for t in course['topics'][:3])+f'<span class="tag">{H(course["level"])}</span>'
        steps='<i>→</i>'.join('<span>'+H(step)+'</span>' for step in course.get('cover_steps',['想清楚','做出来','查结果']))
        return f'<article class="course-card" data-topics="{H(json.dumps(course["topics"],ensure_ascii=False),quote=True)}"><a href="{H(target)}"><div class="course-cover" aria-hidden="true">{steps}</div><div class="card-body"><div class="tags">{tags}</div><h2>{H(course["title"])}</h2><p>{H(course["summary"])}</p><div class="card-meta">{len(course["modules"])} 个教学部分 <span>更新 {H(course["updated_at"])}</span></div></div></a></article>'
    def discovery(self):
        route='index.html';course=next((c for c in self.courses if c['slug']==self.series.get('featured_course')),self.courses[0]);intro=f"courses/{course['slug']}/index.html"
        entry_actions=f'<a class="button" href="{H(intro)}">从入门课开始 →</a><a class="button secondary" href="courses/index.html">浏览全部课程</a>'
        if self.series.get('foundation_course'):
            foundation_route=f"courses/{self.series['foundation_course']}/index.html"
            entry_actions=f'<a class="button" href="{H(foundation_route)}">先从先导课开始 →</a><a class="button secondary" href="{H(intro)}">直接进入实战课</a>'
        body=f'<section class="hero"><p class="eyebrow">真实任务 · 方法与实践</p><h1>和 AI 一起，<br>把事做成。</h1><p class="lead">从提供资料、选择方案到检查成果，学会做出自己的判断。先完成一件具体工作，再把方法带到下一件事。</p><div class="actions">{entry_actions}</div></section><section><div class="section-heading"><h2>课程</h2><a href="courses/index.html">全部课程 →</a></div><div class="course-grid">'+''.join(self.card(c,route) for c in self.courses)+'</div></section>'
        self.write(route,self.layout(self.series['name'],body,route))
        route='courses/index.html';topics=sorted({t for c in self.courses for t in c['topics']})
        filters='<div class="filters" role="group" aria-label="按主题筛选"><button data-filter="" aria-pressed="true">全部</button>'+''.join(f'<button data-filter="{H(t)}" aria-pressed="false">{H(t)}</button>' for t in topics)+'</div>'
        body='<h1>全部课程</h1><p class="lead">按眼下的工作选择，从一门课程开始。</p>'+filters+f'<p id="filter-result" role="status">共 {len(self.courses)} 门课程</p><div class="course-grid">'+''.join(self.card(c,route) for c in self.courses)+'</div>'
        self.write(route,self.layout('全部课程',body,route))
        for c in self.courses:self.introduction(c)
        route='about/index.html';body='<article class="prose"><p class="eyebrow">关于这个系列</p><h1>AI协同</h1><p>这个系列围绕一个问题展开：怎样和 AI 一起完成真实任务。</p><p>先导课帮助读者理解AI、工具与基本操作；入门实战课从完整任务出发，按需要学习文字、图片、数据、PPT或视频。已有基础可以直接实战，术语库供整个系列查阅。后续准备好的课程会加入目录。</p><p>课程中的模拟资料、自制示意与实际验证分别标明。入门课的 API 内容采用 GPT 模拟，无真实密钥或消费要求。真实试学、试讲与录制仍待后续安排。</p><a href="'+relative('courses/index.html',route)+'">浏览已发布课程 →</a></article>'
        self.write(route,self.layout('关于AI协同',body,route))
    def introduction(self,c):
        route=f"courses/{c['slug']}/index.html";units=c['modules']
        groups={}
        for u in units:groups.setdefault(u['stage'],[]).append(u)
        directory=''.join(f'<section class="chapter-group"><h3>{H(stage)}</h3>'+''.join(f'<a class="chapter-row" href="{H(relative(lesson_route(c,u),route))}"><span>第{u["number"]}章　{H(u["title"])}</span><small>{H(u.get("scenario","进入正文"))} →</small></a>' for u in us)+'</section>' for stage,us in groups.items())
        first=next((u for u in units if u['slug']==c.get('start_unit')),units[0]);start=relative(lesson_route(c,first),route)
        guide=next((u for u in units if u['slug']==c.get('guide_unit')),None)
        guide_link=('<a href="'+H(relative(lesson_route(c,guide),route))+'">先看简短导读</a>') if guide else ''
        if c.get('guide_course'):
            foundation=next(item for item in self.courses if item['slug']==c['guide_course'])
            guide_link='<a href="'+H(relative(f"courses/{foundation["slug"]}/index.html",route))+'">先导课：'+H(foundation['title'])+'</a>'
        learning_path=H(c.get('learning_path','按章节目录阅读，根据任务与前置要求选择需要的部分。'))
        formats=H(' · '.join(c.get('format',['图文'])))
        body=f'<div class="course-intro"><article><p class="eyebrow">AI协同 · {H(c["level"])}</p><h1>{H(c["title"])}</h1><div class="metadata"><span>难度<strong>{H(c["level"])}</strong></span><span>教学部分<strong>{len(units)}</strong></span><span>内容更新<strong>{H(c["updated_at"])}</strong></span></div><p class="lead">{H(c["summary"])}</p><div class="callout"><h2>适合谁</h2><p>{H(c["audience"])}</p><h3>开始前需要什么</h3><p>{H(c["prerequisites"])}</p></div><h2>学完之后，你能够</h2><ul>'+''.join('<li>'+H(x)+'</li>' for x in c['outcomes'])+f'</ul><h2>可以这样学</h2><p>{learning_path}</p><h2 id="curriculum">章节目录</h2>{directory}</article><aside class="start-card"><h2>开始学习</h2><p>{formats}</p><a class="button" href="{H(start)}">{H(c.get("start_label","从第一项任务开始 →"))}</a>{guide_link}<a href="materials/index.html">查看课程资料</a></aside></div>'
        self.write(route,self.layout(c['title'],body,route,c))
    def lesson(self,c,u):
        route=lesson_route(c,u);content=self.markdown(inside(self.root,u['source']),route)
        content=re.sub(r'^<h1[^>]*>.*?</h1>','',content,count=1,flags=re.S)
        content=number_headings(content,u['number'])
        deck=lesson_route(c,u,True)
        actions=f'<a href="{H(relative(deck,route))}">用课件方式阅读</a> · <a href="{H(relative(f"courses/{c["slug"]}/materials/index.html",route))}">课程资料</a>'
        if u.get('task'):
            target=self.routes.get(inside(self.root,u['task']))
            if target:actions+=' · <a href="'+H(relative(target,route))+'">本章任务资料</a>'
        for extra in u.get('supplements',[]):
            target=self.routes.get(inside(self.root,extra['source']))
            if target:actions+=' · <a href="'+H(relative(target,route))+'">'+H(extra['title'])+'</a>'
        index=c['modules'].index(u);pager='<nav class="pager" aria-label="章节翻页">'
        for label,n in [('上一章',index-1),('下一章',index+1)]:
            if 0<=n<len(c['modules']):
                other=c['modules'][n];pager+=f'<a href="{H(relative(lesson_route(c,other),route))}"><small>{label} · 第{other["number"]}章</small>{H(other["title"])}</a>'
        pager+='</nav>'
        author=relative('author/index.html',route)+'#'+c['slug']+'--'+u['slug']
        body=f'<div class="lesson-heading"><p class="eyebrow">第{u["number"]}章 / 共{len(c["modules"])}章 · {H(u["stage"])}</p><h1>{H(u["title"])}</h1><div class="reader-actions">{actions}</div></div><article class="prose">{content}</article>{pager}<p class="author-link"><a href="{H(author)}">作者改稿：编辑本章</a></p>'
        self.write(route,self.layout(u['title'],body,route,c,u))
        content=number_headings(self.markdown(inside(self.root,u['source']),deck),u['number'])
        chunks=[x for x in re.split(r'(?=<h2\b)',content) if x.strip()]
        slides=''.join(f'<section class="slide" id="slide-{i+1}">{part}</section>' for i,part in enumerate(chunks))
        controls=f'<div class="deck-controls"><a href="{H(relative(route,deck))}">返回连续阅读</a><button id="previous">上一节</button><span id="counter" aria-live="polite"></span><button id="next">下一节</button></div>'
        self.write(deck,self.layout(u['title'],controls+slides,deck,c,deck=True))
    def resources(self):
        done=set()
        if self.glossary:
            route='glossary/index.html'
            self.write(route,self.layout('AI 术语库',self.glossary.index_html(guide=bool(self.series.get('concept_guide'))),route));done.add(route)
        if self.series.get('concept_guide'):
            route='glossary/guide/index.html'
            content=self.markdown(inside(self.root,self.series['concept_guide']),route)
            self.write(route,self.layout('概念导读','<article class="prose">'+content+'</article>',route))
        for c in self.courses:
            rows=[]
            for item in c['resources_data']:
                source=inside(self.root,item['source']);route=item['route']
                if route not in done:
                    done.add(route)
                    if source.suffix=='.md':
                        content=self.markdown(source,route);title=re.search(r'<h1[^>]*>(.*?)</h1>',content,re.S)
                        title=re.sub('<[^>]+>','',title[1]) if title else visible_names(source.stem).strip()
                        owner=c if route.startswith(f"courses/{c['slug']}/") else None
                        self.write(route,self.layout(title,'<article class="prose">'+content+'</article>',route,owner))
                    else:
                        output=inside(self.out,route);output.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(source,output)
                if item.get('index'):
                    label=item.get('title') or visible_names(source.parent.name).strip()
                    rows.append('<li><a href="'+H(relative(route,f"courses/{c['slug']}/materials/index.html"))+'">'+H(label)+'</a></li>')
            route=f"courses/{c['slug']}/materials/index.html"
            if self.glossary:rows.insert(0,'<li><a href="'+H(relative('glossary/index.html',route))+'">AI术语库：按名称和主题查阅</a></li>')
            if self.series.get('concept_guide'):rows.insert(1,'<li><a href="'+H(relative('glossary/guide/index.html',route))+'">概念导读：把几个关键关系连起来</a></li>')
            body='<h1>课程资料</h1><p class="lead">按任务查找原资料、示范、练习与可编辑工程。先独立完成，再打开核验依据。</p><ul class="resource-list">'+''.join(rows)+'</ul>'
            self.write(route,self.layout('课程资料',body,route,c))
        for key,title in [('help','操作帮助'),('glossary','概念速查')]:
            route=key+'/index.html'
            if route not in done:self.write(route,self.layout(title,f'<h1>{title}</h1><p>请从课程相关任务查阅所需帮助。</p>',route))
    def author_page(self):
        route='author/index.html'
        repository=self.series.get('source_repository','https://github.com/Murphy456/How-to-Use-LLM-Better')
        branch=self.series.get('source_branch','main')
        body='<h1>作者改稿</h1><p class="lead">找到课程和小节，修改原稿中的那一段，再预览和发布。阅读页与课件来自同一份正文。</p>'
        body+='<p>改普通段落、章节标题或小节标题，只需修改正文；增删章节、调整顺序和阶段时再改课程目录。网页中的章号与小节号自动生成。</p>'
        guide=repository+'/blob/'+quote(branch,safe='')+'/docs/authoring.md'
        body+=f'<p><a href="{H(guide)}">查看完整改稿、预览与发布步骤</a>。在 GitHub 编辑时，建议先保存到新分支，检查预览后合并；保存原稿并不等于已更新线上页面。</p>'
        for course in self.courses:
            body+='<h2>'+H(course['title'])+'</h2>'
            for unit in course['modules']:
                source=inside(self.root,unit['source'])
                file=quote(unit['source'],safe='/')
                blob=repository+'/blob/'+quote(branch,safe='')+'/'+file
                edit=repository+'/edit/'+quote(branch,safe='')+'/'+file
                headings=outline(source.read_text(encoding='utf-8'))
                section=subsection=0;rows=[]
                for heading in headings:
                    if heading['level']==1:continue
                    if heading['level']==2:section+=1;subsection=0;label=f'{unit["number"]}.{section}'
                    else:subsection+=1;label=f'{unit["number"]}.{section}.{subsection}'
                    rows.append(f'<li><a href="{H(blob)}#L{heading["line"]}">{label} {H(heading["title"])}</a> <small>原稿第{heading["line"]}行</small></li>')
                reader=H(relative(lesson_route(course,unit),route))
                body+=f'<section class="author-chapter" id="{course["slug"]}--{unit["slug"]}"><h3>第{unit["number"]}章　{H(unit["title"])}</h3><p><a href="{reader}">阅读本章</a> · <a href="{H(edit)}">在 GitHub 编辑正文</a> · <a href="{H(blob)}">查看原稿</a></p><p><code>{H(unit["source"])}</code></p><details><summary>按小节定位原文</summary><ul>'+''.join(rows)+'</ul></details></section>'
        self.write(route,self.layout('作者改稿','<article class="prose">'+body+'</article>',route))
    def redirect(self,old,target,items=None,anchor_map=None):
        items=items or [];anchor_map=anchor_map or {}
        dest=inside(self.out,target.split('#')[0]).read_text()
        ids=html_ids(dest)
        def link(target):
            path,separator,fragment=target.partition('#')
            return relative(path,old)+(('#'+fragment) if separator else '')
        notes=[];records=[]
        for item in items:
            exact=item['id'] in ids and item['id'] not in anchor_map
            selected=anchor_map.get(item['id'],target)
            notes.append(f'<section id="{H(item["id"],quote=True)}"><p>旧小节“{H(old_heading(item["heading"]))}”已整理。<a href="{H(link(selected),quote=True)}">阅读对应内容 →</a></p></section>')
            records.append({'id':item['id'],'mode':'exact' if exact else 'explanation'})
        encoded=lambda value:json.dumps(value,ensure_ascii=False).replace('<','\\u003c')
        script='<script>const target='+encoded(link(target))+';const mapped='+encoded({key:link(value) for key,value in anchor_map.items()})+';const ids='+encoded(sorted(ids))+';let key;try{key=decodeURIComponent(location.hash.slice(1))}catch(e){key=""}if(mapped[key]){location.replace(mapped[key])}else if(!location.hash||ids.includes(key)){location.replace(target.split("#")[0]+(location.hash||(target.includes("#")?"#"+target.split("#")[1]:"")))};</script>'
        content=f'<h1>内容已整理到新的课程入口</h1><p><a href="{H(link(target),quote=True)}">继续阅读对应内容 →</a></p><p>旧小节若已合并或调整名称，请按新目录查阅。此页保留迁移说明，不另提供历史教学全文。</p>'+''.join(notes)+script
        self.write(old,self.layout('课程入口已更新',content,old))
        return {'old':old,'target':target,'anchors':records}

    def aliases(self):
        if not self.baseline:
            for item in self.series.get('redirects',[]):
                self.redirect(item['from'],item['to'],[{'id':key,'heading':key} for key in item.get('anchors',{})],item.get('anchors'))
            return
        c=legacy_owner(self.series,self.courses);intro=f"courses/{c['slug']}/index.html"
        mapping={'course-map.html':intro+'#curriculum'}
        units={u['slug']:u for u in c['modules']}
        overrides={r['from']:r for r in self.series.get('redirects',[])}
        for old in self.baseline['old_generated']:
            if old in overrides:
                mapping[old]=overrides[old]['to'];continue
            if old.startswith('slides/'):
                mapping[old]=lesson_route(c,units[Path(old).stem],True)
            elif old.startswith('learn/materials/'):
                src=old.removeprefix('learn/materials/').removesuffix('.html')+'.md'
                mapping[old]=self.routes.get(inside(self.root,src),intro)
            elif old.startswith('learn/'):
                mapping[old]=lesson_route(c,units[Path(old).stem])
        anchors=self.baseline['legacy_anchors']
        records=[]
        for old,target in mapping.items():
            source_key=overrides.get(old,{}).get('source') or (old.removeprefix('learn/materials/').removesuffix('.html')+'.md' if old.startswith('learn/materials/') else next((u['source'] for u in c['modules'] if old=='learn/'+u['slug']+'.html'),None))
            if source_key and source_key not in anchors:
                source_key=next((key for key,val in self.moves.items() if val==source_key),source_key)
            items=anchors.get(source_key,[])
            records.append(self.redirect(old,target,items,overrides.get(old,{}).get('anchors')))
        for old,redirect in overrides.items():
            if old not in mapping:self.redirect(old,redirect['to'],[{'id':key,'heading':key} for key in redirect.get('anchors',{})],redirect.get('anchors'))
        # Raw material aliases preserve file types and local project dependencies.
        for e in self.baseline['entries']:
            if e['source'].startswith(('02-练习与工具/','03-参考资料/','06-演示材料/')):
                source=inside(self.root,e['target']);route=self.routes.get(inside(self.root,e['source']))
                if not route or not source.is_file() or source.suffix in ('.py','.mjs'):continue
                target=inside(self.out,e['source']);target.parent.mkdir(parents=True,exist_ok=True)
                if source.suffix=='.md':
                    target.write_text('# 资料已整理\n\n[进入当前资料]('+relative(route,e['source'])+')\n',encoding='utf-8')
                else:shutil.copyfile(source,target)
        self.write('compatibility.json',json.dumps(records,ensure_ascii=False,indent=2)+'\n')
    def run(self):
        for c in self.courses:
            for u in c['modules']:self.lesson(c,u)
        self.resources();self.discovery();self.author_page();self.aliases()
        site=self.root/'site'
        for name in ('series.css','series.js'):
            source=site/name;destination=self.out/'assets'/name;destination.parent.mkdir(exist_ok=True)
            if source.exists():shutil.copyfile(source,destination)
            else:destination.write_text('',encoding='utf-8')
        origin='https://murphy456.github.io'+self.series.get('base_path','/')
        retired={r['from'] for r in self.series.get('redirects',[])}
        urls=[origin+r.removesuffix('index.html') for r in sorted(set(self.pages)) if not r.startswith(('learn/','slides/')) and r!='course-map.html' and r not in retired]
        self.write('sitemap.xml','<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>'+H(u)+'</loc></url>' for u in urls)+'</urlset>')
        self.write('.nojekyll','')
        sources={self.root/'series.json',Path(__file__).resolve(),Path(__file__).with_name('course_text.py').resolve()}
        sources.add(Path(__file__).with_name('terminology.py').resolve())
        sources.update(Path(__file__).with_name(name).resolve() for name in ('reading.py','materials.py'))
        if self.glossary:sources.add(self.glossary.path)
        if self.series.get('concept_guide'):sources.add(inside(self.root,self.series['concept_guide']))
        sources.update(self.root/'site'/name for name in ('series.css','series.js') if (self.root/'site'/name).exists())
        if self.series.get('compatibility'):sources.add(inside(self.root,self.series['compatibility']))
        for course in self.courses:
            sources.update(course['root']/name for name in ('course.json',course['catalog'],course['resources']))
            sources.update(inside(self.root,u['source']) for u in course['modules'])
            sources.update(inside(self.root,r['source']) for r in course['resources_data'])
        sources={p for p in sources if p.is_relative_to(self.root)}
        fingerprints={p.relative_to(self.root).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(sources)}
        outputs={p.relative_to(self.out).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(self.out.rglob('*')) if p.is_file()}
        self.write('build-manifest.json',json.dumps({'sources':fingerprints,'outputs':outputs},ensure_ascii=False,sort_keys=True,indent=2)+'\n')
        return {'courses':len(self.courses),'chapters':sum(len(c['modules']) for c in self.courses),'pages':len(self.pages)}

def build(root=ROOT,output=None):
    root=Path(root).resolve();out=Path(output).resolve() if output else root/'dist'
    if out==root or root.is_relative_to(out) or (out.is_relative_to(root) and out!=root/'dist'):raise ValueError('输出必须为仓库dist或仓库外独立目录')
    series,courses=load_series(root)
    renderer=Renderer(root,out,series,courses)
    renderer.validate_materials()
    renderer.validate_redirect_fragments()
    if out.exists() and any(out.iterdir()) and not (out/'build-manifest.json').is_file():
        raise ValueError('非空输出目录缺少构建标记，请使用独立输出目录')
    if out.exists():shutil.rmtree(out)
    out.mkdir(parents=True)
    return renderer.run()

if __name__=='__main__':print(json.dumps(build(),ensure_ascii=False))
