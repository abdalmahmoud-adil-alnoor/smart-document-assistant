/* Smart Document Assistant Platform
   Developer: Abdalmahmoud Adil Alnoor Suliman / عبدالمحمود عادل النور سليمان */
"use strict";
const $ = (s) => document.querySelector(s);
const $$ = (s) => [...document.querySelectorAll(s)];
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) =>
  ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

const I18N = {
  en: {
    eyebrow: "Premium document intelligence", appTitle: "Smart Document Assistant",
    appTitleShort: "Smart Documents",
    heroSub: "Summaries, keywords, entities, answers and comparisons for Arabic and English documents. Transparent local TF-IDF analysis, with no fake external model claims.",
    statLang: "Languages, full RTL", statFormats: "File formats", statLocal: "Local and private",
    pillSummary: "Extractive summary", pillQa: "Ask your document",
    pillCompare: "Compare documents", pillExport: "Export reports",
    welcome: "Welcome back", createAccount: "Create your account",
    demoHint: "One click demo with five labelled sample documents",
    demoUser: "Demo user", demoAdmin: "Demo admin", name: "Name", email: "Email",
    password: "Password", signIn: "Sign in", register: "Register", signOut: "Sign out",
    needAccount: "Need an account? Register", haveAccount: "Already have an account? Sign in",
    privacy: "Your documents stay in your own local database on this machine.",
    navDashboard: "Dashboard", navLibrary: "Library", navStudio: "New document",
    navCompare: "Compare", navGlossary: "Glossary", navAdmin: "Admin",
    honestTitle: "Honest analysis",
    honestBody: "Rule based and TF-IDF methods running locally. Summaries quote original sentences. Answers cite their source.",
    chartKeywords: "Top keywords", chartMix: "Library mix", liveTag: "Live",
    recentDocs: "Recent documents", activity: "Activity history",
    searchPh: "Search title or content", allLanguages: "All languages", mixed: "Mixed",
    allFolders: "All folders", allTags: "All tags", newDocument: "New document",
    emptyTitle: "No documents match", emptyBody: "Try another search, or add a new document in the studio.",
    studioTitle: "Document studio", docTitle: "Title", docTitlePh: "Quarterly sales report",
    folder: "Folder", tags: "Tags, comma separated",
    dropTitle: "Drop a file or click to upload",
    dropBody: "txt, md, csv, docx and text based pdf. Scanned pdf files need OCR and are reported honestly.",
    pasteText: "Or paste text", pastePh: "Paste your Arabic or English document here",
    saveAnalyse: "Save and analyse", instantAnalyse: "Instant preview", loadSample: "Load a sample",
    instantTitle: "Instant intelligence",
    instantHint: "Paste text and choose instant preview, or save the document to unlock questions, comparison and export.",
    backLibrary: "Back to library", exportReport: "Export report", deleteDoc: "Delete",
    tabSummary: "Summary", tabInsights: "Insights", tabEntities: "Entities",
    tabAsk: "Ask", tabOriginal: "Original",
    askTitle: "Ask this document",
    askHint: "Retrieval scoring finds the best original sentences and cites them. Weak matches are refused instead of invented.",
    questionPh: "What is the revenue target?", ask: "Ask",
    editSave: "Edit and save",
    compareTitle: "Compare two documents",
    compareHint: "TF-IDF cosine similarity, vocabulary overlap, shared and unique terms, sentiment and language.",
    compare: "Compare",
    glossaryTitle: "Arabic English glossary helper",
    glossaryHint: "A curated business and data glossary lookup. This is honestly not machine translation, and unknown words are shown as unknown.",
    autoDetect: "Auto detect", lookup: "Look up terms",
    adminUsers: "Platform users", notifications: "Notifications",
    documents: "Documents", totalWords: "Total words", folders: "Folders",
    analyses: "Analyses", questions: "Questions asked", readability: "Avg readability",
    words: "Words", sentences: "Sentences", sentiment: "Sentiment", tone: "Tone",
    language: "Language", readingTime: "Reading minutes", keywords: "Keywords",
    summaryMethod: "Extractive TF-IDF summary. Every sentence below is quoted from the original document.",
    compression: "Compression", confidence: "Confidence", citations: "Source sentences",
    noAnswer: "No confident answer was found in this document. Nothing was invented.",
    sharedKeywords: "Shared keywords", sharedTerms: "Shared terms",
    onlyFirst: "Only in first", onlySecond: "Only in second",
    verdict: "Verdict", unknownWords: "Unknown words", coverage: "Glossary coverage",
    saved: "Document saved and analysed.", deleted: "Document deleted.",
    updated: "Document updated.", welcomeToast: "Welcome to Smart Document Assistant.",
    confirmDelete: "Delete this document permanently?",
    dashSub: "Your document intelligence at a glance",
    librarySub: "Folders, tags, search and language filters",
    studioSub: "Upload or paste, then analyse in seconds",
    compareSub: "Similarity with evidence, not guesswork",
    glossarySub: "Curated terms in both directions",
    adminSub: "Platform totals and registered users",
    detailSub: "Summary, insights, entities and cited answers",
    sampleLoaded: "A labelled sample was loaded into the editor.",
    fileReady: "File text extracted and ready to save.",
    positive: "positive", negative: "negative", neutral: "neutral",
    english: "English", arabic: "Arabic",
    dates: "Dates", money: "Money", percentages: "Percentages", emails: "Emails",
    phones: "Phones", urls: "Links", names: "People and names",
    organisations: "Organisations", numbers: "Numbers", none: "None found",
    csvProfile: "Table profile", rows: "Rows", columns: "Columns",
    users: "Users", role: "Role", joined: "Joined",
    suggested: ["What is the main target?", "What are the main risks?", "What improved and by how much?"],
  },
  ar: {
    eyebrow: "ذكاء مستندات احترافي", appTitle: "مساعد المستندات الذكي",
    appTitleShort: "المستندات الذكية",
    heroSub: "ملخصات وكلمات مفتاحية وكيانات وإجابات ومقارنات للمستندات العربية والإنجليزية. تحليل محلي شفاف بطريقة TF-IDF دون ادعاءات كاذبة عن نماذج خارجية.",
    statLang: "لغتان مع دعم كامل للاتجاه", statFormats: "صيغ ملفات", statLocal: "محلي وخاص",
    pillSummary: "ملخص استخلاصي", pillQa: "اسأل مستندك",
    pillCompare: "مقارنة المستندات", pillExport: "تصدير التقارير",
    welcome: "مرحباً بعودتك", createAccount: "أنشئ حسابك",
    demoHint: "تجربة بنقرة واحدة مع خمسة مستندات نموذجية موسومة بوضوح",
    demoUser: "مستخدم تجريبي", demoAdmin: "مدير تجريبي", name: "الاسم", email: "البريد الإلكتروني",
    password: "كلمة المرور", signIn: "تسجيل الدخول", register: "إنشاء حساب", signOut: "تسجيل الخروج",
    needAccount: "ليس لديك حساب؟ سجل الآن", haveAccount: "لديك حساب؟ سجل الدخول",
    privacy: "تبقى مستنداتك في قاعدة بياناتك المحلية على هذا الجهاز.",
    navDashboard: "لوحة المتابعة", navLibrary: "المكتبة", navStudio: "مستند جديد",
    navCompare: "المقارنة", navGlossary: "المسرد", navAdmin: "الإدارة",
    honestTitle: "تحليل صادق",
    honestBody: "طرق قائمة على القواعد و TF-IDF تعمل محلياً. الملخصات تقتبس جملاً أصلية، والإجابات توثق مصدرها.",
    chartKeywords: "أهم الكلمات المفتاحية", chartMix: "توزيع المكتبة", liveTag: "مباشر",
    recentDocs: "أحدث المستندات", activity: "سجل النشاط",
    searchPh: "ابحث في العنوان أو المحتوى", allLanguages: "كل اللغات", mixed: "مختلط",
    allFolders: "كل المجلدات", allTags: "كل الوسوم", newDocument: "مستند جديد",
    emptyTitle: "لا توجد مستندات مطابقة", emptyBody: "جرّب بحثاً آخر أو أضف مستنداً جديداً من الاستوديو.",
    studioTitle: "استوديو المستندات", docTitle: "العنوان", docTitlePh: "تقرير المبيعات الربع سنوي",
    folder: "المجلد", tags: "الوسوم مفصولة بفواصل",
    dropTitle: "اسحب ملفاً أو انقر للرفع",
    dropBody: "يدعم txt و md و csv و docx و pdf النصي. ملفات pdf الممسوحة ضوئياً تحتاج OCR ويتم الإبلاغ عنها بصدق.",
    pasteText: "أو الصق النص", pastePh: "الصق مستندك العربي أو الإنجليزي هنا",
    saveAnalyse: "حفظ وتحليل", instantAnalyse: "معاينة فورية", loadSample: "تحميل نموذج",
    instantTitle: "ذكاء فوري",
    instantHint: "الصق النص واختر المعاينة الفورية، أو احفظ المستند لفتح الأسئلة والمقارنة والتصدير.",
    backLibrary: "عودة إلى المكتبة", exportReport: "تصدير التقرير", deleteDoc: "حذف",
    tabSummary: "الملخص", tabInsights: "الرؤى", tabEntities: "الكيانات",
    tabAsk: "اسأل", tabOriginal: "النص الأصلي",
    askTitle: "اسأل هذا المستند",
    askHint: "يجد تقييم الاسترجاع أفضل الجمل الأصلية ويوثقها. المطابقات الضعيفة تُرفض بدلاً من اختراع إجابة.",
    questionPh: "ما هو هدف الإيرادات؟", ask: "اسأل",
    editSave: "تحرير وحفظ",
    compareTitle: "مقارنة مستندين",
    compareHint: "تشابه جيب التمام TF-IDF وتداخل المفردات والمصطلحات المشتركة والفريدة والمشاعر واللغة.",
    compare: "قارن",
    glossaryTitle: "مساعد المسرد العربي الإنجليزي",
    glossaryHint: "بحث في مسرد أعمال وبيانات منسق بعناية. هذه ليست ترجمة آلية بصدق، والكلمات غير المعروفة تظهر كغير معروفة.",
    autoDetect: "كشف تلقائي", lookup: "ابحث عن المصطلحات",
    adminUsers: "مستخدمو المنصة", notifications: "الإشعارات",
    documents: "المستندات", totalWords: "إجمالي الكلمات", folders: "المجلدات",
    analyses: "التحليلات", questions: "الأسئلة المطروحة", readability: "متوسط سهولة القراءة",
    words: "الكلمات", sentences: "الجمل", sentiment: "المشاعر", tone: "النبرة",
    language: "اللغة", readingTime: "دقائق القراءة", keywords: "الكلمات المفتاحية",
    summaryMethod: "ملخص استخلاصي TF-IDF. كل جملة أدناه مقتبسة من المستند الأصلي.",
    compression: "نسبة الضغط", confidence: "الثقة", citations: "جمل المصدر",
    noAnswer: "لم يتم العثور على إجابة واثقة في هذا المستند. لم يتم اختراع أي شيء.",
    sharedKeywords: "كلمات مفتاحية مشتركة", sharedTerms: "مصطلحات مشتركة",
    onlyFirst: "في الأول فقط", onlySecond: "في الثاني فقط",
    verdict: "الحكم", unknownWords: "كلمات غير معروفة", coverage: "تغطية المسرد",
    saved: "تم حفظ المستند وتحليله.", deleted: "تم حذف المستند.",
    updated: "تم تحديث المستند.", welcomeToast: "مرحباً بك في مساعد المستندات الذكي.",
    confirmDelete: "حذف هذا المستند نهائياً؟",
    dashSub: "ذكاء مستنداتك في لمحة واحدة",
    librarySub: "مجلدات ووسوم وبحث وفلاتر لغة",
    studioSub: "ارفع أو الصق ثم حلل في ثوانٍ",
    compareSub: "تشابه مدعوم بالأدلة لا بالتخمين",
    glossarySub: "مصطلحات منسقة في الاتجاهين",
    adminSub: "إجماليات المنصة والمستخدمون المسجلون",
    detailSub: "ملخص ورؤى وكيانات وإجابات موثقة",
    sampleLoaded: "تم تحميل نموذج موسوم في المحرر.",
    fileReady: "تم استخراج نص الملف وهو جاهز للحفظ.",
    positive: "إيجابي", negative: "سلبي", neutral: "محايد",
    english: "الإنجليزية", arabic: "العربية",
    dates: "التواريخ", money: "المبالغ", percentages: "النسب المئوية", emails: "البريد",
    phones: "الهواتف", urls: "الروابط", names: "الأشخاص والأسماء",
    organisations: "المنظمات", numbers: "الأرقام", none: "لا يوجد",
    csvProfile: "ملف الجدول", rows: "الصفوف", columns: "الأعمدة",
    users: "المستخدمون", role: "الدور", joined: "انضم في",
    suggested: ["ما هو الهدف الرئيسي؟", "ما هي أهم المخاطر؟", "ما الذي تحسن وبكم؟"],
  },
};

