"""B02素材的验收检查；不执行浏览器或替代真人试学。"""
import datetime as _series_datetime
from zoneinfo import ZoneInfo as _SeriesZoneInfo
from course_checks import verify_unit
from pathlib import Path
import json
import re
import xml.etree.ElementTree as ET
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
REPORT_DIR = ROOT / 'docs/verification/ai-collaboration-basics/series-regression'
REPORT_DIR.mkdir(parents=True, exist_ok=True)
CASE = ROOT / "courses/ai-collaboration-basics/materials/B02_排查与改稿"


def check():
    errors = []
    lecture = (ROOT / "courses/ai-collaboration-basics/lessons/B02_方法回看.md").read_text()
    codes = verify_unit("B02", lecture, errors)
    before = ET.fromstring((ROOT / "courses/ai-collaboration-basics/materials/B01_旧书交换海报/参考成果/参考定稿.svg").read_text())
    after = ET.fromstring((CASE / "调整后.svg").read_text())
    original_time = before.find(".//*[@id='s-time']")
    updated_time = after.find(".//*[@id='s-time']")
    if original_time.text != "14:00—16:00" or updated_time.text != "15:00—17:00":
        errors.append("时间变化与模拟通知不符")
    original_time.text = "15:00—17:00"
    if ET.tostring(before) != ET.tostring(after):
        errors.append("源图存在时间以外的改动")
    with Image.open(CASE / "调整后.png") as image:
        image.load()
        dimensions = image.size
        if dimensions != (1080, 1440):
            errors.append("B02参考PNG尺寸不符")
    if (CASE / "调整后.png").read_bytes() == (ROOT / "courses/ai-collaboration-basics/materials/B01_旧书交换海报/参考成果/参考定稿.png").read_bytes():
        errors.append("新旧参考图相同")
    report = {"checked_on": _series_datetime.datetime.now(_SeriesZoneInfo("Asia/Shanghai")).date().isoformat(),
        "date": "2026-12-01",
        "scope": "B02讲稿与静态参考文件",
        "lesson_codes": codes,
        "reference_change": {"from": "14:00—16:00", "to": "15:00—17:00", "other_svg_content_unchanged": ET.tostring(before) == ET.tostring(after)},
        "png_dimensions": dimensions,
        "errors": errors,
        "limits": ["参考PNG由Inkscape从SVG构建", "未执行浏览器新时间练习", "未验证零基础学员独立完成或讲课实际时长"],
    }
    (REPORT_DIR / 'Issue02_结构与参考素材检查.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return bool(errors)


if __name__ == "__main__":
    raise SystemExit(check())

