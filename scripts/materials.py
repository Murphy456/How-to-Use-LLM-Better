"""Render local registered materials in place, retaining ordinary file links."""
from html import escape as H
from pathlib import Path
from urllib.parse import unquote, urlsplit
import re
from reading import outline


class Materials:
    def __init__(self, root, routes, resolve, render):
        self.root, self.routes, self.resolve, self.render = root, routes, resolve, render

    def destination(self, value, source, output):
        parsed = urlsplit(value)
        if parsed.scheme or parsed.netloc or not parsed.path or parsed.path.startswith('/'):
            raise ValueError('随文素材必须使用已登记的本地资料：' + value)
        path = (source.parent / unquote(parsed.path)).resolve()
        if not path.is_relative_to(self.root) or path not in self.routes or not path.is_file():
            raise ValueError('随文素材未登记或不存在：' + value)
        return path, H(self.resolve(value, source, output), quote=True)

    def expand(self, text, source, output, trail=()):
        if source in trail:
            raise ValueError('资料引用形成循环：' + str(source))
        # Fenced examples and inline code remain literal author documentation.
        chunks = re.split(r'(^\s*`{3,}[^\n]*\n.*?^\s*`{3,}\s*$|^\s*~{3,}[^\n]*\n.*?^\s*~{3,}\s*$|`[^`\n]*`)', text, flags=re.M | re.S)

        def include(match):
            path, url = self.destination(match[1].strip(), source, output)
            if path.suffix != '.md':
                raise ValueError('include只用于Markdown资料：' + str(path))
            raw = path.read_text(encoding='utf-8')
            fragment = unquote(urlsplit(match[1].strip()).fragment)
            if fragment:
                headings = outline(raw)
                selected = next((h for h in headings if h['title'] == fragment), None)
                if not selected:
                    raise ValueError('引用的小节不存在：' + match[1])
                end = next((h['line'] - 1 for h in headings if h['line'] > selected['line'] and h['level'] <= selected['level']), len(raw.splitlines()))
                raw = '# ' + selected['title'] + '\n\n' + '\n'.join(raw.splitlines()[selected['line']:end])
            raw = self.expand(raw, path, output, trail + (source,))
            raw = re.sub(r'\]\(#([^\n)]+)\)', lambda m: '](' + path.name + '#' + m[1] + ')', raw)
            body = self.render(raw, path, output)
            title = re.search(r'<h1[^>]*>(.*?)</h1>', body, re.S)
            label = re.sub('<[^>]+>', '', title[1]) if title else path.stem
            body = re.sub(r'<h1[^>]*>.*?</h1>', '', body, count=1, flags=re.S)
            # Material headings do not become the surrounding lesson's sections.
            body = re.sub(r'<(/?)h([2-6])\b', lambda m: '<' + m[1] + 'h' + str(min(int(m[2]) + 2, 6)), body)
            # Avoid duplicate IDs when a source is also quoted elsewhere in this chapter.
            body = re.sub(r'\s+id="[^"]*"', '', body)
            return f'<section class="material-text"><p class="material-label">{label}</p>{body}<p class="material-file"><a href="{url}">单独阅读这份资料</a></p></section>'

        def media(match):
            caption, value = match.groups()
            suffix = Path(urlsplit(value).path).suffix.lower()
            if suffix not in ('.png', '.jpg', '.jpeg', '.webp', '.svg', '.mp4', '.webm', '.ogg', '.mp3', '.wav', '.pdf', '.html') or urlsplit(value).scheme:
                return match[0]
            _, url = self.destination(value, source, output)
            label = H(caption)
            fallback = f'<a href="{url}">单独打开或保存：{label}</a>'
            if suffix in ('.png', '.jpg', '.jpeg', '.webp', '.svg'):
                return f'<figure class="material-image"><a href="{url}"><img src="{url}" alt="{label}" loading="lazy" decoding="async"></a><figcaption>{label}（点击查看大图）</figcaption></figure>'
            if suffix in ('.mp4', '.webm'):
                content = f'<video controls preload="none" playsinline aria-label="{label}" src="{url}">{fallback}</video>'
            elif suffix in ('.ogg', '.mp3', '.wav'):
                content = f'<audio controls preload="none" aria-label="{label}" src="{url}">{fallback}</audio>'
            elif suffix == '.pdf':
                content = f'<object class="document-preview" data="{url}" type="application/pdf" aria-label="{label}"><p>当前浏览器未显示预览，请使用下方文件链接。</p></object>'
            else:
                # Only registered, trusted local workbenches can use this embedding path.
                content = f'<iframe class="workbench-preview" src="{url}" title="{label}" loading="lazy" sandbox="allow-scripts allow-downloads allow-same-origin"></iframe>'
            return f'<figure class="material-media">{content}<figcaption>{label} · {fallback}</figcaption></figure>'

        for index in range(0, len(chunks), 2):
            chunk = re.sub(r'^\{\{include:([^\n}]+)\}\}\s*$', include, chunks[index], flags=re.M)
            chunks[index] = re.sub(r'!\[([^\]\n]*)\]\(([^\n)]+)\)', media, chunk)
        return ''.join(chunks)
