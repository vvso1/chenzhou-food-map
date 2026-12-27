# -*- coding: utf-8 -*-
"""生成课程项目报告 DOCX。"""
import json, re
from pathlib import Path
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT, WD_TAB_LEADER, WD_COLOR_INDEX
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
import report_content_student as RC

BASE=Path(__file__).resolve().parents[1]
OUT=BASE/'reports'/'郴州家乡美食地图_项目报告_学生填写版.docx'
TOC_JSON=BASE/'report'/'toc_pages_student.json'
BLOCKS=RC.BLOCKS
TOC_ITEMS=['摘要','1 项目概述','2 数据采集、清洗与核验','3 基于开源模型的个性化推荐',
 '4 地图可视化与人文介绍','5 对照实验','6 幻觉风险与校验方案','7 保留风土与避免网红化',
 '8 系统实现与复现','9 结论','参考文献','附录A 运行命令与数据字典','附录B 人工核验清单']

def remove_para(p): p._element.getparent().remove(p._element)
def clear_para(p):
    for ch in list(p._element):
        if ch.tag != qn('w:pPr'): p._element.remove(ch)
def set_font(run,east='宋体',size=12,bold=False,latin='Times New Roman',color=None,super=False):
    run.font.name=latin; run.font.size=Pt(size); run.bold=bold; run.font.superscript=super
    if color: run.font.color.rgb=color
    rPr=run._element.get_or_add_rPr(); rFonts=rPr.find(qn('w:rFonts'))
    if rFonts is None:
        rFonts=OxmlElement('w:rFonts'); rPr.insert(0,rFonts)
    rFonts.set(qn('w:eastAsia'),east); rFonts.set(qn('w:ascii'),latin); rFonts.set(qn('w:hAnsi'),latin)

def add_text(p,text,size=12,east='宋体',bold=False):
    pos=0
    for m in re.finditer(r'\[(\d+)\]',text):
        if m.start()>pos:
            r=p.add_run(text[pos:m.start()]); set_font(r,east,size,bold)
        r=p.add_run(m.group(0)); set_font(r,east,8.5,False,super=True)
        pos=m.end()
    if pos<len(text):
        r=p.add_run(text[pos:]); set_font(r,east,size,bold)

def shade(cell,fill):
    tcPr=cell._tc.get_or_add_tcPr(); shd=tcPr.find(qn('w:shd'))
    if shd is None:
        shd=OxmlElement('w:shd'); tcPr.append(shd)
    shd.set(qn('w:fill'),fill); shd.set(qn('w:val'),'clear')

def borders(table):
    tblPr=table._tbl.tblPr; b=tblPr.find(qn('w:tblBorders'))
    if b is None:
        b=OxmlElement('w:tblBorders'); tblPr.append(b)
    for edge in ('top','left','bottom','right','insideH','insideV'):
        el=b.find(qn('w:'+edge))
        if el is None:
            el=OxmlElement('w:'+edge); b.append(el)
        el.set(qn('w:val'),'single'); el.set(qn('w:sz'),'4'); el.set(qn('w:space'),'0'); el.set(qn('w:color'),'B7C4CB')

def cell_margins(table):
    tblPr=table._tbl.tblPr; mar=tblPr.find(qn('w:tblCellMar'))
    if mar is None:
        mar=OxmlElement('w:tblCellMar'); tblPr.append(mar)
    for name,val in [('top',80),('left',100),('bottom',80),('right',100)]:
        el=mar.find(qn('w:'+name))
        if el is None:
            el=OxmlElement('w:'+name); mar.append(el)
        el.set(qn('w:w'),str(val)); el.set(qn('w:type'),'dxa')

