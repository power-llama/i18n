#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = ["fluent.syntax==0.19.0"]
# ///
"""Checks the translations against the English texts of the program, and the list of the languages.

    ./check.py                  against the English texts on GitHub
    ./check.py --english DIR    against those of a copy of the program: ../power-llama/locales/en
    ./check.py --write          also writes languages.json, for the files that changed
"""

import argparse
import hashlib
import json
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

from fluent.syntax import FluentParser, ast, visitor

ROOT = Path(__file__).resolve().parent
LIST = ROOT / "languages.json"
ENGLISH = "https://raw.githubusercontent.com/power-llama/power-llama/{}/locales/en/{}"
# The second one is only in the published version, up to 0.9.1.
ENGLISH_FILES = ["main.ftl", "countries.ftl"]
# `fr`, `pt-BR`, `zh-Hans`: as the program writes them.
CODE = re.compile(r"[a-z]{2,3}(-[A-Z][a-z]{3})?(-([A-Z]{2}|[0-9]{3}))?")


class Variables(visitor.Visitor):
    def __init__(self):
        self.names = set()

    def visit_VariableReference(self, node):
        self.names.add(node.id.name)


def read(text, name, errors):
    """The variables of each text, and the name that the language gives itself."""
    keys, language = {}, None
    for entry in FluentParser().parse(text).body:
        if isinstance(entry, ast.Junk):
            line = text.count("\n", 0, entry.span.start) + 1
            errors.append(f"{name}:{line}: {entry.annotations[0].message}")
        elif isinstance(entry, ast.Message):
            key = entry.id.name
            if key in keys:
                errors.append(f"{name}: {key} is there twice")
            if entry.value is None:
                errors.append(f"{name}: {key} has no text")
                continue
            found = Variables()
            found.visit(entry.value)
            keys[key] = found.names
            if key == "language-name":
                language = "".join(getattr(e, "value", "") for e in entry.value.elements)
    return keys, language


def english(folder, branch, errors):
    parts = []
    for file in ENGLISH_FILES:
        try:
            if folder:
                parts.append((folder / file).read_text(encoding="utf-8"))
                continue
            with urllib.request.urlopen(ENGLISH.format(branch, file), timeout=30) as answer:
                parts.append(answer.read().decode("utf-8"))
        except (FileNotFoundError, urllib.error.HTTPError) as error:
            is_missing = isinstance(error, FileNotFoundError) or error.code == 404
            if file == ENGLISH_FILES[0] or not is_missing:
                raise
    return read("\n".join(parts), f"English ({folder or branch})", errors)[0]


def compare(name, keys, wanted, published, errors):
    """`wanted`: the texts of the next version. Those of the published one may stay."""
    for key in sorted(wanted.keys() - keys.keys()):
        errors.append(f"{name}: {key} is missing")
    for key in sorted(keys.keys() - wanted.keys() - published.keys()):
        errors.append(f"{name}: {key} is not in English")
    for key in sorted(keys.keys()):
        expected = wanted.get(key, published.get(key))
        if expected is not None and keys[key] != expected:
            errors.append(f"{name}: {key} has the variables {sorted(keys[key])}, not {sorted(expected)}")


def describe(path, language, before):
    """What the program reads to know what to download. The version grows with each change."""
    data = path.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    version = 1
    if before:
        version = before["version"] + (before["sha256"] != digest)
    return {
        "code": path.stem,
        "name": language,
        "file": path.relative_to(ROOT).as_posix(),
        "version": version,
        "size": len(data),
        "sha256": digest,
    }


def main():
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--english", type=Path, metavar="DIR")
    parser.add_argument("--write", action="store_true")
    options = parser.parse_args()

    errors = []
    wanted = english(options.english, "develop", errors)
    published = {} if options.english else english(None, "master", errors)

    text = LIST.read_text(encoding="utf-8") if LIST.exists() else '{"languages": []}'
    before = {entry["code"]: entry for entry in json.loads(text)["languages"]}
    languages = []
    for path in sorted((ROOT / "locales").iterdir()):
        name = path.relative_to(ROOT).as_posix()
        if path.suffix != ".ftl" or not CODE.fullmatch(path.stem) or path.stem == "en":
            errors.append(f"{name}: not the name of a translation, such as pt-BR.ftl")
            continue
        content = path.read_bytes()
        if b"\r" in content or content.startswith(b"\xef\xbb\xbf"):
            errors.append(f"{name}: must be UTF-8 without BOM, with Unix line endings")
        keys, language = read(content.decode("utf-8"), name, errors)
        compare(name, keys, wanted, published, errors)
        languages.append(describe(path, language, before.get(path.stem)))

    new = json.dumps({"languages": languages}, ensure_ascii=False, indent=2) + "\n"
    if new != text and options.write and not errors:
        LIST.write_text(new, encoding="utf-8", newline="\n")
        print("languages.json is written")
    elif new != text and not options.write:
        errors.append("languages.json is not up to date: run ./check.py --write")

    for error in errors:
        print(error, file=sys.stderr)
    if errors:
        sys.exit(1)
    print(f"{len(languages)} languages, {len(wanted)} texts: all is right")


if __name__ == "__main__":
    main()
