"""Generate /courses/ (hub + one page per course) from course-bank.json.

usage (from the site root):
    python -I tools/build_courses.py <course-bank.json>

Rewrites courses/index.html and courses/<slug>/index.html. Preview images live in
courses/assets/og/ and are made by tools/make_og.py.
"""
import html
import json
import re
import sys
from pathlib import Path
from urllib.parse import quote

SRC = Path(sys.argv[1])
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "courses"
BASE = "https://diplomakalena-cloud.github.io"
WA = "962779283635"
VER = "20261205i"

# slug, icon symbol id
COURSES = {
    32: ("ai-in-education", "c-ai"),
    36: ("social-media", "c-chat"),
    35: ("design-thinking", "c-bulb"),
    373: ("digital-literacy", "c-globe"),
    120: ("learning-environment", "c-board"),
    460: ("early-reading", "c-read"),
    193: ("data-teams", "c-chart"),
    127: ("differentiated-instruction", "c-layers"),
    118: ("virtual-classrooms", "c-screen"),
    337: ("behavior-management", "c-heart"),
    "steam": ("steam", "c-atom"),
    "prompt-engineering": ("prompt-engineering", "c-prompt"),
    "inclusive-education": ("inclusive-education", "c-people"),
}

ICONS = """
<symbol id="i-check" viewBox="0 0 24 24"><path d="M5 12.5l4.5 4.5L19 7.5"/></symbol>
<symbol id="i-copy" viewBox="0 0 24 24"><rect x="8" y="8" width="12" height="12" rx="2.5"/><path d="M16 8V6a2 2 0 0 0-2-2H6a2 2 0 0 0-2 2v8a2 2 0 0 0 2 2h2"/></symbol>
<symbol id="i-image" viewBox="0 0 24 24"><rect x="3.5" y="4.5" width="17" height="15" rx="2.5"/><circle cx="9" cy="10" r="1.8"/><path d="m4 17 5-4.5 4 3.5 3-2.5 4.5 3.5"/></symbol>
<symbol id="i-link" viewBox="0 0 24 24"><path d="M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1 1"/><path d="M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1-1"/></symbol>
<symbol id="c-ai" viewBox="0 0 24 24"><rect x="6.5" y="6.5" width="11" height="11" rx="2.5"/><path d="M10 3.5v3M14 3.5v3M10 17.5v3M14 17.5v3M3.5 10h3M3.5 14h3M17.5 10h3M17.5 14h3"/><path d="M10 14.5l1.2-5h1.6l1.2 5M10.4 13h3.2"/></symbol>
<symbol id="c-chat" viewBox="0 0 24 24"><path d="M4 6.5A2.5 2.5 0 0 1 6.5 4h7A2.5 2.5 0 0 1 16 6.5v4a2.5 2.5 0 0 1-2.5 2.5H9l-3.5 3v-3A2.5 2.5 0 0 1 4 10.5z"/><path d="M16 9h1.5A2.5 2.5 0 0 1 20 11.5v4a2.5 2.5 0 0 1-2.5 2.5v2.5L14.5 18h-3a2.5 2.5 0 0 1-2-1"/></symbol>
<symbol id="c-bulb" viewBox="0 0 24 24"><path d="M9 17.5h6M10 20.5h4"/><path d="M12 3.5a6 6 0 0 0-3.6 10.8c.6.5 1.1 1.3 1.1 2.2v1h5v-1c0-.9.5-1.7 1.1-2.2A6 6 0 0 0 12 3.5z"/><path d="M12 7.5v3M10.5 9h3"/></symbol>
<symbol id="c-globe" viewBox="0 0 24 24"><circle cx="12" cy="12" r="8.5"/><path d="M3.5 12h17M12 3.5c2.4 2.4 3.5 5.3 3.5 8.5s-1.1 6.1-3.5 8.5c-2.4-2.4-3.5-5.3-3.5-8.5S9.6 5.9 12 3.5z"/></symbol>
<symbol id="c-board" viewBox="0 0 24 24"><rect x="3.5" y="4" width="17" height="11.5" rx="1.8"/><path d="M8 20l2-4.5M16 20l-2-4.5M12 4V2.8M7 8.5h6M7 11.5h4"/></symbol>
<symbol id="c-read" viewBox="0 0 24 24"><path d="M12 6.5C10 5 7.5 4.5 4 4.8v13c3.5-.3 6 .2 8 1.7 2-1.5 4.5-2 8-1.7v-13c-3.5-.3-6 .2-8 1.7z"/><path d="M12 6.5v13"/></symbol>
<symbol id="c-chart" viewBox="0 0 24 24"><path d="M4 20h16"/><rect x="5.5" y="12" width="3" height="6" rx=".8"/><rect x="10.5" y="8" width="3" height="10" rx=".8"/><rect x="15.5" y="4.5" width="3" height="13.5" rx=".8"/></symbol>
<symbol id="c-layers" viewBox="0 0 24 24"><path d="m12 4 8.5 4.5L12 13 3.5 8.5z"/><path d="m3.5 12.5 8.5 4.5 8.5-4.5"/><path d="m3.5 16.5 8.5 4.5 8.5-4.5"/></symbol>
<symbol id="c-screen" viewBox="0 0 24 24"><rect x="3" y="4.5" width="18" height="12" rx="2"/><path d="M9 20.5h6M12 16.5v4"/><path d="m10.5 8.3 4 2.2-4 2.2z"/></symbol>
<symbol id="c-atom" viewBox="0 0 24 24"><circle cx="12" cy="12" r="1.6"/><ellipse cx="12" cy="12" rx="9" ry="3.6"/><ellipse cx="12" cy="12" rx="9" ry="3.6" transform="rotate(60 12 12)"/><ellipse cx="12" cy="12" rx="9" ry="3.6" transform="rotate(120 12 12)"/></symbol>
<symbol id="c-prompt" viewBox="0 0 24 24"><rect x="3" y="4.5" width="18" height="15" rx="2.5"/><path d="m7 10 3 2.5L7 15M12.5 15h4.5"/></symbol>
<symbol id="c-people" viewBox="0 0 24 24"><circle cx="9" cy="8" r="3"/><path d="M3.5 19.5a5.5 5.5 0 0 1 11 0"/><circle cx="16.5" cy="9" r="2.4"/><path d="M15.2 14.1a4.5 4.5 0 0 1 5.3 4.9"/></symbol>
<symbol id="c-heart" viewBox="0 0 24 24"><path d="M12 20s-7.5-4.6-7.5-10A4.3 4.3 0 0 1 12 7.2 4.3 4.3 0 0 1 19.5 10c0 5.4-7.5 10-7.5 10z"/></symbol>
"""