def page_field(p):
    r=p.add_run('— '); set_font(r,'宋体',9)
    fld=OxmlElement('w:fldSimple'); fld.set(qn('w:instr'),'PAGE')
    r2=OxmlElement('w:r'); rPr=OxmlElement('w:rPr')
    rf=OxmlElement('w:rFonts'); rf.set(qn('w:ascii'),'Times New Roman'); rf.set(qn('w:hAnsi'),'Times New Roman'); rf.set(qn('w:eastAsia'),'宋体'); rPr.append(rf)
    sz=OxmlElement('w:sz'); sz.set(qn('w:val'),'18'); rPr.append(sz)
    r2.append(rPr); t=OxmlElement('w:t'); t.text='1'; r2.append(t); fld.append(r2); p._p.append(fld)
    r=p.add_run(' —'); set_font(r,'宋体',9)

def caption(doc,text,size=10.5,bold=True,space_after=3):
    p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent=Pt(0); p.paragraph_format.space_before=Pt(5); p.paragraph_format.space_after=Pt(space_after)
    p.paragraph_format.keep_with_next=True
    r=p.add_run(text); set_font(r,'宋体',size,bold)
    return p

def add_figure(doc,rel,cap,width,source):
    p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent=Pt(0); p.paragraph_format.space_before=Pt(6); p.paragraph_format.space_after=Pt(2)
    p.paragraph_format.keep_with_next=True
    p.add_run().add_picture(str(BASE/rel),width=Cm(width))
    c=caption(doc,cap)
    s=doc.add_paragraph(); s.alignment=WD_ALIGN_PARAGRAPH.CENTER
    s.paragraph_format.first_line_indent=Pt(0); s.paragraph_format.space_before=Pt(0); s.paragraph_format.space_after=Pt(6)
    r=s.add_run(source); set_font(r,'宋体',9,False)

def add_table(doc,headers,rows,cap,source,widths):
    caption(doc,cap)
    table=doc.add_table(rows=1+len(rows),cols=len(headers)); table.alignment=WD_TABLE_ALIGNMENT.CENTER; table.autofit=False
    borders(table); cell_margins(table)
    for j,w in enumerate(widths): table.columns[j].width=Cm(w)
    for j,h in enumerate(headers):
        c=table.rows[0].cells[j]; c.width=Cm(widths[j]); c.vertical_alignment=WD_ALIGN_VERTICAL.CENTER; shade(c,'17324D')
        p=c.paragraphs[0]; p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.first_line_indent=Pt(0); p.paragraph_format.line_spacing=1.0
        r=p.add_run(h); set_font(r,'宋体',10.5,True); r.font.color.rgb=RGBColor(255,255,255)
    trPr=table.rows[0]._tr.get_or_add_trPr(); trPr.append(OxmlElement('w:tblHeader')); trPr.append(OxmlElement('w:cantSplit'))
    for i,row in enumerate(rows,1):
        for j,val in enumerate(row):
            c=table.rows[i].cells[j]; c.width=Cm(widths[j]); c.vertical_alignment=WD_ALIGN_VERTICAL.CENTER
            if i%2==0: shade(c,'F1F6F3')
            p=c.paragraphs[0]; p.alignment=WD_ALIGN_PARAGRAPH.LEFT; p.paragraph_format.first_line_indent=Pt(0); p.paragraph_format.line_spacing=1.0
            r=p.add_run(val); set_font(r,'宋体',10.5,False)
        trPr=table.rows[i]._tr.get_or_add_trPr(); trPr.append(OxmlElement('w:cantSplit'))
    for r in table.rows[:-1]:
        for c in r.cells:
            for p in c.paragraphs: p.paragraph_format.keep_with_next=True
    s=doc.add_paragraph(); s.alignment=WD_ALIGN_PARAGRAPH.LEFT
    s.paragraph_format.first_line_indent=Pt(0); s.paragraph_format.space_before=Pt(2); s.paragraph_format.space_after=Pt(6)
    r=s.add_run(source); set_font(r,'宋体',9,False)

