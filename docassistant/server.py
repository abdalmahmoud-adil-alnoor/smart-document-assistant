"""HTTP server and REST API, standard library only.

Developer: Abdalmahmoud Adil Alnoor Suliman / عبدالمحمود عادل النور سليمان
"""
import base64
import json
import mimetypes
import os
import re
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from . import extract as extract_mod
from . import glossary, nlp, report
from .auth import user_for_token
from .service import Service, ServiceError

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WEB = os.path.join(ROOT, "web")
LOCK = threading.Lock()


def make_handler(service):
    class Handler(BaseHTTPRequestHandler):
        server_version = "SmartDocumentAssistant/1.0"

        def log_message(self, fmt, *args):
            pass

        def send_json(self, payload, status=200):
            body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.security_headers()
            self.end_headers()
            self.wfile.write(body)

        def security_headers(self):
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("X-Frame-Options", "SAMEORIGIN")
            self.send_header("Referrer-Policy", "no-referrer")

        def read_json(self):
            length = int(self.headers.get("Content-Length") or 0)
            if length > 8_000_000:
                raise ServiceError("Request is too large.", 413)
            raw = self.rfile.read(length) if length else b"{}"
            try:
                return json.loads(raw.decode("utf-8") or "{}")
            except Exception:
                raise ServiceError("Invalid JSON body.")

        def current_user(self):
            auth = self.headers.get("Authorization") or ""
            token = auth[7:] if auth.lower().startswith("bearer ") else ""
            user = user_for_token(service.conn, token)
            if not user:
                raise ServiceError("Please sign in first.", 401)
            return user, token

        def do_GET(self):
            self.route("GET")

        def do_POST(self):
            self.route("POST")

        def do_PUT(self):
            self.route("PUT")

        def do_DELETE(self):
            self.route("DELETE")

        def route(self, method):
            parsed = urlparse(self.path)
            path = parsed.path.rstrip("/") or "/"
            query = {k: v[0] for k, v in parse_qs(parsed.query).items()}
            try:
                with LOCK:
                    self.dispatch(method, path, query)
            except ServiceError as exc:
                self.send_json({"error": str(exc)}, exc.status)
            except BrokenPipeError:
                pass
            except Exception as exc:  # honest error surface, no stack leak
                self.send_json({"error": "Server error: " + str(exc)}, 500)

        def dispatch(self, method, path, query):
            # Public endpoints
            if method == "GET" and path == "/api/health":
                return self.send_json({"ok": True, "service": "Smart Document Assistant",
                                       "developer": "Abdalmahmoud Adil Alnoor Suliman"})
            if method == "POST" and path == "/api/auth/register":
                data = self.read_json()
                return self.send_json(service.register(
                    data.get("name"), data.get("email"), data.get("password")), 201)
            if method == "POST" and path == "/api/auth/login":
                data = self.read_json()
                return self.send_json(service.login(data.get("email"), data.get("password")))
            if method == "POST" and path == "/api/analyze":
                data = self.read_json()
                text = (data.get("text") or "").strip()
                if len(text) < 20:
                    raise ServiceError("Add at least 20 characters of text.")
                return self.send_json(nlp.analyze(
                    text, data.get("title") or "Untitled",
                    int(data.get("max_sentences") or 5)))
            if method == "POST" and path == "/api/compare":
                data = self.read_json()
                return self.send_json(nlp.compare(data.get("first") or "",
                                                  data.get("second") or ""))
            if method == "POST" and path == "/api/glossary":
                data = self.read_json()
                return self.send_json(glossary.lookup(
                    data.get("text") or "", data.get("direction") or "auto"))
            if not path.startswith("/api/"):
                return self.serve_static(path)

            user, token = self.current_user()
            if method == "GET" and path == "/api/me":
                from .service import public_user
                return self.send_json({"user": public_user(user)})
            if method == "POST" and path == "/api/auth/logout":
                return self.send_json(service.logout(token))
            if method == "GET" and path == "/api/documents":
                return self.send_json({"documents": service.list_documents(
                    user, query.get("q", ""), query.get("folder", ""),
                    query.get("tag", ""), query.get("language", ""))})
            if method == "POST" and path == "/api/documents":
                data = self.read_json()
                return self.send_json(service.create_document(
                    user, data.get("title"), data.get("content"),
                    data.get("kind") or "txt", data.get("folder") or "Inbox",
                    data.get("tags") or []), 201)
            if method == "POST" and path == "/api/documents/upload":
                data = self.read_json()
                filename = data.get("filename") or "document.txt"
                try:
                    raw = base64.b64decode(data.get("data_base64") or "", validate=True)
                except Exception:
                    raise ServiceError("Uploaded file data could not be read.")
                if len(raw) > 6_000_000:
                    raise ServiceError("File is larger than the 6 MB upload limit.", 413)
                try:
                    text, kind = extract_mod.extract(filename, raw)
                except ValueError as exc:
                    raise ServiceError(str(exc))
                title = data.get("title") or re.sub(r"\.[^.]+$", "", filename)
                return self.send_json(service.create_document(
                    user, title, text, kind, data.get("folder") or "Inbox",
                    data.get("tags") or []), 201)
            if method == "GET" and path == "/api/folders":
                return self.send_json({"folders": service.list_folders(user)})
            if method == "POST" and path == "/api/folders":
                data = self.read_json()
                return self.send_json(service.create_folder(user, data.get("name")), 201)
            if method == "GET" and path == "/api/tags":
                return self.send_json({"tags": service.list_tags(user)})
            if method == "GET" and path == "/api/analytics":
                return self.send_json(service.analytics(user))
            if method == "GET" and path == "/api/notifications":
                return self.send_json({"notifications": service.notifications(user)})
            if method == "POST" and path == "/api/notifications/read":
                return self.send_json(service.mark_notifications_read(user))
            if method == "GET" and path == "/api/history":
                return self.send_json({"history": service.history(user)})
            if method == "GET" and path == "/api/admin/stats":
                return self.send_json(service.admin_stats(user))
            if method == "POST" and path == "/api/documents/compare":
                data = self.read_json()
                return self.send_json(service.compare_documents(
                    user, int(data.get("first_id")), int(data.get("second_id"))))

            match = re.match(r"^/api/documents/(\d+)(?:/(analyze|ask|export))?$", path)
            if match:
                doc_id = int(match.group(1))
                action = match.group(2)
                if method == "GET" and not action:
                    return self.send_json(service.get_document(user, doc_id))
                if method == "PUT" and not action:
                    return self.send_json(service.update_document(user, doc_id, self.read_json()))
                if method == "DELETE" and not action:
                    return self.send_json(service.delete_document(user, doc_id))
                if method == "POST" and action == "analyze":
                    data = self.read_json()
                    return self.send_json(service.analyze_document(
                        user, doc_id, int(data.get("max_sentences") or 5)))
                if method == "POST" and action == "ask":
                    data = self.read_json()
                    return self.send_json(service.ask_document(
                        user, doc_id, data.get("question") or ""))
                if method == "GET" and action == "export":
                    doc = service.get_document(user, doc_id)
                    analysis = nlp.analyze(doc["content"], doc["title"])
                    fmt = (query.get("format") or "html").lower()
                    if fmt == "json":
                        body, ctype, ext = report.to_json(doc, analysis), "application/json", "json"
                    elif fmt in ("md", "markdown"):
                        body, ctype, ext = report.to_markdown(doc, analysis), "text/markdown", "md"
                    else:
                        body, ctype, ext = report.to_html(doc, analysis), "text/html", "html"
                    raw = body.encode("utf-8")
                    self.send_response(200)
                    self.send_header("Content-Type", ctype + "; charset=utf-8")
                    self.send_header("Content-Disposition",
                                     'attachment; filename="document-report.' + ext + '"')
                    self.send_header("Content-Length", str(len(raw)))
                    self.security_headers()
                    self.end_headers()
                    self.wfile.write(raw)
                    return
            raise ServiceError("Route not found.", 404)

        def serve_static(self, path):
            if path == "/":
                path = "/index.html"
            safe = os.path.normpath(os.path.join(WEB, path.lstrip("/")))
            if not safe.startswith(WEB) or not os.path.isfile(safe):
                safe = os.path.join(WEB, "index.html")
            with open(safe, "rb") as fh:
                body = fh.read()
            ctype = mimetypes.guess_type(safe)[0] or "text/html"
            self.send_response(200)
            self.send_header("Content-Type", ctype + "; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.security_headers()
            self.end_headers()
            self.wfile.write(body)

    return Handler


def serve(conn, host="127.0.0.1", port=8765):
    service = Service(conn)
    service.seed_demo()
    httpd = ThreadingHTTPServer((host, port), make_handler(service))
    print("Smart Document Assistant by Abdalmahmoud Adil Alnoor Suliman")
    print("Open http://" + host + ":" + str(port) + "  (Ctrl C to stop)")
    print("Demo user: user@demo.local / User123!   Demo admin: admin@demo.local / Admin123!")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
    finally:
        httpd.server_close()
