"""Render local registered materials in place, retaining ordinary file links."""
from html import escape as H
from pathlib import Path
from urllib.parse import unquote, urlsplit, parse_qs
import csv, io, json, re
from reading import outline


class Materials:
    def __init__(self, root, routes, resolve, render, prepare):
        self.root, self.routes, self.resolve, self.render = root, routes, resolve, render
        self.prepare=prepare

    def destination(self, value, source, output):
        parsed = urlsplit(value)
        if parsed.scheme or parsed.netloc or not parsed.path or parsed.path.startswith('/'):
            raise ValueError('随文素材必须使用已登记的本地资料：' + value)
        path = (source.parent / unquote(parsed.path)).resolve()
        if not path.is_relative_to(self.root) or path not in self.routes or not path.is_file():
            raise ValueError('随文素材未登记或不存在：' + value)
        return path, H(self.resolve(value, source, output), quote=True)

    def dataset(self, path, value, url):
        parsed=urlsplit(value)
        if path.suffix=='.json':
            if parsed.query or parsed.fragment:raise ValueError('JSON引用请使用完整文件路径：'+value)
            data=json.loads(path.read_text(encoding='utf-8-sig'))
            body='<pre><code>'+H(json.dumps(data,ensure_ascii=False,indent=2))+'</code></pre>'
            caption='原始JSON记录；字段与数值来自该文件，不代表真实调用。' if isinstance(data,dict) and (data.get('_teaching') or data.get('evidence_type')=='teaching_simulation') else 'JSON内容直接来自源文件。'
        else:
            options=parse_qs(parsed.query,keep_blank_values=True)
            if set(options)-{'limit'} or any(len(v)!=1 for v in options.values()):raise ValueError('CSV预览参数无效：'+value)
            try:limit=int(options.get('limit',['12'])[0])
            except ValueError:raise ValueError('CSV limit需要1至50的整数：'+value)
            if not 1<=limit<=50:raise ValueError('CSV limit需要1至50的整数：'+value)
            rows=list(csv.reader(io.StringIO(path.read_text(encoding='utf-8-sig'))))
            if not rows or not rows[0]:raise ValueError('CSV需要表头：'+value)
            header,records=rows[0],rows[1:]
            if any(len(row)!=len(header) for row in records):raise ValueError('CSV字段数量与表头不符：'+value)
            keys=unquote(parsed.fragment).split(',') if parsed.fragment else []
            if keys:
                if len(keys)!=len(set(keys)) or any(not any(row[0]==key for row in records) for key in keys):raise ValueError('CSV引用的记录不存在或重复：'+value)
                selected=[row for row in records if row[0] in keys]
                if len(selected)>limit:raise ValueError('选中记录超过limit，请明确展示范围：'+value)
                caption=f'选取{len(selected)} / 共{len(records)}条记录；按源文件顺序展示。'
            else:
                selected=records[:limit];caption=f'展示前{len(selected)} / 共{len(records)}条记录。'
            cell=lambda value:H(value) if value!='' else '<span class="data-empty">（空白）</span>'
            body='<table><thead><tr>'+''.join('<th scope="col">'+H(v)+'</th>' for v in header)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+cell(v)+'</td>' for v in row)+'</tr>' for row in selected)+'</tbody></table>'
            caption+=' 空白表示源单元格未填写，与0不同；具体含义按任务口径判断。'
        return f'<section class="material-text data-preview"><p class="material-label">源文件片段：{H(path.name)}</p><p class="data-caption">{caption}</p>{body}<p class="material-file"><a href="{url}">打开或保存完整源文件</a></p></section>'

    def expand(self, text, source, output, trail=()):
        if source in trail:
            raise ValueError('资料引用形成循环：' + str(source))
        # Fenced examples and inline code remain literal author documentation.
        chunks = re.split(r'(^\s*`{3,}[^\n]*\n.*?^\s*`{3,}\s*$|^\s*~{3,}[^\n]*\n.*?^\s*~{3,}\s*$|`[^`\n]*`)', text, flags=re.M | re.S)

        def include(match):
            path, url = self.destination(match[1].strip(), source, output)
            if path.suffix in ('.csv','.json'):
                return self.dataset(path,match[1].strip(),url)
            if path.suffix != '.md':
                raise ValueError('include只用于Markdown、CSV或JSON资料：' + str(path))
            raw = path.read_text(encoding='utf-8')
            fragment = unquote(urlsplit(match[1].strip()).fragment)
            if fragment:
                headings = outline(raw)
                selected = next((h for h in headings if h['title'] == fragment), None)
                if not selected:
                    raise ValueError('引用的小节不存在：' + match[1])
                heading=self.render(self.prepare('#'*selected['level']+' '+selected['title'],path,output),path,output)
                anchor=re.search(r'<h[1-3]\b[^>]*\bid="([^"]+)"',heading)
                if not anchor:raise ValueError('引用的小节没有可用地址：'+match[1])
                url=url.split('#')[0]+'#'+anchor[1]
                end = next((h['line'] - 1 for h in headings if h['line'] > selected['line'] and h['level'] <= selected['level']), len(raw.splitlines()))
                raw = '# ' + selected['title'] + '\n\n' + '\n'.join(raw.splitlines()[selected['line']:end])
            raw = re.sub(r'\]\(#([^\n)]+)\)', lambda m: '](' + path.name + '#' + m[1] + ')', raw)
            raw = self.expand(raw, path, output, trail + (source,))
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
            blocks=[]
            def preserve(markup):
                token='INLINE_MATERIAL_SLOT_'+str(len(blocks))+'_END'
                while token in chunks[index]:token+='X'
                blocks.append((token,markup))
                return token
            chunk = re.sub(r'^\{\{include:([^\n}]+)\}\}\s*$', lambda m:preserve(include(m)), chunks[index], flags=re.M)
            def image(match):
                markup=media(match)
                return preserve(markup) if markup!=match[0] else markup
            chunk=re.sub(r'!\[([^\]\n]*)\]\(([^\n)]+)\)', image, chunk)
            chunk=self.prepare(chunk,source,output)
            for token,markup in blocks:chunk=chunk.replace(token,markup)
            chunks[index]=chunk
        return ''.join(chunks)
