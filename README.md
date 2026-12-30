# האתר של נמסר שליחויות

https://nimsarexpress.netlify.app

- `site/` – האתר המוכן. מה שכאן הוא מה שגולשים רואים.
- `source/` – המקור. עורכים כאן, ובונים ל-`site/`.

## Build (for Claude)

```
cd source
npm ci
pip install --break-system-packages pillow fonttools brotli
OUT=../site/ python3 build2.py      # home page, articles, sitemap
(OUT=../site/ python3 srv.py &)     # http://127.0.0.1:8765
OUT=../site/ python3 og.py          # link-preview pictures, needs Playwright + Chrome
python3 t5.py                       # tests: links, form, WhatsApp, phone widths
```

- Article texts, order, hooks and header picture: `source/pages_content.py` (`P`, `ORDER`, `HOOK`, `IMG`).
- Home page texts: `source/src/index.html`. Questions: `FAQ` in `source/build2.py`.
- Price ranges per route: `source/src/prices.json` as `[motorbike from, to, car from, to]`, keys sorted.
- Pictures in `site/img/*.webp` were rendered in Blender from `source/r3d/`. Keep them: the builder reuses the finished files.
- Never delete `site/google56180aa3e518b028.html` (Google Search Console ownership).
- To add an article: add it to `P`, `ORDER`, `HOOK`, `IMG`, and add its name to `S` in `t5.py`.
