"""Build build/onsets.md (python3 tools/onset_candidates.py), the table the
onset list is decided from.

For every pair of consonants that the onset rule decides (the last two of a run
of consonants between two vowels), it shows how the pair sits in real words,
from the morpheme divisions of the Coptic SCRIPTORIUM corpora fetched by
scriptorium.py:

  inside   both consonants inside one morpheme, not at its start (ⲕⲩⲡⲣⲟⲥ)
  opens    the pair is the first two letters of a morpheme (ⲁⲩ+ϭⲣⲟ)
  lone     the first consonant is a morpheme by itself (ⲉ+ⲫ+ⲣⲁⲛ, ⲁ+ϥ+ⲧⲏⲥ)
  ends     the first consonant ends a longer morpheme (ⲉⲧ+ⲣⲏⲧ)

It proposes a call for each pair from where the morphemes divide (see PROPOSAL
below). With --words LIST, a word list of your own, it also counts the words of
the list whose breaks each pair changes, and the list's own cases can decide the
proposal.
"""

import argparse
import collections
import dataclasses
import sys
import tomllib
import unicodedata
from pathlib import Path

from scriptorium import BUILD, REVIEW, ROOT, SCRIPTORIUM, Morph, corpus_groups

sys.path.insert(0, str(ROOT))

from coptic_hyphenation import Hyphenator, load, units  # noqa: E402
from coptic_hyphenation.rules import DEFAULT_RULES  # noqa: E402

POS_NAMES = {
    "ART": "article",
    "PPOS": "possessive article",
    "PPERS": "subject pronoun",
    "PPERO": "object pronoun",
    "PREP": "preposition",
    "CREL": "relative",
    "CCIRC": "circumstantial",
    "CPRET": "preterite",
    "APST": "past auxiliary",
    "N": "noun",
    "V": "verb",
    "NPROP": "name",
    "CONJ": "conjunction",
    "VSTAT": "stative verb",
    "ADV": "adverb",
    "ACAUS": "causative",
    "ACONJ": "conjunctive",
    "NEG": "negation",
    "ANEGOPT": "negative optative",
}


def medial_pairs(h: Hyphenator, us: list[str]):
    lower = [u.lower() for u in us]
    kinds = [h.kind(u) for u in lower]
    i = 0
    while i < len(us):
        if kinds[i] != "consonant":
            i += 1
            continue
        end = i
        while end < len(us) and kinds[end] == "consonant":
            end += 1
        if i > 0 and end < len(us) and end - i >= 2:
            yield end - 2, lower[end - 2] + lower[end - 1]
        i = end


SONORANTS = set("ⲗⲣⲙⲛ")
STOPS = set("ⲡⲧⲕϭϫⲫⲑⲭⲃⲅⲇ")
SHAPES = {
    "rising": "a consonant before ⲗ, ⲣ, ⲙ or ⲛ (ⲡⲣ, ⲭⲣ, ⲥⲙ)",
    "s+stop": "ⲥ or ϣ before a stop (ⲥⲧ, ⲥⲕ, ϣⲧ)",
    "other": "anything else: two stops, a sonorant first, two of a kind (ⲕⲧ, ⲣⲭ, ⲛⲧ, ⲗⲗ)",
}


def shape(pair: str) -> str:
    a, b = pair[0], pair[1]
    if a == b:
        return "other"
    if b in SONORANTS and a not in SONORANTS:
        return "rising"
    if a in "ⲥϣ" and b in STOPS:
        return "s+stop"
    return "other"


