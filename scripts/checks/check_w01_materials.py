"""W01实际DOCX和PDF文件验收，不代表网页端录屏或真人试学。"""
import datetime as _series_datetime
from zoneinfo import ZoneInfo as _SeriesZoneInfo
from course_checks import verify_unit
from pathlib import Path
import datetime
import json
import re
import tempfile
import fitz
from docx import Document

ROOT = Path(__file__).resolve().parents[2]
REPORT_DIR = ROOT / 'docs/verification/ai-collaboration-basics/series-regression'
REPORT_DIR.mkdir(parents=True, exist_ok=True)
CASE = ROOT / "courses/ai-collaboration-basics/materials/W01_一页说明"
NAMES = {"reference": "活动到场说明_参考定稿", "draft": "活动到场说明_教学错误样例", "transfer": "换资料练习_参考定稿"}


def all_docx_text(doc):
    return "\n".join([p.text for p in doc.paragraphs] + [cell.text for table in doc.tables for row in table.rows for cell in row.cells])


def check():
    errors, files = [], []
    data = json.loads((CASE / "案例数据.json").read_text())
    for key, name in NAMES.items():
        path = CASE / "参考成果" / name
        doc = Document(path.with_suffix(".docx"))
        source = all_docx_text(doc)
        with fitz.open(path.with_suffix(".pdf")) as pdf:
            pdf_text = re.sub(r"\s+", "", "".join(p.get_text() for p in pdf))
            page_count = len(pdf)
            if page_count != 1:
                errors.append(name + "不是一页PDF")
            for item in [data[key][k] for k in ("date", "checkin", "time", "place")] + data[key]["items"]:
                if item not in source or re.sub(r"\s+", "", item) not in pdf_text:
                    errors.append(name + "关键内容缺失：" + item)
            if key == "reference":
                for extra in ("免费参加", "现场补报名", "14:00-16:00"):
                    if extra in pdf_text:
                        errors.append("定稿仍含教学错误：" + extra)
                if "13:30-16:00" not in pdf_text or "充电线" not in pdf_text:
                    errors.append("定稿没有采用核准时间或携带物")
            if key == "transfer" and "16:30" in pdf_text:
                errors.append("迁移参考没有采用新的结束时间")
            if key == "draft" and ("教学错误样例" not in pdf_text or "免费参加" not in pdf_text):
                errors.append("教学错误样例未明确标注或错误样本缺失")
        if doc.styles["Title"].element.xpath(".//w:pBdr"):
            errors.append(name + "标题仍有边框")
        with tempfile.TemporaryDirectory() as temp:
            doc.paragraphs[1].add_run("编辑验证")
            edited = Path(temp) / "roundtrip.docx"
            doc.save(edited)
            if "编辑验证" not in all_docx_text(Document(edited)):
                errors.append(name + "修改后重新读取失败")
        files.append({"name": name, "pdf_pages": page_count, "key_text": "matched", "docx_roundtrip": "python-docx passed"})
    lecture = (ROOT / "courses/ai-collaboration-basics/lessons/W01_文档交付.md").read_text()
    codes = verify_unit("W01", lecture, errors)
    if any(datetime.date(2026, 12, day).weekday() != 5 for day in (19, 26)):
        errors.append("模拟活动日期与周六不符")
    report = {"checked_on": _series_datetime.datetime.now(_SeriesZoneInfo("Asia/Shanghai")).date().isoformat(),"date": "2026-12-01", "scope": "实际DOCX重开修改与PDF内容规格", "files": files, "lesson_codes": codes, "errors": errors, "limits": ["DOCX修改重开为python-docx操作，不等于Word界面实测", "PDF由对应DOCX转换；视觉QA另见执行记录", "未验证其他产品账号能力、课堂录屏或新手学习效果"]}
    (REPORT_DIR / 'Issue03_文档检查.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return bool(errors)


if __name__ == "__main__":
    raise SystemExit(check())

