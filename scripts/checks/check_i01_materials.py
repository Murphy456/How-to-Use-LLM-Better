"""检查I01实际SVG、照片引用、导出尺寸及一次局部修改复现。"""
import datetime as _series_datetime
from zoneinfo import ZoneInfo as _SeriesZoneInfo
from course_checks import verify_unit
from pathlib import Path
import hashlib
import json
import shutil
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from PIL import Image, ImageChops

ROOT = Path(__file__).resolve().parents[2]
REPORT_DIR = ROOT / 'docs/verification/ai-collaboration-basics/series-regression'
REPORT_DIR.mkdir(parents=True, exist_ok=True)
CASE = ROOT / "courses/ai-collaboration-basics/materials/I01_烘焙店宣传图"
SVG = "http://www.w3.org/2000/svg"
XLINK = "http://www.w3.org/1999/xlink"
ET.register_namespace("", SVG)
ET.register_namespace("xlink", XLINK)


def texts(tree):
    return {node.get("id").removeprefix("copy-"): node.text for node in tree.iter("{" + SVG + "}text")}


def render(source, target):
    subprocess.run(["inkscape", str(source.resolve()), "--export-type=png", "--export-filename=" + str(target)], capture_output=True, check=True)


def check():
    errors, files = [], []
    data = json.loads((CASE / "任务数据.json").read_text())
    manifest = json.loads((CASE / "素材/素材记录.json").read_text())
    for asset in manifest["assets"]:
        path = CASE / "素材" / (asset["name"] + ".jpg")
        if hashlib.sha256(path.read_bytes()).hexdigest() != asset["packaged_jpeg_sha256"]:
            errors.append(path.name + "素材校验值变化")
        with Image.open(path) as picture:
            if picture.size != tuple(manifest["original_size"]):
                errors.append(path.name + "素材尺寸不符")
    for key, name, size in [
        ("reference", "竖版_修改前", (1080, 1440)),
        ("reference", "竖版_参考定稿", (1080, 1440)),
        ("reference", "横版_门店屏", (1920, 1080)),
        ("transfer", "迁移_竖版参考", (1080, 1440)),
        ("transfer", "迁移_横版参考", (1920, 1080)),
    ]:
        path = CASE / "参考成果" / (name + ".svg")
        tree = ET.parse(path)
        if texts(tree) != data[key]:
            errors.append(name + "文字与核准资料不符")
        if tuple(int(tree.getroot().get(attr)) for attr in ("width", "height")) != size:
            errors.append(name + "SVG尺寸不符")
        photo = tree.find(".//{" + SVG + "}image")
        linked = path.parent / photo.get("{" + XLINK + "}href")
        if not linked.is_file() or photo.get("preserveAspectRatio") != "xMidYMid slice":
            errors.append(name + "素材不可达或照片未等比显示")
        with Image.open(path.with_suffix(".jpg")) as picture:
            picture.load()
            if picture.size != size:
                errors.append(name + "实际JPG尺寸不符")
        query = subprocess.check_output(["inkscape", str(path.resolve()), "--query-all"], stderr=subprocess.DEVNULL).decode()
        for line in query.splitlines():
            parts = line.split(",")
            if len(parts) == 5 and parts[0].startswith("copy-"):
                x, y, w, h = map(float, parts[1:])
                if x < 0 or y < 0 or x + w > size[0] or y + h > size[1]:
                    errors.append(name + "文字超出画布：" + parts[0])
        files.append({"name": name, "export_size": list(size), "copy_matches": texts(tree) == data[key], "photo_exists": linked.is_file(), "copy_within_canvas": not any(e.startswith(name + "文字超出") for e in errors)})
    with tempfile.TemporaryDirectory() as temp:
        copied = Path(temp) / "case"
        shutil.copytree(CASE, copied)
        before = copied / "参考成果/竖版_修改前.svg"
        final = copied / "参考成果/竖版_参考定稿.svg"
        tree = ET.parse(before)
        original_text = texts(tree)
        tree.find(".//{" + SVG + "}text[@id='copy-time']").set("font-size", "52")
        tree.find(".//{" + SVG + "}image").set("{" + XLINK + "}href", "../素材/选定素材_移除杯子.jpg")
        edited = copied / "参考成果/复现修改.svg"
        tree.write(edited, encoding="utf-8", xml_declaration=True)
        reopened = ET.parse(edited)
        text_preserved = texts(reopened) == original_text
        before_png, final_png = Path(temp) / "edited.png", Path(temp) / "final.png"
        render(edited, before_png)
        render(final, final_png)
        with Image.open(before_png) as edited_image, Image.open(final_png) as expected_image:
            same = ImageChops.difference(edited_image.convert("RGB"), expected_image.convert("RGB")).getbbox() is None
        if not text_preserved or not same:
            errors.append("局部修改重开渲染未复现参考定稿或改变了文字")
    lecture = (ROOT / "courses/ai-collaboration-basics/lessons/I01_图片制作.md").read_text()
    import re
    codes = verify_unit("I01", (ROOT / "courses/ai-collaboration-basics/lessons/I01_图片制作.md").read_text(), errors)
    report = {"checked_on": _series_datetime.datetime.now(_SeriesZoneInfo("Asia/Shanghai")).date().isoformat(),"date": "2026-12-01", "scope": "实际SVG/JPG、素材与局部源文件修改复现", "files": files, "local_edit": {"copy_preserved": text_preserved, "render_matches_final": same, "method": "程序修改SVG、保存重读、Inkscape打开渲染"}, "reading_sizes": {"portrait": [360, 480], "landscape": [960, 540]}, "lesson_codes": codes, "errors": errors, "limits": ["杯子移除与纹理变化通过人工查看照片判定，非像素不变证明", "桌面阅读大小视觉QA另记，不代表真实手机平台或门店屏幕", "学员编辑器GUI与账号套餐未实测"]}
    (REPORT_DIR / 'Issue05_图片检查.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return bool(errors)


if __name__ == "__main__":
    raise SystemExit(check())
