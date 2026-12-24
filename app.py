#!/usr/bin/env python3
"""Smart Document Assistant Platform command line.

Developer: Abdalmahmoud Adil Alnoor Suliman / عبدالمحمود عادل النور سليمان

Examples:
  python3 app.py serve --port 8765
  python3 app.py analyze data/sample-sales-report.txt
  python3 app.py analyze notes.md --question "What is the revenue target?"
  python3 app.py compare first.txt second.txt
  python3 app.py glossary "revenue and customer satisfaction"
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from docassistant import extract as extract_mod
from docassistant import glossary, nlp
from docassistant.db import connect
from docassistant.server import serve

ROOT = os.path.dirname(os.path.abspath(__file__))


def read_document(path):
    with open(path, "rb") as fh:
        data = fh.read()
    text, kind = extract_mod.extract(os.path.basename(path), data)
    return text, kind


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Smart Document Assistant by Abdalmahmoud Adil Alnoor Suliman")
    sub = parser.add_subparsers(dest="command", required=True)

    p_serve = sub.add_parser("serve", help="Run the web platform")
    p_serve.add_argument("--host", default="127.0.0.1")
    p_serve.add_argument("--port", type=int, default=8765)
    p_serve.add_argument("--db", default=os.path.join(ROOT, "data", "app.db"))

    p_analyze = sub.add_parser("analyze", help="Analyse one document file")
    p_analyze.add_argument("file")
    p_analyze.add_argument("--sentences", type=int, default=5)
    p_analyze.add_argument("--question", default="")
    p_analyze.add_argument("--json", action="store_true", help="Print full JSON")

    p_compare = sub.add_parser("compare", help="Compare two document files")
    p_compare.add_argument("first")
    p_compare.add_argument("second")

    p_glossary = sub.add_parser("glossary", help="Look up glossary terms")
    p_glossary.add_argument("text")
    p_glossary.add_argument("--direction", default="auto",
                            choices=["auto", "en-ar", "ar-en"])

    args = parser.parse_args(argv)
    try:
        if args.command == "serve":
            serve(connect(args.db), args.host, args.port)
        elif args.command == "analyze":
            text, kind = read_document(args.file)
            result = nlp.analyze(text, os.path.basename(args.file), args.sentences)
            if args.question:
                result["question_answer"] = nlp.answer_question(text, args.question)
            if args.json:
                print(json.dumps(result, ensure_ascii=False, indent=2))
            else:
                print("Smart Document Assistant by Abdalmahmoud Adil Alnoor Suliman")
                print("File:", args.file, "(" + kind + ")")
                print("Language:", result["language"]["language"],
                      "| Words:", result["stats"]["words"],
                      "| Sentences:", result["stats"]["sentences"])
                print("Sentiment:", result["sentiment"]["label"],
                      result["sentiment"]["score"],
                      "| Tone:", result["sentiment"]["tone"],
                      "| Readability:", result["readability"]["score"],
                      result["readability"]["label"])
                print("\nSummary (extractive TF-IDF, original sentences):")
                print(result["summary"]["summary"])
                print("\nKeywords:", ", ".join(k["term"] for k in result["keywords"][:12]))
                print("Dates:", ", ".join(result["entities"]["dates"]) or "none")
                print("Money:", ", ".join(result["entities"]["money"]) or "none")
                if args.question:
                    qa = result["question_answer"]
                    print("\nQuestion:", args.question)
                    print("Answer:", qa["answer"] or qa["note"])
                    print("Confidence:", qa["confidence"])
        elif args.command == "compare":
            first, _ = read_document(args.first)
            second, _ = read_document(args.second)
            result = nlp.compare(first, second)
            print(json.dumps(result, ensure_ascii=False, indent=2))
        elif args.command == "glossary":
            print(json.dumps(glossary.lookup(args.text, args.direction),
                             ensure_ascii=False, indent=2))
    except (ValueError, FileNotFoundError) as exc:
        print("Error:", exc, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
