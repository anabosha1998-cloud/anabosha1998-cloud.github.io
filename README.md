# anabosha1998-cloud.github.io

ده جذر الدومين بتاع «ناكل إيه النهاردة». الموقع نفسه (الوصفات) على المسار
[/akl-el-naharda/](https://anabosha1998-cloud.github.io/akl-el-naharda/)،
والصفحة اللي هنا فهرس كامل بكل الوصفات وأقسامها وأدوات الموقع.

## الملفات

- `index.html` — فهرس الجذر: الأقسام بأعدادها، وكل الوصفات بلينكات، وأدوات الموقع. بيتولّد من كتالوج الوصفات، مش مكتوب بإيد.
- `gen-root-index.py` — السكربت اللي بيبني `index.html` من `assets/data.js` بتاع الموقع.
- `privacy.html` — سياسة الخصوصية.
- `contact.html` — صفحة التواصل.
- `ads.txt` — سطر AdSense الرسمي (لازم يفضل في الجذر).
- `robots.txt` — بيسمح بالزحف وبيعلن عن الـ sitemap.

## تحديث الفهرس بعد أي دفعة وصفات

```bash
git clone https://github.com/anabosha1998-cloud/akl-el-naharda.git
python3 gen-root-index.py --data akl-el-naharda/assets/data.js --out index.html
```

الأعداد كلها بتتحسب من الكتالوج، فمفيش رقم محتاج يتعدّل بإيد.

## حاجات لازم تفضل زي ما هي

- ملف `ads.txt` وسطر `google-adsense-account` وعلامة `google-site-verification` في `index.html` — أي واحدة تتشال، ملكية الموقع في AdSense أو Search Console بتضيع.
- اللينكات كلها بتشاور على `/akl-el-naharda/...` ومفيش أي عنوان اتغيّر.
