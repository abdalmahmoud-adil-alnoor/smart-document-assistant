"""Local document intelligence engine.

Developer: Abdalmahmoud Adil Alnoor Suliman / عبدالمحمود عادل النور سليمان

Everything here is transparent and local: tokenisation, stop word removal,
term frequency and TF-IDF sentence scoring, curated sentiment lexicons,
readability formulas and regular expression entity extraction for Arabic
and English. No external language model is used or claimed.
"""
import csv
import io
import math
import re
from collections import Counter

STOP_EN = set("""a about above after again against all am an and any are as at be because been before being below between both but by could did do does doing down during each few for from further had has have having he her here hers herself him himself his how i if in into is it its itself just me more most my no nor not now of off on once only or other our ours out over own same she should so some such than that the their theirs them themselves then there these they this those through to too under until up very was we were what when where which while who whom why will with you your yours yourself can may also one two first new using used use per within across among""".split())
STOP_AR = set("لذلك كذلك حيث بينما فقط جدا جميع بعض أخرى آخر نفس ذات خلال ضمن لدى نحو حول أمام خلف في من إلى على أن إن ما لا لم لن هو هي كان كانت يكون تكون هذا هذه ذلك تلك الذي التي الذين مع عن بعد قبل عند لدى بين غير كل أي أيضا كما لكن بل أو ثم حتى إذا لو لقد قد يتم تم تكونوا يكونوا نحن أنت أنتم هم هن أنا له لها لهم بها به فيه فيها عليه عليها منه منها إليه إليها الذي والتي وما ولا فلا وهو وهي كما كي لكي حيث إذ إذن لدى دون نحو حول خلال ضمن أمام خلف فوق تحت يمين شمال اليوم أمس غدا هنا هناك متى كيف لماذا ماذا من هو".split())
# Normalised Arabic stop words (alef unified, ta marbuta to ha) added at runtime.

POS_EN = set("good great excellent outstanding successful success improve improved improvement growth strong positive happy satisfied satisfaction best leading innovative effective efficient profit increase increased gain gains opportunity opportunities quality trusted reliable fast easy beautiful love loved wonderful amazing remarkable progress achievement achievements win winning benefit benefits advantage".split())
NEG_EN = set("bad poor weak negative decline declined decrease decreased loss losses problem problems risk risks fail failed failure difficult delay delayed complaint complaints dissatisfied worst slow expensive error errors issue issues challenge challenges threat threats damage broken unhappy angry refund cancel cancelled shortage crisis".split())
POS_AR = set("نموا ممتازا رائعا ناجحا ارتفع ارتفعت تحسنت تحسنوا ممتاز رائع ناجح نجاح تحسن تحسين نمو قوي إيجابي سعيد رضا أفضل مبتكر فعال كفاءة ربح زيادة مكاسب فرصة فرص جودة موثوق سريع سهل جميل تقدم إنجاز إنجازات فوز فائدة فوائد ميزة جيد جيدة ممتازة ناجحة قوية".split())
NEG_AR = set("سيئ ضعيف سلبي انخفاض تراجع خسارة خسائر مشكلة مشاكل مخاطرة مخاطر فشل فاشل صعب تأخير شكوى شكاوى أسوأ بطيء غالي خطأ أخطاء قضية تحديات تهديد ضرر مكسور غاضب إلغاء نقص أزمة".split())

AR_DIACRITICS = re.compile(r"[\u064b-\u0652\u0640]")
TOKEN_RE = re.compile(r"[A-Za-z][A-Za-z'-]*|[\u0600-\u06ff]+|\d+(?:[.,]\d+)?")
SENT_RE = re.compile(r"[^.!?؟\n]+(?:[.!?؟]+|$)")


def normalize_arabic(word):
    word = AR_DIACRITICS.sub("", word)
    word = re.sub(r"[إأآا]", "ا", word)
    word = word.replace("ى", "ي").replace("ة", "ه").replace("ؤ", "و").replace("ئ", "ي")
    return word


STOP_AR_NORM = {normalize_arabic(w) for w in STOP_AR}
POS_AR_NORM = {normalize_arabic(w) for w in POS_AR}
NEG_AR_NORM = {normalize_arabic(w) for w in NEG_AR}


