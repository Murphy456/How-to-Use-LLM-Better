"""Keep maintenance identifiers out of learner prose without touching resource URLs."""
import re

NAMES = {
    'G00': '开始前的导读', 'P00': '公开体验', 'B01': '活动海报', 'B02': '方法回看',
    'W01': '一页说明', 'W02': '教师组卷', 'I01': '图片制作', 'D01': '数据分析',
    'P01': '汇报PPT', 'V01': '短视频制作', 'A01': '多份资料整理', 'A02': 'API模拟',
    'X01': '独立练习', 'T1': '到场说明补充练习', 'T2': '提醒图补充练习',
    'T3': '多份资料补充练习', 'T4': '分镜补充练习',
    'M01': '开始前的导读', 'M02': '活动海报', 'M03': '一页说明', 'M04': '图片制作',
    'M05': '短视频制作', 'M06': '多份资料整理', 'M07': 'API模拟', 'M08': '独立练习',
}
IDENTIFIER = re.compile(r'(?<![A-Za-z0-9_/])(' + '|'.join(NAMES) + r')(?:\.\d{2})?(?![A-Za-z0-9_/])')


def visible_names(text):
    """Inline literals, code fences and link destinations are maintenance-safe."""
    output, fenced = [], False
    for line in text.splitlines():
        if line.lstrip().startswith(('```', '~~~')):
            fenced = not fenced
        if not fenced:
            pieces = re.split(r'(\]\([^\n)]*\)|`[^`]*`|<a\b[^>]*>)', line)
            line = ''.join(piece if piece.startswith(('](', '`', '<a')) else IDENTIFIER.sub(lambda m: NAMES[m[1]], piece) for piece in pieces)
        output.append(line)
    return '\n'.join(output) + '\n'
