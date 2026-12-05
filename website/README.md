# website

The study's static site (Vite and TypeScript, no framework). `build/project_data.py` projects the claims and the stored run logs into `public/data.json`; `build/check_projection.py` compares every field back. `tools/check_export.py` checks an exported seed record against the logs. `tools/check_text_columns.mjs`, run from the package folder with `node website/tools/check_text_columns.mjs` (needs Chrome and Playwright), checks that no label or value column is squeezed at 200% and 250% text and writes `qa/text-columns.json`.

```
npm ci
npm run build      # writes dist/
npm run check      # projection check
npm run preview    # serves dist/ on 127.0.0.1
```

Set `SITE_BASE` to the path the host serves the site under before `npm run build` (default `./`). Design notes: `UI-SPEC.md` and `UNSLOP_REVIEW.md`.
