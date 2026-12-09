"""用原始记录独立复算，再检查实际XLSX数值、公式、图表绑定与原始字段。"""
import datetime as _series_datetime
from zoneinfo import ZoneInfo as _SeriesZoneInfo
from course_checks import verify_unit
from pathlib import Path
import argparse
import csv
import datetime
import json
import re
import xml.etree.ElementTree as ET
import zipfile

ROOT = Path(__file__).resolve().parents[2]
REPORT_DIR = ROOT / 'docs/verification/ai-collaboration-basics/series-regression'
REPORT_DIR.mkdir(parents=True, exist_ok=True)
CASE = ROOT / "courses/ai-collaboration-basics/materials/D01_报名数据分析"
S = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
C = "http://schemas.openxmlformats.org/drawingml/2006/chart"
A = "http://schemas.openxmlformats.org/drawingml/2006/main"


def calculate(case, deduplicate=True):
    seen, processed, groups = {}, [], {}
    for row in case["rows"]:
        record, order, date, channel, course, paid, refund, state, note = row
        channel = {"微信群": "社群", "": "未记录"}.get(channel, channel)
        if order in seen and row[1:8] != seen[order][1:8]:
            raise ValueError("重复订单业务字段冲突，不能直接保留首条：" + order)
        if order in seen and deduplicate:
            decision = "重复"
        elif not case["start"] <= date <= case["end"]:
            decision = "期间外"
        elif state == "已取消":
            decision = "取消"
        elif state not in ("已支付", "已退款", "部分退款"):
            decision = "状态待核"
        elif paid is None or refund is None:
            decision = "金额缺失"
        elif paid < 0 or refund < 0 or refund > paid:
            decision = "金额待核"
        else:
            decision = "纳入"
        seen.setdefault(order, row)
        net = paid - refund if decision == "纳入" else None
        processed.append(row + [channel, decision, net])
        group = groups.setdefault(channel, {"orders": 0, "paid": 0, "refund": 0, "net": 0, "pending": 0})
        if decision == "纳入":
            for key, value in (("orders", 1), ("paid", paid), ("refund", refund), ("net", net)):
                group[key] += value
        if decision in ("金额缺失", "金额待核", "状态待核"):
            group["pending"] += 1
    totals = {key: sum(group[key] for group in groups.values()) for key in ("orders", "paid", "refund", "net", "pending")}
    counts = {label: sum(row[-2] == label for row in processed) for label in ("纳入", "重复", "期间外", "取消", "金额缺失")}
    return {"groups": groups, "totals": totals, "counts": counts}, processed


def read_xlsx(path):
    with zipfile.ZipFile(path) as archive:
        shared = []
        if "xl/sharedStrings.xml" in archive.namelist():
            shared = ["".join(si.itertext()) for si in ET.fromstring(archive.read("xl/sharedStrings.xml"))]
        sheets = []
        for filename in ("xl/worksheets/sheet1.xml", "xl/worksheets/sheet2.xml"):
            cells = {}
            for cell in ET.fromstring(archive.read(filename)).iter("{" + S + "}c"):
                raw = cell.find("{" + S + "}v")
                value = raw.text if raw is not None else None
                kind = cell.get("t")
                if kind == "s" and value is not None:
                    value = shared[int(value)]
                elif kind == "inlineStr":
                    value = "".join(cell.find("{" + S + "}is").itertext())
                elif kind == "e":
                    raise ValueError("XLSX公式错误：" + cell.get("r") + "=" + str(value))
                elif kind not in ("str", "s", "inlineStr") and value is not None:
                    value = float(value)
                formula = cell.find("{" + S + "}f")
                cells[cell.get("r")] = (value, formula.text if formula is not None else None)
            sheets.append(cells)
        charts = [filename for filename in archive.namelist() if re.search(r"/charts/chart\d+\.xml$", filename)]
        chart = ET.fromstring(archive.read(charts[0])) if len(charts) == 1 else None
        return sheets, chart