VOWELS = set("ⲁⲉⲏⲓⲟⲩⲱ")
GREEK_ONSETS = set(
    "ⲃⲇ ⲃⲗ ⲃⲣ ⲅⲗ ⲅⲛ ⲅⲣ ⲇⲙ ⲇⲛ ⲇⲣ ⲑⲗ ⲑⲛ ⲑⲣ ⲕⲗ ⲕⲙ ⲕⲛ ⲕⲣ ⲕⲧ ⲙⲛ ⲡⲗ ⲡⲛ ⲡⲣ ⲡⲧ ⲥⲃ ⲥⲑ ⲥⲕ ⲥⲙ ⲥⲡ ⲥⲧ ⲥⲫ ⲥⲭ ⲧⲗ ⲧⲙ ⲧⲣ "
    "ⲫⲑ ⲫⲗ ⲫⲣ ⲭⲑ ⲭⲗ ⲭⲛ ⲭⲣ".split()
)
COMPOUND_PREFIXES = ["ⲙⲉⲧ", "ⲙⲉⲑ", "ⲣⲉϥ", "ⲁⲧ", "ⲁⲑ", "ϫⲓⲛ", "ϭⲓⲛ", "ⲉⲣ", "ϭⲓ", "ϯ", "ϣⲉⲡ", "ⲙⲁⲓ", "ⲣⲉⲙ", "ϫⲉⲙ"]
DEASPIRATED = {"ⲑ": "ⲧ", "ⲫ": "ⲡ", "ⲭ": "ⲕ"}
PROPOSAL = """\
The proposal comes from where Coptic SCRIPTORIUM divides the morphemes. For every place the pair is the last
two consonants between two vowels, and where the choice changes the word's breaks under the current rules
(so places the prefixes or syllabic units already decide do not count), one of the two choices breaks in
the right place:

- a morpheme boundary right before the pair: *together* (ⲁⲩ+ϭⲣⲟ);
- a boundary between its two letters: *apart* (ⲉⲧ+ⲣⲏⲧ), except that a lone article goes with what follows
  and a lone subject pronoun with what precedes, as decided; other lone letters, and prepositions the
  liturgical books write as separate words, count for neither;
- inside a Greek morpheme: *together* if a Greek word can begin with the pair (κτίζω, φθόνος), else *apart*;
- inside a native morpheme: where a common compound prefix ends ({prefixes}), as at a boundary; else
  where the morpheme splits into two that occur on their own (ⲉ+ϩⲣⲏⲓ), if only one choice does that; else
  *apart* if the pair is the whole run of consonants (ⲙⲉⲥ-ⲧⲉ), and neither if the run is longer.

The counts are given twice: over the words of the word list that also occur in Coptic SCRIPTORIUM
({matched:,} of {words:,}, matched without marks, so the list's jinkims are kept), and over all of Coptic
SCRIPTORIUM. The list's count decides when it has at least 10 cases, otherwise Coptic SCRIPTORIUM's. **together** when at
least 75% of the cases want it, **apart** at 25% or less, **depends** in between (these need a rule that
looks at the word, not a bare pair), **few** under 5 cases (stays apart).
"""