const state = {
  lang: localStorage.getItem("sda-lang") || "en",
  token: localStorage.getItem("sda-token") || "",
  user: null, documents: [], folders: [], tags: [],
  currentDoc: null, analysis: null, view: "dashboard", authMode: "login",
};
const t = (key) => (I18N[state.lang] && I18N[state.lang][key]) || I18N.en[key] || key;

function toast(message, isError) {
  const el = $("#toast");
  el.textContent = message;
  el.className = "toast" + (isError ? " error" : "");
  clearTimeout(toast.timer);
  toast.timer = setTimeout(() => el.classList.add("hidden"), 3600);
}

async function api(path, options = {}) {
  const res = await fetch(path, {
    method: options.method || "GET",
    headers: { "Content-Type": "application/json",
               ...(state.token ? { Authorization: "Bearer " + state.token } : {}) },
    body: options.body ? JSON.stringify(options.body) : undefined,
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.error || ("Request failed: " + res.status));
  return data;
}

function applyLanguage() {
  document.documentElement.lang = state.lang;
  document.documentElement.dir = state.lang === "ar" ? "rtl" : "ltr";
  $$("[data-i18n]").forEach((el) => { el.textContent = t(el.dataset.i18n); });
  $$("[data-i18n-ph]").forEach((el) => { el.placeholder = t(el.dataset.i18nPh); });
  const label = state.lang === "ar" ? "English" : "العربية";
  $("#langToggle").textContent = label;
  $("#langToggleAuth").textContent = label;
  localStorage.setItem("sda-lang", state.lang);
  setViewTitle(state.view);
  renderSuggested();
}
function toggleLanguage() {
  state.lang = state.lang === "ar" ? "en" : "ar";
  applyLanguage();
  if (state.user) { refreshLibrary(); if (state.analysis) renderDetail(); }
}

const VIEW_META = {
  dashboard: ["navDashboard", "dashSub"], library: ["navLibrary", "librarySub"],
  studio: ["navStudio", "studioSub"], compare: ["navCompare", "compareSub"],
  glossary: ["navGlossary", "glossarySub"], admin: ["navAdmin", "adminSub"],
  detail: ["tabSummary", "detailSub"],
};
function setViewTitle(view) {
  const meta = VIEW_META[view] || VIEW_META.dashboard;
  $("#viewTitle").textContent = view === "detail" && state.currentDoc
    ? state.currentDoc.title : t(meta[0]);
  $("#viewSubtitle").textContent = t(meta[1]);
}
function showView(view) {
  state.view = view;
  $$(".view").forEach((el) => el.classList.add("hidden"));
  $("#view-" + view).classList.remove("hidden");
  $$("#mainNav button").forEach((b) => b.classList.toggle("active", b.dataset.view === view));
  setViewTitle(view);
  window.scrollTo({ top: 0, behavior: "smooth" });
  if (view === "dashboard") loadDashboard();
  if (view === "library") refreshLibrary();
  if (view === "compare") fillCompareSelects();
  if (view === "admin") loadAdmin();
}

/* ---------- auth ---------- */
async function afterLogin(data) {
  state.token = data.token; state.user = data.user;
  localStorage.setItem("sda-token", state.token);
  $("#authView").classList.add("hidden");
  $("#appView").classList.remove("hidden");
  $("#userName").textContent = state.user.name;
  $("#userRole").textContent = state.user.role;
  $("#userAvatar").textContent = state.user.name.trim()[0].toUpperCase();
  $("#adminNav").classList.toggle("hidden", state.user.role !== "admin");
  toast(t("welcomeToast"));
  await refreshMeta();
  showView("dashboard");
  loadNotifications();
}
async function demoLogin(email, password) {
  try { afterLogin(await api("/api/auth/login", { method: "POST", body: { email, password } })); }
  catch (e) { toast(e.message, true); }
}
$("#demoUserBtn").onclick = () => demoLogin("user@demo.local", "User123!");
$("#demoAdminBtn").onclick = () => demoLogin("admin@demo.local", "Admin123!");
$("#authModeToggle").onclick = () => {
  state.authMode = state.authMode === "login" ? "register" : "login";
  const reg = state.authMode === "register";
  $("#nameField").classList.toggle("hidden", !reg);
  $("#authHeading").textContent = reg ? t("createAccount") : t("welcome");
  $("#authSubmit").textContent = reg ? t("register") : t("signIn");
  $("#authModeToggle").textContent = reg ? t("haveAccount") : t("needAccount");
};
$("#authForm").onsubmit = async (ev) => {
  ev.preventDefault();
  const body = { name: $("#authName").value, email: $("#authEmail").value,
                 password: $("#authPassword").value };
  try {
    const path = state.authMode === "register" ? "/api/auth/register" : "/api/auth/login";
    afterLogin(await api(path, { method: "POST", body }));
  } catch (e) { toast(e.message, true); }
};
$("#logoutBtn").onclick = async () => {
  try { await api("/api/auth/logout", { method: "POST", body: {} }); } catch (e) { /* local sign out still applies */ }
  state.token = ""; state.user = null;
  localStorage.removeItem("sda-token");
  $("#appView").classList.add("hidden");
  $("#authView").classList.remove("hidden");
};
$("#langToggle").onclick = toggleLanguage;
$("#langToggleAuth").onclick = toggleLanguage;
$("#themeBtn").onclick = () => {
  document.body.classList.toggle("light");
  $("#themeBtn").textContent = document.body.classList.contains("light") ? "☾" : "☀";
  if (state.view === "dashboard") loadDashboard();
};
$$("#mainNav button").forEach((b) => { b.onclick = () => showView(b.dataset.view); });
$("#newDocBtn").onclick = () => showView("studio");

/* ---------- dashboard and charts ---------- */
function kpiCard(icon, value, label) {
  return `<div class="kpi glass"><div class="kpi-icon">${icon}</div><b>${esc(value)}</b><span>${esc(label)}</span></div>`;
}
function drawBars(canvas, items) {
  const dpr = window.devicePixelRatio || 1;
  const w = canvas.clientWidth || 520, h = 220;
  canvas.width = w * dpr; canvas.height = h * dpr;
  const ctx = canvas.getContext("2d"); ctx.scale(dpr, dpr);
  ctx.clearRect(0, 0, w, h);
  const dark = !document.body.classList.contains("light");
  ctx.fillStyle = dark ? "#9fb0d0" : "#5b6b8c"; ctx.font = "12px system-ui";
  if (!items.length) { ctx.fillText(t("none"), 14, 30); return; }
  const max = Math.max(...items.map((i) => i.count), 1);
  const slot = (w - 20) / items.length;
  const colors = ["#2dd4bf", "#38bdf8", "#8b7cf6", "#fbbf24", "#fb7185", "#34d399"];
  items.slice(0, 8).forEach((item, i) => {
    const bh = Math.max(8, (item.count / max) * 140);
    const x = 12 + i * slot, y = h - 48 - bh;
    const grad = ctx.createLinearGradient(0, y, 0, h - 48);
    grad.addColorStop(0, colors[i % colors.length]); grad.addColorStop(1, "#6366f1");
    ctx.fillStyle = grad;
    ctx.beginPath(); ctx.roundRect(x, y, Math.max(18, slot - 16), bh, 8); ctx.fill();
    ctx.fillStyle = dark ? "#edf2ff" : "#14213d"; ctx.textAlign = "center";
    ctx.fillText(String(item.count), x + (slot - 16) / 2, y - 7);
    ctx.fillStyle = dark ? "#9fb0d0" : "#5b6b8c";
    const label = item.term.length > 11 ? item.term.slice(0, 10) + "…" : item.term;
    ctx.fillText(label, x + (slot - 16) / 2, h - 28);
  });
}
function drawDonut(canvas, entries) {
  const dpr = window.devicePixelRatio || 1;
  const w = canvas.clientWidth || 520, h = 220;
  canvas.width = w * dpr; canvas.height = h * dpr;
  const ctx = canvas.getContext("2d"); ctx.scale(dpr, dpr);
  ctx.clearRect(0, 0, w, h);
  const total = entries.reduce((s, e) => s + e.value, 0) || 1;
  const colors = ["#2dd4bf", "#8b7cf6", "#fbbf24", "#fb7185", "#38bdf8"];
  let angle = -Math.PI / 2;
  entries.forEach((entry, i) => {
    const sweep = (entry.value / total) * Math.PI * 2;
    ctx.beginPath(); ctx.strokeStyle = colors[i % colors.length]; ctx.lineWidth = 34;
    ctx.arc(w / 2, h / 2, 72, angle, angle + sweep); ctx.stroke();
    angle += sweep;
  });
  ctx.fillStyle = document.body.classList.contains("light") ? "#14213d" : "#edf2ff";
  ctx.font = "800 30px system-ui"; ctx.textAlign = "center";
  ctx.fillText(String(total), w / 2, h / 2 + 4);
  ctx.font = "12px system-ui"; ctx.fillStyle = "#9fb0d0";
  ctx.fillText(t("documents"), w / 2, h / 2 + 25);
  $("#mixLegend").innerHTML = entries.map((e, i) =>
    `<span><i style="background:${colors[i % colors.length]}"></i>${esc(e.label)} · ${e.value}</span>`).join("");
}
async function loadDashboard() {
  try {
    const a = await api("/api/analytics");
    $("#kpiGrid").innerHTML =
      kpiCard("▦", a.documents, t("documents")) + kpiCard("✎", a.total_words.toLocaleString(), t("totalWords")) +
      kpiCard("🗂", a.folders, t("folders")) + kpiCard("✦", a.analyses, t("analyses")) +
      kpiCard("?", a.questions, t("questions")) + kpiCard("◈", a.average_readability, t("readability"));
    drawBars($("#keywordChart"), a.top_keywords);
    const mix = Object.entries(a.by_language).map(([label, value]) => ({ label: t(label) || label, value }));
    drawDonut($("#mixChart"), mix.length ? mix : [{ label: t("documents"), value: 0 }]);
    $("#recentDocs").innerHTML = a.recent_documents.map((d) =>
      `<div class="list-row" data-open="${d.id}"><div><b>${esc(d.title)}</b>
       <small>${esc(d.folder || "Inbox")} · ${d.word_count} ${t("words")} · ${esc(t(d.language) || d.language)}</small></div>
       <span class="tag">${esc(d.kind)}</span></div>`).join("") || `<p class="muted">${t("none")}</p>`;
    bindOpenRows();
    const hist = await api("/api/history");
    $("#historyList").innerHTML = hist.history.slice(0, 14).map((h) =>
      `<div><b>${esc(h.action)}</b> ${esc(h.detail)}<small>${esc(h.created_at.replace("T", " ").slice(0, 16))}</small></div>`
    ).join("") || `<p class="muted">${t("none")}</p>`;
  } catch (e) { toast(e.message, true); }
}
function bindOpenRows() {
  $$("[data-open]").forEach((el) => { el.onclick = () => openDocument(Number(el.dataset.open)); });
}

/* ---------- library ---------- */
async function refreshMeta() {
  const [folders, tags] = await Promise.all([api("/api/folders"), api("/api/tags")]);
  state.folders = folders.folders; state.tags = tags.tags;
  $("#folderFilter").innerHTML = `<option value="">${t("allFolders")}</option>` +
    state.folders.map((f) => `<option>${esc(f.name)}</option>`).join("");
  $("#tagFilter").innerHTML = `<option value="">${t("allTags")}</option>` +
    state.tags.map((x) => `<option>${esc(x.name)}</option>`).join("");
  $("#folderList").innerHTML = state.folders.map((f) => `<option value="${esc(f.name)}">`).join("");
}
async function refreshLibrary() {
  const q = new URLSearchParams({
    q: $("#searchInput").value, folder: $("#folderFilter").value,
    tag: $("#tagFilter").value, language: $("#languageFilter").value });
  try {
    const data = await api("/api/documents?" + q.toString());
    state.documents = data.documents;
    $("#libraryGrid").innerHTML = state.documents.map((d) => `
      <article class="doc-card glass" data-open="${d.id}">
        <div class="row between"><span class="tag kind-badge">${esc(d.kind)}</span>
        <span class="muted small">${esc((d.updated_at || "").slice(0, 10))}</span></div>
        <h3>${esc(d.title)}</h3><p>${esc(d.preview)}</p>
        <div class="doc-meta"><span>🗂 ${esc(d.folder || "Inbox")}</span>
        <span>${d.word_count} ${t("words")}</span><span>${esc(t(d.language) || d.language)}</span>
        ${d.tags.map((tag) => `<span>#${esc(tag)}</span>`).join("")}</div>
      </article>`).join("");
    $("#libraryEmpty").classList.toggle("hidden", state.documents.length > 0);
    bindOpenRows();
  } catch (e) { toast(e.message, true); }
}
let searchTimer;
$("#searchInput").oninput = () => { clearTimeout(searchTimer); searchTimer = setTimeout(refreshLibrary, 280); };
["folderFilter", "tagFilter", "languageFilter"].forEach((id) =>
  $("#" + id).onchange = refreshLibrary);

/* ---------- studio ---------- */
const SAMPLE_TEXT = {
  title: "Sample market update",
  content: "Sample document for demonstration only. Revenue grew by 16% to SAR 2,900,000 as customer satisfaction reached 91%. The new dashboard helped the sales team find growth opportunities in Riyadh and Jeddah. Delivery delays remain the main risk, so the warehouse team added weekend shipping and a weekly supplier review. The target for next quarter is SAR 3,300,000 with a profit margin of 21% by 31 December 2026.",
};
$("#sampleBtn").onclick = () => {
  $("#docTitle").value = SAMPLE_TEXT.title;
  $("#docContent").value = SAMPLE_TEXT.content;
  $("#docTags").value = "sample, market";
  updateWordCounter(); toast(t("sampleLoaded"));
};
function updateWordCounter() {
  const words = $("#docContent").value.trim().split(/\s+/).filter(Boolean).length;
  $("#wordCounter").textContent = words + " " + t("words");
}
$("#docContent").oninput = updateWordCounter;
const dropZone = $("#dropZone");
dropZone.onclick = () => $("#fileInput").click();
["dragover", "dragenter"].forEach((ev) => dropZone.addEventListener(ev, (e) => {
  e.preventDefault(); dropZone.classList.add("drag"); }));
["dragleave", "drop"].forEach((ev) => dropZone.addEventListener(ev, (e) => {
  e.preventDefault(); dropZone.classList.remove("drag"); }));
dropZone.addEventListener("drop", (e) => {
  const file = e.dataTransfer.files[0]; if (file) uploadFile(file);
});
$("#fileInput").onchange = (e) => { if (e.target.files[0]) uploadFile(e.target.files[0]); };
function uploadFile(file) {
  const reader = new FileReader();
  reader.onload = async () => {
    const base64 = String(reader.result).split(",")[1] || "";
    try {
      const doc = await api("/api/documents/upload", { method: "POST", body: {
        filename: file.name, data_base64: base64,
        title: $("#docTitle").value || undefined,
        folder: $("#docFolder").value || "Inbox",
        tags: $("#docTags").value.split(",").map((s) => s.trim()).filter(Boolean) } });
      toast(t("fileReady"));
      await refreshMeta();
      openDocument(doc.id);
    } catch (e) { toast(e.message, true); }
  };
  reader.readAsDataURL(file);
}
$("#saveDocBtn").onclick = async () => {
  try {
    const doc = await api("/api/documents", { method: "POST", body: {
      title: $("#docTitle").value, content: $("#docContent").value, kind: "txt",
      folder: $("#docFolder").value || "Inbox",
      tags: $("#docTags").value.split(",").map((s) => s.trim()).filter(Boolean) } });
    toast(t("saved"));
    await refreshMeta();
    openDocument(doc.id);
  } catch (e) { toast(e.message, true); }
};
function analysisHtml(a) {
  const kw = a.keywords.slice(0, 14).map((k) =>
    `<span class="chip">${esc(k.term)} <b>${k.count}</b></span>`).join("");
  return `
    <div class="insight-grid">
      <div class="insight"><span class="muted">${t("sentiment")}</span>
        <b class="big">${esc(t(a.sentiment.label))}</b><small>${a.sentiment.score} · ${esc(a.sentiment.tone)}</small></div>
      <div class="insight"><span class="muted">${t("readability")}</span>
        <b class="big">${a.readability.score}</b><small>${esc(a.readability.label)}</small></div>
      <div class="insight"><span class="muted">${t("words")}</span>
        <b class="big">${a.stats.words}</b><small>${a.stats.sentences} ${t("sentences")}</small></div>
      <div class="insight"><span class="muted">${t("language")}</span>
        <b class="big">${esc(t(a.language.language) || a.language.language)}</b>
        <small>${a.readability.estimated_reading_minutes} ${t("readingTime")}</small></div>
    </div>
    <h4>${t("tabSummary")}</h4><p class="summary-text">${esc(a.summary.summary)}</p>
    <h4>${t("keywords")}</h4><div class="chips">${kw}</div>`;
}
$("#instantBtn").onclick = async () => {
  try {
    const a = await api("/api/analyze", { method: "POST", body: {
      title: $("#docTitle").value || "Preview", text: $("#docContent").value } });
    $("#instantResult").innerHTML = analysisHtml(a);
  } catch (e) { toast(e.message, true); }
};

/* ---------- detail ---------- */
async function openDocument(id) {
  try {
    state.currentDoc = await api("/api/documents/" + id);
    state.analysis = await api("/api/documents/" + id + "/analyze",
      { method: "POST", body: { max_sentences: 5 } });
    renderDetail();
    showView("detail");
    loadNotifications();
  } catch (e) { toast(e.message, true); }
}
function renderDetail() {
  const d = state.currentDoc, a = state.analysis;
  if (!d || !a) return;
  $("#detailTitle").textContent = d.title;
  $("#detailMeta").textContent = [d.folder || "Inbox", d.kind.toUpperCase(),
    d.word_count + " " + t("words"), t(d.language) || d.language,
    (d.updated_at || "").slice(0, 10)].join(" · ");
  $("#detailTags").innerHTML = d.tags.map((tag) => `<span class="tag">#${esc(tag)}</span>`).join("");
  $("#detailKpis").innerHTML =
    kpiCard("✎", a.stats.words, t("words")) + kpiCard("☰", a.stats.sentences, t("sentences")) +
    kpiCard("♥", t(a.sentiment.label), t("sentiment") + " " + a.sentiment.score) +
    kpiCard("◈", a.readability.score, t("readability")) +
    kpiCard("文", t(a.language.language) || a.language.language, t("language")) +
    kpiCard("◷", a.readability.estimated_reading_minutes, t("readingTime"));
  $("#tab-summary").innerHTML = `
    <p class="muted">${t("summaryMethod")} ${t("compression")}: ${Math.round(a.summary.compression_ratio * 100)}%</p>
    <p class="summary-text">${esc(a.summary.summary)}</p>
    <div class="sentence-list">${a.summary.sentences.map((s) =>
      `<div><small>#${s.index + 1} · ${s.score}</small><br>${esc(s.text)}</div>`).join("")}</div>`;
  const posPct = Math.round(((a.sentiment.score + 1) / 2) * 100);
  $("#tab-insights").innerHTML = `
    <div class="insight-grid">
      <div class="insight"><span class="muted">${t("sentiment")}</span>
        <b class="big">${esc(t(a.sentiment.label))}</b>
        <div class="meter"><i style="width:${posPct}%"></i></div>
        <small>+${a.sentiment.positive_hits} / -${a.sentiment.negative_hits} · ${t("tone")}: ${esc(a.sentiment.tone)}</small></div>
      <div class="insight"><span class="muted">${t("readability")}</span>
        <b class="big">${a.readability.score}</b>
        <div class="meter"><i style="width:${a.readability.score}%"></i></div>
        <small>${esc(a.readability.label)} · ${a.readability.avg_sentence_words} ${t("words")} / ${t("sentences")}</small></div>
    </div>
    <h4>${t("keywords")}</h4>
    <div class="chips">${a.keywords.map((k) =>
      `<span class="chip">${esc(k.term)} <b>${k.count}</b></span>`).join("")}</div>
    ${a.csv_profile ? `<h4>${t("csvProfile")}</h4>
      <p class="muted">${a.csv_profile.rows} ${t("rows")} · ${a.csv_profile.columns_count} ${t("columns")}</p>
      <table><tr><th>${t("columns")}</th><th>${t("language")}</th><th>${t("numbers")}</th></tr>
      ${a.csv_profile.columns.map((c) => `<tr><td><b>${esc(c.name)}</b></td><td>${esc(c.type)}</td>
        <td>${c.type === "numeric" ? `min ${c.min} · avg ${c.average} · max ${c.max} · sum ${c.sum}`
          : esc((c.top_values || []).map((v) => v.value + " (" + v.count + ")").join(", "))}</td></tr>`).join("")}
      </table>` : ""}`;
  const groups = [["dates", a.entities.dates], ["money", a.entities.money],
    ["percentages", a.entities.percentages], ["emails", a.entities.emails],
    ["phones", a.entities.phones], ["urls", a.entities.urls],
    ["names", a.entities.people_and_names], ["organisations", a.entities.organisations],
    ["numbers", a.entities.numbers]];
  $("#tab-entities").innerHTML = `<table>${groups.map(([key, values]) =>
    `<tr><td style="width:210px"><b>${t(key)}</b></td>
     <td>${values.length ? values.map((v) => `<span class="chip">${esc(v)}</span>`).join(" ") : t("none")}</td></tr>`
  ).join("")}</table>`;
  $("#originalText").value = d.content;
  $("#answerBox").innerHTML = "";
  renderSuggested();
}
function renderSuggested() {
  const box = $("#suggestedQuestions");
  if (!box) return;
  box.innerHTML = t("suggested").map((q) =>
    `<button class="chip-btn" type="button" data-question="${esc(q)}">${esc(q)}</button>`).join("");
  $$("[data-question]").forEach((b) => { b.onclick = () => {
    $("#questionInput").value = b.dataset.question; askQuestion(); }; });
}
$$("#detailTabs button").forEach((b) => { b.onclick = () => {
  $$("#detailTabs button").forEach((x) => x.classList.toggle("active", x === b));
  $$(".tab-panel").forEach((p) => p.classList.add("hidden"));
  $("#tab-" + b.dataset.tab).classList.remove("hidden");
}; });
$("#backToLibrary").onclick = () => showView("library");
async function askQuestion() {
  const question = $("#questionInput").value.trim();
  if (!question || !state.currentDoc) return;
  try {
    const r = await api("/api/documents/" + state.currentDoc.id + "/ask",
      { method: "POST", body: { question } });
    $("#answerBox").innerHTML = r.answer ? `
      <div class="answer-box"><b>${esc(question)}</b><p>${esc(r.answer)}</p>
      <small>${t("confidence")}: ${Math.round(r.confidence * 100)}%</small>
      <h4>${t("citations")}</h4>
      ${r.citations.map((c) => `<div class="citation">#${c.sentence_index + 1} · ${c.score}<br>${esc(c.text)}</div>`).join("")}
      </div>` : `<div class="answer-box"><b>${esc(question)}</b><p>${t("noAnswer")}</p>
      <small>${t("confidence")}: ${Math.round(r.confidence * 100)}%</small></div>`;
  } catch (e) { toast(e.message, true); }
}
$("#askBtn").onclick = askQuestion;
$("#questionInput").addEventListener("keydown", (e) => { if (e.key === "Enter") askQuestion(); });
$("#exportBtn").onclick = async () => {
  if (!state.currentDoc) return;
  const fmt = $("#exportFormat").value;
  try {
    const res = await fetch("/api/documents/" + state.currentDoc.id + "/export?format=" + fmt,
      { headers: { Authorization: "Bearer " + state.token } });
    if (!res.ok) throw new Error("Export failed");
    const blob = await res.blob();
    const link = document.createElement("a");
    link.href = URL.createObjectURL(blob);
    link.download = "document-report." + fmt;
    link.click();
    URL.revokeObjectURL(link.href);
  } catch (e) { toast(e.message, true); }
};
$("#deleteDocBtn").onclick = async () => {
  if (!state.currentDoc || !confirm(t("confirmDelete"))) return;
  try {
    await api("/api/documents/" + state.currentDoc.id, { method: "DELETE" });
    toast(t("deleted"));
    await refreshMeta();
    showView("library");
  } catch (e) { toast(e.message, true); }
};
$("#editDocBtn").onclick = async () => {
  if (!state.currentDoc) return;
  try {
    state.currentDoc = await api("/api/documents/" + state.currentDoc.id,
      { method: "PUT", body: { content: $("#originalText").value } });
    state.analysis = await api("/api/documents/" + state.currentDoc.id + "/analyze",
      { method: "POST", body: {} });
    renderDetail(); toast(t("updated"));
  } catch (e) { toast(e.message, true); }
};

/* ---------- compare, glossary, admin, notifications ---------- */
async function fillCompareSelects() {
  const data = await api("/api/documents");
  state.documents = data.documents;
  const options = state.documents.map((d) =>
    `<option value="${d.id}">${esc(d.title)}</option>`).join("");
  $("#compareFirst").innerHTML = options;
  $("#compareSecond").innerHTML = options;
  if (state.documents.length > 1) $("#compareSecond").selectedIndex = 1;
}
$("#compareBtn").onclick = async () => {
  try {
    const r = await api("/api/documents/compare", { method: "POST", body: {
      first_id: Number($("#compareFirst").value),
      second_id: Number($("#compareSecond").value) } });
    const chips = (items) => items.length
      ? items.map((x) => `<span class="chip">${esc(x)}</span>`).join(" ") : t("none");
    $("#compareResult").innerHTML = `
      <div class="grid-2" style="margin-top:20px">
        <div class="insight" style="text-align:center">
          <div class="similarity-ring" style="--p:${r.similarity_percent}%">
            <div><b>${r.similarity_percent}%</b><span>${t("compare")}</span></div></div>
          <p><b>${t("verdict")}:</b> ${esc(r.verdict)} · Jaccard ${r.jaccard}</p>
          <p class="muted">${esc(r.first.title)} (${r.words_first} ${t("words")}) ⇄
             ${esc(r.second.title)} (${r.words_second} ${t("words")})</p>
          <p class="muted">${t("sentiment")}: ${esc(t(r.sentiment_first.label))} ⇄ ${esc(t(r.sentiment_second.label))}</p>
        </div>
        <div>
          <h4>${t("sharedKeywords")}</h4><div class="chips">${chips(r.shared_keywords)}</div>
          <h4>${t("sharedTerms")}</h4><div class="chips">${chips(r.shared_terms.slice(0, 24))}</div>
          <h4>${t("onlyFirst")}</h4><div class="chips">${chips(r.only_in_first.slice(0, 24))}</div>
          <h4>${t("onlySecond")}</h4><div class="chips">${chips(r.only_in_second.slice(0, 24))}</div>
        </div>
      </div>`;
  } catch (e) { toast(e.message, true); }
};
$("#glossaryBtn").onclick = async () => {
  try {
    const r = await api("/api/glossary", { method: "POST", body: {
      text: $("#glossaryInput").value, direction: $("#glossaryDirection").value } });
    $("#glossaryResult").innerHTML = `
      <p class="muted">${t("coverage")}: ${Math.round(r.coverage * 100)}% · ${esc(r.note)}</p>
      <table>${r.matches.map((m) =>
        `<tr><td><b>${esc(m.term)}</b></td><td>${esc(m.translation)}</td></tr>`).join("")}</table>
      ${r.unknown.length ? `<h4>${t("unknownWords")}</h4>
        <div class="chips">${r.unknown.map((u) => `<span class="chip">${esc(u)}</span>`).join("")}</div>` : ""}`;
  } catch (e) { toast(e.message, true); }
};
async function loadAdmin() {
  try {
    const a = await api("/api/admin/stats");
    $("#adminKpis").innerHTML =
      kpiCard("👥", a.users, t("users")) + kpiCard("▦", a.documents, t("documents")) +
      kpiCard("✎", a.total_words.toLocaleString(), t("totalWords")) +
      kpiCard("✦", a.analyses, t("analyses")) + kpiCard("?", a.questions, t("questions"));
    $("#adminUsers").innerHTML = `<table>
      <tr><th>${t("name")}</th><th>${t("email")}</th><th>${t("role")}</th><th>${t("joined")}</th></tr>
      ${a.user_list.map((u) => `<tr><td><b>${esc(u.name)}</b></td><td>${esc(u.email)}</td>
        <td><span class="tag">${esc(u.role)}</span></td><td>${esc((u.created_at || "").slice(0, 10))}</td></tr>`).join("")}
      </table>`;
  } catch (e) { toast(e.message, true); }
}
async function loadNotifications() {
  try {
    const data = await api("/api/notifications");
    const unread = data.notifications.filter((n) => !n.is_read).length;
    $("#notifBadge").textContent = unread;
    $("#notifBadge").classList.toggle("hidden", unread === 0);
    $("#notifList").innerHTML = data.notifications.map((n) =>
      `<div class="notif ${n.is_read ? "" : "unread"}"><b>${esc(n.title)}</b>
       <p class="muted">${esc(n.body)}</p>
       <small>${esc((n.created_at || "").replace("T", " ").slice(0, 16))}</small></div>`
    ).join("") || `<p class="muted">${t("none")}</p>`;
  } catch (e) { /* notifications are non critical */ }
}
$("#notifBtn").onclick = async () => {
  $("#notifDrawer").classList.toggle("hidden");
  await loadNotifications();
  await api("/api/notifications/read", { method: "POST", body: {} }).catch(() => {});
  $("#notifBadge").classList.add("hidden");
};
$("#closeNotif").onclick = () => $("#notifDrawer").classList.add("hidden");

/* ---------- boot ---------- */
(async function boot() {
  applyLanguage();
  updateWordCounter();
  if (state.token) {
    try {
      const me = await api("/api/me");
      state.user = me.user;
      $("#authView").classList.add("hidden");
      $("#appView").classList.remove("hidden");
      $("#userName").textContent = state.user.name;
      $("#userRole").textContent = state.user.role;
      $("#userAvatar").textContent = state.user.name.trim()[0].toUpperCase();
      $("#adminNav").classList.toggle("hidden", state.user.role !== "admin");
      await refreshMeta();
      showView("dashboard");
      loadNotifications();
    } catch (e) {
      state.token = ""; localStorage.removeItem("sda-token");
    }
  }
})();
