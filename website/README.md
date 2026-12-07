# website

A static Vite and TypeScript site for this study: the question and the paper's result, a signal inspector (pick a signal, compare a second, export a case card) and a paired-error chart over all 74 signals. Design notes: UI-SPEC.md and UNSLOP_REVIEW.md.

- `build/project_data.py` writes public/data.json from the validated results only; `build/check_projection.py` compares it back.
- `tools/check_export.py <file>` checks an exported case card against data.json.
- `SITE_BASE` sets the base path at build time (default `./`).

```
npm ci
npm run build
npm run check
npm run preview
```

`npm run preview` binds 127.0.0.1.
