#!/usr/bin/env python3
"""Check docs.json for mistakes the reader would show without complaint.

Usage: python3 check_docs.py [--add-ids] [file]     (default: docs.json next to this script)

--add-ids first gives every explanation without an id a free one and saves the file.

Errors make the check fail (exit code 1). Warnings are guesses worth a look and do not.
"""
import datetime
import json
import os
import re
import sys

# Same marker syntax and numbering as marked() in index.html: keep the two in step.
MARK = re.compile(r"\[\[(.+?)(?:\|([0-9]+))?\]\]")
KINDS = {"meta", "h", "p", "li", "sign", "cap"}  # the .row styles in index.html
DOC_FIELDS = ("id", "title", "titleEn", "source", "date", "added", "level", "kind", "summary")
LANGS = {"de": "German", "en": "English"}


def filled(value):
    return isinstance(value, str) and value.strip() != ""


def read_marks(text):
    """Return {explanation index: highlighted text}, joining the parts of a split phrase."""
    marks, following = {}, 0
    for m in MARK.finditer(text):
        i = int(m[2]) if m[2] else following
        following = max(following, i + 1)
        marks[i] = f"{marks[i]} … {m[1]}" if i in marks else m[1]
    return marks


def overlap(a, b):
    """Length of the longest piece of a word in a that also occurs in b."""
    b, best = b.lower(), 0
    for word in re.findall(r"\w+", a.lower()):
        for start in range(len(word)):
            while start + best < len(word) and word[start:start + best + 1] in b:
                best += 1
    return best


def check_paragraph(p, where, errors, warnings):
    if not isinstance(p, dict):
        errors.append(f"{where}: must be an object with de, en and hl")
        return
    if p.get("k") not in KINDS:
        errors.append(f"{where}: k is {p.get('k')!r}, expected one of {', '.join(sorted(KINDS))}")

    hl = p.get("hl", [])
    if not isinstance(hl, list):
        errors.append(f"{where}: hl must be a list")
        return
    for i, h in enumerate(hl):
        for field in "pmn":
            if not isinstance(h, dict) or not filled(h.get(field)):
                errors.append(f"{where}: explanation {i} has no {field!r} text")

    missing = [lang for lang in LANGS if not filled(p.get(lang))]
    for lang in missing:
        errors.append(f"{where}: no {LANGS[lang]} text")
    if missing:
        return

    for lang, name in LANGS.items():
        text = p[lang]
        marks = read_marks(text)
        if re.search(r"\[\[|\]\]", MARK.sub("", text)) or any(
            re.search(r"\[\[|\]\]|\|", t) or not t.strip() for t in marks.values()
        ):
            errors.append(f"{where}: broken [[...]] marker in the {name} text")
        for i in sorted(marks.keys() - set(range(len(hl)))):
            errors.append(f"{where}: {name} highlight {i} ({marks[i]!r}) has no explanation")
        for i in range(len(hl)):
            if i not in marks:
                errors.append(f"{where}: explanation {i} is not highlighted in the {name} text")

        # Counts can match while two explanations are swapped, so compare the wording too.
        field = "p" if lang == "de" else "m"
        wording = [h[field] if isinstance(h, dict) and filled(h.get(field)) else "" for h in hl]
        for i, t in marks.items():
            if i >= len(hl) or overlap(t, wording[i]) > 3:
                continue
            j = max(range(len(hl)), key=lambda n: overlap(t, wording[n]))
            if overlap(t, wording[j]) >= 5:
                warnings.append(
                    f"{where}: {name} highlight {i} ({t!r}) opens {wording[i]!r}, "
                    f"but looks more like explanation {j} ({wording[j]!r})"
                )

    de, en = p["de"], p["en"]
    if de.count("\n") != en.count("\n"):
        errors.append(f"{where}: German has {de.count(chr(10)) + 1} line(s), English {en.count(chr(10)) + 1}")
    if len(de) >= 40 and not 0.5 <= len(en) / len(de) <= 2:
        warnings.append(f"{where}: German and English differ a lot in length, is it the same paragraph?")


