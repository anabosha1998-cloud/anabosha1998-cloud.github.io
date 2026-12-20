#!/usr/bin/env python3
"""يبني فهرس السايت‌ماب في الجذر من سايت‌ماب الموقع نفسه.

الاستخدام:
    python3 gen-sitemap-index.py                    # يقرا السايت‌ماب اللايف ويكتب sitemap.xml
    python3 gen-sitemap-index.py --check            # يفشل لو الفهرس مش مطابق للايف
    python3 gen-sitemap-index.py --today --poll 600 # يستنى لحد ما اللايف يبقى بتاريخ النهارده

--today بيمنع كتابة تاريخ قديم: لو أحدث lastmod في اللايف مش تاريخ النهارده (بتوقيت القاهرة)
السكربت بيوقف من غير ما يكتب حاجة، و--poll بيعيد المحاولة كل 20 ثانية لحد المهلة.

تاريخ آخر تعديل في صف الموقع بيتحسب من أحدث <lastmod> جوه سايت‌ماب الموقع نفسه،
مش تاريخ مكتوب بإيد. فكل مرة الموقع بينشر، الرقم ده بيتحرّك لوحده لما السكربت يتشغّل.
لو اللايف مش متاح، السكربت بيوقف ومش بيكتب حاجة قديمة على عماه.
"""
import datetime
import pathlib
import re
import sys
import time
import urllib.request
import zoneinfo

CHILD = "https://anabosha1998-cloud.github.io/akl-el-naharda/sitemap.xml"
OUT = pathlib.Path(__file__).resolve().parent / "sitemap.xml"
TEMPLATE = (
    '<?xml version="1.0" encoding="UTF-8"?>\n'
    '<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    "<sitemap>\n"
    "<loc>%s</loc>\n"
    "<lastmod>%s</lastmod>\n"
    "</sitemap>\n"
    "</sitemapindex>\n"
)


def child_lastmod():
    req = urllib.request.Request(CHILD, headers={"Cache-Control": "no-cache"})
    xml = urllib.request.urlopen(req, timeout=30).read().decode("utf-8")
    dates = re.findall(r"<lastmod>([^<]+)</lastmod>", xml)
    if not dates:
        sys.exit("no <lastmod> in the child sitemap - nothing written")
    return max(d.strip() for d in dates)


def today_cairo():
    return datetime.datetime.now(zoneinfo.ZoneInfo("Africa/Cairo")).date().isoformat()


def poll_lastmod(deadline_seconds, want_today):
    end = time.time() + deadline_seconds
    while True:
        try:
            got = child_lastmod()
        except Exception as exc:
            got = "unreachable (%s)" % exc
        ok = got == want_today if want_today else got[:4].isdigit()
        if ok or time.time() >= end:
            return got, ok
        time.sleep(20)


def main():
    check = "--check" in sys.argv
    want_today = today_cairo() if "--today" in sys.argv else None
    poll = 0
    if "--poll" in sys.argv:
        poll = int(sys.argv[sys.argv.index("--poll") + 1])
    got, ok = poll_lastmod(poll, want_today)
    if not ok:
        sys.exit("child sitemap newest lastmod is %s, wanted %s - nothing written, root left untouched"
                 % (got, want_today))
    want = TEMPLATE % (CHILD, got)
    have = OUT.read_text(encoding="utf-8") if OUT.exists() else ""
    if check:
        if have != want:
            sys.exit("sitemap index is stale: run python3 gen-sitemap-index.py")
        print("sitemap index: matches the live child sitemap")
        return
    if have == want:
        print("sitemap index: already current (%s)" % child_lastmod())
        return
    OUT.write_text(want, encoding="utf-8")
    print("sitemap index: wrote lastmod %s" % child_lastmod())


if __name__ == "__main__":
    main()