def add_heading(doc,text,level):
    p=doc.add_paragraph(style=f'Heading {level}')
    p.alignment=WD_ALIGN_PARAGRAPH.LEFT; p.paragraph_format.first_line_indent=Pt(0); p.paragraph_format.keep_with_next=True
    if level==1:
        p.paragraph_format.space_before=Pt(18); p.paragraph_format.space_after=Pt(10); p.paragraph_format.line_spacing=1.2
        if text=='参考文献' or text.startswith('附录'): p.paragraph_format.page_break_before=True
        r=p.add_run(text); set_font(r,'黑体',16,True,latin='黑体',color=RGBColor(0,0,0))
    else:
        p.paragraph_format.space_before=Pt(12); p.paragraph_format.space_after=Pt(6); p.paragraph_format.line_spacing=1.2
        r=p.add_run(text); set_font(r,'黑体',14,False,latin='黑体',color=RGBColor(0,0,0))

def add_fill(doc,text):
    p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.first_line_indent=Pt(24); p.paragraph_format.space_before=Pt(2); p.paragraph_format.space_after=Pt(2); p.paragraph_format.line_spacing=1.5
    r=p.add_run(text); set_font(r,'宋体',12,False); r.font.highlight_color=WD_COLOR_INDEX.YELLOW

def add_body(doc,text):
    p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.first_line_indent=Pt(24); p.paragraph_format.space_before=Pt(0); p.paragraph_format.space_after=Pt(0); p.paragraph_format.line_spacing=1.5
    add_text(p,text,12,'宋体')

def add_ref(doc,text):
    p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.left_indent=Cm(0.74); p.paragraph_format.first_line_indent=Cm(-0.74)
    p.paragraph_format.space_before=Pt(0); p.paragraph_format.space_after=Pt(2); p.paragraph_format.line_spacing=1.0
    r=p.add_run(text); set_font(r,'宋体',10.5,False)

