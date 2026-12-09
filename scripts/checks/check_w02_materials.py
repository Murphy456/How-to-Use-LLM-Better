"""核对W02原式、实际DOCX原生公式、答案等价性与PDF分页。"""
import datetime as _series_datetime
from zoneinfo import ZoneInfo as _SeriesZoneInfo
from course_checks import verify_unit
from pathlib import Path
import json
import re
import tempfile
import fitz
import sympy as sp
from sympy.parsing.sympy_parser import parse_expr, standard_transformations, implicit_multiplication_application, rationalize
from docx import Document
from docx.oxml.ns import qn

ROOT = Path(__file__).resolve().parents[2]
REPORT_DIR = ROOT / 'docs/verification/ai-collaboration-basics/series-regression'
REPORT_DIR.mkdir(parents=True, exist_ok=True)
CASE = ROOT / "courses/ai-collaboration-basics/materials/W02_教师组卷"
X = sp.Symbol("x")
TRANSFORM = standard_transformations + (implicit_multiplication_application, rationalize)


def expression(text):
    return parse_expr(text, local_dict={"x": X}, transformations=TRANSFORM)


def solve(text):
    left, right = text.split("=")
    return sp.solve(expression(left) - expression(right), X)


def math_text(element):
    if element.tag == qn("m:t"):
        return element.text or ""
    if element.tag == qn("m:f"):
        numerator = math_text(element.find(qn("m:num")))
        denominator = math_text(element.find(qn("m:den")))
        return f"({numerator})/({denominator})"
    return "".join(math_text(child) for child in element)


def check():
    errors, results, files = [], [], []
    data = json.loads((CASE / "题目数据.json").read_text())
    for key, title in (("reference", "一元一次方程"), ("transfer", "换题迁移")):
        if [q["id"] for q in data[key]] != list(range(1, 9)):
            errors.append(key + "题号不完整")
        for question in data[key]:
            answer = sp.Integer(question["solution"])
            equations = [question["equation"]] + question["steps"]
            steps_equivalent = True
            for equation in equations:
                if solve(equation) != [answer]:
                    steps_equivalent = False
                    errors.append(f"{key}第{question['id']}题解法不等价：{equation}")
            left, right = map(expression, question["equation"].split("="))
            values = [sp.simplify(side.subs(X, answer)) for side in (left, right)]
            if values != [sp.Rational(question["check_value"])] * 2:
                errors.append(f"{key}第{question['id']}题代回结果不符")
            results.append({"task": key, "id": question["id"], "solution": str(answer), "left": str(values[0]), "right": str(values[1]), "steps_equivalent": steps_equivalent, "source": question["source"]})
        for ending, answers in (("练习卷", False), ("答案与解析", True)):
            name = title + "_" + ending
            base = CASE / "参考成果" / name
            doc = Document(base.with_suffix(".docx"))
            maths = doc.element.xpath(".//m:oMath")
            expected_solutions, expected_equations = [], []
            for question in data[key]:
                expected_solutions.append(question["solution"])
                expected_equations.append(question["equation"])
                if answers:
                    expected_solutions.extend([question["solution"]] * len(question["steps"]))
                    expected_equations.extend(question["steps"])
            if len(maths) != len(expected_solutions):
                errors.append(name + "公式数量不符")
            for node, expected, intended in zip(maths, expected_solutions, expected_equations):
                if solve(math_text(node)) != [expected]:
                    errors.append(name + "实际DOCX公式求解结果不符：" + math_text(node))
                actual_sides = list(map(expression, math_text(node).split("=")))
                intended_sides = list(map(expression, intended.split("=")))
                if any(sp.simplify(actual - target) != 0 for actual, target in zip(actual_sides, intended_sides)):
                    errors.append(name + "实际DOCX原式或步骤与命题单不一致")
            fractions = doc.element.xpath(".//m:f")
            if len(fractions) != 3 or doc.element.xpath(".//w:drawing"):
                errors.append(name + "分式未保留为三个原生公式结构")
            if doc.styles["Title"].element.xpath(".//w:pBdr"):
                errors.append(name + "仍有标题装饰线")
            with tempfile.TemporaryDirectory() as temp:
                value = fractions[1].find(".//" + qn("m:t"))
                value.text += " + 1"
                target = Path(temp) / "edited.docx"
                doc.save(target)
                reopened = Document(target)
                formula_roundtrip = reopened.element.xpath(".//m:f")[1].find(".//" + qn("m:t")).text.endswith(" + 1")
                if not formula_roundtrip:
                    errors.append(name + "公式修改保存重开失败")
            with fitz.open(base.with_suffix(".pdf")) as pdf:
                if len(pdf) != 2:
                    errors.append(name + "PDF不是2页")
                for page_no, page in enumerate(pdf):
                    text = re.sub(r"\s+", "", page.get_text())
                    ids = re.findall(r"第(\d+)题", text)
                    expected = [str(n) for n in range(page_no * 4 + 1, page_no * 4 + 5)]
                    if ids != expected:
                        errors.append(name + f"PDF第{page_no+1}页题号不符：{ids}")
                    if answers and text.count("代回原式") != 4:
                        errors.append(name + "PDF代回检查缺失或跨页")
                    if not answers and any(item in text for item in ("代回原式", "答案与解析")):
                        errors.append(name + "学生题卷混入答案")
                page_count = len(pdf)
            files.append({"name": name, "pdf_pages": page_count, "native_math": len(maths), "native_fractions": len(fractions), "formula_edit_roundtrip": {"method": "python-docx", "passed": formula_roundtrip}})
    wrong = "3*(2*x+1)=5*x+4"
    if solve(wrong) != [1] or solve(data["reference"][5]["equation"]) != [17]:
        errors.append("第6题错误修订的对照不成立")
    corrected = CASE / "参考成果/第6题_错误与修订"
    doc = Document(corrected.with_suffix(".docx"))
    actual = [solve(math_text(n)) for n in doc.element.xpath(".//m:oMath")]
    intentional_error_checked = actual == [[17], [1], [1], [1], [17], [17], [17]]
    if not intentional_error_checked:
        errors.append("错误与修订DOCX的实际公式不符")
    with fitz.open(corrected.with_suffix(".pdf")) as pdf:
        if len(pdf) != 1 or "教学错误样例" not in pdf[0].get_text():
            errors.append("错误与修订PDF页数或标记不符")
        files.append({"name": corrected.name, "pdf_pages": len(pdf), "native_math": len(actual), "intentional_error_checked": intentional_error_checked})
    lecture = (ROOT / "courses/ai-collaboration-basics/lessons/W02_教师组卷.md").read_text()
    codes = verify_unit("W02", lecture, errors)
    report = {"checked_on": _series_datetime.datetime.now(_SeriesZoneInfo("Asia/Shanghai")).date().isoformat(),"date": "2026-12-01", "scope": "实际DOCX公式独立求解与编辑重开、PDF内容与分页", "questions": results, "files": files, "lesson_codes": codes, "errors": errors, "limits": ["符号求解用于本组自编方程，不替代教师判断实际教学适用性", "DOCX修改重开为程序操作，编辑器界面由学员自行实测", "视觉QA另记；纸张试打、网页录屏与真人教学未做"]}
    (REPORT_DIR / 'Issue04_公式与文档检查.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return bool(errors)


if __name__ == "__main__":
    raise SystemExit(check())