def stem_en(word):
    for suf in ("ingly", "edly", "ing", "edly", "ed", "ies", "es", "s"):
        if len(word) > 5 and word.endswith(suf):
            return word[:-len(suf)] + ("y" if suf == "ies" else "")
    return word


def normalize_token(token):
    token = token.strip("'-").lower()
    if re.search(r"[\u0600-\u06ff]", token):
        t = normalize_arabic(token)
        # Light Arabic prefix stripping for retrieval matching only.
        for pref in ("وال", "بال", "كال", "فال", "ال", "و", "ب", "ل"):
            if len(t) > len(pref) + 3 and t.startswith(pref):
                t = t[len(pref):]
                break
        return t
    return stem_en(token)


def tokens(text, content_only=True):
    out = []
    for raw in TOKEN_RE.findall(text or ""):
        if raw[0].isdigit():
            continue
        norm = normalize_token(raw)
        if len(norm) < 3:
            continue
        if content_only and (norm in STOP_EN or norm in STOP_AR_NORM):
            continue
        out.append(norm)
    return out


def raw_words(text):
    return [w for w in TOKEN_RE.findall(text or "") if not w[0].isdigit()]


def sentences(text):
    parts = []
    for chunk in re.split(r"\n{2,}", text or ""):
        chunk = re.sub(r"\s+", " ", chunk).strip(" #*-")
        if not chunk:
            continue
        for m in SENT_RE.findall(chunk):
            s = m.strip()
            if len(s.split()) >= 3:
                parts.append(s)
    if not parts and (text or "").strip():
        parts = [re.sub(r"\s+", " ", text).strip()]
    return parts


def detect_language(text):
    ar = len(re.findall(r"[\u0600-\u06ff]", text or ""))
    en = len(re.findall(r"[A-Za-z]", text or ""))
    total = ar + en
    if total == 0:
        return {"language": "unknown", "arabic_ratio": 0.0, "english_ratio": 0.0}
    ar_r = round(ar / total, 3)
    lang = "mixed" if 0.25 < ar_r < 0.75 else ("arabic" if ar_r >= 0.75 else "english")
    return {"language": lang, "arabic_ratio": ar_r,
            "english_ratio": round(en / total, 3)}


def tfidf_vectors(docs_tokens):
    n = max(1, len(docs_tokens))
    df = Counter()
    for doc in docs_tokens:
        df.update(set(doc))
    vectors = []
    for doc in docs_tokens:
        tf = Counter(doc)
        vec = {}
        for term, count in tf.items():
            idf = math.log((1 + n) / (1 + df[term])) + 1.0
            vec[term] = (1 + math.log(count)) * idf
        norm = math.sqrt(sum(v * v for v in vec.values())) or 1.0
        vectors.append({k: v / norm for k, v in vec.items()})
    return vectors


def cosine(vec_a, vec_b):
    if not vec_a or not vec_b:
        return 0.0
    small, big = (vec_a, vec_b) if len(vec_a) < len(vec_b) else (vec_b, vec_a)
    return round(sum(v * big.get(k, 0.0) for k, v in small.items()), 4)


def summarize(text, max_sentences=5):
    sents = sentences(text)
    if not sents:
        return {"sentences": [], "summary": "", "method": "extractive TF-IDF",
                "compression_ratio": 0.0}
    if len(sents) <= max_sentences:
        chosen = list(range(len(sents)))
        scores = [1.0] * len(sents)
    else:
        sent_tokens = [tokens(s) for s in sents]
        doc_vec = tfidf_vectors([tokens(text)])[0]
        sent_vecs = tfidf_vectors(sent_tokens)
        scores = []
        for i, vec in enumerate(sent_vecs):
            centrality = cosine(vec, doc_vec)
            position = 1.0 / (1.0 + i * 0.12)
            length = len(sent_tokens[i])
            length_factor = 1.0 if 6 <= length <= 32 else 0.65
            has_number = 1.08 if re.search(r"\d", sents[i]) else 1.0
            scores.append(round((centrality * 2.2 + position * 0.35)
                                * length_factor * has_number, 4))
        ranked = sorted(range(len(sents)), key=lambda i: scores[i], reverse=True)
        # Mild diversity: skip a sentence almost identical to a chosen one.
        chosen = []
        for idx in ranked:
            if any(cosine(sent_vecs[idx], sent_vecs[c]) > 0.88 for c in chosen):
                continue
            chosen.append(idx)
            if len(chosen) >= max_sentences:
                break
        chosen.sort()
    picked = [{"index": i, "text": sents[i], "score": scores[i]} for i in chosen]
    summary = " ".join(sents[i] for i in chosen)
    return {"sentences": picked, "summary": summary,
            "method": "extractive TF-IDF sentence scoring, original sentences only",
            "compression_ratio": round(len(summary) / max(1, len(text)), 3)}


