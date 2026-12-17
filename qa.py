import re, json
from pathlib import Path
from docx import Document
from pypdf import PdfReader
p=Path('reports/郴州家乡美食地图_项目报告.docx')
d=Document(p)
text='\n'.join(x.text for x in d.paragraphs)
body=text[:text.rfind('参考文献')]
print('report paras',len(d.paragraphs),'tables',len(d.tables),'figures',len(d.inline_shapes))
print('backticks',text.count('`'),'straight quotes',text.count('"'))
cites=[int(n) for n in re.findall(r'\[(\d+)\]',body)]
print('cites',sorted(set(cites)),'missing',[i for i in range(1,14) if i not in set(cites)])
r=PdfReader('reports/郴州家乡美食地图_项目报告.pdf')
print('pdf pages',len(r.pages))
# README local links
md=Path('README.md').read_text(encoding='utf-8')
links=re.findall(r'\]\(([^)]+)\)',md)
missing=[]
for l in links:
    if l.startswith('http') or l.startswith('#'): continue
    if not Path(l).exists(): missing.append(l)
print('README links',len(links),'missing',missing)
