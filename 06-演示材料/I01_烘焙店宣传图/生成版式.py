"""开发复现：文字为可编辑SVG节点，照片独立引用，Inkscape实际渲染。"""
from pathlib import Path
import json
import subprocess
import tempfile
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent
SVG = "http://www.w3.org/2000/svg"
XLINK = "http://www.w3.org/1999/xlink"
ET.register_namespace("", SVG)
ET.register_namespace("xlink", XLINK)


def node(parent, name, **attributes):
    return ET.SubElement(parent, "{" + SVG + "}" + name, {key.replace("_", "-"): str(value) for key, value in attributes.items()})


def build(data, path, landscape=False, draft=False):
    width, height = (1920, 1080) if landscape else (1080, 1440)
    svg = ET.Element("{" + SVG + "}svg", {"width": str(width), "height": str(height), "viewBox": f"0 0 {width} {height}"})
    node(svg, "title").text = data["brand"] + " · " + data["title"]
    node(svg, "desc").text = "教学虚构宣传图。可编辑文字与合成照片分层；请连同素材文件夹保存。"
    node(svg, "rect", x=0, y=0, width=width, height=height, fill="#F4EDDF")
    defs = node(svg, "defs")
    clip = node(defs, "clipPath", id="photo-clip")
    area = (880, 0, 1040, 1080) if landscape else (60, 340, 960, 720)
    x, y, w, h = area
    node(clip, "rect", x=x, y=y, width=w, height=h)
    image = node(svg, "image", id="photo", x=x, y=y, width=w, height=h, preserveAspectRatio="xMidYMid slice", clip_path="url(#photo-clip)")
    name = "候选A_暖色含杯.jpg" if draft else "选定素材_移除杯子.jpg"
    image.set("{" + XLINK + "}href", "../素材/" + name)
    group = node(svg, "g", id="editable-copy", fill="#243B32", font_family="Noto Sans CJK SC,Microsoft YaHei,sans-serif")
    if landscape:
        fields = {
            "brand": (90, 112, 38), "title": (90, 320, 108), "products": (90, 430, 48),
            "date": (90, 620, 48), "time": (90, 720, 58), "service": (90, 860, 38),
            "cta": (90, 925, 34), "note": (90, 1020, 24)
        }
    else:
        fields = {
            "brand": (60, 98, 36), "title": (60, 218, 92), "products": (60, 294, 44),
            "date": (60, 1158, 48), "time": (60, 1236, 30 if draft else 52),
            "service": (60, 1310, 36), "cta": (640, 1310, 34), "note": (60, 1395, 24)
        }
    for key, (left, baseline, size) in fields.items():
        text = node(group, "text", id="copy-" + key, x=left, y=baseline, font_size=size)
        if key == "title":
            text.set("font-weight", "700")
        if key in ("date", "time"):
            text.set("fill", "#A54A2A")
        text.text = data[key]
    ET.ElementTree(svg).write(path, encoding="utf-8", xml_declaration=True)


def export(svg_path):
    with tempfile.TemporaryDirectory() as folder:
        png = Path(folder) / "render.png"
        subprocess.run(["inkscape", str(svg_path.resolve()), "--export-type=png", "--export-filename=" + str(png)], check=True, capture_output=True)
        subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(png), "-q:v", "2", "-frames:v", "1", str(svg_path.with_suffix(".jpg"))], check=True)


if __name__ == "__main__":
    data = json.loads((ROOT / "任务数据.json").read_text())
    output = ROOT / "参考成果"
    output.mkdir(exist_ok=True)
    for key, name, landscape, draft in [
        ("reference", "竖版_修改前", False, True),
        ("reference", "竖版_参考定稿", False, False),
        ("reference", "横版_门店屏", True, False),
        ("transfer", "迁移_竖版参考", False, False),
        ("transfer", "迁移_横版参考", True, False),
    ]:
        path = output / (name + ".svg")
        build(data[key], path, landscape, draft)
        export(path)
        print(name, flush=True)
