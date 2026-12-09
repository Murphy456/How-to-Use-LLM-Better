"""课程开发脚本：从自编题目生成原生Word公式，不是学员先修内容。"""
from pathlib import Path
import json
import re
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT = Path(__file__).resolve().parent
FRACTION = re.compile(r"\{([^{}|]+)\|([^{}|]+)\}")


def math_run(text):
    run = OxmlElement("m:r")
    value = OxmlElement("m:t")
    value.text = text
    run.append(value)
    return run


def formula(paragraph, text):
    math = OxmlElement("m:oMath")
    position = 0
    for match in FRACTION.finditer(text):
        if match.start() > position:
            math.append(math_run(text[position:match.start()]))
        fraction = OxmlElement("m:f")
        for tag, value in (("m:num", match[1]), ("m:den", match[2])):
            part = OxmlElement(tag)
            part.append(math_run(value))
            fraction.append(part)
        math.append(fraction)
        position = match.end()
    if position < len(text):
        math.append(math_run(text[position:]))
    paragraph._p.append(math)


def new_document(title):
    doc = Document()
    section = doc.sections[0]
    section.page_width, section.page_height = Inches(8.5), Inches(11)
    section.top_margin = section.bottom_margin = Inches(.65)
    section.left_margin = section.right_margin = Inches(.8)
    for name, size in (("Normal", 11), ("Title", 20), ("Heading 1", 12)):
        style = doc.styles[name]
        style.font.name = "Noto Sans CJK SC"
        style.font.size = Pt(size)
        style.font.color.rgb = RGBColor(0, 0, 0)
        style.element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), "Noto Sans CJK SC")
        for border in list(style.element.xpath(".//w:pBdr")):
            border.getparent().remove(border)
    normal = doc.styles["Normal"].paragraph_format
    normal.line_spacing = 1.15
    normal.space_after = Pt(5)
    normal.widow_control = True
    doc.styles["Title"].paragraph_format.space_after = Pt(8)
    doc.styles["Heading 1"].paragraph_format.space_before = Pt(9)
    doc.styles["Heading 1"].paragraph_format.space_after = Pt(5)
    footer = section.footer.paragraphs[0]
    footer.add_run("教师组卷 · 教学自编题 · 参考资料与核验记录见任务包")
    for run in footer.runs:
        run.font.size = Pt(8)
    doc.core_properties.title = title
    doc.core_properties.author = "课程开发"
    return doc


def build_sheet(questions, title, path, answers=False):
    doc = new_document(title)
    for page_index in range(2):
        if page_index:
            doc.add_page_break()
        doc.add_paragraph(title, "Title")
        doc.add_paragraph(f"一元一次方程 · 第{page_index + 1}页 / 共2页 · {'独立答案与解析' if answers else '8题，建议20分钟'}")
        if not answers:
            doc.add_paragraph("姓名：________________    日期：________________")
            doc.add_paragraph("解下列方程，写出主要步骤；分式的分子作为整体处理。")
        for question in questions[page_index * 4:page_index * 4 + 4]:
            heading = doc.add_paragraph(f"第{question['id']}题" + (f" · {question['skill']}" if answers else ""), "Heading 1")
            heading.paragraph_format.keep_with_next = True
            p = doc.add_paragraph()
            formula(p, question["display"])
            if answers:
                doc.add_paragraph(question["reason"])
                p = doc.add_paragraph()
                for index, step in enumerate(question["steps"]):
                    if index:
                        p.add_run("； ")
                    formula(p, step)
                doc.add_paragraph(f"代回原式：左边 = {question['check_value']}，右边 = {question['check_value']}。")
            else:
                # 留作答空间；以每页实际渲染结果为准，不缩小字号凑页。
                p = doc.add_paragraph()
                p.paragraph_format.space_after = Pt(53)
    doc.save(path)


def build_correction(path, question):
    title = "第6题：去分母时漏乘了谁"
    doc = new_document(title)
    doc.add_paragraph(title, "Title")
    doc.add_paragraph("教学错误样例：为练习而自制，不是真实产品错误记录。")
    doc.add_heading("原题", 1)
    formula(doc.add_paragraph(), question["display"])
    doc.add_heading("错误解法", 1)
    formula(doc.add_paragraph(), "3(2x + 1) = 5x + 4")
    formula(doc.add_paragraph(), "6x + 3 = 5x + 4")
    formula(doc.add_paragraph(), "x = 1")
    doc.add_paragraph("代回原式：左边3/5，右边5/3，两边不相等。答案需要重查。")
    doc.add_heading("定位与修改", 1)
    doc.add_paragraph("两边乘15后，右边应是5乘整个分子(x + 4)。错误行只把x乘了5。")
    for step in question["steps"]:
        formula(doc.add_paragraph(), step)
    doc.add_paragraph("代回原式：左边35/5 = 7，右边21/3 = 7。")
    doc.add_paragraph("只修订第6题的解法与答案。题目、其余7题、难度和分页要求不变。")
    doc.save(path)


if __name__ == "__main__":
    data = json.loads((ROOT / "题目数据.json").read_text())
    output = ROOT / "参考成果"
    output.mkdir(exist_ok=True)
    for key, label in (("reference", "一元一次方程"), ("transfer", "换题迁移")):
        for answer, ending in ((False, "练习卷"), (True, "答案与解析")):
            title = f"{label}_{ending}"
            build_sheet(data[key], title.replace("_", " · "), output / (title + ".docx"), answer)
    build_correction(output / "第6题_错误与修订.docx", data["reference"][5])
    print("五份DOCX已生成。PDF须从对应DOCX转换，逐页检查后交付。")