def check(native_workbook=None):
    errors = []
    data = json.loads((CASE / "案例数据.json").read_text())
    reports = {}
    for key, expected in (("reference", [16, 1835, 148, 1687, 1]), ("transfer", [9, 992, 198, 794, 1])):
        report, processed = calculate(data[key])
        if list(report["totals"].values()) != expected:
            errors.append(key + "独立复算与控制值不符")
        reports[key] = report
        filename = "处理明细.csv" if key == "reference" else "迁移处理参考.csv"
        with (CASE / filename).open("w", encoding="utf-8-sig", newline="") as handle:
            writer = csv.writer(handle)
            writer.writerow(data["columns"] + ["归并渠道", "处理结果", "已知净收（元）"])
            writer.writerows(processed)
    incorrect, _ = calculate(data["reference"], deduplicate=False)
    if incorrect["totals"]["net"] != 1786 or incorrect["totals"]["net"] - reports["reference"]["totals"]["net"] != 99:
        errors.append("重复计入的教学错误对照不符")
    book = CASE / "参考成果/报名数据分析.xlsx"
    sheets, chart = read_xlsx(book)
    totals = [sheets[0][col + "12"][0] for col in "BCDEF"]
    if totals != [16, 1835, 148, 1687, 1]:
        errors.append("实际XLSX缓存汇总与独立复算不符")
    for index, row in enumerate(data["reference"]["rows"], 6):
        for column, expected in zip("ABCDEFGHI", row):
            value, formula = sheets[1].get(column + str(index), (None, None))
            if column == "C":
                expected = (datetime.date.fromisoformat(expected) - datetime.date(1899, 12, 30)).days
            if expected in (None, ""):
                matches = value in (None, "")
            else:
                matches = value == expected
            if not matches or formula is not None:
                errors.append(f"原始字段改变：{column}{index}")
    formula_results = True
    for index, row in enumerate(calculate(data["reference"])[1], 6):
        if sheets[1][f"L{index}"][0] != row[-2] or sheets[1].get(f"M{index}", (None,))[0] not in (row[-1], "" if row[-1] is None else row[-1]):
            formula_results = False
            errors.append(f"实际XLSX处理结果不符：源行{index}")
    bindings = [] if chart is None else [node.text.replace("'", "") for node in chart.iter("{" + C + "}f") if "!" in (node.text or "")]
    if set(bindings) != {"汇总!$A$8:$A$11", "汇总!$E$8:$E$11"}:
        errors.append("原生图表没有绑定渠道与已知净收四行")
    chart_values = [] if chart is None else [float(node.text) for node in chart.findall(".//{" + C + "}val//{" + C + "}numCache/{" + C + "}pt/{" + C + "}v")]
    if chart_values != [595, 547, 446, 99]:
        errors.append("原生图表缓存值与汇总不符")
    series_color = [] if chart is None else [node.get("val") for node in chart.findall(".//{" + C + "}ser/{" + C + "}spPr/{" + A + "}solidFill/{" + A + "}srgbClr")]
    if series_color != ["43699B"]:
        errors.append("保存后原生图表系列颜色不符")
    native = {"method": "未提供本机表格引擎副本", "passed": None}
    if native_workbook:
        native_sheets, _ = read_xlsx(native_workbook)
        values = [native_sheets[0][col + "12"][0] for col in "BCDEF"]
        native = {"method": "LibreOffice无界面重开并重算的独立副本", "totals": values, "passed": values == totals}
        if not native["passed"]:
            errors.append("本机表格引擎重算结果不符")
    codes = verify_unit("D01", (ROOT / "courses/ai-collaboration-basics/lessons/D01_数据分析.md").read_text(), errors)
    report = {"checked_on": _series_datetime.datetime.now(_SeriesZoneInfo("Asia/Shanghai")).date().isoformat(),"date": "2026-12-01", "source_recalculation": reports, "intentional_duplicate_error_net": incorrect["totals"]["net"], "saved_xlsx_totals": totals, "source_fields_preserved": not any(e.startswith("原始字段") for e in errors), "row_formula_results_match": formula_results, "native_chart": {"bindings": bindings, "values": chart_values, "series_color": series_color}, "native_engine": native, "lesson_codes": codes, "errors": errors, "limits": ["全部数据为自制模拟，不是运营实绩", "原生文件与计算引擎重算不代表学员Excel或WPS界面已验证", "视觉检查另记，真人学习效果与教学计时待验"]}
    (REPORT_DIR / 'Issue06_数据与工作簿检查.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return bool(errors)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--native-workbook", type=Path)
    raise SystemExit(check(parser.parse_args().native_workbook))
