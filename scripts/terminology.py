"""One terminology source serves the index, stable links and inline explanations."""
from html.parser import HTMLParser
from pathlib import Path
import html,json,os,re

H=html.escape
INDEX='glossary/index.html'
GUIDE='glossary/guide/index.html'

def href(route,current):return Path(os.path.relpath(route,Path(current).parent)).as_posix()

class Terminology:
    def __init__(self,root,source):
        self.path=(root/source).resolve()
        if not self.path.is_relative_to(root.resolve()):raise ValueError('术语来源超出仓库')
        data=json.loads(self.path.read_text(encoding='utf-8'))
        if data.get('schema_version')!=1:raise ValueError('术语数据版本不支持')
        self.categories=data['categories'];self.terms=data['terms'];self.by_id={};self.by_alias={}
        categories={c['id'] for c in self.categories}
        if len(categories)!=len(self.categories):raise ValueError('术语分类重复')
        if not all(re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*',key) for key in categories):raise ValueError('术语分类标识无效')
        claimed={'category-'+key for key in categories}
        for term in self.terms:
            key=term['id']
            if not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*',key) or key in self.by_id:raise ValueError('术语标识无效或重复：'+key)
            if term['category'] not in categories:raise ValueError('术语分类不存在：'+key)
            for field in ('title','brief','explanation','example','impact','confusion','sources'):
                if not term.get(field):raise ValueError('术语缺少信息：'+key+'/'+field)
            for source in term['sources']:
                if not source.get('label') or not source.get('url','').startswith('https://'):raise ValueError('术语来源必须有名称与HTTPS地址')
            for anchor in dict.fromkeys([key]+term.get('legacy_anchors',[])):
                if anchor in claimed:raise ValueError('术语锚点重复：'+anchor)
                claimed.add(anchor)
            self.by_id[key]=term
            for alias in dict.fromkeys([term['title']]+term.get('aliases',[])):
                normalized=alias.casefold()
                if normalized in self.by_alias and self.by_alias[normalized]['id']!=key:raise ValueError('术语别名有歧义：'+alias)
                self.by_alias[normalized]=term
        for term in self.terms:
            if any(key not in self.by_id or key==term['id'] for key in term.get('related',[])):raise ValueError('相关术语引用无效：'+term['id'])
        aliases=sorted(self.by_alias,key=len,reverse=True)
        choices=[]
        for alias in aliases:
            left=r'(?<![A-Za-z0-9_])' if alias[0].isascii() and alias[0].isalnum() else ''
            right=r'(?![A-Za-z0-9_])' if alias[-1].isascii() and alias[-1].isalnum() else ''
            choices.append(left+re.escape(alias)+right)
        self.pattern=re.compile('|'.join(choices),re.I) if choices else None

    def destination(self,key,current):
        if key not in self.by_id:raise ValueError('正文引用未知术语：'+key)
        return href(INDEX,current)+'#'+key

    def validate_sources(self,sources):
        for source in sources:
            if source.suffix=='.md':
                for key in re.findall(r'\]\(term:([^\n)]*)\)',source.read_text(encoding='utf-8')):
                    if key not in self.by_id:raise ValueError('正文引用未知术语：'+key)

    def annotate(self,markup,current):
        parser=TermLinks(self,current);parser.feed(markup);parser.close()
        return ''.join(parser.output)

    def index_html(self,current=INDEX,guide=False):
        categories=''.join(f'<a href="#category-{H(c["id"])}">{H(c["title"])}</a>' for c in self.categories)
        guide_link=f'<a class="button secondary" href="{href(GUIDE,current)}">先看概念导读 →</a>' if guide else ''
        filters='<div class="glossary-controls" hidden><label for="term-query">查术语：中文、英文或别名</label><input id="term-query" type="search" placeholder="例如：上下文、Token、API"><div class="term-categories" role="group" aria-label="按术语主题筛选"><button data-term-category="" aria-pressed="true">全部主题</button>'+''.join(f'<button data-term-category="{H(c["id"])}" aria-pressed="false">{H(c["title"])}</button>' for c in self.categories)+'</div><button id="clear-terms" type="button">清空查找</button></div>'
        body='<div class="glossary-heading"><p class="eyebrow">AI协同 · 随时查阅</p><h1>AI 术语库</h1><p class="lead">先读一句解释，再看它会影响哪一步。遇到陌生词可以直接查；想把概念串起来，就从导读开始。</p>'+guide_link+'</div>'+filters+f'<p id="term-result" role="status">共 {len(self.terms)} 个词条</p><nav class="concept-index" aria-label="术语分类">{categories}</nav>'
        for category in self.categories:
            rows=[]
            for term in self.terms:
                if term['category']!=category['id']:continue
                aliases=' · '.join(term.get('aliases',[]))
                search=' '.join([term['title'],aliases,term['brief'],term['explanation']])
                old=''.join(f'<span id="{H(a,quote=True)}"></span>' for a in term.get('legacy_anchors',[]) if a!=term['id'])
                related=' · '.join(f'<a href="#{H(key)}">{H(self.by_id[key]["title"])}</a>' for key in term.get('related',[]))
                sources=' · '.join(f'<a href="{H(s["url"],quote=True)}">{H(s["label"])}</a>' for s in term['sources'])
                rows.append(f'<section class="term-entry" id="{H(term["id"])}" data-category="{H(category["id"])}" data-search="{H(search,quote=True)}">{old}<div class="term-title"><h3>{H(term["title"])}</h3><span class="tag">{H(term.get("level","基础"))}</span></div><p class="term-aliases">{H(aliases)}</p><p class="term-brief">{H(term["brief"])}</p><p>{H(term["explanation"])}</p><dl><dt>放到一件事里</dt><dd>{H(term["example"])}</dd><dt>会影响什么</dt><dd>{H(term["impact"])}</dd><dt>容易混淆</dt><dd>{H(term["confusion"])}</dd></dl><p class="term-related">相关概念：{related or "可按主题继续阅读"}</p><details class="term-sources"><summary>查看定义来源</summary><p>{sources}</p><p>核查：{H(term.get("checked_on") or "日期未记录")}；例子为课程自拟。</p></details></section>')
            body+=f'<section class="term-group" id="category-{H(category["id"])}"><h2>{H(category["title"])}</h2><p>{H(category.get("summary",""))}</p>'+''.join(rows)+'</section>'
        return body

class TermLinks(HTMLParser):
    """Annotate eligible text once per concept, preserving author links and code."""
    blocked={'a','pre','code','script','style','button','summary','h1','h2','h3','h4','h5','h6','textarea','select','option','optgroup','label','datalist','output'}
    interactive_roles={'button','link','textbox','combobox','listbox','option','checkbox','radio','switch','slider','spinbutton','searchbox','menuitem','tab'}
    def __init__(self,terms,current):
        super().__init__(convert_charrefs=False)
        self.terms,self.current=terms,current;self.output=[];self.stack=[];self.seen=set()
    def handle_starttag(self,tag,attrs):
        self.output.append(self.get_starttag_text())
        attributes=dict(attrs)
        editable='contenteditable' in attributes and attributes['contenteditable']!='false'
        excluded=tag in self.blocked or editable or attributes.get('role') in self.interactive_roles
        if tag not in {'img','br','hr','input','meta','link','source','wbr'}:self.stack.append((tag,excluded))
    def handle_startendtag(self,tag,attrs):self.output.append(self.get_starttag_text())
    def handle_endtag(self,tag):
        self.output.append('</'+tag+'>')
        for index in range(len(self.stack)-1,-1,-1):
            if self.stack[index][0]==tag:
                del self.stack[index:];break
    def handle_entityref(self,name):self.output.append('&'+name+';')
    def handle_charref(self,name):self.output.append('&#'+name+';')
    def handle_comment(self,data):self.output.append('<!--'+data+'-->')
    def handle_data(self,text):
        if any(excluded for _,excluded in self.stack) or self.terms.pattern is None:self.output.append(text);return
        def link(match):
            term=self.terms.by_alias.get(match[0].casefold())
            if term is None:return match[0]
            if term['id'] in self.seen:return match[0]
            self.seen.add(term['id'])
            return f'<a class="term-ref" data-term="{H(term["id"])}" data-title="{H(term["title"],quote=True)}" data-brief="{H(term["brief"],quote=True)}" href="{H(self.terms.destination(term["id"],self.current),quote=True)}" aria-label="{H(match[0]+"："+term["brief"]+" 查看完整词条",quote=True)}">{H(match[0])}</a>'
        self.output.append(self.terms.pattern.sub(link,text))
