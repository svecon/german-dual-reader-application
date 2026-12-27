# german-dual-reader-application

A side-by-side German–English reader for scanned German texts (letters, magazines, documents).
German on the left, English on the right, paragraph by paragraph, with useful phrases
highlighted and explained. Starred phrases can be reviewed as flashcards.

Live on GitHub Pages: https://svecon.github.io/german-dual-reader-application/

Also hosted as a Claude artifact: https://claude.ai/artifact/6nnwZwGs3fuvahw13i98KC

## Files

- `index.html` – the reader app (plain HTML/CSS/JS, no build step). Loads `docs.json`.
- `docs.json` – the documents, newest by `added` date.

## Document format

Each paragraph has `de` and `en` text. Highlighted phrases are wrapped in `[[...]]`, in the
same order in both languages, and explained in the paragraph's `hl` list
(`p` phrase, `m` meaning, `n` note). A phrase split across a sentence can be paired with an
explicit index: `[[für|4]] … [[gewinnen konnte|4]]`.

## Run locally

```
python3 -m http.server
```

Then open http://localhost:8000.
