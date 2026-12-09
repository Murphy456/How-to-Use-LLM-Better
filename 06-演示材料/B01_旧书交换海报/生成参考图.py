"""从工作台的SVG与案例数据生成参考文件；这是素材构建，不是浏览器交互实测。"""
from pathlib import Path
import json, re, subprocess, xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent
NS = {"s": "http://www.w3.org/2000/svg"}
ET.register_namespace("", NS["s"])


def build():
    html = (ROOT / "海报工作台.html").read_text(encoding="utf-8")
    payload = json.loads(re.search(r'<script id="task-data" type="application/json">([\s\S]*?)</script>', html)[1])
    data, palette = payload["cases"], payload["palette"]
    svg_source = re.search(r'<svg id="poster"[\s\S]*?</svg>', html)[0]
    target = ROOT / "参考成果"
    target.mkdir(exist_ok=True)
    names = {"first": "第一版", "reference": "参考定稿", "transfer": "亲子迁移参考"}
    for key, state in data.items():
        tree = ET.fromstring(svg_source)
        for field, value in state.items():
            if field == "emphasis":
                continue
            element = tree.find(f".//*[@id='s-{field}']")
            if element is None:
                raise ValueError(f"找不到SVG文字字段：{field}")
            element.text = value
        colors = palette["emphasis" if state["emphasis"] else "muted"]
        tree.find(".//*[@id='info']").set("fill", colors["background"])
        tree.find(".//*[@id='facts']").set("fill", colors["text"])
        name = names[key]
        svg_file = target / (name + ".svg")
        svg_file.write_text(ET.tostring(tree, encoding="unicode"), encoding="utf-8")
        subprocess.run(["inkscape", str(svg_file), "--export-type=png", "--export-filename=" + str(target / (name + ".png")), "--export-width=1080", "--export-height=1440"], check=True, capture_output=True)
        saved = json.dumps(state, ensure_ascii=False).replace("<", "\\u003c")
        project = re.sub(r'(<script id="saved-state" type="application/json">)[\s\S]*?(</script>)', lambda m: m[1] + saved + m[2], html)
        (target / (name + ".html")).write_text(project, encoding="utf-8")
    print("已从SVG源图构建三组参考成果；未执行浏览器下载与重新打开验证。")


if __name__ == "__main__":
    build()

