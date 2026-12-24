"""Report export. Developer: Abdalmahmoud Adil Alnoor Suliman."""
import html
import json


def to_json(doc, analysis):
    return json.dumps({"document": {k: doc.get(k) for k in
                                    ("id", "title", "kind", "folder", "tags",
                                     "word_count", "language")},
                       "analysis": analysis,
                       "developer": "Abdalmahmoud Adil Alnoor Suliman"},
                      ensure_ascii=False, indent=2)


def to_markdown(doc, analysis):
    kw = ", ".join(k["term"] for k in analysis["keywords"][:12])
    ent = analysis["entities"]
    lines = [
        "# " + doc["title"], "",
        "Developer: Abdalmahmoud Adil Alnoor Suliman / عبدالمحمود عادل النور سليمان", "",
        "Local rule based and TF-IDF analysis. No external language model was called.", "",
        "## Summary", "", analysis["summary"]["summary"] or "No summary available.", "",
        "## Keywords", "", kw or "None", "",
        "## Signals", "",
        "- Language: " + analysis["language"]["language"],
        "- Words: " + str(analysis["stats"]["words"]),
        "- Sentiment: " + analysis["sentiment"]["label"] +
        " (" + str(analysis["sentiment"]["score"]) + ")",
        "- Tone: " + analysis["sentiment"]["tone"],
        "- Readability: " + str(analysis["readability"]["score"]) +
        " (" + analysis["readability"]["label"] + ")", "",
        "## Entities", "",
        "- Dates: " + (", ".join(ent["dates"]) or "None"),
        "- Money: " + (", ".join(ent["money"]) or "None"),
        "- Percentages: " + (", ".join(ent["percentages"]) or "None"),
        "- Emails: " + (", ".join(ent["emails"]) or "None"), "",
        "## Original text", "", doc["content"], "",
    ]
    return "\n".join(lines)


def to_html(doc, analysis):
    esc = html.escape
    kw = "".join("<span class='chip'>" + esc(k["term"]) + "</span>"
                 for k in analysis["keywords"][:14])
    ent = analysis["entities"]
    entity_rows = ""
    for label, key in (("Dates", "dates"), ("Money", "money"),
                       ("Percentages", "percentages"), ("Emails", "emails"),
                       ("Organisations", "organisations")):
        entity_rows += ("<tr><td>" + label + "</td><td>" +
                        esc(", ".join(ent[key]) or "None") + "</td></tr>")
    return """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>{title} report</title>
<style>
body{{font-family:system-ui,Arial,sans-serif;background:#0b1220;color:#e8eefc;margin:0;padding:32px}}
main{{max-width:920px;margin:auto;background:#121c31;border:1px solid #26365c;border-radius:20px;padding:32px}}
h1{{margin-top:0}} .muted{{color:#9fb0d0}} .chip{{display:inline-block;background:#1d2c4d;
border:1px solid #33507f;border-radius:999px;padding:5px 11px;margin:3px}}
table{{width:100%;border-collapse:collapse}} td{{border-top:1px solid #26365c;padding:10px}}
pre{{white-space:pre-wrap;background:#0b1220;border-radius:14px;padding:18px;line-height:1.7}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px}}
.card{{background:#0b1220;border:1px solid #26365c;border-radius:14px;padding:16px}}
.card b{{font-size:26px;display:block}}
</style></head><body><main>
<p class="muted">Smart Document Assistant Platform</p>
<h1>{title}</h1>
<p class="muted">Developer: Abdalmahmoud Adil Alnoor Suliman / عبدالمحمود عادل النور سليمان<br>
Local rule based and TF-IDF analysis. No external language model was called.</p>
<div class="grid">
<div class="card"><b>{words}</b>Words</div>
<div class="card"><b>{sentiment}</b>Sentiment</div>
<div class="card"><b>{readability}</b>Readability</div>
<div class="card"><b>{language}</b>Language</div>
</div>
<h2>Summary</h2><p>{summary}</p>
<h2>Keywords</h2><p>{keywords}</p>
<h2>Entities</h2><table>{entities}</table>
<h2>Original text</h2><pre>{content}</pre>
</main></body></html>""".format(
        title=esc(doc["title"]), words=analysis["stats"]["words"],
        sentiment=esc(analysis["sentiment"]["label"]),
        readability=analysis["readability"]["score"],
        language=esc(analysis["language"]["language"]),
        summary=esc(analysis["summary"]["summary"]),
        keywords=kw, entities=entity_rows, content=esc(doc["content"]))
