from pathlib import Path
src=Path('report/build_report.py').read_text(encoding='utf-8')
src=src.replace('import report_content as RC','import report_content_student as RC')
src=src.replace("OUT=BASE/'reports'/'郴州家乡美食地图_项目报告.docx'","OUT=BASE/'reports'/'郴州家乡美食地图_项目报告_学生填写版.docx'")
src=src.replace("TOC_JSON=BASE/'report'/'toc_pages.json'","TOC_JSON=BASE/'report'/'toc_pages_student.json'")
src=src.replace('from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT, WD_TAB_LEADER','from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT, WD_TAB_LEADER, WD_COLOR_INDEX')
# insert add_fill before add_body
marker='def add_body(doc,text):'
fill='''def add_fill(doc,text):
    p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.first_line_indent=Pt(24); p.paragraph_format.space_before=Pt(2); p.paragraph_format.space_after=Pt(2); p.paragraph_format.line_spacing=1.5
    r=p.add_run(text); set_font(r,'宋体',12,False); r.font.highlight_color=WD_COLOR_INDEX.YELLOW

'''
src=src.replace(marker,fill+marker)
src=src.replace("        elif kind=='p': add_body(doc,content)","        elif kind=='p': add_body(doc,content)\n        elif kind=='fill': add_fill(doc,content)")
Path('report/build_report_student.py').write_text(src,encoding='utf-8')
print('wrote student builder')
