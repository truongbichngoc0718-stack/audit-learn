"""Conservative triage of extracted message candidates; no publication approval."""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOCIAL = re.compile(r'^(?:(?:dạ|vâng|da|vang|ạ|ah|em|e|cảm ơn|cam on|thank you|thanks|cô|co|nhiều|a|chị|anh|vâng ạ|dạ vâng|hiểu rồi|rồi|ok|oke|ạ vâng|nha|nhé|em ạ)[\s,.!ạáà]*|[🙏❤️👍\s,.!]+)+$', re.I)

def main():
    doc = sys.argv[1]
    folder = ROOT / 'review' / doc
    candidates = json.loads((folder / 'message_candidates.json').read_text(encoding='utf-8'))
    records = []
    for m in candidates:
        text = m['normalized_text'].strip()
        if text and len(text) <= 80 and SOCIAL.fullmatch(text):
            group, reason = 'noise_candidate', 'Short social acknowledgement; confirm source and context.'
        elif m['sender_name'].casefold() == 'huệ lê - acca cpa'.casefold() and len(text) > 80:
            group, reason = 'lecturer_knowledge_candidate', 'Possible lecturer knowledge; attribution, meaning and context require verification.'
        else:
            group, reason = 'needs_manual_review', 'Question, context, content, or attribution not yet verified.'
        records.append({'message_id': m['message_id'], 'classification': group, 'reason': reason,
                        'source_page': m['page_number'], 'source_message': m['message_id'],
                        'source_verified': False, 'context_verified': False,
                        'lecturer_statement_verified': False, 'legal_verification_status': 'not_assessed',
                        'human_review_status': 'pending'})
    output = folder / 'triage.json'
    if output.exists():
        raise SystemExit('triage.json already exists; preserve prior review')
    output.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding='utf-8')
    for group in ('lecturer_knowledge_candidate', 'noise_candidate', 'needs_manual_review'):
        print(group, sum(r['classification'] == group for r in records))

if __name__ == '__main__':
    main()
