"""构建W01教学DOCX；PDF由文档渲染器从对应DOCX导出。"""
from pathlib import Path
import json
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT = Path(__file__).resolve().parent


def font(style, size):
    style.font.name = "Noto Sans CJK SC"
    style.font.size = Pt(size)
    style.font.color.rgb = RGBColor(0, 0, 0)
    style.element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), "Noto Sans CJK SC")


def build_one(data, path):
    doc = Document()
    section = doc.sections[0]
    section.page_width, section.page_height = Inches(8.5), Inches(11)
    section.top_margin = section.bottom_margin = Inches(.8)
    section.left_margin = section.right_margin = Inches(.8)
    for name, size in [("Normal", 11), ("Title", 22), ("Heading 1", 14), ("List Bullet", 11)]:
        font(doc.styles[name], size)
        for border in list(doc.styles[name].element.xpath(".//w:pBdr")):
            border.getparent().remove(border)
    normal = doc.styles["Normal"].paragraph_format
    normal.line_spacing = 1.35
    normal.space_after = Pt(8)
    doc.styles["Title"].paragraph_format.space_after = Pt(15)
    doc.styles["Heading 1"].paragraph_format.space_before = Pt(18)
    doc.styles["Heading 1"].paragraph_format.space_after = Pt(8)
    doc.add_paragraph(data["title"], "Title")
    doc.add_paragraph(data["audience"])
    doc.add_heading("时间和地点", level=1)
    table = doc.add_table(rows=1, cols=2)
    table.autofit = False
    table.columns[0].width = Inches(1.3)
    table.columns[1].width = Inches(5.6)
    table.rows[0].cells[0].text = "项目"
    table.rows[0].cells[1].text = "安排"
    header = OxmlElement("w:tblHeader")
    table.rows[0]._tr.get_or_add_trPr().append(header)
    rows = [("活动日期", data["date"]), ("签到时间", data["checkin"]), ("活动时间", data["time"]), ("活动地点", data["place"])]
    for label, value in rows:
        a, b = table.add_row().cells
        a.text, b.text = label, value
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        border = OxmlElement("w:" + edge)
        for key, value in {"val": "single", "sz": "5", "color": "D9D9D9"}.items():
            border.set(qn("w:" + key), value)
        borders.append(border)
    table._tbl.tblPr.append(borders)
    for row_index, row in enumerate(table.rows):
        for col, cell in enumerate(row.cells):
            cell.width = Inches(1.3 if col == 0 else 5.6)
            cell.vertical_alignment = 1
            margins = OxmlElement("w:tcMar")
            for edge, amount in (("top", "95"), ("bottom", "95"), ("left", "140"), ("right", "140")):
                margin = OxmlElement("w:" + edge)
                margin.set(qn("w:w"), amount)
                margin.set(qn("w:type"), "dxa")
                margins.append(margin)
            cell._tc.get_or_add_tcPr().append(margins)
            if row_index == 0:
                shade = OxmlElement("w:shd")
                shade.set(qn("w:fill"), "E6EDF6")
                cell._tc.get_or_add_tcPr().append(shade)
            for paragraph in cell.paragraphs:
                paragraph.paragraph_format.space_after = Pt(1)
                paragraph.paragraph_format.line_spacing = 1.2
                for run in paragraph.runs:
                    if row_index == 0:
                        run.bold = True
    doc.add_heading("请准备", level=1)
    for item in data["items"]:
        doc.add_paragraph(item, "List Bullet")
    doc.add_paragraph(data["closing"])
    note = doc.add_paragraph("教学模拟资料 活动与地点均为虚构")
    for run in note.runs:
        run.font.size = Pt(9)
        run.font.color.rgb = RGBColor.from_string("555555")
    doc.core_properties.title = data["title"]
    doc.core_properties.author = "课程开发"
    doc.save(path)


if __name__ == "__main__":
    source = json.loads((ROOT / "案例数据.json").read_text())
    out = ROOT / "参考成果"
    out.mkdir(exist_ok=True)
    names = {"reference": "活动到场说明_参考定稿", "draft": "活动到场说明_教学错误样例", "transfer": "换资料练习_参考定稿"}
    for key, name in names.items():
        build_one(source[key], out / (name + ".docx"))
    print("三份DOCX已构建；需逐份渲染检查后再交付。")