def keywords(text, limit=18):
    toks = tokens(text)
    if not toks:
        return []
    # Display the most common original surface form, not the stem.
    surface = {}
    for raw in raw_words(text):
        norm = normalize_token(raw)
        surface.setdefault(norm, Counter())[raw.lower()] += 1
    display = {norm: counter.most_common(1)[0][0]
               for norm, counter in surface.items()}
    counts = Counter(toks)
    total = len(toks)
    bigrams = Counter(zip(toks, toks[1:]))
    items = []
    for term, count in counts.most_common(limit * 2):
        items.append({"term": display.get(term, term), "count": count,
                      "score": round((count / total) * (1 + math.log1p(count)), 4),
                      "type": "word"})
    for (a, b), count in bigrams.most_common(8):
        if count >= 2:
            items.append({"term": display.get(a, a) + " " + display.get(b, b),
                          "count": count,
                          "score": round(count / total * 2.2, 4), "type": "phrase"})
    items.sort(key=lambda x: x["score"], reverse=True)
    return items[:limit]


def sentiment(text):
    toks = [normalize_token(w) for w in raw_words(text)]
    pos = sum(1 for t in toks if t in POS_EN or t in POS_AR_NORM)
    neg = sum(1 for t in toks if t in NEG_EN or t in NEG_AR_NORM)
    # Negation flip for a small honest window, English and Arabic.
    for i, t in enumerate(toks[:-1]):
        if t in ("not", "no", "never", "لا", "لم", "لن", "غير"):
            nxt = toks[i + 1]
            if nxt in POS_EN or nxt in POS_AR_NORM:
                pos -= 1; neg += 1
            elif nxt in NEG_EN or nxt in NEG_AR_NORM:
                neg -= 1; pos += 1
    total = pos + neg
    score = round((pos - neg) / total, 3) if total else 0.0
    label = "positive" if score > 0.15 else ("negative" if score < -0.15 else "neutral")
    sents = sentences(text)
    questions = (text or "").count("?") + (text or "").count("؟")
    exclaims = (text or "").count("!")
    avg_len = sum(len(s.split()) for s in sents) / max(1, len(sents))
    if exclaims >= 3:
        tone = "energetic"
    elif questions >= 3:
        tone = "inquisitive"
    elif avg_len >= 20:
        tone = "formal"
    elif avg_len <= 9 and sents:
        tone = "concise"
    else:
        tone = "balanced"
    return {"label": label, "score": score, "positive_hits": max(0, pos),
            "negative_hits": max(0, neg), "tone": tone,
            "method": "curated Arabic and English lexicons with simple negation handling"}


def count_syllables(word):
    word = word.lower()
    if re.search(r"[\u0600-\u06ff]", word):
        return max(1, len(re.findall(r"[اوي]", word)))
    groups = re.findall(r"[aeiouy]+", word)
    n = len(groups)
    if word.endswith("e") and n > 1:
        n -= 1
    return max(1, n)