data = json.loads(SRC.read_text(encoding="utf-8"))
# courses on the new platform: exact question text, answers and images (tools/import_new_platform.py)
NEW = {c["key"]: c for c in json.loads((ROOT / "tools" / "new-platform.json").read_text(encoding="utf-8"))["courses"]}
data["courses"] = [dict(NEW.pop(c["id"]), id=c["id"]) if c["id"] in NEW else c for c in data["courses"]]
data["courses"] += [dict(c, id=c["key"]) for c in NEW.values()]
lib = (ROOT / "library" / "index.html").read_text(encoding="utf-8")
SYMBOLS = re.search(r'<svg width="0" height="0".*?</svg>', lib, re.S).group(0)
SYMBOLS = SYMBOLS.replace("</defs>", "</defs>" + ICONS.replace("\n", ""), 1)

e = html.escape
BR = re.compile(r"\s*\[([^\]]+)\]")


def split_note(s):
    notes = BR.findall(s)
    return BR.sub("", s).strip(), "؛ ".join(n.strip() for n in notes)


def num_ar(n, one, two, few, many):
    if n == 1:
        return one
    if n == 2:
        return two
    if 3 <= n <= 10:
        return f"{n} {few}"
    return f"{n} {many}"


def q_count(n):
    return num_ar(n, "سؤال واحد", "سؤالان", "أسئلة", "سؤالًا")


def z_count(n):
    return num_ar(n, "اختبار واحد", "اختباران", "اختبارات", "اختبارًا")


def c_word(n):
    return "مساقات" if 3 <= n <= 10 else "مساقًا"


def kind(a):
    return "yes" if a in ("صح", "نعم") else "no" if a in ("خطأ", "لا") else "txt"


