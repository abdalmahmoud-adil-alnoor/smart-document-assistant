"""Honest glossary helper by Abdalmahmoud Adil Alnoor Suliman.

This is a curated dictionary lookup, not machine translation. Unknown
words are reported as unknown instead of being invented.
"""

TERMS = {
    "document": "مستند", "summary": "ملخص", "report": "تقرير", "data": "بيانات",
    "analysis": "تحليل", "revenue": "إيرادات", "sales": "مبيعات", "customer": "عميل",
    "customers": "عملاء", "market": "سوق", "growth": "نمو", "profit": "ربح",
    "cost": "تكلفة", "budget": "ميزانية", "project": "مشروع", "team": "فريق",
    "meeting": "اجتماع", "contract": "عقد", "agreement": "اتفاقية", "invoice": "فاتورة",
    "payment": "دفع", "price": "سعر", "quality": "جودة", "service": "خدمة",
    "product": "منتج", "inventory": "مخزون", "demand": "طلب", "forecast": "توقع",
    "risk": "مخاطرة", "strategy": "استراتيجية", "performance": "أداء", "target": "هدف",
    "result": "نتيجة", "results": "نتائج", "research": "بحث", "study": "دراسة",
    "health": "صحة", "patient": "مريض", "clinic": "عيادة", "hospital": "مستشفى",
    "education": "تعليم", "student": "طالب", "university": "جامعة", "training": "تدريب",
    "employee": "موظف", "manager": "مدير", "department": "قسم", "company": "شركة",
    "business": "أعمال", "finance": "مالية", "investment": "استثمار", "bank": "بنك",
    "loan": "قرض", "tax": "ضريبة", "salary": "راتب", "schedule": "جدول",
    "deadline": "موعد نهائي", "delivery": "تسليم", "order": "طلب شراء", "supplier": "مورد",
    "warehouse": "مستودع", "shipping": "شحن", "security": "أمان", "privacy": "خصوصية",
    "system": "نظام", "platform": "منصة", "software": "برمجيات", "database": "قاعدة بيانات",
    "dashboard": "لوحة متابعة", "chart": "رسم بياني", "keyword": "كلمة مفتاحية",
    "question": "سؤال", "answer": "إجابة", "language": "لغة", "translation": "ترجمة",
    "important": "مهم", "excellent": "ممتاز", "successful": "ناجح", "increase": "زيادة",
    "decrease": "انخفاض", "improvement": "تحسين", "problem": "مشكلة", "solution": "حل",
    "opportunity": "فرصة", "challenge": "تحدي", "future": "مستقبل", "plan": "خطة",
    "goal": "هدف", "review": "مراجعة", "approval": "اعتماد", "policy": "سياسة",
    "procedure": "إجراء", "requirement": "متطلب", "requirements": "متطلبات",
    "artificial intelligence": "ذكاء اصطناعي", "machine learning": "تعلم آلي",
    "data science": "علم البيانات", "business intelligence": "ذكاء الأعمال",
    "customer satisfaction": "رضا العملاء", "market share": "حصة سوقية",
    "action plan": "خطة عمل", "key performance indicator": "مؤشر أداء رئيسي",
    "supply chain": "سلسلة إمداد", "human resources": "موارد بشرية",
}
REVERSE = {v: k for k, v in TERMS.items()}


def lookup(text, direction="auto"):
    """Translate known glossary terms in text. Returns terms plus unknowns."""
    raw = (text or "").strip()
    if not raw:
        return {"input": raw, "direction": direction, "matches": [], "unknown": [],
                "note": "Glossary lookup only. This is not machine translation."}
    arabic = sum(1 for c in raw if "\u0600" <= c <= "\u06ff")
    latin = sum(1 for c in raw if c.isascii() and c.isalpha())
    if direction == "auto":
        direction = "ar-en" if arabic > latin else "en-ar"
    source = REVERSE if direction == "ar-en" else TERMS
    lowered = raw.lower()
    matches, covered = [], []
    for term in sorted(source, key=len, reverse=True):
        start = 0
        while True:
            idx = lowered.find(term, start)
            if idx < 0:
                break
            if not any(idx < e and idx + len(term) > s for s, e in covered):
                matches.append({"term": raw[idx:idx + len(term)],
                                "translation": source[term], "position": idx})
                covered.append((idx, idx + len(term)))
            start = idx + len(term)
    matches.sort(key=lambda m: m["position"])
    words = [w.strip(".,;:!?()[]{}\"'") for w in raw.split()]
    unknown = []
    for w in words:
        if w and w.lower() not in source and not any(
                s <= raw.lower().find(w.lower()) < e for s, e in covered):
            if w not in unknown:
                unknown.append(w)
    return {"input": raw, "direction": direction, "matches": matches,
            "unknown": unknown[:40], "coverage": round(
                len(matches) / max(1, len(words)), 3),
            "note": "Glossary lookup only. This is not machine translation."}
