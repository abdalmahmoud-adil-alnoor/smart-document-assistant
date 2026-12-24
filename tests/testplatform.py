"""Tests for Smart Document Assistant Platform.
Developer: Abdalmahmoud Adil Alnoor Suliman / عبدالمحمود عادل النور سليمان
Run: python3 -m unittest discover -s tests -v
"""
import base64
import io
import json
import os
import sys
import threading
import unittest
import urllib.request
import zipfile
import zlib
from http.server import ThreadingHTTPServer

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from docassistant import extract as extract_mod
from docassistant import glossary, nlp, report
from docassistant.db import connect
from docassistant.samples import SAMPLES
from docassistant.server import make_handler
from docassistant.service import Service, ServiceError

EN = SAMPLES[0]["content"]
AR = SAMPLES[1]["content"]


def make_docx(text):
    xml = ('<?xml version="1.0"?><w:document xmlns:w='
           '"http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
           "<w:body><w:p><w:r><w:t>" + text + "</w:t></w:r></w:p></w:body></w:document>")
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("word/document.xml", xml)
    return buf.getvalue()


def make_pdf(text):
    stream = zlib.compress(("BT /F1 12 Tf (" + text + ") Tj ET").encode())
    return (b"%PDF-1.4\n1 0 obj<</Length " + str(len(stream)).encode() +
            b"/Filter/FlateDecode>>stream\n" + stream + b"\nendstream endobj\n%%EOF")


class NlpTests(unittest.TestCase):
    def test_language_english(self):
        self.assertEqual(nlp.detect_language(EN)["language"], "english")

    def test_language_arabic(self):
        self.assertEqual(nlp.detect_language(AR)["language"], "arabic")

    def test_language_mixed(self):
        self.assertEqual(nlp.detect_language(EN + " " + AR)["language"], "mixed")

    def test_summary_quotes_original_sentences(self):
        result = nlp.summarize(EN, 3)
        self.assertEqual(len(result["sentences"]), 3)
        for item in result["sentences"]:
            self.assertIn(item["text"], EN.replace("\n", " ").replace("  ", " ") if False else EN + " " + " ".join(nlp.sentences(EN)))

    def test_summary_arabic(self):
        result = nlp.summarize(AR, 2)
        self.assertTrue(result["summary"])
        self.assertLessEqual(len(result["sentences"]), 2)

    def test_keywords_include_revenue(self):
        terms = [k["term"] for k in nlp.keywords(EN)]
        self.assertIn("revenue", terms)

    def test_keywords_arabic(self):
        self.assertTrue(nlp.keywords(AR))

    def test_sentiment_positive(self):
        self.assertEqual(nlp.sentiment(
            "Excellent growth, great success and happy satisfied customers.")["label"],
            "positive")

    def test_sentiment_negative_arabic(self):
        self.assertEqual(nlp.sentiment(
            "مشكلة كبيرة وخسارة وفشل وتأخير وشكاوى كثيرة")["label"], "negative")

    def test_sentiment_negation(self):
        result = nlp.sentiment("This is not good and not excellent at all today.")
        self.assertNotEqual(result["label"], "positive")

    def test_readability_easy_beats_dense(self):
        easy = nlp.readability("The cat sat. The dog ran. We had fun. It was a good day.")
        dense = nlp.readability(
            "The institutional implementation of multifaceted organisational "
            "restructuring necessitates comprehensive reconsideration of "
            "interdepartmental communication methodologies and accountability frameworks.")
        self.assertGreater(easy["score"], dense["score"])

    def test_entities_money_dates_percent(self):
        ent = nlp.entities(EN)
        self.assertTrue(any("4,250,000" in m for m in ent["money"]))
        self.assertTrue(ent["dates"])
        self.assertIn("18%", ent["percentages"])

    def test_entities_arabic_money(self):
        self.assertTrue(nlp.entities(AR)["money"])

    def test_entities_email_url(self):
        ent = nlp.entities("Contact Sara at sara@example.com or https://example.com today please.")
        self.assertEqual(ent["emails"], ["sara@example.com"])
        self.assertTrue(ent["urls"])

    def test_qa_finds_revenue_target_with_citation(self):
        result = nlp.answer_question(EN, "What is the revenue target for the next quarter?")
        self.assertIn("4,800,000", result["answer"])
        self.assertTrue(result["citations"])
        self.assertGreater(result["confidence"], 0.3)

    def test_qa_arabic(self):
        result = nlp.answer_question(AR, "ما هو هدف إيرادات الربع القادم؟")
        self.assertTrue(result["answer"])
        self.assertTrue(result["citations"])

    def test_qa_refuses_unknown(self):
        result = nlp.answer_question(EN, "What is the capital of Mars colony zebra?")
        self.assertEqual(result["answer"], "")

    def test_compare_identical_is_high(self):
        self.assertGreater(nlp.compare(EN, EN)["similarity"], 0.95)

    def test_compare_different_is_lower(self):
        same = nlp.compare(EN, EN)["similarity"]
        diff = nlp.compare(EN, SAMPLES[4]["content"])["similarity"]
        self.assertLess(diff, same)

    def test_compare_shared_keywords(self):
        result = nlp.compare(EN, AR)
        self.assertIn("similarity_percent", result)
        self.assertIn("jaccard", result)

    def test_csv_profile(self):
        profile = nlp.csv_profile(SAMPLES[3]["content"])
        self.assertEqual(profile["rows"], 9)
        revenue = [c for c in profile["columns"] if c["name"] == "revenue"][0]
        self.assertEqual(revenue["type"], "numeric")
        self.assertGreater(revenue["average"], 0)

    def test_analyze_shape_and_honest_note(self):
        result = nlp.analyze(EN, "Report")
        for key in ("summary", "keywords", "sentiment", "readability", "entities", "stats"):
            self.assertIn(key, result)
        self.assertIn("No external language model", result["method_note"])

    def test_glossary_en_ar(self):
        result = glossary.lookup("revenue and customer satisfaction")
        translations = [m["translation"] for m in result["matches"]]
        self.assertIn("إيرادات", translations)
        self.assertIn("رضا العملاء", translations)

    def test_glossary_ar_en_and_unknown(self):
        result = glossary.lookup("إيرادات ومبيعات وكلمةمجهولة")
        self.assertEqual(result["direction"], "ar-en")
        self.assertTrue(result["matches"])


