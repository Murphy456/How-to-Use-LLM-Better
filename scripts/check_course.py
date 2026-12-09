"""Validate the learner route, generated documents and baseline resource coverage."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
import json
import re
from build_course import reader_sources, page_fingerprint
from course_text import visible_names

ROOT = Path(__file__).resolve().parents[1]


class Document(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.ids, self.links, self.visible = set(), [], []
        self.ignore = 0
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if values.get('id'):
            self.ids.add(values['id'])
        for name in ('href', 'src'):
            if values.get(name):
                self.links.append(values[name])
        if tag in ('script', 'style', 'code', 'pre'):
            self.ignore += 1
        if tag not in ('script', 'style'):
            for name in ('aria-label', 'title', 'alt'):
                if values.get(name):
                    self.visible.append(values[name])

    def handle_endtag(self, tag):
        if tag in ('script', 'style', 'code', 'pre'):
            self.ignore = max(0, self.ignore - 1)

    def handle_data(self, data):
        if not self.ignore:
            self.visible.append(data)


def check(root=ROOT):
    errors, links, anchors = [], 0, 0
    data = json.loads((root / 'course/catalog.json').read_text())
    units = data['modules']
    routes = reader_sources(data, root)
    for source, output in routes.items():
        expected = page_fingerprint(visible_names(source.read_text()), data)
        if not output.exists() or ('course-build-sha256: ' + expected) not in output.read_text():
            errors.append('正文修改后尚未重建阅读页：' + source.relative_to(root).as_posix())
    for filename in ('index.html', 'course-map.html'):
        path = root / filename
        if not path.exists() or ('course-build-sha256: ' + page_fingerprint('', data)) not in path.read_text():
            errors.append('课程目录修改后尚未重建入口：' + filename)
    parsed = {}
    for file in root.rglob('*.html'):
        if '.git' not in file.parts:
            parsed[file.resolve()] = Document(file.read_text(encoding='utf-8'))
    for path, doc in parsed.items():
        for url in doc.links:
            target = urlsplit(url)
            if target.scheme or target.netloc:
                continue
            resolved = (path.parent / unquote(target.path)).resolve() if target.path else path
            if target.path and not resolved.exists():
                errors.append(f'{path.relative_to(root)}: 链接不存在 {url}')
                continue
            links += 1
            if target.fragment and resolved in parsed:
                anchors += 1
                if unquote(target.fragment) not in parsed[resolved].ids:
                    errors.append(f'{path.relative_to(root)}: 锚点不存在 {url}')
        if path.is_relative_to(root / 'learn') or path.is_relative_to(root / 'slides') or path.name in ('index.html', 'course-map.html'):
            visible = ' '.join(doc.visible)
            # Course identifiers, not ordinary terms such as API or source record IDs.
            if re.search(r'(?<![A-Za-z0-9_/])(?:G00|P00|[BWIDPVAXML]\d{2}|T[1-4])(?:\.\d{2})?(?![A-Za-z0-9_/])', visible):
                errors.append(f'{path.relative_to(root)}: 可见文本仍有内部课号')
    for unit in units:
        source = root / unit['source']
        rendered = root / 'learn' / (unit['slug'] + '.html')
        deck = root / 'slides' / (unit['slug'] + '.html')
        for file in (source, rendered, deck):
            if not file.exists():
                errors.append('课程缺少文件：' + str(file.relative_to(root)))
        if unit['task'] and not (root / unit['task']).exists():
            errors.append('任务资料不存在：' + unit['title'])
        text = source.read_text()
        if not re.search(r'^# ' + re.escape(unit['title']) + r'$', text, re.M):
            errors.append('目录与正文课程名不一致：' + unit['title'])
        if unit['sections'] and re.findall(r'^## (.+)$', text, re.M) != [s['title'] for s in unit['sections']]:
            errors.append('目录与正文节标题不一致：' + unit['title'])
        if sum(s['minutes'] for s in unit['sections']) != unit['planned_minutes']:
            errors.append('预算不一致：' + unit['title'])
        expected = page_fingerprint(visible_names(text), data)
        if deck.exists() and ('course-build-sha256: ' + expected) not in deck.read_text():
            errors.append('正文修改后尚未重建课件：' + unit['title'])
    # A file existing is not enough: retained teaching routes must be reachable.
    reachable, pending = set(), [(root / 'index.html').resolve()]
    while pending:
        page = pending.pop()
        if page in reachable or page not in parsed:
            continue
        reachable.add(page)
        for link in parsed[page].links:
            url = urlsplit(link)
            if not url.scheme and not url.netloc and url.path:
                destination = (page.parent / unquote(url.path)).resolve()
                if destination in parsed:
                    pending.append(destination)
    for unit in units:
        for supplement in unit.get('supplements', []):
            source = root / supplement['source']
            if routes[source].resolve() not in reachable:
                errors.append('补充练习无法从首页到达：' + supplement['source'])
    legacy_path = root / 'course/legacy-anchors.json'
    if legacy_path.exists():
        for source, items in json.loads(legacy_path.read_text()).items():
            document = parsed.get(routes[root / source].resolve())
            for item in items:
                if not document or item['id'] not in document.ids:
                    errors.append('原小节锚点不兼容：' + source + '#' + item['id'])
    inventory = json.loads((root / 'course/inventory.json').read_text())['entries']
    targets = {u['id'] for u in units} | {'catalog', 'production', 'maintenance'}
    for entry in inventory:
        if not (root / entry['source']).exists():
            errors.append('盘点资源丢失：' + entry['source'])
        if entry['target'] not in targets:
            errors.append('资源没有整合去向：' + entry['source'])
    return {'reader_pages': sum(p.is_relative_to(root / 'learn') for p in parsed), 'decks': len(units), 'links_checked': links, 'anchors_checked': anchors, 'inventory_items': len(inventory), 'legacy_anchors_checked': sum(len(v) for v in json.loads(legacy_path.read_text()).values()) if legacy_path.exists() else 0, 'supplement_routes_checked': sum(len(u.get('supplements', [])) for u in units), 'errors': errors, 'scope': '内容结构、生成页面、资源和旧入口；不代替真人学习效果验证'}


if __name__ == '__main__':
    report = check()
    (ROOT / 'course/validation.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps(report, ensure_ascii=False, indent=2))
    raise SystemExit(bool(report['errors']))
