"""Reproducible, self-authored teaching assets for the public experience.

The bag is an SVG illustration, not a photo or model-generated product image.
The editable HTML uses the tested poster editor. Video uses a JSON timeline,
self-authored frames and the course's existing original music. No model calls.
"""
from pathlib import Path
from xml.sax.saxutils import escape
import json
import re
import subprocess
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / 'courses/ai-collaboration-basics/materials/P00_公开课'


def validate_timeline(timeline):
    if timeline.get('size') != [720, 1280]:
        raise ValueError('这份教学工程仅支持720×1280；修改尺寸需要同时调整版式。')
    if type(timeline.get('fps')) is not int or not 1 <= timeline['fps'] <= 60:
        raise ValueError('帧率需要是1至60之间的整数。')
    if not timeline.get('scenes') or any(type(s.get('seconds')) is not int or s['seconds'] <= 0 for s in timeline['scenes']):
        raise ValueError('每个镜头的时长需要是正整数秒。')


def build():
    timeline_path = TARGET / '短片工程.json'
    if timeline_path.exists():
        timeline = json.loads(timeline_path.read_text())
    else:
        timeline = {'description': '自制教学示意；非模型或账号实测', 'size': [720, 1280], 'fps': 25, 'scenes': [{'seconds': 5, 'caption': x} for x in ['把日常，装进这一袋', '青禾帆布袋 · 浅米色', '38×34厘米 · 39元', '购买入口为教学占位']], 'music': '../V01_烘焙店短视频/素材/轻音乐.ogg'}
    validate_timeline(timeline)
    target = TARGET / '参考成果'
    target.mkdir(exist_ok=True)
    template = (ROOT / 'courses/ai-collaboration-basics/materials/B01_旧书交换海报/海报工作台.html').read_text()
    template = template.replace('旧书交换', '帆布袋宣传').replace('活动海报', '产品海报')
    template = template.replace('教学用虚构活动。', '产品为教学示意绘图，不代表真实商品。')
    template = template.replace('松果社区 · 周末帆布袋宣传', '青禾 · 自制产品示意')
    start = template.index('<circle cx="535"')
    end = template.index('<text id="s-rule"', start)
    bag = '''<g transform="translate(300 480)"><path d="M110 120V55C110 -35 310 -35 310 55V120" fill="none" stroke="#b9a788" stroke-width="32"/><path d="M30 110H390L420 400Q420 435 385 435H35Q0 435 0 400Z" fill="#e0d1b7" stroke="#b9a788" stroke-width="5"/><path d="M65 135L50 395M355 135L370 395" stroke="#c8b89b" stroke-width="3"/><text x="210" y="290" text-anchor="middle" font-size="48" fill="#466651">青禾</text><text x="210" y="339" text-anchor="middle" font-size="23" fill="#6d7667">教学示意绘图</text></g>'''
    template = template[:start] + bag + template[end:]
    template = template.replace('免费参加 · 全部活动信息为教学模拟，请勿据此赴约', '产品、品牌与价格为教学设定，不提供真实购买入口')
    labels = {'日期（最多20字）': '产品名（最多20字）', '时间（最多14字）': '价格（最多14字）', '地点（最多20字）': '入口说明（最多20字）', '参加要求（最多24字）': '产品信息（最多24字）', '参加入口（最多24字）': '教学标识（最多24字）', '让时间与地点更醒目': '让价格与产品信息更醒目', '日期、时间、地点对吗？': '产品、尺寸、价格对吗？'}
    for before, after in labels.items():
        template = template.replace(before, after)
    first = {'title1': '把日常', 'title2': '装进这一袋', 'subtitle': '给日常通勤的你', 'date': '青禾帆布袋', 'time': '39元', 'place': '购买入口（教学占位）', 'rule': '浅米色 · 38×34厘米', 'entry': '教学示意产品，不用于真实购买', 'emphasis': False}
    reference = {**first, 'emphasis': True}
    student = {**reference, 'title1': '上课出门', 'title2': '带上这一袋', 'subtitle': '给上学与日常出行的你'}
    data = {'cases': {'first': first, 'reference': reference, 'transfer': student}, 'palette': {'muted': {'background': '#ece8dc', 'text': '#8b897f'}, 'emphasis': {'background': '#1e5648', 'text': '#fff9e8'}}}
    template = re.sub(r'(<script id="task-data" type="application/json">)[\s\S]*?(</script>)', lambda m: m[1] + json.dumps(data, ensure_ascii=False) + m[2], template)
    (TARGET / '帆布袋海报工作台.html').write_text(template)
    for name, state in [('第一版', first), ('通勤参考', reference), ('学生参考', student)]:
        saved = template.replace('<script id="saved-state" type="application/json">null</script>', '<script id="saved-state" type="application/json">' + json.dumps(state, ensure_ascii=False) + '</script>')
        (target / (name + '.html')).write_text(saved)
        svg = re.search(r'<svg id="poster"[\s\S]*?</svg>', template)[0]
        for field, value in state.items():
            if field != 'emphasis':
                svg = re.sub(r'(<text id="s-' + field + r'"[^>]*?)/>', lambda m: m[1] + '>' + escape(str(value)) + '</text>', svg)
        if state['emphasis']:
            svg = svg.replace('fill="#ece8dc"', 'fill="#1e5648"').replace('fill="#8b897f"', 'fill="#fff9e8"')
        path = target / (name + '.svg')
        path.write_text(svg)
        subprocess.run(['inkscape', str(path), '--export-type=png', '--export-filename=' + str(target / (name + '.png'))], check=True, capture_output=True)
    # The two source illustrations are explicit vector sketches, not commercial photos.
    for name, transform in [('产品主体示意', ''), ('产品辅助示意', 'translate(85 0) skewX(-8)')]:
        (target / (name + '.svg')).write_text('<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1080" viewBox="0 0 1080 1080"><rect width="1080" height="1080" fill="#f5f0e3"/><g transform="' + transform + '">' + bag + '</g></svg>')
    if not timeline_path.exists():
        timeline_path.write_text(json.dumps(timeline, ensure_ascii=False, indent=2) + '\n')
    font = ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc', 32)
    poster = Image.open(target / '通勤参考.png').convert('RGB').resize((720, 960))
    frames = []
    for i, scene in enumerate(timeline['scenes']):
        image = Image.new('RGB', (720, 1280), '#f5f0e3')
        image.paste(poster, (0, 0))
        draw = ImageDraw.Draw(image)
        draw.text((40, 1040), scene['caption'], font=font, fill='#173f35')
        draw.text((40, 1140), '自制教学示意 · 配乐无口播', font=font.font_variant(size=24), fill='#516769')
        path = target / f'短片画面{i+1}.png'
        image.save(path)
        frames += ["file '" + path.name + "'", 'duration ' + str(scene['seconds'])]
    frames.append("file '" + path.name + "'")
    (target / '短片画面清单.txt').write_text('\n'.join(frames) + '\n')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', str(target / '短片画面清单.txt'), '-i', str((TARGET / timeline['music']).resolve()), '-t', str(sum(x['seconds'] for x in timeline['scenes'])), '-r', str(timeline['fps']), '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-movflags', '+faststart', str(target / '帆布袋宣传示意.mp4')], check=True)
    print('Public experience: editable poster, references, two SVG illustrations and 20-second audio video.')


if __name__ == '__main__':
    build()