def ans_html(a):
    parts = [p.strip() for p in a.split("؛") if p.strip()]
    if len(parts) < 2:
        return f"<strong>{e(a)}</strong>"
    return '<ul class="parts">' + "".join(f"<li>{e(p)}</li>" for p in parts) + "</ul>"


def qcard(x, n_label):
    k = kind(x["a"])
    mk = "i-x" if k == "no" else "i-check"
    note = f'<span class="note">{e(x["note"])}</span>' if x["note"] else ""
    img = f'<img class="q-img" src="{x["img"]}" alt="صورة السؤال" loading="lazy" decoding="async">' if x.get("img") else ""
    n_parts = len([p for p in x["a"].split("؛") if p.strip()])
    label = ("الترتيب الصحيح" if "←" in x["a"] else f"الجواب ({n_parts} خيارات)" if n_parts > 2
             else "الجواب (خياران)" if n_parts == 2 else "الجواب")
    return f"""
        <article class="qc" id="{x['id']}" data-a="{e(x['a'])}">
          <div class="qc-q"><span class="qn">{n_label}</span><div class="q-body"><p class="q">{e(x['q'])}</p>{img}</div></div>
          <div class="ans {k}"><span class="mk"><svg class="i" aria-hidden="true"><use href="#{mk}"/></svg></span><div><small>{label}</small>{ans_html(x['a'])}{note}</div></div>
          <div class="qc-act">
            <button type="button" data-act="wa"><svg class="i wa" aria-hidden="true"><use href="#i-wa"/></svg>واتساب</button>
            <button type="button" data-act="copy"><svg class="i" aria-hidden="true"><use href="#i-copy"/></svg>نسخ</button>
          </div>
        </article>"""


HEAD = """<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
<meta name="theme-color" content="#F3EDE0">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta property="og:type" content="website">
<meta property="og:locale" content="ar_JO">
<meta property="og:site_name" content="دبلومك علينا">
<meta property="og:title" content="{ogtitle}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{base}/courses/assets/og/{og}.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{ogtitle}">
<meta name="twitter:card" content="summary_large_image">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Alexandria:wght@500;700;800;900&family=IBM+Plex+Sans+Arabic:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/library/assets/library.css?v=20261106">
<link rel="stylesheet" href="/courses/assets/courses.css?v={ver}">
<script type="application/ld+json">{ld}</script>
</head>
<body>
<a class="skip" href="#main">تخطَّ إلى المحتوى</a>
{symbols}
<header class="top">
  <div class="wrap">
    <a class="brand" href="/" aria-label="دبلومك علينا — الصفحة الرئيسية"><img src="/library/assets/logo-dark.webp" width="480" height="288" alt="دبلومك علينا"></a>
    <nav class="top-nav" aria-label="روابط الموقع">
      <a class="top-link" href="/"><svg class="i" aria-hidden="true"><use href="#i-home"/></svg><span>الرئيسية</span></a>
      <a class="top-link hide-sm" href="/library/"><svg class="i" aria-hidden="true"><use href="#i-book"/></svg>الأدلة المجانية</a>
      <a class="top-wa" href="https://wa.me/{wa}" target="_blank" rel="noopener"><svg class="i" aria-hidden="true"><use href="#i-wa"/></svg>احكي معنا</a>
    </nav>
  </div>
</header>
<main id="main">
"""

ORB = '<svg class="orb" viewBox="0 0 1000 400" preserveAspectRatio="none" aria-hidden="true"><path d="M-20 80 C 300 0, 700 20, 1020 180"/><path d="M-30 380 C 300 230, 700 260, 1030 60"/></svg>'

