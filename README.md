# german-dual-reader-application

A side-by-side German–English reader for scanned German texts (letters, magazines, documents).
German on the left, English on the right, paragraph by paragraph, with useful phrases
highlighted and explained. Starred phrases can be reviewed as flashcards.

Live on GitHub Pages: https://svecon.github.io/german-dual-reader-application/

Also hosted as a Claude artifact: https://claude.ai/artifact/6nnwZwGs3fuvahw13i98KC

## Files

- `index.html` – the reader app (plain HTML/CSS/JS, no build step). Loads `docs.json`.
- `docs.json` – the documents, newest by `added` date.
- `check_docs.py` – checks `docs.json` for mistakes; runs on every pull request.
- `test_check_docs.py` – tests for the check itself.

## Add a text

1. On a new branch, add the document to `docs.json`. The app sorts by `added`, so its place in the
   file does not matter. The fields are described under [Document format](#document-format).
2. Run the check and fix every error. Look at the warnings too: they are guesses, such as two
   explanations that seem swapped, and do not fail the check.

   ```
   python3 check_docs.py
   ```

3. [Run the app locally](#run-locally), open the new text and tap the highlights. The check cannot
   judge whether a translation or an explanation is right.
4. Open a pull request. The same check runs there ("Check texts"). Merge once it is green.
5. Publish in both places. They are separate copies, and merging updates only the first:
   - **GitHub Pages** deploys from `main` by itself after the merge, usually within a few minutes.
   - **Claude artifact** has to be updated by hand after the merge: ask Claude to replace
     `docs.json` in the [artifact](https://claude.ai/artifact/6nnwZwGs3fuvahw13i98KC) with the
     version from `main` (and `index.html`, if the app changed too).
6. Open the new text in both places to confirm that it is there.

When editing a text that is already published, do not insert, remove or reorder paragraphs or
explanations, and do not change its `id`. Stars are saved in the reader's browser by document `id`,
paragraph position and explanation position, so they would move to other phrases or disappear.

## Document format

Each document in `docs.json` has:

| Field | Content |
| --- | --- |
| `id` | Unique, only `a-z`, `0-9` and `-`. Used in links (`#id`) and for saved stars. |
| `title`, `titleEn` | German title and its English translation |
| `source` | Where the text is from |
| `kind` | Type of text, such as `Letter` |
| `level` | Language level, such as `B1–B2` |
| `date` | Date of the text, as shown to the reader |
| `added` | Date it was added, as `YYYY-MM-DD` |
| `summary` | One or two sentences in English |
| `notes` | Optional background notes, each with a title `t` and text `d` |
| `paras` | The paragraphs |

Each paragraph has a style `k`: `p` text, `h` heading, `li` list item, `meta` date or sender line,
`sign` signature, `cap` caption.

Each paragraph has `de` and `en` text. Highlighted phrases are wrapped in `[[...]]`, in the
same order in both languages, and explained in the paragraph's `hl` list
(`p` phrase, `m` meaning, `n` note). A phrase split across a sentence can be paired with an
explicit index: `[[für|4]] … [[gewinnen konnte|4]]`. The index is the position in `hl`, counted
from 0. Use it as well when the English word order differs from the German.

## Run locally

```
python3 -m http.server
```

Then open http://localhost:8000.
