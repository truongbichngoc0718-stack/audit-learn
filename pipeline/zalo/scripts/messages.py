"""Create review candidates from existing native extraction, preserving raw files."""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HEADER = re.compile(r'\[(\d{2}/\d{2}/\d{4})\s+(\d{2}:\d{2}:\d{2})\]\s+([^:\n]{1,100}):\s*')

def main():
    doc = sys.argv[1]
    raw = ROOT / 'raw' / doc
    out = ROOT / 'review' / doc
    out.mkdir(parents=True, exist_ok=True)
    pages = [json.loads(x) for x in (raw / 'pages.jsonl').read_text(encoding='utf-8').splitlines()]
    messages, review = [], []
    for page in pages:
        n = page['page_number']
        original = (raw / f'page-{n:03}.txt').read_text(encoding='utf-8')
        # Search copy only; the raw evidence remains unchanged.
        normalized = re.sub(r'\s+', ' ', original).strip()
        matches = list(HEADER.finditer(normalized))
        if not matches or (matches and normalized[:matches[0].start()].strip()):
            review.append({'page': n, 'reason': 'image or text without a recoverable message header; inspect page and adjacent context'})
        for i, match in enumerate(matches):
            end = matches[i + 1].start() if i + 1 < len(matches) else len(normalized)
            messages.append({'message_id': f'{doc}-p{n:03}-m{i+1:03}', 'document_id': doc,
                'page_number': n, 'sequence_index': i + 1,
                'original_timestamp': match.group(1) + ' ' + match.group(2),
                'sender_name': match.group(3), 'sender_role': 'unknown',
                'normalized_text': normalized[match.end():end].strip(),
                'raw_page_ref': page['raw_text_ref'], 'image_refs': page['image_refs'],
                'image_link_status': 'needs_review', 'extraction_method': 'native text, whitespace-normalized',
                'extraction_confidence': 'unverified', 'human_review_status': 'pending'})
        if page['images_available']:
            review.append({'page': n, 'reason': 'inspect all embedded images and establish message links', 'image_refs': page['image_refs']})
        if matches:
            review.append({'page': n, 'reason': 'verify message boundaries, attribution and cross-page continuation'})
    (out / 'message_candidates.json').write_text(json.dumps(messages, ensure_ascii=False, indent=2), encoding='utf-8')
    (out / 'page_review.json').write_text(json.dumps(review, ensure_ascii=False, indent=2), encoding='utf-8')
    print(f'{len(messages)} message candidates; {len(review)} review tasks')

if __name__ == '__main__':
    main()