CTA_TEXT = "مرحبا، شفت إجابات المساقات الجانبية وبدي أسأل عن الباقة الأساسية للدبلوم"
TAIL = """
  <section class="cta" aria-labelledby="ctaTitle">
    <div class="wrap">
      <div class="cta-box dark">
        {orb}
        <img src="/logo.webp" width="1291" height="775" alt="دبلومك علينا" loading="lazy" decoding="async">
        <h2 id="ctaTitle">المساقات سهلة. <span class="foil">والدبلوم كمان علينا</span></h2>
        <p>بالباقة الأساسية بننجزلك الدبلوم كامل، مع ضمان النجاح. بتسلّمنا المنصة وبترجع لصفّك.</p>
        <div class="cta-btns">
          <a class="btn btn-gold" href="https://wa.me/{wa}?text={cta}" target="_blank" rel="noopener"><svg class="i" aria-hidden="true"><use href="#i-wa"/></svg>اسألنا عن الباقة الأساسية</a>
          <a class="btn btn-ghost" href="/#packages">شوف الباقات</a>
        </div>
      </div>
    </div>
  </section>
</main>
<footer>
  <div class="wrap">
    <a href="/" aria-label="دبلومك علينا — الصفحة الرئيسية"><img src="/logo.webp" width="1291" height="775" alt="دبلومك علينا" loading="lazy" decoding="async"></a>
    <nav class="f-links" aria-label="روابط التذييل">
      <a href="/">الصفحة الرئيسية</a>
      <a href="/courses/">إجابات المساقات</a>
      <a href="/library/">الأدلة المجانية</a>
      <a href="/#packages">الباقات</a>
      <a href="https://wa.me/{wa}" target="_blank" rel="noopener">تواصل معنا</a>
    </nav>
    <p>موقع مستقل وغير تابع لأكاديمية الملكة رانيا لتدريب المعلمين.</p>
    <small>© 2026 دبلومك علينا</small>
  </div>
</footer>
<script src="/courses/assets/courses.js?v={ver}" defer></script>
</body>
</html>
"""

FIELD = """<div class="field" id="{id}">
          <svg class="i" aria-hidden="true"><use href="#i-search"/></svg>
          <input type="search" id="{id}In" aria-label="{ph}" placeholder="{ph}" autocomplete="off" enterkeyhint="search">
          <button class="clear" type="button" aria-label="امسح البحث"><svg class="i" aria-hidden="true"><use href="#i-x"/></svg></button>
        </div>"""

verified = data["verified_on"]
y, m, d = (int(x) for x in verified.split("-"))
MONTHS = ["يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو", "يوليو", "أغسطس", "سبتمبر", "أكتوبر", "نوفمبر", "ديسمبر"]
VERIFIED_AR = f"{d} {MONTHS[m - 1]} {y}"

courses = []
for i, c in enumerate(data["courses"], 1):
    slug, icon = COURSES[c["id"]]
    quizzes = []
    for zi, z in enumerate(c["quizzes"], 1):
        qs = []
        for qi, x in enumerate(z["questions"], 1):
            q, qn = split_note(x["question"])
            a, an = split_note(x["answer"])
            qs.append({"id": f"q{zi}-{qi}", "n": qi, "q": q, "a": a, "img": x.get("img", ""),
                       "note": "؛ ".join(p for p in [qn, an, x.get("note", "")] if p)})
        quizzes.append({"id": f"quiz-{zi}", "title": z["title"], "qs": qs})
    courses.append({"i": i, "slug": slug, "icon": icon, "title": c["title"], "quizzes": quizzes,
                    "nq": sum(len(z["qs"]) for z in quizzes)})

total_q = sum(c["nq"] for c in courses)
total_z = sum(len(c["quizzes"]) for c in courses)


def render(head_kw, body):
    head = HEAD.format(symbols=SYMBOLS, wa=WA, ver=VER, base=BASE, **head_kw)
    return head + body + TAIL.format(wa=WA, ver=VER, cta=quote(CTA_TEXT), orb=ORB)


# ---------------- Hub ----------------
bank = []
for c in courses:
    for z in c["quizzes"]:
        for x in z["qs"]:
            bank.append({"id": x["id"], "q": x["q"], "a": x["a"], "note": x["note"], **({"img": x["img"]} if x["img"] else {}),
                         "c": c["title"], "z": z["title"], "u": f"/courses/{c['slug']}/"})

cards = "".join(f"""
        <li><a class="cc" href="/courses/{c['slug']}/">
          <span class="ix" aria-hidden="true">{c['i']:02d}</span>
          <span class="ico"><svg class="i" aria-hidden="true"><use href="#{c['icon']}"/></svg></span>
          <h3>{e(c['title'])}</h3>
          <span class="ft"><span class="cnt"><b>{c['nq']}</b> {'سؤالًا' if c['nq'] > 10 else 'أسئلة'} بإجاباتها</span><span class="go" aria-hidden="true"><svg class="i"><use href="#i-arrow"/></svg></span></span>
        </a></li>""" for c in courses)

