"""Business logic. Developer: Abdalmahmoud Adil Alnoor Suliman /
عبدالمحمود عادل النور سليمان. Roles: user owns documents, admin can
view platform statistics and all documents for support."""
import json
import re
from collections import Counter

from . import nlp
from .auth import hash_password, new_session, now_iso, verify_password
from .samples import SAMPLES

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
DEMO_ADMIN = ("admin@demo.local", "Admin123!")
DEMO_USER = ("user@demo.local", "User123!")


class ServiceError(Exception):
    def __init__(self, message, status=400):
        super().__init__(message)
        self.status = status


def public_user(row):
    return {"id": row["id"], "name": row["name"], "email": row["email"],
            "role": row["role"], "created_at": row["created_at"]}


class Service:
    def __init__(self, conn):
        self.conn = conn

    # ---------- helpers ----------
    def log(self, user_id, action, detail=""):
        self.conn.execute("INSERT INTO history(user_id,action,detail,created_at) VALUES(?,?,?,?)",
                          (user_id, action, detail[:300], now_iso()))

    def notify(self, user_id, title, body=""):
        self.conn.execute(
            "INSERT INTO notifications(user_id,title,body,created_at) VALUES(?,?,?,?)",
            (user_id, title, body, now_iso()))

    # ---------- auth ----------
    def register(self, name, email, password, role="user"):
        name, email = (name or "").strip(), (email or "").strip().lower()
        if len(name) < 2:
            raise ServiceError("Please enter your name.")
        if not EMAIL_RE.match(email):
            raise ServiceError("Please enter a valid email address.")
        if len(password or "") < 8:
            raise ServiceError("Password must be at least 8 characters.")
        if self.conn.execute("SELECT id FROM users WHERE email=?", (email,)).fetchone():
            raise ServiceError("An account with this email already exists.", 409)
        digest, salt = hash_password(password)
        cur = self.conn.execute(
            "INSERT INTO users(name,email,password_hash,salt,role,created_at) VALUES(?,?,?,?,?,?)",
            (name, email, digest, salt, role if role in ("user", "admin") else "user", now_iso()))
        self.conn.commit()
        user = self.get_user(cur.lastrowid)
        self.notify(user["id"], "Welcome to Smart Document Assistant",
                    "Your private document library is ready.")
        self.log(user["id"], "register", email)
        self.conn.commit()
        return {"user": public_user(user), "token": new_session(self.conn, user["id"])}

    def login(self, email, password):
        row = self.conn.execute("SELECT * FROM users WHERE email=?",
                                ((email or "").strip().lower(),)).fetchone()
        if not row or not verify_password(password or "", row["password_hash"], row["salt"]):
            raise ServiceError("Invalid email or password.", 401)
        self.log(row["id"], "login", row["email"])
        self.conn.commit()
        return {"user": public_user(dict(row)), "token": new_session(self.conn, row["id"])}

    def logout(self, token):
        self.conn.execute("DELETE FROM sessions WHERE token=?", (token,))
        self.conn.commit()
        return {"ok": True}

    def get_user(self, user_id):
        row = self.conn.execute("SELECT * FROM users WHERE id=?", (user_id,)).fetchone()
        return dict(row) if row else None

    def seed_demo(self):
        """Create labelled demo accounts and samples once."""
        created = []
        for name, (email, password), role in (
                ("Demo Admin", DEMO_ADMIN, "admin"),
                ("Demo User", DEMO_USER, "user")):
            if not self.conn.execute("SELECT id FROM users WHERE email=?", (email,)).fetchone():
                digest, salt = hash_password(password)
                self.conn.execute(
                    "INSERT INTO users(name,email,password_hash,salt,role,created_at) VALUES(?,?,?,?,?,?)",
                    (name, email, digest, salt, role, now_iso()))
                created.append(email)
        self.conn.commit()
        demo = dict(self.conn.execute("SELECT * FROM users WHERE email=?",
                                      (DEMO_USER[0],)).fetchone())
        count = self.conn.execute("SELECT COUNT(*) c FROM documents WHERE user_id=?",
                                  (demo["id"],)).fetchone()["c"]
        if count == 0:
            for sample in SAMPLES:
                self.create_document(demo, sample["title"], sample["content"],
                                     sample["kind"], sample["folder"], sample["tags"])
            self.notify(demo["id"], "Sample documents are ready",
                        "Five honestly labelled sample documents were added to your library.")
            self.conn.commit()
        return {"created_accounts": created, "demo_user_id": demo["id"]}

    # ---------- folders and tags ----------
    def ensure_folder(self, user_id, name):
        name = (name or "Inbox").strip()[:80] or "Inbox"
        self.conn.execute("INSERT OR IGNORE INTO folders(user_id,name,created_at) VALUES(?,?,?)",
                          (user_id, name, now_iso()))
        row = self.conn.execute("SELECT * FROM folders WHERE user_id=? AND name=?",
                                (user_id, name)).fetchone()
        return dict(row)

    def list_folders(self, user):
        rows = self.conn.execute(
            "SELECT f.*, COUNT(d.id) AS documents FROM folders f "
            "LEFT JOIN documents d ON d.folder_id=f.id WHERE f.user_id=? "
            "GROUP BY f.id ORDER BY f.name", (user["id"],)).fetchall()
        return [dict(r) for r in rows]

    def create_folder(self, user, name):
        if not (name or "").strip():
            raise ServiceError("Folder name is required.")
        folder = self.ensure_folder(user["id"], name)
        self.log(user["id"], "folder created", folder["name"])
        self.conn.commit()
        return folder

    def set_tags(self, user_id, document_id, tags):
        self.conn.execute("DELETE FROM document_tags WHERE document_id=?", (document_id,))
        clean = []
        for tag in tags or []:
            name = str(tag).strip()[:40]
            if name and name.lower() not in [c.lower() for c in clean]:
                clean.append(name)
        for name in clean[:12]:
            self.conn.execute("INSERT OR IGNORE INTO tags(user_id,name) VALUES(?,?)",
                              (user_id, name))
            tag_id = self.conn.execute("SELECT id FROM tags WHERE user_id=? AND name=?",
                                       (user_id, name)).fetchone()["id"]
            self.conn.execute("INSERT OR IGNORE INTO document_tags(document_id,tag_id) VALUES(?,?)",
                              (document_id, tag_id))
        return clean

    def list_tags(self, user):
        rows = self.conn.execute(
            "SELECT t.name, COUNT(dt.document_id) AS documents FROM tags t "
            "LEFT JOIN document_tags dt ON dt.tag_id=t.id WHERE t.user_id=? "
            "GROUP BY t.id ORDER BY documents DESC, t.name", (user["id"],)).fetchall()
        return [dict(r) for r in rows]

    # ---------- documents ----------
    def document_view(self, row, include_content=True):
        doc = dict(row)
        folder = None
        if doc.get("folder_id"):
            f = self.conn.execute("SELECT name FROM folders WHERE id=?",
                                  (doc["folder_id"],)).fetchone()
            folder = f["name"] if f else None
        tags = [r["name"] for r in self.conn.execute(
            "SELECT t.name FROM tags t JOIN document_tags dt ON dt.tag_id=t.id "
            "WHERE dt.document_id=? ORDER BY t.name", (doc["id"],)).fetchall()]
        view = {"id": doc["id"], "user_id": doc["user_id"], "title": doc["title"],
                "kind": doc["kind"], "folder": folder, "tags": tags,
                "word_count": doc["word_count"], "language": doc["language"],
                "created_at": doc["created_at"], "updated_at": doc["updated_at"]}
        if include_content:
            view["content"] = doc["content"]
        else:
            view["preview"] = doc["content"][:220]
        return view

    def create_document(self, user, title, content, kind="txt", folder="Inbox", tags=None):
        title = (title or "").strip()[:180]
        content = (content or "").strip()
        if not title:
            raise ServiceError("Document title is required.")
        if len(content) < 20:
            raise ServiceError("Document text is too short. Add at least 20 characters.")
        if len(content) > 2_000_000:
            raise ServiceError("Document is larger than the 2 MB text limit.", 413)
        folder_row = self.ensure_folder(user["id"], folder)
        lang = nlp.detect_language(content)["language"]
        cur = self.conn.execute(
            "INSERT INTO documents(user_id,folder_id,title,kind,content,word_count,language,"
            "created_at,updated_at) VALUES(?,?,?,?,?,?,?,?,?)",
            (user["id"], folder_row["id"], title, (kind or "txt").lower()[:12], content,
             len(nlp.raw_words(content)), lang, now_iso(), now_iso()))
        doc_id = cur.lastrowid
        self.set_tags(user["id"], doc_id, tags)
        self.log(user["id"], "document created", title)
        self.notify(user["id"], "Document added", title)
        self.conn.commit()
        return self.get_document(user, doc_id)

    def get_document(self, user, document_id):
        row = self.conn.execute("SELECT * FROM documents WHERE id=?",
                                (document_id,)).fetchone()
        if not row:
            raise ServiceError("Document not found.", 404)
        if row["user_id"] != user["id"] and user["role"] != "admin":
            raise ServiceError("You do not have access to this document.", 403)
        return self.document_view(row)

    def list_documents(self, user, query="", folder="", tag="", language=""):
        sql = "SELECT d.* FROM documents d WHERE (d.user_id=? OR ?='admin')"
        params = [user["id"], user["role"]]
        if query:
            sql += " AND (d.title LIKE ? OR d.content LIKE ?)"
            params += ["%" + query + "%", "%" + query + "%"]
        if language:
            sql += " AND d.language=?"
            params.append(language)
        sql += " ORDER BY d.updated_at DESC, d.id DESC LIMIT 300"
        docs = [self.document_view(r, include_content=False)
                for r in self.conn.execute(sql, params).fetchall()]
        if folder:
            docs = [d for d in docs if (d["folder"] or "").lower() == folder.lower()]
        if tag:
            docs = [d for d in docs if tag.lower() in [t.lower() for t in d["tags"]]]
        return docs

    def update_document(self, user, document_id, fields):
        doc = self.get_document(user, document_id)
        if doc["user_id"] != user["id"] and user["role"] != "admin":
            raise ServiceError("You do not have access to this document.", 403)
        title = (fields.get("title") or doc["title"]).strip()[:180]
        content = (fields.get("content") or doc["content"]).strip()
        if len(content) < 20:
            raise ServiceError("Document text is too short.")
        folder_row = self.ensure_folder(doc["user_id"], fields.get("folder") or doc["folder"] or "Inbox")
        self.conn.execute(
            "UPDATE documents SET title=?,content=?,folder_id=?,word_count=?,language=?,updated_at=? WHERE id=?",
            (title, content, folder_row["id"], len(nlp.raw_words(content)),
             nlp.detect_language(content)["language"], now_iso(), document_id))
        if "tags" in fields:
            self.set_tags(doc["user_id"], document_id, fields.get("tags"))
        self.log(user["id"], "document updated", title)
        self.conn.commit()
        return self.get_document(user, document_id)

    def delete_document(self, user, document_id):
        doc = self.get_document(user, document_id)
        self.conn.execute("DELETE FROM documents WHERE id=?", (document_id,))
        self.log(user["id"], "document deleted", doc["title"])
        self.conn.commit()
        return {"ok": True, "deleted": document_id}

    # ---------- intelligence ----------
    def analyze_document(self, user, document_id, max_sentences=5):
        doc = self.get_document(user, document_id)
        result = nlp.analyze(doc["content"], doc["title"], max_sentences)
        result["document_id"] = doc["id"]
        self.conn.execute(
            "INSERT INTO analyses(document_id,user_id,result_json,created_at) VALUES(?,?,?,?)",
            (doc["id"], user["id"], json.dumps(result, ensure_ascii=False), now_iso()))
        self.log(user["id"], "document analysed", doc["title"])
        self.notify(user["id"], "Analysis complete", doc["title"])
        self.conn.commit()
        return result

    def ask_document(self, user, document_id, question):
        if len((question or "").strip()) < 3:
            raise ServiceError("Please enter a question.")
        doc = self.get_document(user, document_id)
        result = nlp.answer_question(doc["content"], question)
        result["document_id"] = doc["id"]
        result["question"] = question
        self.conn.execute(
            "INSERT INTO questions(document_id,user_id,question,answer,confidence,created_at) "
            "VALUES(?,?,?,?,?,?)",
            (doc["id"], user["id"], question, result["answer"],
             result["confidence"], now_iso()))
        self.log(user["id"], "question asked", question[:120])
        self.conn.commit()
        return result

    def compare_documents(self, user, first_id, second_id):
        first = self.get_document(user, first_id)
        second = self.get_document(user, second_id)
        result = nlp.compare(first["content"], second["content"])
        result["first"] = {"id": first["id"], "title": first["title"]}
        result["second"] = {"id": second["id"], "title": second["title"]}
        self.log(user["id"], "documents compared",
                 first["title"] + " / " + second["title"])
        self.conn.commit()
        return result

    # ---------- dashboard, history, admin ----------
    def analytics(self, user):
        docs = self.list_documents(user)
        full = [self.get_document(user, d["id"]) for d in docs]
        languages = Counter(d["language"] for d in docs)
        folders = Counter(d["folder"] or "Inbox" for d in docs)
        tags = Counter(t for d in docs for t in d["tags"])
        sentiments, keyword_counter, readability_scores = Counter(), Counter(), []
        for doc in full:
            sentiments[nlp.sentiment(doc["content"])["label"]] += 1
            readability_scores.append(nlp.readability(doc["content"])["score"])
            for kw in nlp.keywords(doc["content"], 8):
                keyword_counter[kw["term"]] += kw["count"]
        analyses = self.conn.execute(
            "SELECT COUNT(*) c FROM analyses WHERE user_id=?", (user["id"],)).fetchone()["c"]
        questions = self.conn.execute(
            "SELECT COUNT(*) c FROM questions WHERE user_id=?", (user["id"],)).fetchone()["c"]
        return {
            "documents": len(docs),
            "total_words": sum(d["word_count"] for d in docs),
            "folders": len(folders), "tags": len(tags),
            "analyses": analyses, "questions": questions,
            "average_readability": round(sum(readability_scores) / max(1, len(readability_scores)), 1),
            "by_language": dict(languages), "by_folder": dict(folders),
            "by_sentiment": dict(sentiments),
            "top_tags": [{"name": k, "count": v} for k, v in tags.most_common(10)],
            "top_keywords": [{"term": k, "count": v} for k, v in keyword_counter.most_common(12)],
            "recent_documents": docs[:6],
        }

    def notifications(self, user):
        rows = self.conn.execute(
            "SELECT * FROM notifications WHERE user_id=? ORDER BY id DESC LIMIT 50",
            (user["id"],)).fetchall()
        return [dict(r) for r in rows]

    def mark_notifications_read(self, user):
        self.conn.execute("UPDATE notifications SET is_read=1 WHERE user_id=?", (user["id"],))
        self.conn.commit()
        return {"ok": True}

    def history(self, user):
        rows = self.conn.execute(
            "SELECT * FROM history WHERE user_id=? ORDER BY id DESC LIMIT 80",
            (user["id"],)).fetchall()
        return [dict(r) for r in rows]

    def admin_stats(self, user):
        if user["role"] != "admin":
            raise ServiceError("Admin access is required.", 403)
        def count(sql):
            return self.conn.execute(sql).fetchone()["c"]
        users = [public_user(dict(r)) for r in self.conn.execute(
            "SELECT * FROM users ORDER BY id").fetchall()]
        return {
            "users": count("SELECT COUNT(*) c FROM users"),
            "documents": count("SELECT COUNT(*) c FROM documents"),
            "analyses": count("SELECT COUNT(*) c FROM analyses"),
            "questions": count("SELECT COUNT(*) c FROM questions"),
            "total_words": self.conn.execute(
                "SELECT COALESCE(SUM(word_count),0) c FROM documents").fetchone()["c"],
            "user_list": users,
        }
