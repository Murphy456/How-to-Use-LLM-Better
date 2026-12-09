"""Build the reader site and lesson decks from the same Markdown and catalog.

Requires Python 3 and pandoc. No model calls, paid services or network requests.
"""
from pathlib import Path
from urllib.parse import unquote, urlsplit
import html
import hashlib
import json
import os
import re
import shutil
import subprocess
from course_text import visible_names

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / 'course/catalog.json'


def catalog():
    return json.loads(CATALOG.read_text(encoding='utf-8'))


def relative(target, output):
    return Path(os.path.relpath(target, output.parent)).as_posix()


def reader_sources(data, root=ROOT):
    """Every linked learner document gets a rendered destination, including aliases."""
    sources = {root / 'README.md'}
    for folder in ('00-课程规划', '01-课程方案', '02-练习与工具', '03-参考资料', '05-课程文稿', '06-演示材料'):
        sources.update((root / folder).rglob('*.md'))
    primary = {root / m['source']: root / 'learn' / (m['slug'] + '.html') for m in data['modules']}
    return {p: primary.get(p, root / 'learn/materials' / p.relative_to(root).with_suffix('.html')) for p in sources}


def page_fingerprint(text, data):
    """Navigation and the renderer are part of a generated page, too."""
    renderer = Path(__file__).read_text() + Path(__file__).with_name('course_text.py').read_text()
    payload = text + json.dumps(data, ensure_ascii=False, sort_keys=True) + renderer
    return hashlib.sha256(payload.encode()).hexdigest()


def write_catalog_documents(data):
    outline = ['# 每一部分学什么\n\n分钟为讲解与演示预算，资料准备、生成等待和本人练习另计，不作为已经测出的学习时长。']
    rows = []
    for unit in data['modules']:
        prereq = '可直接进入' if not unit['prerequisites'] else ('活动海报' if unit['id'] == 'B02' else '共同基础与一条专项' if unit['id'] == 'X01' else '共同基础')
        rows.append(f"| {unit['stage']} | [{unit['title']}](../{unit['source']}) | {unit['scenario']} | {prereq} |")
        if unit['sections']:
            table = '\n'.join(f"| {s['title']} | {s['minutes']} |" for s in unit['sections'])
            outline.append(f"## {unit['title']}\n\n阶段：{unit['stage']} · 预算{unit['planned_minutes']}分钟\n\n| 这一节处理什么 | 预算分钟 |\n| --- | --- |\n{table}\n\n[进入课程](../{unit['source']})")
    outline.append('共同基础、所选专项与独立练习分别安排。全部选项的预算由逐节内容相加，不要求全员全部选学；导学查阅与本人练习另计。')
    write(ROOT / '01-课程方案/课程内容.md', '\n\n'.join(outline) + '\n')
    directory = '# 从这里选择要做的工作\n\n先做成一张活动海报，再回看方法。之后挑一条专项，最后换资料自己完成。导学与进阶按需查用。\n\n| 学习阶段 | 课程 | 这次做什么 | 前置 |\n| --- | --- | --- | --- |\n' + '\n'.join(rows)
    directory += '\n\n普通文档与教师组卷可直接选其中之一。图片、数据、PPT、视频之间没有先后要求。\n\n[逐节内容与预算](课程内容.md) · [任务工作卡](../02-练习与工具/任务工作卡.md) · [概念速查](../03-参考资料/大模型概念速查.md)\n'
    write(ROOT / '01-课程方案/学习目录.md', directory)


def rewrite_links(text, source, output, routes):
    def change(match):
        label, target = match.group(1), match.group(2)
        if urlsplit(target).scheme or target.startswith('#'):
            return match.group(0)
        path, marker, fragment = target.partition('#')
        destination = (source.parent / unquote(path)).resolve()
        if not path:
            return match.group(0)
        rendered = routes.get(destination, destination)
        url = relative(rendered, output)
        if marker:
            url += '#' + fragment
        return '[' + label + '](' + url + ')'
    return re.sub(r'\[([^\]]*)\]\(([^\n)]+)\)', change, text)


def render(text):
    return subprocess.run(['pandoc', '--from=gfm', '--to=html5', '--wrap=none'],
                          input=text, text=True, capture_output=True, check=True).stdout


def layout(title, content, output, data, extra='', deck=False):
    home = relative(ROOT / 'index.html', output)
    glossary = relative(ROOT / 'learn/materials/03-参考资料/大模型概念速查.html', output)
    help_url = relative(ROOT / 'learn/materials/02-练习与工具/基础操作帮助.html', output)
    css = relative(ROOT / 'assets/course.css', output)
    sidebar = ''.join('<a href="' + html.escape(relative(ROOT / 'learn' / (m['slug'] + '.html'), output)) + '"><small>' + html.escape(m['stage']) + '</small>' + html.escape(m['title']) + '</a>' for m in data['modules'])
    return f'''<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="description" content="和 AI 一起把事做成：从任务、判断到可用成果。"><title>{html.escape(title)}｜和 AI 一起把事做成</title>
<link rel="stylesheet" href="{css}"></head><body class="{'deck' if deck else 'reading'}">
<a class="skip" href="#content">跳到正文</a><header><a class="brand" href="{home}">和 AI 一起把事做成</a><nav aria-label="帮助导航"><a href="{home}">学习目录</a><a href="{glossary}">概念速查</a><a href="{help_url}">操作帮助</a></nav></header>
<div class="reading-layout"><aside aria-label="课程目录">{sidebar}</aside><main id="content">{extra}{content}</main></div>
<footer>按实际任务选学，把判断和检查带到自己的工作里。<a href="{home}">回到学习目录</a></footer></body></html>'''