hub_url = f"{BASE}/courses/"
hub_ld = json.dumps({
    "@context": "https://schema.org", "@type": "CollectionPage", "url": hub_url, "inLanguage": "ar",
    "name": "إجابات اختبارات المساقات الجانبية",
    "hasPart": [{"@type": "WebPage", "name": c["title"], "url": f"{BASE}/courses/{c['slug']}/"} for c in courses],
}, ensure_ascii=False)

hub_body = f"""
  <section class="hx-sec" aria-labelledby="pageTitle">
    <div class="wrap">
      <div class="hx" data-share-title="إجابات المساقات الجانبية">
        {ORB}
        <span class="pill">مجانًا لكل المعلمين</span>
        <h1 id="pageTitle">إجابات <span class="foil">المساقات الجانبية</span></h1>
        <p class="sub">اكتب كلمتين من السؤال، <b>وبيطلعلك الجواب الصحيح فورًا.</b></p>
        <div class="finder" role="search">
          {FIELD.format(id="hubFinder", ph="دوّر على سؤالك… مثلًا: التعزيز السلبي")}
        </div>
        <div class="hx-foot">
          <span class="facts"><span><b>{len(courses)}</b> {c_word(len(courses))}</span><span><b>{total_q}</b> سؤالًا بإجاباتها</span><span>محدّثة {VERIFIED_AR}</span></span>
          <button class="chip-btn" type="button" data-share-page><svg class="i wa" aria-hidden="true"><use href="#i-wa"/></svg>ابعثها لزملائك</button>
        </div>
      </div>
      <div class="results" id="results" aria-live="polite"></div>
    </div>
  </section>

  <section class="grid-sec" id="list" aria-labelledby="listTitle">
    <div class="wrap">
      <h2 class="h2" id="listTitle">اختار <span class="foil">مساقك</span></h2>
      <ul class="cc-grid">{cards}
      </ul>
    </div>
  </section>
<script type="application/json" id="bank">{json.dumps(bank, ensure_ascii=False).replace('</', '<\\/')}</script>
"""

OUT.mkdir(parents=True, exist_ok=True)
(OUT / "index.html").write_text(render({
    "title": "إجابات اختبارات المساقات الجانبية مجانًا | دبلومك علينا",
    "ogtitle": "إجابات المساقات الجانبية، مجانًا لكل المعلمين",
    "desc": f"إجابات {total_q} سؤالًا من اختبارات {len(courses)} {c_word(len(courses))} جانبية على منصة أكاديمية الملكة رانيا. اكتب كلمتين من السؤال وخذ الجواب فورًا.",
    "url": hub_url, "ld": hub_ld, "og": "courses",
}, hub_body), encoding="utf-8")

