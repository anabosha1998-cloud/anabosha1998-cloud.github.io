#!/usr/bin/env python3
"""يبني صفحة فهرس الجذر (index.html) لموقع «ناكل إيه النهاردة» من كتالوج الوصفات.

الاستخدام:
    python3 gen-root-index.py --data ../akl-el-naharda/assets/data.js --out index.html

الأعداد كلها بتتحسب من الكتالوج نفسه، فمع كل دفعة وصفات جديدة شغّل السكربت تاني
والصفحة هتتحدّث لوحدها. مفيش أي عدد مكتوب بإيد.
"""
import argparse, json

AR_DIGITS = str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩")
def ar(n):
    return str(n).translate(AR_DIGITS)

BASE = "https://anabosha1998-cloud.github.io"
SITE = BASE + "/akl-el-naharda/"

SECTION_ORDER = ["masry", "helw", "snacks", "faransi", "italy", "lubnani",
                 "iraqi", "turath", "saudi", "saudi-helw"]

TOOLS = [
    ("andiaeh", "مطبخ الإنقاذ", "قولّي عندك إيه وأنا أقولك تعملي إيه"),
    ("nafsi", "نفسك في إيه؟", "٤ أسئلة صغيرة وطلعتلك أكلة على مزاجك"),
    ("planner", "جدول الأسبوع", "رتّبي أكل الأسبوع كله في دقيقة"),
    ("wheel", "عجلة الحظ", "هنخرج فين؟ هناكل إيه؟ خليها على العجلة"),
    ("mafdalat", "المفضلة", "الوصفات اللي حفظتيها على جهازك"),
    ("badayel", "بدائل المكوّنات", "ناقصك مكوّن؟ فيه بديل ينجّي الأكلة"),
    ("boaqy", "هعمل إيه بالبواقي؟", "أفكار للأكل اللي فاضل من إمبارح"),
    ("hiyal", "حيل المطبخ", "حيل صغيرة بتوفر وقت ومجهود"),
    ("search", "بحث في الوصفات", "دوري باسم الأكلة أو بمكوّن عندك"),
]


def load_recipes(path):
    src = open(path, encoding="utf-8").read()
    i = src.index("[")
    depth = 0
    for j in range(i, len(src)):
        if src[j] == "[":
            depth += 1
        elif src[j] == "]":
            depth -= 1
            if depth == 0:
                return json.loads(src[i:j + 1])
    raise ValueError("لم يتم العثور على مصفوفة الوصفات في الملف")


def esc(s):
    return (s.replace("&", "&amp;").replace("<", "&lt;")
             .replace(">", "&gt;").replace('"', "&quot;"))


def build(recipes):
    by_section = {}
    for r in recipes:
        by_section.setdefault(r["slug"], []).append(r)

    order = [s for s in SECTION_ORDER if s in by_section]
    order += [s for s in by_section if s not in order]
    total = len(recipes)

    sections_html = "\n".join(
        '    <a class="sec" href="%s%s/">\n      <b>%s</b><span>%s وصفة</span>\n    </a>'
        % (SITE, slug, esc(by_section[slug][0]["cname"]), ar(len(by_section[slug])))
        for slug in order)

    tools_html = "\n".join(
        '    <li><a href="%s%s/">%s</a><span>%s</span></li>' % (SITE, slug, esc(name), esc(desc))
        for slug, name, desc in TOOLS)

    index_blocks = []
    for slug in order:
        items = sorted(by_section[slug], key=lambda r: r["t"])
        links = "\n".join(
            '        <li><a href="%sr/%s/"><span aria-hidden="true">%s</span>%s</a></li>'
            % (SITE, r["id"], r.get("e", ""), esc(r["t"])) for r in items)
        index_blocks.append(
            '      <section class="block" id="%s">\n'
            '        <h3>%s <small>%s وصفة</small></h3>\n'
            '        <ul class="recipes">\n%s\n        </ul>\n      </section>'
            % (slug, esc(items[0]["cname"]), ar(len(items)), links))
    index_html = "\n".join(index_blocks)

    names = [by_section[s][0]["cname"] for s in order]
    section_names = "، ".join(names[:-1]) + "، و" + names[-1] if len(names) > 1 else (names[0] if names else "")
    return TEMPLATE.format(total=ar(total), sections=ar(len(order)), site=SITE, base=BASE,
                           section_names=section_names,
                           sections_html=sections_html, tools_html=tools_html,
                           index_html=index_html)


