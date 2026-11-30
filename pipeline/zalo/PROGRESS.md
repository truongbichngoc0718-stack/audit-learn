# Zalo PDF pilot — progress

## Audit

- Input SHA-256: `73b424cbac0e352e88e8ff9ac76649d710039b3b314cd5a18e01ed3a7f8608ea`; 23 pages. The PDF remains unchanged.
- Existing `scripts/ingest_tax.py` normalizes text and targets the tax library; `scripts/ocr_tax_exams.py` targets English exam scans and writes outside this pipeline. Neither preserves the required Zalo evidence as-is.
- Native extraction saved in `raw/pdf-73b424cbac0e352e/`; 35 image occurrences in `assets/pdf-73b424cbac0e352e/`, each mapped to a page in `media_metadata.json`. Extraction quality has not been visually validated. Nine pages were classified image-only by the original extractor; whitespace-only text can affect this count.
- `scripts/messages.py` generated 125 **unverified candidates**, not validated messages, in `review/pdf-73b424cbac0e352e/message_candidates.json`. It also generated 38 page review tasks. Page-level image associations are candidates only, not message links. Cross-page continuations require manual reconstruction.
- `scripts/classify.py` made a conservative triage of those 125 candidates: 38 possible lecturer knowledge, 3 possible social acknowledgements, 84 other manual review. These are provisional, not verified classifications; none has been discarded. See `review/pdf-73b424cbac0e352e/triage.json`.

## Remaining

- Inspect every page and all relevant images, OCR where necessary, reconstruct conversations, separate independent questions, and validate against source.
- Produce Q&A, legal review, source index and review queue; obtain human approval before publishing records. No records are currently approved or integrated.
- Add approved content, run content/link/regression checks and a successful production build. Do not deploy.
- `npm ci --no-audit --no-fund` was started but produced no output and was interrupted; dependencies and production build are not verified.
- No npm process remains. The previous run was manually interrupted before an error was recorded, so its cause is unknown. The sandbox uses a separate npm cache; no dependency versions were changed.

## Next action

Review page 1 against the PDF and continue in page order, retaining cross-page context; process image-only pages with suitable Vietnamese-capable OCR or visual review. Do not treat candidate counts as final Q&A counts.

## Text-only continuation

- Images are out of scope for the current request. Page 1 was visually compared with the original PDF: eight candidate messages reviewed, including three source-linked question/answer pairs and two social/administrative messages. The pair references and separate review statuses are in `review/pdf-73b424cbac0e352e/page-001-validation.json`; human approval and legal checks remain pending. The other 117 candidate messages have not been individually validated.
- `npm ci` failed because the existing lockfile lacks platform-specific packages. `npm install --no-save --package-lock=false` succeeded after network access was approved; Node 24 warned that the project specifies Node 22. The existing website production build succeeded (92 pages); this does not validate future content integration. No frontend integration has been made.
- Next: review remaining candidates against original pages, generate and approve source-traceable text records, integrate, repeat build and checks, and only then review and commit/push intended non-private files.