def write(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding='utf-8')


def build():
    if not shutil.which('pandoc'):
        raise SystemExit('请先安装 pandoc，再运行 python scripts/build_course.py。')
    data = catalog()
    write_catalog_documents(data)
    routes = {p.resolve(): out for p, out in reader_sources(data).items()}
    generated_paths = [p.relative_to(ROOT).as_posix() for p in routes.values()]
    generated_paths += ['slides/' + m['slug'] + '.html' for m in data['modules']]
    manifest = ROOT / 'course/generated-pages.json'
    previous = json.loads(manifest.read_text()) if manifest.exists() else []
    for old in set(previous) - set(generated_paths):
        stale = (ROOT / old).resolve()
        if stale.is_relative_to(ROOT / 'learn') or stale.is_relative_to(ROOT / 'slides'):
            stale.unlink(missing_ok=True)
    modules = {str((ROOT / m['source']).resolve()): m for m in data['modules']}
    for source, output in sorted(routes.items()):
        text = visible_names(source.read_text(encoding='utf-8'))
        title = re.search(r'^# (.+)', text, re.M)
        title = title.group(1) if title else source.stem
        extra = ''
        module = modules.get(str(source))
        if module:
            deck_url = relative(ROOT / 'slides' / (module['slug'] + '.html'), output)
            extra = f'<p class="reader-actions"><a href="{deck_url}">用课件方式阅读</a></p>'
        rendered = render(rewrite_links(text, source, output, routes))
        fingerprint = '<!-- course-build-sha256: ' + page_fingerprint(text, data) + ' -->\n'
        write(output, fingerprint + layout(title, rendered, output, data, extra))
        if module:
            deck_output = ROOT / 'slides' / (module['slug'] + '.html')
            deck_render = render(rewrite_links(text, source, deck_output, routes))
            chunks = [x for x in re.split(r'(?=<h2\b)', deck_render) if x.strip()]
            deck_content = ''.join(f'<section class="slide" id="slide-{i+1}">{chunk}</section>' for i, chunk in enumerate(chunks))
            read_url = relative(output, deck_output)
            controls = f'<div class="deck-controls"><a href="{read_url}">返回连续阅读</a><button id="previous" type="button">上一节</button><span id="counter" aria-live="polite"></span><button id="next" type="button">下一节</button></div>'
            script = '''<script>
const slides=[...document.querySelectorAll('.slide')];let current=0;
function show(n){current=Math.max(0,Math.min(slides.length-1,n));slides.forEach((s,i)=>s.hidden=i!==current);document.querySelector('#counter').textContent=(current+1)+' / '+slides.length;document.querySelector('#previous').disabled=current===0;document.querySelector('#next').disabled=current===slides.length-1;history.replaceState(null,'','#slide-'+(current+1));window.scrollTo(0,0)}
document.querySelector('#previous').onclick=()=>show(current-1);document.querySelector('#next').onclick=()=>show(current+1);
document.addEventListener('keydown',e=>{if(/INPUT|TEXTAREA|SELECT/.test(e.target.tagName)||e.target.isContentEditable)return;if(e.key==='ArrowRight'){e.preventDefault();show(current+1)}if(e.key==='ArrowLeft'){e.preventDefault();show(current-1)}});
const initial=location.hash.match(/^#slide-(\\d+)$/);show(initial?Number(initial[1])-1:0);
</script>'''
            document = layout(title, deck_content, deck_output, data, controls, True)
            write(deck_output, fingerprint + document.replace('</body>', script + '</body>'))
    cards = []
    for m in data['modules']:
        cards.append(f'<a class="course-card" href="learn/{m["slug"]}.html"><span class="stage">{html.escape(m["stage"])}</span><h3>{html.escape(m["title"])}</h3><p>{html.escape(m["scenario"])}</p><span class="go">打开课程 →</span></a>')
    content = '''<section class="hero"><span class="eyebrow">AI 协同快速入门实战课</span><h1>和 AI 一起<br>把事做成</h1><p>从一张活动海报开始，学会提供资料、选择方案、检查结果。再挑一件眼下需要完成的工作，把方法用起来。</p><a class="primary" href="learn/poster.html">先做成一张海报</a><a class="secondary" href="learn/start.html">开始前，我想先了解一下</a></section>
<section class="route-note"><h2>你可以这样学</h2><p>共同基础 → 选择一条专项 → 换资料自己完成。导学和概念随用随查，多步整理与 API 流程按需进阶。已有电脑操作经验，可以直接进入任务。</p></section><section><h2>按眼下的工作选择</h2><div class="cards">''' + ''.join(cards) + '</div></section>'
    output = ROOT / 'index.html'
    homepage = '<!-- course-build-sha256: ' + page_fingerprint('', data) + ' -->\n' + layout(data['course'], content, output, data).replace('class="reading"', 'class="home"')
    write(output, homepage)
    write(ROOT / 'course-map.html', homepage)
    write(manifest, json.dumps(sorted(generated_paths), ensure_ascii=False, indent=2) + '\n')
    report = {'reader_pages': len(routes), 'decks': len(data['modules']), 'entry': 'index.html', 'course_map': 'course-map.html'}
    write(ROOT / 'course/build-report.json', json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps(report, ensure_ascii=False))


if __name__ == '__main__':
    build()