# ---------------- Course pages ----------------
for idx, c in enumerate(courses):
    url = f"{BASE}/courses/{c['slug']}/"
    multi = len(c["quizzes"]) > 1
    secs, tabs = [], []
    for z in c["quizzes"]:
        tabs.append(f'<a href="#{z["id"]}">{e(z["title"])} <span>{len(z["qs"])}</span></a>')
        secs.append(f"""
      <section class="quiz" id="{z['id']}" data-z="{e(z['title'])}" aria-labelledby="{z['id']}-t">
        <div class="quiz-h">
          <h2 id="{z['id']}-t">{e(z['title'])}<small>{q_count(len(z['qs']))}</small></h2>
          <span class="quiz-btns">{'<button class="quiz-share" type="button" data-shots="quiz"><svg class="i" aria-hidden="true"><use href="#i-image"/></svg>صور هالاختبار</button>' if multi else ''}<button class="quiz-share" type="button" data-copy-quiz><svg class="i" aria-hidden="true"><use href="#i-copy"/></svg>انسخ الإجابات نص</button></span>
        </div>
        <div class="qlist">{''.join(qcard(x, x['n']) for x in z['qs'])}
        </div>
      </section>""")
    prev = courses[idx - 1] if idx > 0 else None
    nxt = courses[idx + 1] if idx + 1 < len(courses) else None
    pager = '<nav class="pager" aria-label="تنقل بين المساقات">' + (
        f'<a class="prev" href="/courses/{prev["slug"]}/"><small>→ المساق السابق</small><b>{e(prev["title"])}</b></a>' if prev else "<span></span>"
    ) + '<a class="all" href="/courses/"><small>كل</small><b>المساقات</b></a>' + (
        f'<a class="next" href="/courses/{nxt["slug"]}/"><small>المساق التالي ←</small><b>{e(nxt["title"])}</b></a>' if nxt else "<span></span>"
    ) + "</nav>"

    faq = [{"@type": "Question", "name": x["q"], "acceptedAnswer": {"@type": "Answer", "text": x["a"]}}
           for z in c["quizzes"] for x in z["qs"]]
    ld = json.dumps({"@context": "https://schema.org", "@graph": [
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "دبلومك علينا", "item": f"{BASE}/"},
            {"@type": "ListItem", "position": 2, "name": "إجابات المساقات", "item": hub_url},
            {"@type": "ListItem", "position": 3, "name": c["title"], "item": url}]},
        {"@type": "FAQPage", "url": url, "inLanguage": "ar", "mainEntity": faq},
    ]}, ensure_ascii=False).replace("</", "<\\/")

    body = f"""
  <section class="hx-sec" aria-labelledby="pageTitle">
    <div class="wrap">
      <div class="hx course" data-share-title="إجابات مساق {e(c['title'])}">
        {ORB}
        <nav class="crumbs" aria-label="مسار التنقل"><a href="/courses/">إجابات المساقات</a><span aria-hidden="true">›</span><span aria-current="page">{e(c['title'])}</span></nav>
        <span class="ico"><svg class="i" aria-hidden="true"><use href="#{c['icon']}"/></svg></span>
        <h1 id="pageTitle">{e(c['title'])}</h1>
        <p class="sub"><b>{q_count(c['nq'])}</b> من {('اختبارين' if len(c['quizzes']) == 2 else z_count(len(c['quizzes']))) if multi else e(c['quizzes'][0]['title'])}، كل سؤال بجوابه الصحيح.</p>
        <div class="hx-act">
          <button class="chip-btn solid" type="button" data-shots="course"><svg class="i" aria-hidden="true"><use href="#i-image"/></svg>صور الإجابات كاملة</button>
          <button class="chip-btn" type="button" data-share-page><svg class="i wa" aria-hidden="true"><use href="#i-wa"/></svg>شارك الرابط</button>
        </div>
      </div>
    </div>
  </section>

  <div class="wrap" data-c="{e(c['title'])}" data-u="/courses/{c['slug']}/">
    <div class="toolbar">
      {FIELD.format(id="pageFinder", ph="دوّر على سؤال بهالمساق")}
      {'<nav class="quiz-tabs" aria-label="اختبارات المساق">' + ''.join(tabs) + '</nav>' if multi else ''}
    </div>
    <p class="tip"><svg class="i" aria-hidden="true"><use href="#i-swap"/></svg>اختار الجواب حسب نصّه، لأن ترتيب الخيارات بيتغير.</p>
    <p class="r-empty no-hit" id="noHit">ما في سؤال بهالكلمات بهالمساق. جرّب <a href="/courses/">البحث بكل المساقات</a>.</p>
    {''.join(secs)}
    {pager}
  </div>
"""
    d_out = OUT / c["slug"]
    d_out.mkdir(parents=True, exist_ok=True)
    (d_out / "index.html").write_text(render({
        "title": f"إجابات مساق {c['title']} | دبلومك علينا",
        "ogtitle": f"إجابات مساق {c['title']}",
        "desc": f"إجابات {q_count(c['nq'])} من اختبارات مساق {c['title']}، كل سؤال بجوابه الصحيح. مجانًا من دبلومك علينا.",
        "url": url, "ld": ld, "og": c["slug"],
    }, body), encoding="utf-8")

(OUT / "assets" / "og").mkdir(parents=True, exist_ok=True)
(ROOT / "tools" / "og-list.json").write_text(json.dumps([{"slug": "courses", "t": "", "n": total_q, "m": len(courses)}] + [{"slug": c["slug"], "t": c["title"], "n": c["nq"]} for c in courses], ensure_ascii=False), encoding="utf-8")
print(f"wrote hub + {len(courses)} course pages, {total_q} questions")