def readability(text):
    words = raw_words(text)
    sents = sentences(text)
    if not words or not sents:
        return {"score": 0, "label": "unknown", "avg_sentence_words": 0,
                "avg_word_chars": 0, "estimated_reading_minutes": 0}
    avg_sent = len(words) / len(sents)
    syll = sum(count_syllables(w) for w in words) / len(words)
    lang = detect_language(text)["language"]
    if lang == "arabic":
        score = max(0.0, min(100.0, 115 - avg_sent * 1.7 - syll * 9))
    else:
        score = 206.835 - 1.015 * avg_sent - 84.6 * syll
        score = max(0.0, min(100.0, score))
    label = ("very easy" if score >= 80 else "easy" if score >= 65 else
             "moderate" if score >= 50 else "difficult" if score >= 35 else "very difficult")
    return {"score": round(score, 1), "label": label,
            "avg_sentence_words": round(avg_sent, 1),
            "avg_word_chars": round(sum(len(w) for w in words) / len(words), 1),
            "estimated_reading_minutes": round(len(words) / 180, 1),
            "method": "Flesch style estimate adapted for Arabic sentence length"}


MONTHS = ("January|February|March|April|May|June|July|August|September|October|"
          "November|December|Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Oct|Nov|Dec|"
          "يناير|فبراير|مارس|أبريل|مايو|يونيو|يوليو|أغسطس|سبتمبر|أكتوبر|نوفمبر|ديسمبر")


def entities(text):
    text = text or ""
    def uniq(items, limit=30):
        seen, out = set(), []
        for item in items:
            key = item.strip().lower()
            if key and key not in seen:
                seen.add(key); out.append(item.strip())
            if len(out) >= limit:
                break
        return out
    dates = uniq(re.findall(r"\b\d{4}[-/]\d{1,2}[-/]\d{1,2}\b|\b\d{1,2}[-/]\d{1,2}[-/]\d{2,4}\b|"
                            r"\b\d{1,2}\s+(?:" + MONTHS + r")\s+\d{4}\b|"
                            r"\b(?:" + MONTHS + r")\s+\d{1,2},?\s+\d{4}\b", text))
    money = uniq(re.findall(r"(?:SAR|USD|EUR|GBP|ر\.س|ريال|\$|€|£)\s?[\d,]+(?:\.\d+)?|"
                            r"[\d,]+(?:\.\d+)?\s?(?:SAR|USD|EUR|GBP|ريال|ريالات|دولار|دولارات)", text))
    percents = uniq(re.findall(r"\d+(?:\.\d+)?\s?%", text))
    emails = uniq(re.findall(r"[\w.+-]+@[\w-]+\.[\w.-]+", text))
    urls = uniq(re.findall(r"https?://[^\s)]+|www\.[^\s)]+", text))
    phones = uniq(re.findall(r"(?:\+\d{1,3}[\s-]?)?(?:\d[\s-]?){8,14}\d", text))
    phones = [p for p in phones if 9 <= len(re.sub(r"\D", "", p)) <= 15][:15]
    names = uniq(re.findall(r"\b(?:[A-Z][a-z]{2,}\s+){1,3}[A-Z][a-z]{2,}\b", text))
    orgs = uniq(re.findall(r"\b(?:[A-Z][A-Za-z&]+\s+){0,3}(?:Company|Corporation|University|Hospital|"
                           r"Bank|Ministry|Institute|Platform|Group|Systems|Technologies)\b", text))
    numbers = uniq(re.findall(r"\b\d{1,3}(?:,\d{3})+(?:\.\d+)?\b|\b\d+(?:\.\d+)?\b", text), 25)
    return {"dates": dates, "money": money, "percentages": percents, "emails": emails,
            "urls": urls, "phones": phones, "people_and_names": names,
            "organisations": orgs, "numbers": numbers}


def csv_profile(text):
    try:
        rows = list(csv.reader(io.StringIO(text or "")))
    except Exception:
        return None
    rows = [r for r in rows if any(c.strip() for c in r)]
    if len(rows) < 2 or max(len(r) for r in rows) < 2:
        return None
    header = rows[0]
    columns = []
    for idx, name in enumerate(header):
        values = [r[idx].strip() for r in rows[1:] if idx < len(r) and r[idx].strip()]
        numeric = []
        for v in values:
            try:
                numeric.append(float(v.replace(",", "").replace("%", "")))
            except ValueError:
                pass
        col = {"name": name.strip() or ("Column " + str(idx + 1)),
               "filled": len(values), "unique": len(set(values))}
        if numeric and len(numeric) >= max(1, len(values) * 0.6):
            col.update({"type": "numeric", "min": min(numeric), "max": max(numeric),
                        "average": round(sum(numeric) / len(numeric), 3),
                        "sum": round(sum(numeric), 3)})
        else:
            col["type"] = "text"
            col["top_values"] = [{"value": v, "count": c}
                                 for v, c in Counter(values).most_common(5)]
        columns.append(col)
    return {"rows": len(rows) - 1, "columns_count": len(header), "columns": columns}


