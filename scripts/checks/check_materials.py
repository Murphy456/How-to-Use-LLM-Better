"""课程结构、可访问文件和实际媒体规格检查；不是学习效果测试。"""
import datetime as _series_datetime
from zoneinfo import ZoneInfo as _SeriesZoneInfo
from course_checks import verify_all, modules
from reading import link_targets
from pathlib import Path
import csv, json, re, subprocess
from urllib.parse import unquote
import fitz
from PIL import Image

ROOT=Path(__file__).resolve().parents[2]
REPORT_DIR = ROOT / 'docs/verification/ai-collaboration-basics/series-regression'
REPORT_DIR.mkdir(parents=True, exist_ok=True)
errors=[]
links=0
for f in ROOT.rglob('*.md'):
    if '.git' in f.parts or 'dist' in f.parts: continue
    text=f.read_text()
    for target in link_targets(text):
        if re.match(r'^[a-zA-Z][a-zA-Z\d+.-]*:',target) or target.startswith('#'): continue
        target=unquote(target.split('#')[0])
        if not target: continue
        links+=1
        if not (f.parent/target).exists(): errors.append(f'{f.relative_to(ROOT)}: broken link {target}')
rows=verify_all(errors)
actual=[m['planned_minutes'] for m in modules() if m['id'] not in ('G00','P00')]
script_codes=[code for code,minutes in rows]
with (ROOT/'courses/ai-collaboration-basics/references/热点案例台账.csv').open() as f: cases=list(csv.DictReader(f))
if len(cases)!=21 or len({x['id'] for x in cases})!=21: errors.append('case id count')
pdf=fitz.open(ROOT/'courses/ai-collaboration-basics/materials/T1_文档/到场说明.pdf')
pdftext=''.join(p.get_text() for p in pdf)
if len(pdf)!=1 or '15:00' not in pdftext or '16:00' not in pdftext or '笔记本' not in pdftext: errors.append('PDF content/pages')
if '免费参加' in pdftext or '15:30' in pdftext: errors.append('PDF contains known teaching errors')
png=Image.open(ROOT/'courses/ai-collaboration-basics/materials/T2_图片/提醒图.png')
if png.size!=(1080,1350): errors.append('PNG size')
video=ROOT/'courses/ai-collaboration-basics/materials/T4_视频/无声动态分镜_待配音.mp4'
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_format','-show_streams','-of','json',str(video)]))
streams=probe['streams']; vs=next(x for x in streams if x['codec_type']=='video')
duration=float(probe['format']['duration'])
if (vs['width'],vs['height'])!=(1280,720) or abs(duration-45)>0.1: errors.append('video geometry/duration')
if any(x['codec_type']=='audio' for x in streams): errors.append('silent preview unexpectedly includes audio; update evidence')
decode=subprocess.run(['ffmpeg','-v','error','-i',str(video),'-f','null','-'],capture_output=True)
if decode.returncode or decode.stderr: errors.append('full video decode failed: '+decode.stderr.decode()[-500:])
timeline=json.loads((video.parent/'timeline.json').read_text())
if sum(x['duration'] for x in timeline['scenes'])!=45: errors.append('timeline duration')
srt=(video.parent/'字幕.srt').read_text()
if len(re.findall(r' --> ',srt))!=5 or '00:00:45,000' not in srt: errors.append('subtitle coverage')
report={"checked_on": _series_datetime.datetime.now(_SeriesZoneInfo("Asia/Shanghai")).date().isoformat(),'date':'2026-12-01','local_links_checked':links,'lessons':len(rows),'module_minutes':actual,'total_minutes':sum(actual),'script_lesson_coverage':len(script_codes),'case_records':len(cases),'pdf_pages':len(pdf),'png_size':png.size,'video':{'seconds':duration,'width':vs['width'],'height':vs['height'],'fps':vs['r_frame_rate'],'audio':False,'full_decode':'passed' if not decode.returncode and not decode.stderr else 'failed'},'errors':errors,'limits':['未检验真实模型账号或API调用','视频无声，仅分镜预览','HTML交互未完成浏览器运行测试','机器解码与抽帧不等于完整有声播放或真人试学']}
(REPORT_DIR / '结构与媒体检查.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(report,ensure_ascii=False,indent=2))
raise SystemExit(bool(errors))
