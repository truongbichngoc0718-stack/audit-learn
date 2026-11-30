"""Import the user's existing marketing digest, retaining paragraph structure and links."""
from pathlib import Path
import json
from docx import Document
from docx.oxml.ns import qn

root = Path(__file__).resolve().parents[1]
source = next((root.parent / 'Skill').glob('*.docx'))
doc = Document(source)
paragraphs = []
for paragraph in doc.paragraphs:
    text = paragraph.text.strip()
    if not text:
        continue
    links = []
    for node in paragraph._p.iter(qn('w:hyperlink')):
        rid = node.get(qn('r:id'))
        if rid and rid in doc.part.rels:
            target = doc.part.rels[rid].target_ref
            if target.startswith(('http://', 'https://')):
                links.append({'label': ''.join(n.text or '' for n in node.iter(qn('w:t'))), 'url': target})
    paragraphs.append({'style': paragraph.style.name, 'text': text, 'links': links})
destination = root / 'public' / 'skill' / 'marketing-data.json'
destination.write_text(json.dumps(paragraphs, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
print(f'Imported {len(paragraphs)} paragraphs to {destination}')
