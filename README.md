# Smart Document Assistant Platform

Premium Arabic and English document intelligence, built by **Abdalmahmoud Adil Alnoor Suliman / عبدالمحمود عادل النور سليمان**.

Upload or paste a document and get an extractive summary, keywords, sentiment, tone, readability, entities, cited answers to your questions, document comparison, a glossary helper and polished report exports. Everything runs locally with transparent rule based and TF-IDF methods. No external language model is called, and no such claim is made anywhere in this project. Summaries quote original sentences. Answers cite their source sentences. Weak matches are refused instead of invented.

## Quick start

No dependencies are needed for the platform itself. Python 3.10 or newer is enough.

```bash
python3 app.py serve --port 8765
```

Then open `http://127.0.0.1:8765` in your browser.

Demo accounts are created automatically on first run, together with five honestly labelled sample documents in the demo user library.

| Role | Email | Password |
| --- | --- | --- |
| Demo user | user@demo.local | User123! |
| Demo admin | admin@demo.local | Admin123! |

The sign in screen also has one click demo buttons for both roles.

## Live demo

Open `live-demo/index.html` in any modern browser. It is a single self contained file with no CDN and no network calls. The one click demo loads five labelled sample documents, and the full workflow works in the browser: paste or upload txt, md and csv files, summary, keywords, sentiment, readability, entities, ask questions with citations, compare two documents, glossary lookup and report export.

Privacy note: files stay local. The live demo processes everything in your browser and saves its library only in browser local storage on your device. Nothing is uploaded anywhere.

## Command line

```bash
python3 app.py serve --port 8765
python3 app.py analyze data/sample-sales-report.txt
python3 app.py analyze data/sample-sales-report.txt --question "What is the revenue target for the next quarter?"
python3 app.py analyze data/sample-arabic-customer-report.txt --json
python3 app.py compare data/sample-sales-report.txt data/sample-supplier-agreement.txt
python3 app.py glossary "revenue and customer satisfaction"
python3 app.py glossary "إيرادات ومبيعات ولوحة متابعة"
```

## Feature list

1. Account registration, sign in, sign out and expiring bearer sessions with PBKDF2 password hashing.
2. Two roles, user and admin, with ownership protection on every document.
3. One click demo accounts for both roles.
4. Document library with create, read, update and delete.
5. Folders with document counts.
6. Tags with counts and tag filtering.
7. Full text search across titles and content, plus folder, tag and language filters.
8. Paste text documents in Arabic or English.
9. Upload txt and md files.
10. Upload csv files with a column profile: numeric min, average, max and sum, plus top text values.
11. Upload docx files with standard library zip and XML text extraction.
12. Upload text based pdf files with standard library stream extraction.
13. Honest pdf limits: scanned image pdf files need OCR and encrypted pdf files need their password removed, and both cases say so clearly.
14. Language detection for Arabic, English and mixed documents.
15. Extractive TF-IDF summarisation that quotes original sentences with scores and a compression ratio.
16. Keyword and key phrase extraction with counts and scores.
17. Sentiment analysis from curated Arabic and English lexicons with simple negation handling.
18. Tone detection: formal, concise, balanced, energetic or inquisitive.
19. Readability score, label, average sentence length and estimated reading time.
20. Entity extraction: dates, money, percentages, emails, links, phones, people and names, organisations and numbers.
21. Question answering over a document by retrieval scoring, with confidence and cited source sentences.
22. Honest refusal when no confident answer exists in the document.
23. Document comparison with TF-IDF cosine similarity, Jaccard overlap, shared keywords and unique terms.
24. Arabic English glossary helper with coverage reporting and unknown words shown as unknown. It is a curated dictionary, honestly not machine translation.
25. Report export in HTML, Markdown and JSON, each carrying the developer credit.
26. Analytics dashboard with KPI cards, a keyword bar chart and a library mix donut chart.
27. Notifications with unread badges.
28. Activity history timeline.
29. Arabic RTL and English toggle across the whole interface.
30. Dark and light themes with a responsive premium glass interface for desktop and phone.
31. Admin panel with platform totals and the registered user list.
32. Self contained live demo with local storage, one click samples and a clear privacy note.
33. REST API covering auth, documents, folders, tags, analysis, questions, comparison, glossary, analytics, notifications, history, export and admin statistics.
34. Command line tools to serve, analyze, compare and look up glossary terms.
35. Five honestly labelled synthetic sample documents, including Arabic and csv examples.

## How the analysis works

