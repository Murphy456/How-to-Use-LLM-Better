"""检查新版目录与参考素材；不执行浏览器，不验证真人学习效果。"""
from pathlib import Path
from urllib.parse import unquote
import datetime
import json
import re
import subprocess
import xml.etree.ElementTree as ET

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
CASE = ROOT / "06-演示材料/B01_旧书交换海报"


def check():
    errors = []
    local_links = 0
    for source in ROOT.rglob("*.md"):
        if ".git" in source.parts:
            continue
        for target in re.findall(r"\[[^\]]*\]\(([^)]+)\)", source.read_text(encoding="utf-8")):
            if re.match(r"^[a-zA-Z][a-zA-Z\d+.-]*:", target) or target.startswith("#"):
                continue
            target = unquote(target.split("#")[0])
            if target:
                local_links += 1
                if not (source.parent / target).exists():
                    errors.append(f"{source.relative_to(ROOT)}: broken link {target}")
    course = (ROOT / "01-课程方案/新版课程地图.md").read_text(encoding="utf-8")
    lessons = re.findall(r"^\| ([BWDIPVAX]\d{2}\.\d{2}) \| (\d+) \|", course, re.M)
    totals = {}
    for code, minutes in lessons:
        totals[code.split(".")[0]] = totals.get(code.split(".")[0], 0) + int(minutes)
    if len(lessons) != 57 or len({code for code, _ in lessons}) != 57:
        errors.append("新版课节数量或课号唯一性不符")
    planned = {code: int(minutes) for code, minutes in re.findall(r"^\| ([BWDIPVAX]\d{2}) [^|]+ \| (\d+) \|", course, re.M)}
    if planned != totals:
        errors.append("单元预算与逐节合计不符")
    common = sum(totals.get(code, 0) for code in ("B01", "B02", "X01"))
    core = common + sum(totals.get(code, 0) for code in ("W01", "I01", "D01", "P01", "V01"))
    if common != 110 or core != 350 or sum(totals.values()) != 500:
        errors.append("学习路线的预算口径不符")
    script = (ROOT / "05-课程文稿/B01_海报入门.md").read_text(encoding="utf-8")
    if re.findall(r"^## (B01\.\d{2}) ", script, re.M) != [code for code, _ in lessons if code.startswith("B01.")]:
        errors.append("B01讲稿课节与地图不符")
    html = (CASE / "海报工作台.html").read_text(encoding="utf-8")
    data = json.loads(re.search(r'<script id="task-data" type="application/json">([\s\S]*?)</script>', html)[1])["cases"]
    if datetime.date(2026, 12, 12).weekday() != 5:
        errors.append("案例日期星期不符")
    names = {"first": "第一版", "reference": "参考定稿", "transfer": "亲子迁移参考"}
    media = []
    for key, name in names.items():
        image_file = CASE / "参考成果" / (name + ".png")
        with Image.open(image_file) as image:
            image.load()
            if image.size != (1080, 1440):
                errors.append(f"{name}: 图片尺寸不符")
        svg = ET.fromstring((CASE / "参考成果" / (name + ".svg")).read_text())
        strings = {e.get("id"): e.text for e in svg.iter() if e.tag.endswith("text")}
        for field, value in data[key].items():
            if field != "emphasis" and strings.get("s-" + field) != value:
                errors.append(f"{name}: 文字字段{field}不符")
        for exact in ("2026年12月12日（周六）", "14:00—16:00", "松果社区活动室"):
            if exact not in strings.values():
                errors.append(f"{name}: 关键事实不符：{exact}")
        if key == "transfer" and strings.get("s-rule") != "每组家庭带1—2本完整儿童读物":
            errors.append("迁移参考没有保留完整儿童读物要求")
        saved = (CASE / "参考成果" / (name + ".html")).read_text()
        state = json.loads(re.search(r'<script id="saved-state" type="application/json">([\s\S]*?)</script>', saved)[1])
        if state != data[key]:
            errors.append(f"{name}: 工程初始状态不符")
        media.append({"name": name, "size": [1080, 1440], "svg_fields": "matched", "project_state": "matched"})
    if (CASE / "参考成果/第一版.png").read_bytes() == (CASE / "参考成果/参考定稿.png").read_bytes():
        errors.append("修改前后参考图相同")
    javascript = re.findall(r"<script>([\s\S]*?)</script>", html)[0]
    result = subprocess.run(["node", "--check"], input=javascript, capture_output=True, text=True)
    if result.returncode:
        errors.append("JavaScript语法：" + result.stderr)
    report = {
        "date": "2026-12-01",
        "scope": "课程结构、源图与静态参考成果；不含浏览器交互",
        "lessons": len(lessons),
        "module_minutes": totals,
        "all_options_minutes": sum(totals.values()),
        "common_and_exit_minutes": common,
        "five_basic_paths_minutes": core,
        "one_path_minutes": [common + min(totals.get(c, 0) for c in ("W01", "W02", "I01", "D01", "P01", "V01")), common + max(totals.get(c, 0) for c in ("W01", "W02", "I01", "D01", "P01", "V01"))],
        "local_links_checked": local_links,
        "reference_artifacts": media,
        "javascript_syntax": result.returncode == 0,
        "errors": errors,
        "user_reported_browser_result": json.loads((ROOT / "04-开发与验证/Issue01_用户反馈.json").read_text())["original_reply"],
        "evidence_note": "浏览器结果为用户自报，非本检查程序执行",
        "pending": ["AI网页端完整操作与账号条件随内容优化补齐", "真人试学、试讲和录制后移"],
        "unknown_non_blocking": ["浏览器具体版本、本人PNG尺寸与SVG下载结果"],
        "operation_timing_required": False,
        "decision_date": "2026-12-07",
    }
    target = ROOT / "04-开发与验证/Issue01_结构与参考素材检查.json"
    target.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return bool(errors)


if __name__ == "__main__":
    raise SystemExit(check())