def main():
    toc=json.loads(TOC_JSON.read_text(encoding='utf-8-sig')) if TOC_JSON.exists() else {}
    doc=Document()
    # page setup
    sec=doc.sections[0]; sec.page_width=Cm(21); sec.page_height=Cm(29.7)
    sec.top_margin=Cm(2.5); sec.bottom_margin=Cm(2.5); sec.left_margin=Cm(3.0); sec.right_margin=Cm(2.5)
    # styles
    st=doc.styles['Normal']; st.font.name='宋体'; st.font.size=Pt(12)
    st.element.rPr.rFonts.set(qn('w:eastAsia'),'宋体')
    for lvl,size,bold in [(1,16,True),(2,14,False)]:
        h=doc.styles[f'Heading {lvl}']; h.font.name='黑体'; h.font.size=Pt(size); h.font.bold=bold
        h.element.rPr.rFonts.set(qn('w:eastAsia'),'黑体')
    # cover
    p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_before=Pt(54)
    r=p.add_run('长沙理工大学'); set_font(r,'黑体',26,True,latin='黑体')
    p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_before=Pt(10)
    r=p.add_run('课程项目报告'); set_font(r,'黑体',18,False,latin='黑体')
    p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_before=Pt(56)
    r=p.add_run('基于开源大模型构建贴合个人口味、\n高性价比的家乡美食地图'); set_font(r,'黑体',22,True,latin='黑体')
    p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_before=Pt(10)
    r=p.add_run('——以湖南郴州为例'); set_font(r,'黑体',15,False,latin='黑体')
    p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_before=Pt(48)
    r=p.add_run('开源仓库：chenzhou_food_map'); set_font(r,'宋体',11,False)
    for label,val in [('课程名称','____________________'),('专业班级','____________________'),('姓名','____________________'),('完成日期','2026年12月')]:
        p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.LEFT; p.paragraph_format.left_indent=Cm(6.0); p.paragraph_format.space_before=Pt(10)
        r=p.add_run(label+'：'); set_font(r,'宋体',14,False)
        r=p.add_run(val); set_font(r,'宋体',14,False)
    p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_before=Pt(26)
    r=p.add_run('数据仅用于课程研究，门店信息提交前需完成电话/到店核验'); set_font(r,'宋体',9,False,color=RGBColor(100,110,118))
    doc.add_page_break()
    # TOC
    p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_before=Pt(18); p.paragraph_format.space_after=Pt(18)
    r=p.add_run('目        录'); set_font(r,'黑体',22,True,latin='黑体')
    for item in TOC_ITEMS:
        p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.LEFT; p.paragraph_format.first_line_indent=Pt(0)
        p.paragraph_format.space_before=Pt(0); p.paragraph_format.space_after=Pt(3); p.paragraph_format.line_spacing=1.5
        p.paragraph_format.tab_stops.add_tab_stop(Cm(15.0),WD_TAB_ALIGNMENT.RIGHT,WD_TAB_LEADER.DOTS)
        r=p.add_run(item); set_font(r,'宋体',14,True)
        r=p.add_run('\t'+str(toc.get(item,0))); set_font(r,'宋体',14,True)
    # body section
    body=doc.add_section(WD_SECTION.NEW_PAGE); body.footer.is_linked_to_previous=False
    fp=body.footer.paragraphs[0]; fp.alignment=WD_ALIGN_PARAGRAPH.CENTER; clear_para(fp); page_field(fp)
    for s in list(doc.sections)[:-1]:
        s.footer.is_linked_to_previous=False
        for f in s.footer.paragraphs: clear_para(f)
    pg=body._sectPr.find(qn('w:pgNumType'))
    if pg is None:
        pg=OxmlElement('w:pgNumType'); body._sectPr.append(pg)
    pg.set(qn('w:start'),'1'); pg.set(qn('w:fmt'),'decimal')
    # title
    t=doc.add_paragraph(); t.alignment=WD_ALIGN_PARAGRAPH.CENTER; t.paragraph_format.first_line_indent=Pt(0); t.paragraph_format.space_after=Pt(6)
    r=t.add_run('基于开源大模型构建贴合个人口味、高性价比的家乡美食地图'); set_font(r,'黑体',20,True,latin='黑体')
    t2=doc.add_paragraph(); t2.alignment=WD_ALIGN_PARAGRAPH.CENTER; t2.paragraph_format.first_line_indent=Pt(0); t2.paragraph_format.space_after=Pt(12)
    r=t2.add_run('——以湖南郴州为例'); set_font(r,'黑体',14,False,latin='黑体')
    # abstract
    for kind,content,*rest in BLOCKS:
        if kind=='abstract':
            p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.LEFT; p.paragraph_format.first_line_indent=Pt(0); p.paragraph_format.space_before=Pt(6); p.paragraph_format.space_after=Pt(3)
            r=p.add_run('摘  要'); set_font(r,'黑体',14,True,latin='黑体')
            p=doc.add_paragraph(); p.paragraph_format.first_line_indent=Pt(24); p.paragraph_format.line_spacing=1.5; p.paragraph_format.space_after=Pt(4)
            add_text(p,content,12,'宋体')
        elif kind=='keywords':
            p=doc.add_paragraph(); p.paragraph_format.first_line_indent=Pt(0); p.paragraph_format.space_after=Pt(6)
            r=p.add_run('关键词：'); set_font(r,'黑体',12,True,latin='黑体')
            r=p.add_run(content); set_font(r,'宋体',12,False)
        elif kind=='h1': add_heading(doc,content,1)
        elif kind=='h2': add_heading(doc,content,2)
        elif kind=='p': add_body(doc,content)
        elif kind=='fill': add_fill(doc,content)
        elif kind=='figure': add_figure(doc,content,rest[0],rest[1],rest[2])
        elif kind=='table': add_table(doc,content,rest[0],rest[1],rest[2],rest[3])
        elif kind=='ref': add_ref(doc,content)
    doc.core_properties.title='基于开源大模型构建贴合个人口味、高性价比的家乡美食地图——以湖南郴州为例'
    doc.core_properties.subject='课程项目报告'
    doc.core_properties.author=''
    doc.save(str(OUT))
    print('saved',OUT,'paras',len(doc.paragraphs),'tables',len(doc.tables),'sections',len(doc.sections))

if __name__=='__main__': main()