def strip_marks(text: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", text.lower()) if unicodedata.category(c) != "Mn")


class Judge:
    def __init__(self, groups):
        self.native = collections.Counter(m.text.lower() for g in groups for m in g if not m.greek)

    def attested(self, text: str) -> bool:
        if self.native[text] >= 3:
            return True
        return text[:1] in DEASPIRATED and self.native[DEASPIRATED[text[0]] + text[1:]] >= 3

    def compound_cuts(self, text: str, pos: int = 0) -> list[int]:
        for prefix in sorted(COMPOUND_PREFIXES, key=len, reverse=True):
            after = pos + len(prefix)
            if text.startswith(prefix, pos) and len(text) - after >= 2:
                deeper = self.compound_cuts(text, after)
                if deeper:
                    return [after] + deeper
                if self.attested(text[after:]):
                    return [after]
        return []

    def verdict(self, morphs: list[Morph], a: int, run: int) -> str | None:
        owner, starts, pos = [], [], 0
        for index, m in enumerate(morphs):
            starts.append(pos)
            pos += len(m.text)
            owner += [index] * len(m.text)
        ma, mb = owner[a], owner[a + 1]
        if ma != mb:
            m = morphs[ma]
            kind = name(m.pos)
            if len(m.text) == 1:
                return {"article": "T", "subject pronoun": "A"}.get(kind)
            return None if kind == "preposition" else "A"
        m = morphs[ma]
        text, offset = m.text.lower(), a - starts[ma]
        if offset == 0:
            return "T"
        if m.greek:
            return "T" if text[offset : offset + 2] in GREEK_ONSETS else "A"
        cuts = self.compound_cuts(text)
        if offset in cuts:
            return "T"
        if offset + 1 in cuts:
            return "A"
        before = self.attested(text[:offset]) and self.attested(text[offset:])
        inside = self.attested(text[: offset + 1]) and self.attested(text[offset + 1 :])
        if before != inside:
            return "T" if before else "A"
        return "A" if run == 2 and not before else None


def runs_with_pairs(h: Hyphenator, us: list[str]):
    kinds = [h.kind(u.lower()) for u in us]
    i = 0
    while i < len(us):
        if kinds[i] != "consonant":
            i += 1
            continue
        end = i
        while end < len(us) and kinds[end] == "consonant":
            end += 1
        if i > 0 and end < len(us) and end - i >= 2:
            yield end - 2, end - i
        i = end


class Toggle:
    """Whether adding or removing one pair changes a word's breaks under the current rules."""

    def __init__(self, rules):
        self.rules, self.cache = rules, {}

    def hyphenators(self, pair):
        if pair not in self.cache:
            self.cache[pair] = (
                Hyphenator(dataclasses.replace(self.rules, onsets=self.rules.onsets | {pair})),
                Hyphenator(dataclasses.replace(self.rules, onsets=self.rules.onsets - {pair})),
            )
        return self.cache[pair]

    def matters(self, pair, us):
        together, apart = self.hyphenators(pair)
        return together.unit_breaks(us) != apart.unit_breaks(us)


def proposal(scriptorium, listed):
    t, a = listed if sum(listed) >= 10 else scriptorium if sum(scriptorium) >= 10 else (
        scriptorium[0] + listed[0],
        scriptorium[1] + listed[1],
    )
    if t + a < 5:
        return "few", None
    share = t / (t + a)
    return ("together" if share >= 0.75 else "apart" if share <= 0.25 else "depends"), share


def is_marked(pair: str) -> bool:
    return any(len(u) > 1 for u in units(pair))


def name(pos: str) -> str:
    return POS_NAMES.get(pos, pos)


def classify(h: Hyphenator, morphs: list[Morph]):
    us, owner, starts = [], [], []
    for index, m in enumerate(morphs):
        starts.append(len(us))
        for u in units(m.text):
            us.append(u)
            owner.append(index)
    for a, pair in medial_pairs(h, us):
        if is_marked(pair):
            yield pair, "marked", "", us
            continue
        ma, mb = owner[a], owner[a + 1]
        if ma == mb:
            m = morphs[ma]
            if starts[ma] == a:
                yield pair, "opens", name(m.pos), morphs
            else:
                yield pair, "inside", "Greek" if m.greek else "", morphs
        else:
            length = len(units(morphs[ma].text))
            yield pair, "lone" if length == 1 else "ends", name(morphs[ma].pos), morphs


def shown(morphs) -> str:
    if isinstance(morphs[0], Morph):
        return "+".join(m.text.lower() for m in morphs)
    return "".join(morphs).lower()


def list_counts(words_path: Path, rules):
    words = [w for w in words_path.read_text(encoding="utf-8").split("\n") if w]
    listed = set(rules.onsets)
    cache = {}

    def hyphenator(onsets):
        key = frozenset(onsets)
        if key not in cache:
            cache[key] = Hyphenator(dataclasses.replace(rules, onsets=key))
        return cache[key]

    base = hyphenator(listed)
    counts, marked = collections.Counter(), collections.Counter()
    for w in words:
        for _, pair in medial_pairs(base, units(w)):
            if is_marked(pair):
                marked[pair] += 1
            elif hyphenator(listed | {pair}).word_breaks(w) != hyphenator(listed - {pair}).word_breaks(w):
                counts[pair] += 1
    return counts, marked, len(words)


def cell(stats, examples, key, limit=2):
    total = sum(stats.values())
    if not total:
        return ""
    parts = []
    for sub, n in stats.most_common():
        ex = ", ".join(e for e, _ in examples[sub].most_common(limit))
        label = f"{sub} {n}" if sub else f"{n}"
        parts.append(f"{label}: {ex}")
    if key == "inside":
        greek = stats.get("Greek", 0)
        head = f"{total}" + (f" ({greek} Greek)" if greek else "")
        ex = ", ".join(e for sub in stats for e, _ in examples[sub].most_common(limit))
        return f"{head}: {ex}"
    return "; ".join(parts[:3])


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--scriptorium", type=Path, default=SCRIPTORIUM)
    parser.add_argument("--words", type=Path, help="a word list of your own, one word per line")
    parser.add_argument("--out", type=Path, default=BUILD / "onsets.md")
    parser.add_argument("--min", type=int, default=5, help="smallest count that earns a row")
    args = parser.parse_args()

    rules = load()
    h = Hyphenator(rules)
    classes = ("inside", "opens", "lone", "ends")
    stats = collections.defaultdict(lambda: {c: collections.Counter() for c in classes})
    examples = collections.defaultdict(lambda: {c: collections.defaultdict(collections.Counter) for c in classes})
    marked = collections.Counter()
    category = collections.defaultdict(collections.Counter)
    category_examples = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))
    all_groups = list(corpus_groups(args.scriptorium, REVIEW))
    groups = len(all_groups)
    judge = Judge(all_groups)
    toggle = Toggle(rules)
    votes = collections.defaultdict(lambda: [0, 0])
    divisions = collections.defaultdict(collections.Counter)
    for morphs in all_groups:
        letters = "".join(m.text.lower() for m in morphs)
        divisions[strip_marks(letters)][tuple(Morph(strip_marks(m.text), m.pos, m.greek) for m in morphs)] += 1
        us = units(letters)
        if len(us) == len(letters):
            for a, run in runs_with_pairs(h, us):
                pair = letters[a : a + 2]
                v = judge.verdict(morphs, a, run)
                if v and toggle.matters(pair, us):
                    votes[pair][v == "A"] += 1
    for morphs in all_groups:
        for pair, kind, sub, where in classify(h, morphs):
            if kind == "marked":
                marked[pair] += 1
                continue
            stats[pair][kind][sub] += 1
            examples[pair][kind][sub][shown(where)] += 1
            if kind == "lone":
                category[sub][pair] += 1
                category_examples[sub][pair][shown(where)] += 1

    private, private_marked, word_count = ({}, collections.Counter(), 0)
    private_votes, matched = collections.defaultdict(lambda: [0, 0]), 0
    if args.words and args.words.exists():
        private, private_marked, word_count = list_counts(args.words, rules)
        for w in args.words.read_text(encoding="utf-8").split():
            division = divisions.get(strip_marks(w))
            us = units(w)
            if not division or len(us) != len(strip_marks(w)):
                continue
            matched += 1
            morphs = list(division.most_common(1)[0][0])
            for a, run in runs_with_pairs(h, us):
                pair = (us[a] + us[a + 1]).lower()
                if is_marked(pair):
                    continue
                v = judge.verdict(morphs, a, run)
                if v and toggle.matters(pair, us):
                    private_votes[pair][v == "A"] += 1
    else:
        args.words = None
    out_path = args.out

    def corpus_total(pair):
        return sum(sum(c.values()) for c in stats[pair].values())

    pairs = set(stats) | set(private)
    rows = [p for p in pairs if not is_marked(p) and (corpus_total(p) >= args.min or private.get(p, 0) >= args.min)]
    calls = {p: proposal(votes[p], private_votes[p]) for p in rows}
    order = {"together": 0, "depends": 1, "apart": 2, "few": 3}
    rows.sort(key=lambda p: (order[calls[p][0]], -private.get(p, 0), -corpus_total(p), p))
    rules_file = tomllib.loads(DEFAULT_RULES.read_text(encoding="utf-8"))
    def now(entry):
        status = entry.get("status", "")
        if "only_in" in entry:
            return status + ", only in named stems"
        if "not_in" in entry:
            return status + ", with exceptions"
        return status

    listed = {pair: now(entry) for entry in rules_file.get("onsets", []) for pair in entry["pairs"]}
    listed |= {pair: "apart, " + entry.get("status", "") for entry in rules_file.get("apart", []) for pair in entry["pairs"]}

    commit = (args.scriptorium / "COMMIT").read_text().strip() if (args.scriptorium / "COMMIT").exists() else "unknown"
    out = []
    out.append("# Onset candidates\n")
    out.append(
        "Generated by `tools/onset_candidates.py`; do not edit it by hand. "
        "Decisions go into coptic-hyphenation's `rules/coptic.toml`, and the table is generated again.\n"
    )
    out.append("## What the table shows\n")
    out.append(
        "Where two or more consonants stand between two vowels, the onset rule decides one thing: does the next "
        "syllable take the last two consonants (**together**) or only the last one (**apart**)? Each row is one such "
        "pair. The columns say how the pair sits in real words, using the morpheme divisions of Coptic "
        "SCRIPTORIUM (`+` marks a division between morphemes):\n"
    )
    out.append("- **Inside a morpheme**: both letters inside one stem, as in Greek ⲕⲩⲡⲣⲟⲥ. This is the case the onset rule is really about.")
    out.append("- **Opens a morpheme**: the stem begins with the pair, as in ⲁⲩ+ϭⲣⲟ. *Together* breaks at the morpheme boundary (ⲁⲩ-ϭⲣⲟ).")
    out.append(
        "- **Lone letter + morpheme**: the first consonant is a morpheme by itself, an article or a pronoun, as in "
        "ⲉ+ⲫ+ⲣⲁⲛ or ⲁ+ϥ+ⲧⲏⲥ. Both choices break at a morpheme boundary; the question is which side the lone letter "
        "belongs to. *Together* keeps it with what follows (ⲙ̀-ⲫⲣⲏϯ), *apart* with what precedes (ⲁϥ-ⲧⲏⲥ)."
    )
    out.append("- **Ends a morpheme**: the first consonant ends a longer prefix, as in ⲉⲧ+ⲣⲏⲧ. *Apart* breaks at the boundary (ⲉⲧ-ⲣⲏⲧ); *together* splits the prefix.\n")
    out.append(
        "**Shape** groups the pairs by sound, so that whole groups can be settled at once: "
        + "; ".join(f"*{k}*, {v}" for k, v in SHAPES.items())
        + ". Most real onsets have one of the first two shapes. The third holds a few (Greek ⲕⲧ, ⲫⲑ, ⲙⲛ as in "
        "κτίζω, φθόνος, μνῆμα; the Coptic stem ⲕⲧⲟ) beside many pairs that begin no syllable (ⲣⲭ, ⲛⲧ, ⲗⲗ).\n"
    )
    out.append(
        "Labels such as *article* and *subject pronoun* are Coptic SCRIPTORIUM's part-of-speech tags in plain words; "
        "tags without a plain name are shown as they are. **Now** shows the pair's status in the rules file today: on the onset list (for every word, with exceptions, or only in named stems), or decided apart."
        + (
            f" **List words** counts the distinct words of the word list ({word_count:,} words) whose "
            "breaks change with this one decision."
            if args.words
            else ""
        )
        + "\n"
    )
    out.append(
        f"Source: Coptic SCRIPTORIUM corpora (github.com/CopticScriptorium/corpora, commit `{commit[:12]}`, "
        f"CC-BY 4.0): the Bohairic New Testament, the Life of Shenoute, Habakkuk and Jonah, {groups:,} written words. "
        "The New Testament text has no jinkims, so some of its pairs would be split by a syllabic ⲙ̀ or ⲛ̀ in a text "
        "that writes them. These editions also join a preposition to its noun (ϧⲉⲛ+ⲛⲏ), which the liturgical books "
        "write as two words, so the *preposition* counts under *Ends a morpheme* mostly do not arise in "
        "the liturgical books. A pair left without a decision stays *apart*.\n"
    )

    decided = tomllib.loads(DEFAULT_RULES.read_text(encoding="utf-8")).get("lone_letters", {})
    out.append("## First: the lone letters\n")
    out.append(
        "These are decided once for every pair, not pair by pair: does a consonant that is a morpheme by itself go "
        "with what follows or with what precedes? Decisions come from `[lone_letters]` in the rules file. A pair "
        "whose lone-letter kind is decided needs no row of its own for that reading, only for its other readings.\n"
    )
    out.append("| Lone letter | Occurrences | Most frequent pairs | Decided |")
    out.append("|---|---|---|---|")
    for sub, counter in sorted(category.items(), key=lambda kv: -sum(kv[1].values())):
        total = sum(counter.values())
        if total < args.min:
            continue
        top = "; ".join(
            f"{p} {n} ({', '.join(e for e, _ in category_examples[sub][p].most_common(1))})"
            for p, n in counter.most_common(5)
        )
        out.append(f"| {sub} | {total} | {top} | {decided.get(sub, '')} |")
    out.append("")

    out.append(f"## The pairs ({len(rows)} with a count of at least {args.min})\n")
    by_shape = collections.Counter(shape(p) for p in rows)
    out.append("By shape: " + ", ".join(f"{k} {by_shape[k]}" for k in SHAPES) + ".\n")
    proposal_text = PROPOSAL.format(prefixes=", ".join(COMPOUND_PREFIXES), matched=matched, words=word_count)
    if not args.words:
        proposal_text = proposal_text.split("The counts are given twice")[0] + (
            "**together** when at least 75% of the cases want it, **apart** at 25% or less, **depends** in between "
            "(these need a rule that looks at the word, not a bare pair), **few** under 5 cases (stays apart).\n"
        )
    out.append(proposal_text)
    by_call = collections.Counter(calls[p][0] for p in rows)
    out.append("Proposed: " + ", ".join(f"{k} {by_call[k]}" for k in order) + ".\n")
    private_column = ["List words"] if args.words else []
    proposal_columns = ["Proposal"] + (["List together:apart"] if args.words else []) + ["Scriptorium together:apart"]
    header = ["Pair", "Shape", "Now"] + private_column + proposal_columns + ["Inside a morpheme", "Opens a morpheme", "Lone letter + morpheme", "Ends a morpheme"]
    out.append("| " + " | ".join(header) + " |")
    out.append("|" + "---|" * len(header))
    for p in rows:
        s, e = stats[p], examples[p]
        cells = [p, shape(p), listed.get(p, "")] + ([str(private.get(p, ""))] if args.words else [])
        call, share = calls[p]
        cells.append(call + (f" {share:.0%}" if share is not None else ""))
        if args.words:
            cells.append("{}:{}".format(*private_votes[p]))
        cells.append("{}:{}".format(*votes[p]))
        cells += [cell(s[k], e[k], k) for k in ("inside", "opens", "lone", "ends")]
        out.append("| " + " | ".join(cells) + " |")
    out.append("")
    if marked or private_marked:
        out.append("## Pairs with a marked consonant\n")
        out.append(
            "A consonant carrying a mark is never part of a listed pair, so these are not rows here. With a jinkim "
            "(ϣ̀ⲧ) they belong to decision D2, with an overline (ⲡ︦ⲛ︦, an abbreviation) to D5.\n"
        )
        if private_marked:
            out.append("- In the word list (distinct words): " + ", ".join(f"{p} {n}" for p, n in private_marked.most_common(12)) + ".")
        if marked:
            out.append("- In Coptic SCRIPTORIUM (occurrences): " + ", ".join(f"{p} {n}" for p, n in marked.most_common(12)) + ".")
        out.append("")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(out), encoding="utf-8")
    print(f"{out_path}: {len(rows)} pairs from {groups} written words")


if __name__ == "__main__":
    main()
