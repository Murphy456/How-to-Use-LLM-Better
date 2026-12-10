"""Derive reader numbering and author locations from the same Markdown outline."""
import re


def prose_lines(text):
    fence = None
    for line, value in enumerate(text.splitlines(), 1):
        marker = re.match(r'^\s*(`{3,}|~{3,})', value)
        if marker:
            token = marker[1]
            if fence is None:
                fence = token
            elif token[0] == fence[0] and len(token) >= len(fence):
                fence = None
            continue
        if fence:
            continue
        yield line,value


def outline(text):
    headings = []
    for line,value in prose_lines(text):
        match = re.match(r'^(#{1,3})\s+(.+?)\s*#*\s*$', value)
        if match:
            headings.append({'level': len(match[1]), 'title': match[2], 'line': line})
    return headings


def link_targets(text):
    prose='\n'.join(re.sub(r'`[^`]*`','',value) for _,value in prose_lines(text))
    return re.findall(r'\[[^\]]*\]\(([^)]+)\)',prose)


def number_headings(markup, chapter):
    section = subsection = 0

    def replace(match):
        nonlocal section, subsection
        level, attrs, text = match.groups()
        if level == '2':
            section += 1
            subsection = 0
            label = f'{chapter}.{section}'
        else:
            subsection += 1
            label = f'{chapter}.{section}.{subsection}'
        return f'<h{level}{attrs}><span class="section-number">{label} </span>{text}</h{level}>'

    return re.sub(r'<h([23])([^>]*)>(.*?)</h[23]>', replace, markup, flags=re.S)
