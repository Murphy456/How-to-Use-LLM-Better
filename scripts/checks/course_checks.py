"""Check the public lesson structure against the one maintained catalog."""
from pathlib import Path
import json
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'scripts'))
from build_series import load_series


def modules():
    return next(c['modules'] for c in load_series(ROOT)[1] if c['slug']=='ai-collaboration-basics')


def verify_unit(identifier, text, errors):
    unit = next(m for m in modules() if m['id'] == identifier)
    headings = re.findall(r'^## (.+)$', text, re.M)
    expected = [s['title'] for s in unit['sections']]
    if headings != expected:
        errors.append(identifier + '：正文与统一目录的节标题或次序不一致')
    if sum(s['minutes'] for s in unit['sections']) != unit['planned_minutes']:
        errors.append(identifier + '：逐节预算与单元预算不一致')
    if re.search(r'^#{1,3} [A-Z]\d{2}(?:\.\d{2})?\b', text, re.M):
        errors.append(identifier + '：标题仍显示内部课号')
    return headings


def verify_all(errors):
    result = []
    for unit in modules():
        if unit['sections']:
            verify_unit(unit['id'], (ROOT / unit['source']).read_text(), errors)
            if unit['id'] != 'P00':
                result.extend((unit['id'] + '.' + str(i + 1), s['minutes']) for i, s in enumerate(unit['sections']))
    return result
