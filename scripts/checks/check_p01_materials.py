"""核对P01原资料、实际PPTX原生对象和PDF；实际播放单独保留待验状态。"""
import datetime as _series_datetime
from zoneinfo import ZoneInfo as _SeriesZoneInfo
from course_checks import verify_unit
from pathlib import Path
import collections
import csv
import hashlib
import io
import json
import re
import statistics
import xml.etree.ElementTree as ET
import zipfile
import fitz

ROOT = Path(__file__).resolve().parents[2]
REPORT_DIR = ROOT / 'docs/verification/ai-collaboration-basics/series-regression'
REPORT_DIR.mkdir(parents=True, exist_ok=True)
CASE = ROOT / "courses/ai-collaboration-basics/materials/P01_客服试行汇报"
A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
C = "{http://schemas.openxmlformats.org/drawingml/2006/chart}"
P = "{http://schemas.openxmlformats.org/presentationml/2006/main}"
S = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"


def csv_rows(path):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def check():
    errors, calculations = [], {}
    data = json.loads((CASE / "案例数据.json").read_text())
    for key, prefix in (("reference", ""), ("transfer", "迁移")):
        d = data[key]
        rows = csv_rows(CASE / (prefix + "咨询分类记录.csv"))
        counts = collections.Counter(row["采用情况"] for row in rows)
        reasons = collections.Counter(row["弃用原因"] for row in rows if row["采用情况"] == "弃用")
        timed = csv_rows(CASE / (prefix + "计时记录.csv"))
        before = statistics.mean(float(row["原方式分钟"]) for row in timed)
        after = statistics.mean(float(row["辅助后分钟"]) for row in timed)
        if len(rows) != d["consultations"] or [counts[k] for k in ("直接可用", "修改后使用", "弃用")] != [d["direct"], d["modified"], d["discarded"]]:
            errors.append(key + "分类原始记录与汇总不符")
        if reasons != {row[0]: row[1] for row in d["reasons"]}:
            errors.append(key + "弃用原因与原记录不符")
        if len(timed) != d["timed_samples"] or (before, after) != (d["before_minutes"], d["after_minutes"]):
            errors.append(key + "计时均值不符")
        calculations[key] = {"records": len(rows), "counts": dict(counts), "direct_percent": round(100 * counts["直接可用"] / len(rows), 1), "timing_count": len(timed), "before_mean": before, "after_mean": after, "mean_difference": before - after, "proposed_hours": d["reviewers"] * d["hours_each"]}
    filename = CASE / "参考成果/客服试行汇报.pptx"
    with zipfile.ZipFile(filename) as archive:
        slides = sorted((n for n in archive.namelist() if re.fullmatch(r"ppt/slides/slide\d+\.xml", n)), key=lambda n: int(re.search(r"slide(\d+)\.xml", n)[1]))
        if len(slides) != 5:
            errors.append("实际PPTX不是5页")
        text = ["".join(ET.fromstring(archive.read(n)).itertext()) for n in slides]
        expected = {0: ["客服知识库", "5名客服，5天，60条咨询"], 1: ["38条建议回答", "63.3%", "38 / 60条咨询"], 2: ["6条弃用", "条款过期", "未收录", "答错对象"], 3: ["8条计时样本", "8分钟", "5分钟", "没有全量计时"], 4: ["申请4个工时", "2位同事各2小时", "所有回复人工确认"]}
        for index, pieces in expected.items():
            for piece in pieces:
                if piece not in text[index]:
                    errors.append(f"第{index+1}页缺少核准内容：{piece}")
        chart_names = [n for n in archive.namelist() if re.search(r"/charts/chart\d+\.xml$", n)]
        if len(chart_names) != 1:
            errors.append("原生图表数量不符")
        chart = ET.fromstring(archive.read(chart_names[0]))
        values = [float(n.text) for n in chart.findall(".//" + C + "val//" + C + "numCache/" + C + "pt/" + C + "v")]
        if values != [38, 16, 6]:
            errors.append("原生图表缓存不是38、16、6")
        embeddings = [n for n in archive.namelist() if n.startswith("ppt/embeddings/") and n.endswith(".xlsx")]
        embedded_values = []
        for name in embeddings:
            with zipfile.ZipFile(io.BytesIO(archive.read(name))) as workbook:
                for part in workbook.namelist():
                    if re.fullmatch(r"xl/worksheets/sheet\d+\.xml", part):
                        for cell in ET.fromstring(workbook.read(part)).iter(S + "c"):
                            value = cell.find(S + "v")
                            if value is not None and value.text is not None and cell.get("t") in (None, "n"):
                                embedded_values.append(float(value.text))
        if embedded_values != [38, 16, 6]:
            errors.append("图表内嵌数据工作簿不符")
        table = ET.fromstring(archive.read(slides[2])).find(".//" + A + "tbl")
        if table is None or len(table.findall(A + "tr")) != 4:
            errors.append("第3页没有4行原生表格")
        frame = ET.fromstring(archive.read("ppt/presentation.xml")).find(P + "sldSz")
        if frame is None or (frame.get("cx"), frame.get("cy")) != ("12192000", "6858000"):
            errors.append("演示画幅不是16:9")
    with fitz.open(CASE / "参考成果/客服试行汇报.pdf") as pdf:
        if len(pdf) != 5:
            errors.append("实际PDF不是5页")
        for index, pieces in expected.items():
            actual = re.sub(r"\s+", "", pdf[index].get_text())
            for piece in pieces:
                if re.sub(r"\s+", "", piece) not in actual:
                    errors.append(f"PDF第{index+1}页关键文字缺失")
    state = json.loads((ROOT / "docs/verification/ai-collaboration-basics/Issue07_验证状态.json").read_text())
    if hashlib.sha256(filename.read_bytes()).hexdigest() != state["pptx_sha256"]:
        errors.append("验证状态对应的PPTX版本不同")
    codes = verify_unit("P01", (ROOT / "courses/ai-collaboration-basics/lessons/P01_汇报PPT.md").read_text(), errors)
    report = {"checked_on": _series_datetime.datetime.now(_SeriesZoneInfo("Asia/Shanghai")).date().isoformat(),"date": "2026-12-01", "scope": "实际资料、PPTX原生对象及PDF内容；播放状态单列", "source_calculations": calculations, "slides": len(slides), "native_chart_values": values, "embedded_workbook_values": embedded_values, "native_table_slide": 3, "lesson_codes": codes, "edit_roundtrip": state["edit_roundtrip"], "playback": state["playback"], "errors": errors, "issue_acceptance_complete": not errors and state["playback"]["status"] == "passed", "limits": ["编辑重开为文件API操作，不冒充学员界面操作", "原生演示引擎转换预览不代替实际幻灯片播放", "所有业务资料与封面均为教学模拟"]}
    (REPORT_DIR / 'Issue07_演示文件检查.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return bool(errors)


if __name__ == "__main__":
    raise SystemExit(check())