TEMPLATE = """<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>حلة وملح — فهرس الموقع: {total} وصفة بيتية بالمقادير والخطوات</title>
<meta name="description" content="فهرس كامل لموقع حلة وملح: {total} وصفة بيتية مصرية وعربية وعالمية بالمقادير والخطوات، مقسّمة على {sections} أقسام، مع أدوات المطبخ وجدول الأسبوع وبدائل المكوّنات.">
<meta property="og:type" content="website">
<meta property="og:site_name" content="حلة وملح">
<meta property="og:title" content="حلة وملح — فهرس الموقع: {total} وصفة بيتية بالمقادير والخطوات">
<meta property="og:description" content="فهرس كامل لموقع حلة وملح: {total} وصفة بيتية مصرية وعربية وعالمية بالمقادير والخطوات، مقسّمة على {sections} أقسام.">
<meta property="og:url" content="{base}/">
<meta property="og:image" content="{site}assets/img/hero.jpg">
<meta property="og:image:width" content="1400">
<meta property="og:locale" content="ar_EG">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#264e41">
<link rel="icon" href="{site}assets/favicon.svg" type="image/svg+xml">
<link rel="canonical" href="{base}/">
<meta name="google-adsense-account" content="ca-pub-4461620253855824">
<meta name='google-site-verification' content='pdsacklz_A4wR9L33UvzSPpd2j9OyHGYPALBalE1VmM' />
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-4461620253855824" crossorigin="anonymous"></script>
<script type="application/ld+json">
{{"@context":"https://schema.org","@type":"WebSite","name":"حلة وملح","url":"{base}/","inLanguage":"ar","description":"فهرس موقع حلة وملح: {total} وصفة بيتية بالمقادير والخطوات.","publisher":{{"@type":"Organization","name":"حلة وملح","url":"{site}"}}}}
</script>
<style>
:root{{
  --paper:rgba(255,252,246,.72);--paper2:rgba(255,252,246,.6);
  --ink:#0A0603;--ink2:#221610;
  --tomato-d:#84281d;--saffron-l:#ffdf98;--line:#dca76a;
  --font:"Segoe UI",Tahoma,"Noto Naskh Arabic","Geeza Pro",system-ui,-apple-system,sans-serif;
}}
*{{box-sizing:border-box}}
body{{margin:0;font-family:var(--font);color:var(--ink);line-height:1.8;
  background:#0e120e url("{site}assets/bg-photo.jpg") center/cover fixed no-repeat;-webkit-text-size-adjust:100%}}
.wrap{{max-width:1000px;margin:0 auto;padding:16px 16px 40px}}
header.top{{display:flex;align-items:center;justify-content:center;gap:10px;padding:14px 0 6px}}
.brand{{display:flex;align-items:center;gap:10px;text-decoration:none;color:inherit}}
.brand-text{{display:flex;flex-direction:column;line-height:1.15}}
.brand-text b{{font-size:1.6rem;color:var(--saffron-l);text-shadow:0 2px 0 #6b3a12,0 4px 10px rgba(0,0,0,.5)}}
.brand-text i{{font-style:normal;font-size:1.35rem;color:#fff3df;text-shadow:0 2px 0 #6b3a12,0 4px 10px rgba(0,0,0,.5)}}
.signboard{{background:radial-gradient(ellipse at 50% 62%,#31554a 0%,transparent 67%),linear-gradient(145deg,#24473e,#112e2a 72%);
  border:2px solid var(--line);border-radius:22px;padding:22px 18px;margin:10px 0 18px;box-shadow:0 10px 26px rgba(0,0,0,.45);text-align:center}}
.signboard h1{{margin:6px 0 10px;font-size:1.45rem;color:#fff3df}}
.signboard p{{margin:0 auto;max-width:40rem;color:#f7e2c6}}
h2{{color:#fff3df;font-size:1.15rem;margin:26px 0 12px;text-shadow:0 2px 8px rgba(0,0,0,.55)}}
h2 small{{color:#e6cfae;font-weight:400;font-size:.85rem}}
.grid{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}}
@media(min-width:640px){{.grid{{grid-template-columns:repeat(3,minmax(0,1fr))}}}}
@media(min-width:900px){{.grid{{grid-template-columns:repeat(5,minmax(0,1fr))}}}}
.sec{{display:block;text-decoration:none;background:var(--paper);border:1px solid var(--line);border-radius:16px;
  padding:12px;box-shadow:0 6px 18px rgba(0,0,0,.28)}}
.sec:hover,.sec:focus-visible{{border-color:#993e2c;outline:none}}
.sec b{{display:block;font-size:1.02rem;color:var(--tomato-d)}}
.sec span{{display:block;font-size:.85rem;color:var(--ink2);margin-top:2px}}
.tools{{list-style:none;padding:0;margin:0;display:grid;grid-template-columns:repeat(1,minmax(0,1fr));gap:8px}}
@media(min-width:640px){{.tools{{grid-template-columns:repeat(2,minmax(0,1fr))}}}}
@media(min-width:900px){{.tools{{grid-template-columns:repeat(3,minmax(0,1fr))}}}}
.tools li{{background:var(--paper2);border:1px solid var(--line);border-radius:14px;padding:10px 12px;box-shadow:0 4px 14px rgba(0,0,0,.22)}}
.tools a{{color:var(--tomato-d);font-weight:700;text-decoration:none}}
.tools a:hover{{text-decoration:underline}}
.tools span{{display:block;font-size:.85rem;color:var(--ink2)}}
.block{{background:var(--paper);border:1px solid var(--line);border-radius:16px;padding:12px 14px;margin:10px 0;box-shadow:0 6px 18px rgba(0,0,0,.24)}}
.block h3{{margin:2px 0 8px;font-size:1.02rem;color:var(--tomato-d)}}
.block h3 small{{color:#6b5540;font-weight:400;font-size:.8rem}}
.recipes{{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(1,minmax(0,1fr));gap:2px}}
@media(min-width:560px){{.recipes{{grid-template-columns:repeat(2,minmax(0,1fr))}}}}
@media(min-width:860px){{.recipes{{grid-template-columns:repeat(3,minmax(0,1fr))}}}}
.recipes li{{min-width:0}}
.recipes a{{display:flex;align-items:baseline;justify-content:flex-start;gap:7px;text-decoration:none;color:var(--ink2);
  padding:5px 6px;border-radius:8px;font-size:.95rem}}
.recipes a:hover,.recipes a:focus-visible{{background:rgba(255,223,152,.35);color:var(--ink);outline:none}}
.recipes a span{{opacity:.85}}
.note{{background:var(--paper2);border:1px dashed var(--line);border-radius:16px;padding:14px 16px;margin-top:20px;
  font-size:.95rem;color:var(--ink2);box-shadow:0 6px 18px rgba(0,0,0,.24)}}
.note a{{color:var(--tomato-d)}}
footer.site{{margin-top:26px;padding-top:16px;border-top:1px solid rgba(255,255,255,.25);text-align:center;font-size:.9rem;color:#f7e2c6}}
footer.site a{{color:var(--saffron-l);text-decoration:none;margin:0 8px;white-space:nowrap}}
footer.site a:hover{{text-decoration:underline}}
footer.site .copy{{display:block;margin-top:8px;color:#e6cfae;font-size:.82rem}}
</style>
</head>
<body>
<div class="wrap">

<header class="top">
  <a class="brand" href="./" aria-label="حلة وملح">
    <span class="brand-mark" aria-hidden="true">
      <svg viewBox="0 0 48 48" width="42" height="42" role="img" aria-hidden="true">
        <circle cx="24" cy="24" r="23" fill="#FFF3E2"/>
        <path d="M13 24h22a11 11 0 0 1-22 0z" fill="#D7442B"/>
        <path d="M11 22h26a2 2 0 0 1 0 3H11a2 2 0 0 1 0-3z" fill="#A9301C"/>
        <path d="M24 9c3 3 3 6 0 9-3-3-3-6 0-9z" fill="#5B7A3A"/>
        <path d="M17 12c2.5 2 2.8 4.6.8 7" stroke="#5B7A3A" stroke-width="2" fill="none" stroke-linecap="round"/>
        <path d="M31 12c-2.5 2-2.8 4.6-.8 7" stroke="#5B7A3A" stroke-width="2" fill="none" stroke-linecap="round"/>
      </svg>
    </span>
    <span class="brand-text"><b>حلة</b><i>وملح</i></span>
  </a>
</header>

<main>
  <section class="signboard">
    <h1>فهرس الموقع: {total} وصفة بيتية</h1>
    <p>كل وصفة في «حلة وملح» موجودة هنا بلينك مباشر، مقسّمة على {sections} أقسام: {section_names}. المقادير مظبوطة والخطوات خطوة بخطوة، والموقع مجاني ومن غير تسجيل.</p>
  </section>

  <h2>الأقسام</h2>
  <div class="grid">
{sections_html}
  </div>

  <h2>أدوات الموقع</h2>
  <ul class="tools">
{tools_html}
  </ul>

  <h2>كل الوصفات <small>{total} وصفة</small></h2>
{index_html}

  <div class="note">
    بتدوّري على أكلة معيّنة؟ استخدمي <a href="{site}search/">البحث في الوصفات</a> أو ابدأي من <a href="{site}">صفحة الموقع الرئيسية</a>. كل الوصفات مكتوبة بالمقادير والخطوات بالتفصيل، وبتتفتح على موبايلك من غير تحميل تطبيق.
  </div>
</main>

<footer class="site">
  <a href="{site}">الموقع الأساسي</a>
  <a href="./privacy.html">سياسة الخصوصية</a>
  <a href="./contact.html">تواصل معنا</a>
  <a href="{site}advertise/">أعلن عندنا</a>
  <span class="copy">© 2027 حلة وملح — كل الحقوق محفوظة</span>
</footer>

</div>
</body>
</html>
"""


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    html = build(load_recipes(a.data))
    open(a.out, "w", encoding="utf-8").write(html)
    print("wrote", a.out, len(html), "bytes")
