"""Compare TeX pattern files on word lists.

    python3 tools/compare_patterns.py PATTERNS.tex [PATTERNS.tex ...] [--words LIST ...] [--exclude LIST ...]

Each file is measured against the reference rules and against checks that do
not depend on them: a break before a combining mark, a break inside ⲟⲩ, and a
piece left without a vowel. Each word list is also measured with and without
the words that carry a mark. Then patterns are learned from 90% of all the
words to see how they do on the other 10%. Writes build/pattern-comparison.md.

The words default to build/public-words.txt (scriptorium.py words). --exclude
drops the words of other lists, so a file learned from one list can be measured
on the words of another that it never saw:

    python3 -m coptic_hyphenation.generate build/public-words.txt -o build/hyph-cop.tex
    python3 tools/compare_patterns.py build/hyph-cop.tex --words OTHER.txt --exclude build/public-words.txt
"""

import argparse
import collections
import random
import sys
import tempfile
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build"
sys.path.insert(0, str(ROOT))

from coptic_hyphenation import Hyphenator, units  # noqa: E402
from coptic_hyphenation.generate import LEVELS, guard_marks, marked, read_words, run_patgen  # noqa: E402
from coptic_hyphenation.liang import Patterns  # noqa: E402

VOWELS = set("ⲁⲉⲏⲓⲟⲩⲱ")


def pieces_without_vowel(word: str, breaks) -> bool:
    if not breaks:
        return False
    cuts = [0] + list(breaks) + [len(word)]
    for a, z in zip(cuts, cuts[1:]):
        piece = word[a:z]
        if not any(ch in VOWELS or ch == "ϯ" or unicodedata.category(ch) == "Mn" for ch in piece):
            return True
    return False


def limited(p: Patterns, reference):
    return {
        w: [k for k in b if p.left <= k <= len(w) - p.right] if len(w) >= p.shortest else []
        for w, b in reference.items()
    }


def measure(name: str, breaks_of, words, reference, at_minimums=None):
    stats = collections.Counter()
    for word in words:
        got, want = breaks_of(word), reference[word]
        stats["same at minimums"] += got == (at_minimums or reference)[word]
        g, w = set(got), set(want)
        stats["words"] += 1
        stats["same"] += got == want
        stats["breaks"] += len(g)
        stats["ref breaks"] += len(w)
        stats["shared"] += len(g & w)
        stats["no break"] += not got and bool(want)
        stats["before mark"] += any(unicodedata.category(word[k]) == "Mn" for k in got)
        stats["inside ⲟⲩ"] += any(word[k - 1] == "ⲟ" and word[k] == "ⲩ" for k in got)
        stats["no vowel"] += pieces_without_vowel(word, got)
    return stats


def row(name, s):
    pct = lambda a, b: f"{100 * a / b:.1f}%" if b else "–"
    return (
        f"| {name} | {pct(s['same'], s['words'])} | {pct(s['same at minimums'], s['words'])} "
        f"| {pct(s['shared'], s['breaks'])} | {pct(s['shared'], s['ref breaks'])} "
        f"| {s['breaks'] / s['words']:.2f} | {s['before mark']} | {s['inside ⲟⲩ']} | {s['no vowel']} |"
    )


def context(word: str, k: int) -> str:
    def kind(ch):
        if unicodedata.category(ch) == "Mn":
            return "´"
        return "V" if ch in VOWELS else "C"

    left = "".join(kind(c) for c in word[max(0, k - 2) : k])
    right = "".join(kind(c) for c in word[k : k + 2])
    return f"{left}-{right}"