- Tokenisation handles Arabic and English, normalises Arabic letter forms and strips common Arabic prefixes for matching, and applies light English stemming.
- Summarisation scores each sentence by TF-IDF centrality against the whole document, position, length and numeric content, then returns the best original sentences in document order.
- Question answering ranks sentences by TF-IDF cosine similarity plus query term overlap, and only answers above a confidence threshold.
- Comparison uses TF-IDF cosine similarity plus vocabulary overlap.
- Sentiment uses curated positive and negative lexicons in both languages, with a small negation window.
- Readability uses a Flesch style estimate adapted for Arabic sentence length.
- Entities use regular expressions for both languages, including Arabic month names and currency words.

These methods are fast, private and explainable. They are not a substitute for human judgement on legal, medical or financial decisions, and the sample agreement says so.

## REST API

Base address when serving locally: `http://127.0.0.1:8765`

| Method | Path | Purpose |
| --- | --- | --- |
| GET | /api/health | Service health and developer credit |
| POST | /api/auth/register | Create an account |
| POST | /api/auth/login | Sign in |
| POST | /api/auth/logout | Sign out |
| GET | /api/me | Current user |
| GET | /api/documents | List and search documents |
| POST | /api/documents | Create a document from pasted text |
| POST | /api/documents/upload | Upload a file as base64 JSON |
| GET | /api/documents/ID | Read one document |
| PUT | /api/documents/ID | Update a document |
| DELETE | /api/documents/ID | Delete a document |
| POST | /api/documents/ID/analyze | Analyse a stored document |
| POST | /api/documents/ID/ask | Ask a stored document a question |
| GET | /api/documents/ID/export?format=html | Export a report, format html, md or json |
| POST | /api/documents/compare | Compare two stored documents |
| GET | /api/folders | List folders |
| POST | /api/folders | Create a folder |
| GET | /api/tags | List tags |
| GET | /api/analytics | Dashboard analytics |
| GET | /api/notifications | List notifications |
| POST | /api/notifications/read | Mark notifications read |
| GET | /api/history | Activity history |
| GET | /api/admin/stats | Admin totals and users |
| POST | /api/analyze | Analyse ad hoc text without saving |
| POST | /api/compare | Compare two ad hoc texts |
| POST | /api/glossary | Glossary lookup |

Authenticated routes expect an `Authorization: Bearer TOKEN` header.

## Project structure

```text
smart-document-assistant/
  app.py                     Command line entry point
  docassistant/
    nlp.py                   Tokenisation, TF-IDF, summary, QA, compare, entities
    extract.py               txt, md, csv, docx and pdf text extraction
    glossary.py              Curated Arabic English glossary
    samples.py               Honestly labelled sample documents
    db.py                    SQLite schema
    auth.py                  Password hashing and sessions
    service.py               Business logic, roles, analytics
    report.py                HTML, Markdown and JSON export
    server.py                HTTP server and REST API
  web/                       Premium bilingual web interface
  live-demo/index.html       Self contained browser demo
  data/                      Sample document files
  assets/                    Premium preview images
  tests/testplatform.py      Automated test suite
  scripts-make-assets.py     Regenerate the preview images
```

## Tests

```bash
python3 -m unittest discover -s tests -v
```

The suite covers Arabic and English language detection, summarisation, keywords, sentiment with negation, readability, entities, cited question answering and honest refusal, comparison, csv profiling, glossary lookup in both directions, txt, docx and pdf extraction including the scanned pdf error, accounts, roles, ownership protection, library search and filters, analytics, notifications, history, all three export formats, and the live HTTP API including a docx upload.

## Regenerating images

The preview images are generated with Pillow, the only optional dependency, used for image generation and never at runtime.

```bash
python3 scripts-make-assets.py
```

## Privacy and limits

- The platform stores documents in a local SQLite database at `data/app.db`.
- The live demo stores documents only in your browser local storage.
- No document content leaves the machine in either version.
- Upload limits: 6 MB per file and 2 MB of extracted text per document.
- Scanned pdf files need OCR first. Encrypted pdf files need their password removed first.
- The glossary is a curated dictionary, not machine translation.
- Sentiment, tone and readability are transparent estimates, not ground truth.

## Developer

**Abdalmahmoud Adil Alnoor Suliman / عبدالمحمود عادل النور سليمان**

Data scientist and analyst building practical Arabic and English data products: analytics platforms, dashboards, document intelligence and business tools.

## License

MIT License. See the LICENSE file. Copyright Abdalmahmoud Adil Alnoor Suliman.

## Portfolio

Project page: [Smart Document Assistant Platform by Abdalmahmoud Adil Alnoor Suliman](https://abdalmahmoud-adil.pages.dev/en/projects/smart-document-assistant/) · [Arabic project page](https://abdalmahmoud-adil.pages.dev/ar/projects/smart-document-assistant/) · [Portfolio](https://abdalmahmoud-adil.pages.dev/en/)