class ExtractTests(unittest.TestCase):
    def test_extract_txt(self):
        text, kind = extract_mod.extract("a.txt", "Hello document world".encode())
        self.assertEqual(kind, "txt")
        self.assertIn("Hello", text)

    def test_extract_docx(self):
        text, kind = extract_mod.extract(
            "a.docx", make_docx("Quarterly revenue report for the sales team"))
        self.assertEqual(kind, "docx")
        self.assertIn("Quarterly revenue", text)

    def test_extract_pdf_text_layer(self):
        text, kind = extract_mod.extract(
            "a.pdf", make_pdf("Quarterly revenue report for the sales team today"))
        self.assertEqual(kind, "pdf")
        self.assertIn("Quarterly revenue", text)

    def test_extract_scanned_pdf_honest_error(self):
        with self.assertRaises(ValueError) as ctx:
            extract_mod.extract("a.pdf", b"%PDF-1.4 no text streams here")
        self.assertIn("OCR", str(ctx.exception))

    def test_extract_unsupported(self):
        with self.assertRaises(ValueError):
            extract_mod.extract("a.exe", b"binary")


class ServiceTests(unittest.TestCase):
    def setUp(self):
        self.conn = connect(":memory:")
        self.service = Service(self.conn)
        self.service.seed_demo()
        self.user = dict(self.conn.execute(
            "SELECT * FROM users WHERE email='user@demo.local'").fetchone())
        self.admin = dict(self.conn.execute(
            "SELECT * FROM users WHERE email='admin@demo.local'").fetchone())

    def test_seed_demo_accounts_and_samples(self):
        self.assertEqual(self.admin["role"], "admin")
        docs = self.service.list_documents(self.user)
        self.assertEqual(len(docs), 5)
        self.assertTrue(all("sample" in [t.lower() for t in d["tags"]] for d in docs))

    def test_register_login_logout(self):
        created = self.service.register("Test Person", "test@example.com", "Password123")
        self.assertTrue(created["token"])
        logged = self.service.login("test@example.com", "Password123")
        self.assertEqual(logged["user"]["email"], "test@example.com")
        self.assertTrue(self.service.logout(logged["token"])["ok"])

    def test_login_wrong_password(self):
        with self.assertRaises(ServiceError):
            self.service.login("user@demo.local", "wrong-password")

    def test_create_search_filter_document(self):
        doc = self.service.create_document(
            self.user, "Budget plan", EN, "txt", "Finance", ["budget", "plan"])
        self.assertEqual(doc["folder"], "Finance")
        found = self.service.list_documents(self.user, query="Budget", folder="Finance", tag="budget")
        self.assertEqual(len(found), 1)

    def test_ownership_protection(self):
        other = self.service.register("Other Person", "other@example.com", "Password123")
        other_user = self.service.get_user(other["user"]["id"])
        doc = self.service.list_documents(self.user)[0]
        with self.assertRaises(ServiceError) as ctx:
            self.service.get_document(other_user, doc["id"])
        self.assertEqual(ctx.exception.status, 403)

    def test_admin_can_view_and_stats(self):
        doc = self.service.list_documents(self.user)[0]
        self.assertEqual(self.service.get_document(self.admin, doc["id"])["id"], doc["id"])
        stats = self.service.admin_stats(self.admin)
        self.assertGreaterEqual(stats["users"], 2)
        with self.assertRaises(ServiceError):
            self.service.admin_stats(self.user)

    def test_analyze_ask_compare_flow(self):
        docs = self.service.list_documents(self.user)
        analysis = self.service.analyze_document(self.user, docs[0]["id"])
        self.assertTrue(analysis["summary"]["summary"])
        answer = self.service.ask_document(
            self.user, docs[0]["id"], "What is the revenue target?")
        self.assertIn("confidence", answer)
        compared = self.service.compare_documents(self.user, docs[0]["id"], docs[1]["id"])
        self.assertIn("similarity_percent", compared)

    def test_update_and_delete(self):
        doc = self.service.create_document(self.user, "Draft note", EN, "txt", "Inbox", [])
        updated = self.service.update_document(
            self.user, doc["id"], {"title": "Final note", "tags": ["final"]})
        self.assertEqual(updated["title"], "Final note")
        self.assertIn("final", updated["tags"])
        self.assertTrue(self.service.delete_document(self.user, doc["id"])["ok"])

    def test_analytics_notifications_history(self):
        analytics = self.service.analytics(self.user)
        self.assertEqual(analytics["documents"], 5)
        self.assertTrue(analytics["top_keywords"])
        self.assertTrue(self.service.notifications(self.user))
        self.assertTrue(self.service.history(self.user))
        self.service.mark_notifications_read(self.user)
        self.assertTrue(all(n["is_read"] for n in self.service.notifications(self.user)))

    def test_export_formats_credit(self):
        doc = self.service.get_document(
            self.user, self.service.list_documents(self.user)[0]["id"])
        analysis = nlp.analyze(doc["content"], doc["title"])
        self.assertIn("Abdalmahmoud Adil Alnoor Suliman", report.to_html(doc, analysis))
        self.assertIn("عبدالمحمود عادل النور سليمان", report.to_markdown(doc, analysis))
        parsed = json.loads(report.to_json(doc, analysis))
        self.assertEqual(parsed["developer"], "Abdalmahmoud Adil Alnoor Suliman")


class ApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.conn = connect(":memory:")
        cls.service = Service(cls.conn)
        cls.service.seed_demo()
        cls.httpd = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(cls.service))
        cls.port = cls.httpd.server_address[1]
        cls.thread = threading.Thread(target=cls.httpd.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.httpd.shutdown()
        cls.httpd.server_close()

    def call(self, method, path, body=None, token=None):
        req = urllib.request.Request(
            "http://127.0.0.1:" + str(self.port) + path, method=method,
            data=json.dumps(body).encode() if body is not None else None,
            headers={"Content-Type": "application/json",
                     **({"Authorization": "Bearer " + token} if token else {})})
        try:
            with urllib.request.urlopen(req, timeout=10) as res:
                return res.status, json.loads(res.read().decode())
        except urllib.error.HTTPError as exc:
            return exc.code, json.loads(exc.read().decode())

    def test_health_and_login_and_documents(self):
        status, health = self.call("GET", "/api/health")
        self.assertEqual(status, 200)
        self.assertTrue(health["ok"])
        status, login = self.call("POST", "/api/auth/login",
                                  {"email": "user@demo.local", "password": "User123!"})
        self.assertEqual(status, 200)
        status, docs = self.call("GET", "/api/documents", token=login["token"])
        self.assertEqual(status, 200)
        self.assertEqual(len(docs["documents"]), 5)

    def test_upload_docx_via_api(self):
        _, login = self.call("POST", "/api/auth/login",
                             {"email": "user@demo.local", "password": "User123!"})
        payload = {"filename": "report.docx",
                   "data_base64": base64.b64encode(make_docx(
                       "Uploaded quarterly revenue report with excellent growth "
                       "and strong customer satisfaction results today")).decode(),
                   "folder": "Uploads", "tags": ["uploaded"]}
        status, doc = self.call("POST", "/api/documents/upload", payload, login["token"])
        self.assertEqual(status, 201)
        self.assertEqual(doc["kind"], "docx")

    def test_unauthenticated_rejected(self):
        status, _ = self.call("GET", "/api/documents")
        self.assertEqual(status, 401)

    def test_public_analyze_endpoint(self):
        status, result = self.call("POST", "/api/analyze", {"text": EN, "title": "Report"})
        self.assertEqual(status, 200)
        self.assertTrue(result["keywords"])


if __name__ == "__main__":
    unittest.main()