def analyze(text, title="", max_sentences=5):
    text = text or ""
    words = raw_words(text)
    sents = sentences(text)
    paras = [p for p in re.split(r"\n\s*\n", text) if p.strip()]
    return {
        "title": title,
        "language": detect_language(text),
        "stats": {"characters": len(text), "words": len(words),
                  "sentences": len(sents), "paragraphs": len(paras),
                  "unique_terms": len(set(tokens(text))),
                  "lexical_diversity": round(len(set(tokens(text))) / max(1, len(tokens(text))), 3)},
        "summary": summarize(text, max_sentences),
        "keywords": keywords(text),
        "sentiment": sentiment(text),
        "readability": readability(text),
        "entities": entities(text),
        "csv_profile": csv_profile(text),
        "method_note": ("Local rule based and TF-IDF analysis by Abdalmahmoud Adil "
                        "Alnoor Suliman. No external language model was called."),
    }


def answer_question(text, question, top=3):
    """Retrieval QA: rank original sentences, cite them, refuse weak matches."""
    sents = sentences(text)
    q_tokens = tokens(question)
    if not sents or not q_tokens:
        return {"answer": "", "confidence": 0.0, "citations": [],
                "note": "No answer found in the document. Nothing was invented."}
    sent_tokens = [tokens(s) for s in sents]
    vectors = tfidf_vectors(sent_tokens + [q_tokens])
    q_vec = vectors[-1]
    scored = []
    for i, vec in enumerate(vectors[:-1]):
        overlap = len(set(q_tokens) & set(sent_tokens[i])) / max(1, len(set(q_tokens)))
        score = cosine(vec, q_vec) * 0.75 + overlap * 0.45
        scored.append((score, i))
    scored.sort(reverse=True)
    best = scored[0][0] if scored else 0
    if best < 0.12:
        return {"answer": "", "confidence": round(min(1.0, best), 3), "citations": [],
                "note": "No confident answer found in the document. Nothing was invented."}
    picked = [(s, i) for s, i in scored[:top] if s >= max(0.12, best * 0.55)]
    picked.sort(key=lambda x: x[1])
    return {
        "answer": " ".join(sents[i] for _, i in picked),
        "confidence": round(min(1.0, best), 3),
        "citations": [{"sentence_index": i, "text": sents[i], "score": round(s, 3)}
                      for s, i in picked],
        "note": "Answer sentences are quoted from the document by retrieval scoring.",
    }


def compare(text_a, text_b):
    toks_a, toks_b = tokens(text_a), tokens(text_b)
    vec_a, vec_b = tfidf_vectors([toks_a, toks_b])
    set_a, set_b = set(toks_a), set(toks_b)
    union = set_a | set_b
    kw_a = {k["term"] for k in keywords(text_a, 15)}
    kw_b = {k["term"] for k in keywords(text_b, 15)}
    sim = cosine(vec_a, vec_b)
    return {
        "similarity": sim,
        "similarity_percent": round(sim * 100, 1),
        "verdict": ("very similar" if sim >= 0.75 else "similar" if sim >= 0.5 else
                    "some overlap" if sim >= 0.25 else "mostly different"),
        "jaccard": round(len(set_a & set_b) / max(1, len(union)), 3),
        "shared_terms": sorted(set_a & set_b)[:40],
        "only_in_first": sorted(set_a - set_b)[:40],
        "only_in_second": sorted(set_b - set_a)[:40],
        "shared_keywords": sorted(kw_a & kw_b),
        "words_first": len(raw_words(text_a)), "words_second": len(raw_words(text_b)),
        "sentiment_first": sentiment(text_a), "sentiment_second": sentiment(text_b),
        "language_first": detect_language(text_a), "language_second": detect_language(text_b),
        "method": "TF-IDF cosine similarity plus vocabulary overlap",
    }
