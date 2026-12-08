# Coptic hyphenation

Rules for dividing Coptic words at the end of a line, written down as a
specification, kept as data, and turned into the TeX pattern file that TeX,
Typst and other software use to hyphenate.

**Status: version 1, work in progress.** The list of consonant pairs that stay
together has been rebuilt from nothing, including the pairs whose answer
depends on the word (ⲥⲧ and ⲥⲕ aside), and the first rules that look at the
whole word are in.
[SPEC.md](SPEC.md) describes the rules, the problems found so far and the
decisions still open; [NOTES.md](NOTES.md) records how each decision was made,
what was measured and what to do next. The generator below writes a pattern
file, but none is published yet.

## Layout

| Path | What it is |
|---|---|
| [`SPEC.md`](SPEC.md) | The specification: text model, rules, known problems, open decisions, evidence |
| [`rules/coptic.toml`](rules/coptic.toml) | The rules as data: vowels, syllabic units, prefixes, onset clusters, minimums |
| [`coptic_hyphenation/`](coptic_hyphenation) | The reference implementation, which carries out the rules exactly as written |
| [`tests/cases.txt`](tests/cases.txt) | Words written out the way they must break, one per line |
| [`coptic_hyphenation/generate.py`](coptic_hyphenation/generate.py) | Writes `hyph-cop.tex`: patterns learned by patgen from a word list hyphenated by the reference |
| [`coptic_hyphenation/liang.py`](coptic_hyphenation/liang.py) | Applies any TeX pattern file to words, the way TeX does, to check one |
| [`tools/`](tools) | Fetches the Coptic SCRIPTORIUM corpora and builds the public word list, the review table for onset pairs, the pattern-file comparison and the LuaTeX check (see [NOTES.md](NOTES.md#tools)) |
| [`NOTES.md`](NOTES.md) | Working notes: decisions in order, the method, measurements, next steps |

## Use

Python 3.11 or later, no other dependencies.

```bash
python3 -m unittest discover -s tests
```

```bash
echo "ⲡⲓⲭⲣⲓⲥⲧⲟⲥ ⲙ̀ⲫⲣⲏϯ" | python3 -m coptic_hyphenation
```

That prints `ⲡⲓ-ⲭⲣⲓ-ⲥⲧⲟⲥ ⲙ̀-ⲫⲣⲏϯ`; `--mark soft` puts U+00AD SOFT HYPHEN at
each break instead.

```bash
python3 -m coptic_hyphenation.generate words.txt -o build/hyph-cop.tex
```

That needs `patgen` (TeX Live). It reads any number of word lists, hyphenates
every word with the reference, learns patterns from them, adds one for each
combining mark that forbids a break before it in any word, and checks that the
patterns break every one of those words the same way. The patterns are exact
only on the words they were learned from, so the larger the word list, the
better they do on other words. The published file is learned from the words of
Coptic SCRIPTORIUM:

```bash
python3 tools/scriptorium.py fetch
python3 tools/scriptorium.py words
python3 -m coptic_hyphenation.generate build/public-words.txt -o build/hyph-cop.tex
python3 tools/luatex_check.py build/hyph-cop.tex build/public-words.txt
```

## Where the output goes

The pattern file, `hyph-cop.tex`, will be generated from the rules and never
edited by hand. It is meant for:

- [tex-hyphen](https://github.com/hyphenation/tex-hyphen), the hyphenation
  patterns of TeX Live and MiKTeX, replacing the Coptic patterns Claudio
  Beccari wrote in 2004;
- [hypher](https://github.com/typst/hypher), the hyphenation library of
  [Typst](https://typst.app), which copies tex-hyphen's files;
- applications that bundle a copy.

## Licence

MIT, see [LICENSE](LICENSE).
