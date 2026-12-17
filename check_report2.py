from docx import Document
from pathlib import Path
root=Path(r'C:\Users\azizo\Downloads')
for path in root.glob('*.docx'):
    if '2_' in path.name or '2.docx' in path.name:
        doc=Document(path)
        pagebreaks=sum('w:type="page"' in p._p.xml for p in doc.paragraphs)
        print(path.name, 'paras',len(doc.paragraphs),'images',len(doc.inline_shapes),'tables',len(doc.tables),'explicit page breaks',pagebreaks)
        print('headings:',[p.text for p in doc.paragraphs if p.style.name.startswith('Heading')][:8])
