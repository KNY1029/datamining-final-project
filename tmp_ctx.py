from docx import Document
import re

doc = Document('report/report.docx')
flagged = ['1.2','120','2.1','2.2','2.3','3.1','354','4.2','797']

blob = []
for p in doc.paragraphs:
    blob.append((p.text, 'P'))
for t in doc.tables:
    for row in t.rows:
        for cell in row.cells:
            blob.append((cell.text, 'T'))

for tok in flagged:
    print('=== token:', tok, '===')
    cnt = 0
    for text, src in blob:
        for m in re.finditer(re.escape(tok), text):
            cnt += 1
            segment = text[max(0, m.start()-20):m.end()+20].replace('\n', ' ')
            print('  [%s] ...%s...' % (src, segment))
            if cnt >= 4:
                break
        if cnt >= 4:
            break
    print()
