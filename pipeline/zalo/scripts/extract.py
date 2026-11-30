"""Extract native PDF evidence; never alter or interpret the source PDF.

Run: python pipeline/zalo/scripts/extract.py path/to/input.pdf
Requires pypdf and Pillow. Outputs are isolated by document hash.
"""
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]

def digest(data):
    return hashlib.sha256(data).hexdigest()

def main():
    pdf = Path(sys.argv[1]).resolve()
    if pdf.parent != (ROOT / 'input').resolve() or pdf.suffix.lower() != '.pdf':
        raise SystemExit('Input must be a PDF directly inside pipeline/zalo/input')
    h = digest(pdf.read_bytes())
    docid = 'pdf-' + h[:16]
    raw = ROOT / 'raw' / docid
    assets = ROOT / 'assets' / docid
    raw.mkdir(parents=True, exist_ok=True)
    assets.mkdir(parents=True, exist_ok=True)
    reader = PdfReader(str(pdf))
    pages, media = [], []
    for num, page in enumerate(reader.pages, 1):
        error = None
        try:
            text = page.extract_text() or ''
        except Exception as exc:
            text, error = '', str(exc)
        (raw / f'page-{num:03}.txt').write_text(text, encoding='utf-8')
        images = []
        try:
            for i, image in enumerate(page.images, 1):
                data = image.data
                sha = digest(data)
                suffix = Path(image.name).suffix or '.bin'
                path = assets / f'p{num:03}-i{i:03}-{sha[:12]}{suffix}'
                path.write_bytes(data)
                item = {'image_id': f'{docid}-p{num:03}-i{i:03}', 'page_number': num,
                        'sha256': sha, 'file': str(path.relative_to(ROOT)),
                        'image_link_status': 'needs_review', 'manual_review_required': True}
                media.append(item)
                images.append(item['image_id'])
        except Exception as exc:
            error = (error or '') + ' image extraction: ' + str(exc)
        pages.append({'document_id': docid, 'page_number': num, 'page_type': 'unknown',
                      'text_available': bool(text.strip()), 'images_available': bool(images),
                      'image_refs': images, 'extraction_method': 'pypdf native',
                      'extraction_status': 'error' if error else 'extracted',
                      'error': error, 'review_required': True,
                      'raw_text_ref': str((raw / f'page-{num:03}.txt').relative_to(ROOT))})
    manifest = {'document_id': docid, 'original_file_name': pdf.name, 'sha256': h,
                'number_of_pages': len(reader.pages),
                'pdf_metadata': {str(k): str(v) for k, v in (reader.metadata or {}).items()},
                'extraction_date': datetime.now(timezone.utc).isoformat(),
                'pages_with_text': sum(p['text_available'] for p in pages),
                'pages_with_images': sum(p['images_available'] for p in pages),
                'image_only_pages': sum(p['images_available'] and not p['text_available'] for p in pages),
                'text_extraction_quality': 'not assessed', 'processing_status': 'raw_extracted_review_pending'}
    (raw / 'document.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding='utf-8')
    (raw / 'pages.jsonl').write_text(''.join(json.dumps(p, ensure_ascii=False) + '\n' for p in pages), encoding='utf-8')
    (raw / 'media_metadata.json').write_text(json.dumps(media, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps({'manifest': manifest, 'images': len(media)}, ensure_ascii=True, indent=2))

if __name__ == '__main__':
    main()
