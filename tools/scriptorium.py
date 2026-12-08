"""The Coptic SCRIPTORIUM corpora: download them, read them, list their words.

    python3 tools/scriptorium.py fetch [--commit SHA | --commit latest]
    python3 tools/scriptorium.py words [--out build/public-words.txt]

`fetch` downloads the Bohairic corpora of github.com/CopticScriptorium/corpora
(CC-BY 4.0) into build/scriptorium/<corpus>/, pinned to one commit, which it
writes to build/scriptorium/COMMIT. The default commit is the one the onset
decisions were counted on. `words` writes every distinct written word of the
fetched corpora to build/public-words.txt, the list the published pattern file
is learned from.

The review table (onset_candidates.py) reads only the REVIEW corpora: adding a
corpus there changes the counts the onset decisions were made from. The word
list reads them all, and takes the TT version of a corpus where there is one,
because only TT keeps the edition's jinkims and overlines.
"""

import argparse
import dataclasses
import json
import re
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build"
SCRIPTORIUM = BUILD / "scriptorium"
REPO = "CopticScriptorium/corpora"
PINNED = "6fb51458e7156dd5387c2b2dca207aac1692e4d0"
REVIEW = {
    "bohairic.nt": "bohairic.nt_CONLLU",
    "bohairic-life-shenoute": "bohairic.life.shenoute_TT",
    "bohairic-habakkuk": "bohairic.habakkuk_TT",
    "bohairic-jonah": "bohairic.jonah_TT",
}
CORPORA = REVIEW | {
    "bohairic.ot": "bohairic.ot_CONLLU",
    "bohairic-treebank": "bohairic.treebank_TT",
    "bohairic-lausiac": "bohairic.lausiac_TT",
    "bohairic-life-isaac": "bohairic.life.isaac_TT",
    "bohairic.1corinthians": "bohairic.1corinthians_TT",
    "bohairic.mark": "bohairic.mark_TT",
}
HEADERS = {"User-Agent": "coptic-hyphenation-fetch", "Accept": "application/vnd.github+json"}


@dataclasses.dataclass(frozen=True)
class Morph:
    text: str
    pos: str
    greek: bool


def conllu_groups(path: Path):
    group, until = [], 0
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line or line.startswith("#"):
            if group:
                yield group
            group, until = [], 0
            continue
        cols = line.split("\t")
        if "-" in cols[0]:
            if group:
                yield group
            group, until = [], int(cols[0].split("-")[1])
            continue
        if "." in cols[0] or cols[3] == "PUNCT":
            continue
        morph = Morph(cols[1], cols[4], "OrigLang=grc" in cols[9])
        if until and int(cols[0]) <= until:
            group.append(morph)
            if int(cols[0]) == until:
                yield group
                group, until = [], 0
        else:
            if group:
                yield group
            group, until = [], 0
            yield [morph]
    if group:
        yield group


TT_GROUP = re.compile(r'<orig_group orig_group="([^"]*)">(.*?)</orig_group>', re.S)
TT_NORM = re.compile(r"<norm ([^>]*)>(.*?)</norm>", re.S)
TT_POS = re.compile(r'pos="([^"]*)"')
TAG = re.compile(r"<[^>]+>")


def tt_groups(path: Path):
    for whole, body in TT_GROUP.findall(path.read_text(encoding="utf-8")):
        morphs = []
        for attrs, inner in TT_NORM.findall(body):
            pos = TT_POS.search(attrs)
            morphs.append(Morph(TAG.sub("", inner).strip(), pos.group(1) if pos else "", 'lang="Greek"' in inner))
        if morphs and "".join(m.text for m in morphs) == whole:
            yield morphs


def corpus_groups(root: Path = SCRIPTORIUM, corpora=REVIEW):
    """Every written word of the corpora as its morphemes, where the edition divides it."""
    for corpus in sorted(corpora):
        folder = root / corpus
        for f in sorted(folder.glob("*.conllu")):
            yield from conllu_groups(f)
        for f in sorted(folder.glob("*.tt")):
            yield from tt_groups(f)


def written_words(root: Path = SCRIPTORIUM, corpora=CORPORA):
    """Every written word of the corpora as the edition writes it, marks included."""
    for corpus in sorted(corpora):
        folder = root / corpus
        for f in sorted(folder.glob("*.conllu")):
            for group in conllu_groups(f):
                yield "".join(m.text for m in group)
        for f in sorted(folder.glob("*.tt")):
            yield from (whole for whole, _ in TT_GROUP.findall(f.read_text(encoding="utf-8")))


def get(url: str) -> bytes:
    with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS)) as response:
        return response.read()


def listing(path: str, commit: str) -> list[dict]:
    return json.loads(get(f"https://api.github.com/repos/{REPO}/contents/{path}?ref={commit}"))


def fetch(commit: str) -> None:
    if commit == "latest":
        commit = json.loads(get(f"https://api.github.com/repos/{REPO}/commits/master"))["sha"]
    SCRIPTORIUM.mkdir(parents=True, exist_ok=True)
    (SCRIPTORIUM / "COMMIT").write_text(commit + "\n")
    for corpus, folder in CORPORA.items():
        entries = listing(corpus, commit)
        if not any(e["name"] == folder for e in entries):
            folder = next(e["name"] for e in entries if e["name"].endswith(folder.rsplit("_", 1)[1]))
        files = [e for e in listing(f"{corpus}/{folder}", commit) if e["type"] == "file"]
        target = SCRIPTORIUM / corpus
        target.mkdir(exist_ok=True)

        def one(entry: dict) -> None:
            raw = f"https://raw.githubusercontent.com/{REPO}/{commit}/{entry['path']}"
            (target / entry["name"]).write_bytes(get(raw))

        with ThreadPoolExecutor(max_workers=8) as pool:
            list(pool.map(one, files))
        print(f"{corpus}: {len(files)} files")
    print(f"commit {commit}")


def words(out: Path) -> None:
    sys.path.insert(0, str(ROOT))
    from coptic_hyphenation.generate import read_words

    missing = [c for c in CORPORA if not (SCRIPTORIUM / c).is_dir()]
    if missing:
        sys.exit(f"not fetched: {', '.join(missing)}; run python3 tools/scriptorium.py fetch")
    text = "\n".join(written_words())
    out.parent.mkdir(parents=True, exist_ok=True)
    scratch = out.with_suffix(".raw")
    scratch.write_text(text, encoding="utf-8")
    listed = read_words([scratch])
    scratch.unlink()
    out.write_text("\n".join(listed) + "\n", encoding="utf-8")
    print(f"{out}: {len(listed):,} distinct words")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    f = sub.add_parser("fetch", help="download the corpora")
    f.add_argument("--commit", default=PINNED, help=f"commit to fetch, or 'latest' (default {PINNED[:12]})")
    w = sub.add_parser("words", help="write the public word list")
    w.add_argument("--out", type=Path, default=BUILD / "public-words.txt")
    args = parser.parse_args()
    if args.command == "fetch":
        fetch(args.commit)
    else:
        words(args.out)


if __name__ == "__main__":
    main()