def differences(breaks_of, words, reference, limit=12):
    extra, missing = collections.defaultdict(list), collections.defaultdict(list)
    for word in words:
        got, want = set(breaks_of(word)), set(reference[word])
        for k in sorted(got - want):
            extra[context(word, k)].append(word)
        for k in sorted(want - got):
            missing[context(word, k)].append(word)
    return extra, missing


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("patterns", nargs="+", type=Path)
    parser.add_argument("--words", nargs="+", type=Path, default=[BUILD / "public-words.txt"])
    parser.add_argument("--exclude", nargs="+", type=Path, default=[], help="leave out the words of these lists")
    parser.add_argument("--out", type=Path, default=BUILD / "pattern-comparison.md")
    parser.add_argument("--seed", type=int, default=1)
    args = parser.parse_args()

    missing = [str(p) for p in args.words + args.exclude if not p.exists()]
    if missing:
        sys.exit(f"no such word list: {', '.join(missing)} (python3 tools/scriptorium.py words writes the public one)")
    h = Hyphenator()
    excluded = set(read_words(args.exclude)) if args.exclude else set()
    sets = {path.stem: [w for w in read_words([path]) if w not in excluded] for path in args.words}
    everything = sorted({w for ws in sets.values() for w in ws})
    reference = {w: h.word_breaks(w) for w in everything}
    files = {}
    for path in args.patterns:
        label = path.name if path.name not in {p.name for p in args.patterns if p != path} else str(path)
        p = Patterns.load(path)
        files[label] = p
        if p.exceptions:
            files[f"{label}, patterns only (hypher)"] = Patterns.load(path, exceptions=False)
    at_min = {name: limited(p, reference) for name, p in files.items()}

    out = ["# Pattern files compared\n"]
    out.append(
        "Columns: words hyphenated exactly as the rules do; the same, with the rules held to the file's own "
        "minimums; share of the file's breaks the rules also make; "
        "share of the rules' breaks the file finds; breaks per word; words with a break before a combining mark, "
        "a break inside ⲟⲩ, or a piece with no vowel (these three do not depend on the rules).\n"
    )
    out.append("| File | Same as rules | Same at its minimums | Breaks the rules make | Rules' breaks found | Breaks/word | Before a mark | Inside ⲟⲩ | No vowel |")
    out.append("|---|---|---|---|---|---|---|---|---|")
    out.append(row("rules (reference)", measure("rules", lambda w: reference[w], everything, reference)))
    for name, p in files.items():
        size = f"{len(p)} patterns" + (f", {len(p.exceptions)} exceptions" if p.exceptions else "")
        mins = f"minimums {p.left}/{p.right}" + (f", words of {p.shortest}+" if p.shortest else "")
        out.append(row(f"{name} ({size}; {mins})", measure(name, p.word_breaks, everything, reference, at_min[name])))
    out.append("")
    if excluded:
        out.append(f"Left out: the {len(excluded):,} words of {', '.join(p.name for p in args.exclude)}.\n")
    for set_name, ws in sets.items():
        has_mark = {w: any(unicodedata.category(c) == "Mn" for c in w) for w in ws}
        with_marks = [w for w in ws if has_mark[w]]
        without = [w for w in ws if not has_mark[w]]
        out.append(f"### {set_name} ({len(ws):,} words, {len(with_marks):,} of them with a mark)\n")
        out.append("| File | Same as rules | Same at its minimums | Breaks the rules make | Rules' breaks found | Breaks/word | Before a mark | Inside ⲟⲩ | No vowel |")
        out.append("|---|---|---|---|---|---|---|---|---|")
        for name, p in files.items():
            out.append(row(name, measure(name, p.word_breaks, ws, reference, at_min[name])))
            if with_marks and without:
                out.append(row(f"{name}, words without a mark", measure(name, p.word_breaks, without, reference, at_min[name])))
                out.append(row(f"{name}, words with a mark", measure(name, p.word_breaks, with_marks, reference, at_min[name])))
        out.append("")

    rng = random.Random(args.seed)
    shuffled = list(everything)
    rng.shuffle(shuffled)
    cut = len(shuffled) * 9 // 10
    train, test = sorted(shuffled[:cut]), sorted(shuffled[cut:])
    with tempfile.TemporaryDirectory() as tmp:
        learned = Patterns(guard_marks(run_patgen({w: reference[w] for w in train}, LEVELS, Path(tmp)), train))
    s_train = measure("train", learned.word_breaks, train, reference)
    s_test = measure("test", learned.word_breaks, test, reference)
    out.append(f"## Learned from 90% of the words, tried on the other 10% ({len(test):,} words)\n")
    out.append("| Words | Same as rules | Same at its minimums | Breaks the rules make | Rules' breaks found | Breaks/word | Before a mark | Inside ⲟⲩ | No vowel |")
    out.append("|---|---|---|---|---|---|---|---|---|")
    out.append(row(f"seen ({len(learned)} patterns)", s_train))
    out.append(row("unseen", s_test))
    out.append("")
    wrong = [(w, marked(w, reference[w]), learned.hyphenate(w)) for w in test if learned.word_breaks(w) != reference[w]]
    out.append(f"Unseen words that differ ({len(wrong)}), a sample:\n")
    for w, want, got in rng.sample(wrong, min(30, len(wrong))):
        out.append(f"- rules {want}, patterns {got}")
    out.append("")

    for name, p in files.items():
        extra, missing = differences(p.word_breaks, everything, at_min[name])
        out.append(f"## {name}: where it differs from the rules held to its minimums\n")
        out.append("Breaks it makes that the rules do not, by the letters around the break (C consonant, V vowel, ´ mark):\n")
        for ctx, ws in sorted(extra.items(), key=lambda kv: -len(kv[1]))[:10]:
            sample = ", ".join(p.hyphenate(w) for w in rng.sample(ws, min(5, len(ws))))
            out.append(f"- {ctx}: {len(ws):,} — {sample}")
        out.append("\nBreaks the rules make that it misses:\n")
        for ctx, ws in sorted(missing.items(), key=lambda kv: -len(kv[1]))[:10]:
            sample = ", ".join(f"{p.hyphenate(w)} (rules {marked(w, at_min[name][w])})" for w in rng.sample(ws, min(3, len(ws))))
            out.append(f"- {ctx}: {len(ws):,} — {sample}")
        out.append("")

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"{args.out}")


if __name__ == "__main__":
    main()