def check_phrase_ids(doc, name, errors):
    """Stars and practice progress are saved under these ids."""
    seen = set()
    for i, p in enumerate(doc["paras"]):
        hl = p.get("hl", []) if isinstance(p, dict) else []
        for n, h in enumerate(hl if isinstance(hl, list) else []):
            if not isinstance(h, dict):
                continue
            where, pid = f"{name}, paragraph {i}: explanation {n}", h.get("id")
            if not filled(pid):
                errors.append(f"{where} has no id, run: python3 check_docs.py --add-ids")
            elif not re.fullmatch(r"[a-z0-9-]+", pid):
                errors.append(f"{where}: id may only contain a-z, 0-9 and -")
            elif pid in seen:
                errors.append(f"{where}: id {pid!r} is used twice in this document")
            seen.add(pid if isinstance(pid, str) else None)


def add_ids(docs):
    """Give explanations without an id one from their current position. Existing ids stay."""
    for d in docs:
        hls = [p.get("hl", []) for p in d["paras"]]
        used = {h["id"] for hl in hls for h in hl if "id" in h}
        for i, hl in enumerate(hls):
            for n, h in enumerate(hl):
                if "id" in h:
                    continue
                pid, extra = f"{i}-{n}", 2
                while pid in used:
                    pid, extra = f"{i}-{n}-{extra}", extra + 1
                used.add(pid)
                hl[n] = {"id": pid, **h}


def check(docs):
    errors, warnings = [], []
    if not isinstance(docs, list) or not docs:
        return ["the file must be a non-empty list of documents"], warnings
    seen = set()
    for n, d in enumerate(docs):
        if not isinstance(d, dict):
            errors.append(f"document {n}: must be an object")
            continue
        name = d["id"] if filled(d.get("id")) else f"document {n}"
        for field in DOC_FIELDS:
            if not filled(d.get(field)):
                errors.append(f"{name}: no {field!r} text")
        if filled(d.get("id")):
            # The id is the link (#id) and the key under which stars are saved.
            if not re.fullmatch(r"[a-z0-9-]+", name):
                errors.append(f"{name}: id may only contain a-z, 0-9 and -")
            if name in seen:
                errors.append(f"{name}: id is used twice")
            seen.add(name)
        if filled(d.get("added")):
            try:
                if datetime.date.fromisoformat(d["added"]).isoformat() != d["added"]:
                    raise ValueError
            except ValueError:
                errors.append(f"{name}: added is {d['added']!r}, expected a date like 2026-12-30")

        notes = d.get("notes", [])
        if not isinstance(notes, list) or not all(
            isinstance(x, dict) and filled(x.get("t")) and filled(x.get("d")) for x in notes
        ):
            errors.append(f"{name}: every note needs t and d text")
        if not isinstance(d.get("paras"), list) or not d["paras"]:
            errors.append(f"{name}: no paragraphs")
            continue
        for i, p in enumerate(d["paras"]):
            check_paragraph(p, f"{name}, paragraph {i}", errors, warnings)
        check_phrase_ids(d, name, errors)
    return errors, warnings


def main():
    default = os.path.join(os.path.dirname(os.path.abspath(__file__)), "docs.json")
    args = [a for a in sys.argv[1:] if a != "--add-ids"]
    path = args[0] if args else default
    try:
        with open(path, encoding="utf-8") as f:
            docs = json.load(f)
        if "--add-ids" in sys.argv:
            add_ids(docs)
            with open(path, "w", encoding="utf-8") as f:
                f.write(json.dumps(docs, ensure_ascii=False, indent=1) + "\n")
    except (OSError, ValueError) as e:
        errors, warnings = [f"cannot read {path}: {e}"], []
    else:
        errors, warnings = check(docs)

    # On GitHub Actions, this form also shows the message on the pull request.
    prefix = "::{}::" if os.environ.get("GITHUB_ACTIONS") else "{}: "
    for level, messages in (("error", errors), ("warning", warnings)):
        for m in messages:
            print(prefix.format(level) + m.replace("\n", " "))
    if errors:
        print(f"Failed: {len(errors)} error(s), {len(warnings)} warning(s). Paragraphs and explanations count from 0.")
        return 1
    print(f"OK: {len(docs)} document(s), {sum(len(d['paras']) for d in docs)} paragraphs, {len(warnings)} warning(s).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
