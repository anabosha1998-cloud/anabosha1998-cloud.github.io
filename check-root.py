#!/usr/bin/env python3
"""يفحص صفحة فهرس الجذر قبل أي push — تلات شروط بس.

    python3 check-root.py --data ../akl-el-naharda/assets/data.js
    python3 check-root.py --data data.js --base https://anabosha1998-cloud.github.io

1. الاسم القديم «ناكل إيه النهاردة» مش موجود في الصفحة (ولا في الميتا ولا في الـJSON-LD).
2. كل عدد في الصفحة = العدد في الكتالوج: العنوان، وعدّاد «كل الوصفات»، وعدّاد كل قسم،
   ومجموع الأقسام = إجمالي الوصفات، وعدد الأقسام = عدد الأقسام في البيانات.
3. كل لينك في الصفحة بيرجّع 200.

مفيش أي شبكة في الشرطين الأول والتاني، فبيشتغلوا على أي ماكينة. الشرط التالت بيحتاج نت،
وبيتخطّى بصوت عالي لو النت مش متاح (مش بيعدّي على عماه).
"""
import argparse
import concurrent.futures
import json
import pathlib
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

OLD_NAME = "ناكل إيه النهاردة"
AR = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")


def ar_int(s):
    return int(s.translate(AR))


def load_recipes(path):
    """بيقرا مصفوفة الوصفات من data.js بنفس طريقة gen-root-index.py."""
    src = pathlib.Path(path).read_text(encoding="utf-8")
    i = src.index("[")
    depth = 0
    for j in range(i, len(src)):
        if src[j] == "[":
            depth += 1
        elif src[j] == "]":
            depth -= 1
            if depth == 0:
                return json.loads(src[i:j + 1])
    raise ValueError("مفيش مصفوفة وصفات في %s" % path)


def check_names(html, fails):
    hits = html.count(OLD_NAME)
    if hits:
        fails.append("الاسم القديم «%s» لسه موجود %d مرة" % (OLD_NAME, hits))
    else:
        print("الاسم: مفيش أي أثر لـ«%s»" % OLD_NAME)


def check_counts(html, recipes, fails):
    total = len(recipes)
    by_slug = {}
    for r in recipes:
        by_slug[r["slug"]] = by_slug.get(r["slug"], 0) + 1

    m = re.search(r"<title>[^<]*?([٠-٩]+) وصفة", html)
    if not m:
        fails.append("مش لاقي العدد في العنوان")
    elif ar_int(m.group(1)) != total:
        fails.append("العنوان بيقول %d وصفة والكتالوج %d" % (ar_int(m.group(1)), total))

    m = re.search(r"كل الوصفات <small>([٠-٩]+) وصفة</small>", html)
    if not m:
        fails.append("مش لاقي عدّاد «كل الوصفات»")
    elif ar_int(m.group(1)) != total:
        fails.append("عدّاد «كل الوصفات» بيقول %d والكتالوج %d" % (ar_int(m.group(1)), total))

    m = re.search(r"مقسّمة على ([٠-٩]+) أقسام", html)
    if not m:
        fails.append("مش لاقي عدد الأقسام في المقدمة")
    elif ar_int(m.group(1)) != len(by_slug):
        fails.append("المقدمة بتقول %d قسم والبيانات فيها %d" % (ar_int(m.group(1)), len(by_slug)))

    sections = re.findall(r'<section class="block" id="([^"]+)">\s*<h3>[^<]*<small>([٠-٩]+) وصفة</small>',
                          html)
    if not sections:
        fails.append("مفيش أي قسم في الصفحة")
    seen = {}
    for slug, n in sections:
        if slug in seen:
            fails.append("القسم %s مكرر" % slug)
        seen[slug] = ar_int(n)
        if by_slug.get(slug) != ar_int(n):
            fails.append("قسم %s: الصفحة %d والبيانات %s" % (slug, ar_int(n), by_slug.get(slug)))
    for slug in by_slug:
        if slug not in seen:
            fails.append("قسم %s في البيانات ومش في الصفحة" % slug)
    if sum(seen.values()) != total:
        fails.append("مجموع الأقسام %d والإجمالي %d" % (sum(seen.values()), total))
    if not any(f.startswith(("العنوان", "عدّاد", "المقدمة", "قسم", "مجموع", "مفيش أي قسم", "مش لاقي"))
               for f in fails):
        print("الأعداد: العنوان %d، كل الوصفات %d، %d قسم، المجموع %d — كلها مطابقة للكتالوج"
              % (total, total, len(by_slug), total))


def check_links(html, base, fails):
    hrefs = sorted(set(re.findall(r'href="([^"]+)"', html)))
    urls = [urllib.parse.urljoin(base + "/", h) for h in hrefs]
    bad, unreachable = [], 0

    def probe(u):
        req = urllib.request.Request(u, method="GET", headers={"User-Agent": "check-root/1.0"})
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return u, r.status
        except urllib.error.HTTPError as e:
            return u, e.code
        except Exception as e:  # شبكة واقعة أو دومين مش بيرد
            return u, type(e).__name__

    with concurrent.futures.ThreadPoolExecutor(max_workers=16) as ex:
        for u, status in ex.map(probe, urls):
            if status == 200:
                continue
            if isinstance(status, str):
                unreachable += 1
            else:
                bad.append((u, status))
    if unreachable and unreachable == len(urls):
        print("اللينكات: الشبكة مش متاحة (%d لينك ماتفحصوش) — الشرط التالت اتخطّى، مش عدّى" % unreachable)
        return
    if unreachable:
        fails.append("%d لينك ماتفحصوش (مشكلة شبكة) من %d" % (unreachable, len(urls)))
    for u, status in bad[:20]:
        fails.append("لينك مش 200 (%s): %s" % (status, u))
    if not bad and not unreachable:
        print("اللينكات: %d لينك فريد، كلهم 200" % len(urls))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--page", default="index.html")
    ap.add_argument("--data", required=True)
    ap.add_argument("--base", default="https://anabosha1998-cloud.github.io")
    ap.add_argument("--no-links", action="store_true")
    a = ap.parse_args()

    html = pathlib.Path(a.page).read_text(encoding="utf-8")
    recipes = load_recipes(a.data)
    fails = []
    check_names(html, fails)
    check_counts(html, recipes, fails)
    if a.no_links:
        print("اللينكات: اتخطّت بأمر --no-links")
    else:
        check_links(html, a.base, fails)

    if fails:
        print("check-root: FAIL (%d)" % len(fails))
        for f in fails:
            print("  - " + f)
        return 1
    print("check-root: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
