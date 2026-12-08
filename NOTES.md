# Working notes

For whoever continues this work. [SPEC.md](SPEC.md) is the standard: the
rules, the known problems (section 6), the open decisions (section 7) and the
evidence (section 8). This file is the record behind it: how each decision was
reached, what was measured, and what comes next. Keep both current in the same
change as the work.

## Ground rules

- **Content decisions are the maintainer's**: which pairs are onsets, whether a
  letter is a syllable, any change to where the rules break. Propose with
  examples and the cost (the words that change, better and worse), and let the
  maintainer decide. SPEC.md section 7 lists the decisions still open.
- Change `rules/coptic.toml` and SPEC.md together, and pin the new behaviour in
  `tests/cases.txt`. A generated file (`hyph-cop.tex`, the review table) is never
  edited by hand.
- `python3 -m unittest discover -s tests` passes before a change goes in.
- Coptic SCRIPTORIUM is CC-BY 4.0: keep the attribution wherever its words are
  used.
- Coptic Compass's dictionary data is "subject to specific academic rights":
  evidence only. Nothing derived from it goes into this repository without its
  authors' consent.
- **The private corpus is not available.** Most rule decisions below were
  measured on a private corpus of Bohairic liturgical texts and a Bohairic
  Bible (58,049 distinct words; 55,641 once lowercased, 20,888 of them with a
  mark). Its counts are recorded here as "private words"; none of its text may
  be added. Measure new work on the public word list instead.

## Tools

Everything writes to `build/`, which git ignores.

| Command | What it does |
|---|---|
| `python3 tools/scriptorium.py fetch` | Downloads ten Bohairic corpora of Coptic SCRIPTORIUM into `build/scriptorium/`, pinned to commit `6fb51458e715` (the one the decisions were counted on; `--commit latest` for the newest) |
| `python3 tools/scriptorium.py words` | Writes `build/public-words.txt`, every distinct written word of those corpora (65,723, 1,720 with a mark): the list the published file is learned from |
| `python3 tools/onset_candidates.py` | Writes `build/onsets.md`, the review table the onset pairs are decided from (method below); `--words LIST` adds counts from a word list of your own |
| `python3 -m coptic_hyphenation.generate build/public-words.txt -o build/hyph-cop.tex` | Learns the pattern file with patgen and checks it reproduces the rules on every word it was learned from |
| `python3 tools/compare_patterns.py FILE.tex ... [--words LIST ...] [--exclude LIST ...]` | Measures pattern files against the rules, with and without the words that carry a mark, and relearns from 90% to test on 10%; `--exclude` measures only words a file never saw |
| `python3 tools/luatex_check.py FILE.tex LIST ...` | Loads the file into LuaTeX and checks it breaks every word as `liang.py` says |

The generator and `compare_patterns.py` need `patgen`, the check needs
`luatex`; both come with TeX Live.

The review table reads only four corpora (the New Testament, the Life of
Shenoute, Habakkuk, Jonah: `REVIEW` in `tools/scriptorium.py`). Adding one there
changes every count the decisions were made from. The word list reads all ten,
in their TT version where there is one, because only TT keeps an edition's
jinkims and overlines; the New and Old Testament have none in any version.

## What a public-only run does not reproduce

- **The review table's proposals.** When the decisions were made, the table
  also counted the private words, and their count decided a pair wherever it
  had 10 or more cases. On Coptic SCRIPTORIUM alone, 21 of the 268 pairs come
  out differently, 14 of them already decided: ⲙⲗ, ⲙⲙ and ⲙⲡ, decided apart,
  come out together, and ⲥⲧ (pinned) comes out together where it came out
  "depends". The **Now** column shows each decision; a proposal that disagrees
  with it is no reason on its own to reopen it.
- **The "private words" counts** below. Compare a change on
  `build/public-words.txt` before and after instead.

## How the onset pairs were decided

The review table (`tools/onset_candidates.py`, its PROPOSAL text explains the
details) looks at every place a pair is the last two consonants of a run between
two vowels, and judges it against Coptic SCRIPTORIUM's morpheme divisions: a
morpheme boundary before the pair votes *together*, one between its letters
*apart* (a lone article goes with what follows, a lone subject pronoun with what
precedes). Only places where the pair changes the word's breaks under the
current rules count. At least 75% together: **together**; 25% or less:
**apart**; in between: **depends**, which needs a rule that looks at the word;
under 5 cases: **few**, which stays apart.

For a pair that depends, the words it changes were grouped by the letters
around it, the native stems among them checked in Coptic Compass (evidence
only), and an exception list written: `not_in` (words or word parts where the
pair is apart) or `only_in` (the only ones where it is together). Then every
exception list was checked for what it blocks. Three blocked good words at
first and were narrowed (ⲙⲉⲧ-ⲁ-ⲥⲑⲉ-ⲛⲏⲥ by ⲧⲁⲥⲑ, ϣⲁ-ⲡϣⲱⲓ by ϣⲁⲡϣ, ⲙⲁ-ϭⲛⲉ-ϫⲱ
by ⲁϭⲛⲉ).

A rule change was measured with a copy of the reference carrying the candidate
rules, diffed over a word list: the words that change, a vote count per pair
broken down by reason (relative, compound ⲁⲧ+, opens a verb, native run, …), and
a score of each change against Coptic SCRIPTORIUM's boundaries. The "worse"
lists need reading: SCRIPTORIUM divides ⲛⲁ+ⲧϣϧⲱⲛⲧ in texts without the jinkim,
and calls untagged Greek words (ⲛⲏⲥⲧⲉⲩⲓⲛ, ⲇⲁⲙⲁⲥⲕⲟⲥ, ⲇⲓⲙⲏⲧⲣⲓⲟⲥ) native.

## Decisions, in order

**Version 1 rebuilt the onset list from nothing.** It started with only the six
pairs the starting cases need (ⲭⲣ ⲥⲧ ⲡⲛ ϣⲧ ⲥⲕ ⲫⲣ, `pinned`). Nothing of
Beccari's file is kept, so the licence does not credit him: do not reintroduce
his pairs.

**2026-11-20**
- A one-letter article (ⲡ ⲫ ⲧ ⲑ ϯ) goes with what follows, a one-letter subject
  pronoun with what precedes (D1 for lone letters). The article half is R3
  (`[articles]`): after a syllabic unit or a word-initial prefix, a run of
  consonants that begins with an article is not split (ⲙ̀-ⲫⲛⲟⲩϯ, ⲉ̀-ⲡϣⲱⲓ; it
  also keeps stem clusters whole, ⲟⲩ-ⲧϩⲉⲙⲕⲟ). It must stay a positional rule:
  adding ⲑⲙ and the like as onset pairs would split stems (ⲛ̀-ⲑⲙⲉ-ⲑⲙⲏⲓ). The
  pronoun half needs no code.
- ⲉ̀ is a syllabic unit, which also breaks ⲉ̀-ⲃⲟⲗ and the future ⲉϥ-ⲉ̀-ϣⲟⲡⲕ;
  both were seen and accepted.
- The plain preposition ⲉ is a prefix before ⲡ/ⲫ + consonant (`followed_by` in
  `[[prefix]]`), not before ⲧ/ⲑ, where unmarked ⲉⲧ-/ⲉⲑ- is the relative.
- ⲫⲣ stays pinned: dropping it made all 91 private words it touches worse
  (ϩⲓⲫ-ⲣⲏⲥ, ⲕⲁ-ⲧⲁⲫ-ⲣⲟ-ⲛⲓⲛ).
- ϯ follows the article rule too (ⲛ̀-ϯⲙⲉⲑ-ⲙⲏⲓ). It also catches the pronoun ϯ-
  and the verb ϯ (ⲉ̀-ϯⲛⲁϣⲉ, ⲉ̀-ϯϩⲁⲡ), which only lose the break after ϯ.
- ϣ̀ is a syllabic unit too, and **R6: no piece between breaks may be left
  without a vowel** (`[lone_consonants]`; ϯ counts as carrying one). A lone
  consonant joins what follows after a prefix or syllabic unit, otherwise what
  precedes. It repaired 1,248 private words, 448 of them broken by the ⲉ̀
  decision (ⲉⲣⲉ-ⲧⲉ-ⲛ-ⲉ̀-ϣⲱⲧ). When making a letter syllabic, count the lone
  consonants it leaves before and after. The test `NoLoneConsonants` checks the
  pinned words and 5,000 random strings (391 fail with the rule off).

**2026-11-22, the jinkim (D2 closed)**
- ⲓ̀ and ⲁ̀ are syllabic units too (ⲁϥ-ⲓ̀ⲛⲓ, ⲡⲉϥ-ⲁ̀-ϣⲁⲓ, ⲁ̀-ⲛⲟⲕ), at the cost of
  a Greek word whose first vowel carries the jinkim, ⲧⲁ̀-ⲣⲭⲏ (P4).
- On every other letter but the articles the jinkim is a plain mark
  (ⲙⲱⲩ̀-ⲥⲏⲥ, ⲥ̀ⲛⲟⲩϯ). "Every letter" was offered and not taken.
- ⲡ̀ ⲫ̀ ⲧ̀ ⲑ̀ (`[articles] with_jinkim`) carry a vowel (never lone); a break may
  fall before one, never after (ϫⲉⲙ-ⲡ̀ϣⲓⲛⲓ, ⲡ̀ϭⲟⲓⲥ unbroken). Making them
  syllabic like ⲙ̀ was offered and not taken. Together these changed 46 private
  words.

**2026-11-22, the onset pairs (D4) and the inner morphemes**
- 57 pairs together, in four groups in `rules/coptic.toml` (`[[onsets]]`
  `pairs = [...]` per group): article ⲡ ⲫ ⲧ + noun, ϯ + anything (all 19,
  including the pronoun ϯ "I"), native stem onsets, Greek onsets. ⲥⲧ ⲥⲕ stay
  pinned. Everything else apart.
- **ⲙⲉⲧ is always its own syllable**, before consonants and vowels (ϯ-ⲙⲉⲧ-ⲟⲩⲣⲟ),
  winning over the ϯ article rule (ⲛ̀-ϯ-ⲙⲉⲑ-ⲙⲏⲓ). It came from a rejected cost
  (ⲉϯⲙⲉⲧ-ⲣⲱⲙⲓ). Greek μετα- words and the like are `not_in` exceptions.
- New prefix features: `anywhere` (match inside the word), `only_after` (break
  after only), `not_in` (exception word parts, any prefix).
- Possessives ⲡⲉⲕ ⲡⲉϥ ⲡⲉⲥ ⲧⲉⲕ ⲧⲉϥ ⲧⲉⲥ ⲛⲉⲕ ⲛⲉϥ ⲛⲉⲥ: `anywhere`, `only_after`, before a
  consonant (`only_after` because ⲉⲧⲉϥ- is the relative + pronoun). A conjugation
  base + ⲕ/ⲥ at the word's start (ⲁⲕ ⲁⲥ ⲉⲕ ⲉⲥ ϣⲁⲕ ϣⲁⲥ ⲛⲁⲕ ⲛⲁⲥ ⲉⲧⲁⲕ ⲉⲧⲁⲥ). Built
  because ⲕⲗ ⲥⲃ ⲥϧ ⲥⲡ split possessives (ⲡⲉ-ⲕⲗⲁⲟⲥ) and lost ⲁⲕ-ⲗⲉⲥ; with them those
  four pairs cost nothing. 531 private words changed, 5 lost a break.

**2026-11-22, the first rules that look at the word** (all four approved as
proposed, with examples and costs):
1. The relative ⲉⲧ-/ⲉⲑ-: an `anywhere`, `only_after` prefix before a consonant;
   `not_in` ⲙⲉⲧ/ⲙⲉⲑ, ⲉⲑⲣ (the causative ⲉⲑⲣⲉ-: without it 256 private words broke
   ⲉⲑ-ⲣⲉϥ), and Πέτρος/πέτρα. 82 private words changed, 2 wrong (ⲛ̀-ⲥⲉⲧ-ⲫⲟⲓ, a
   rare ⲧⲉⲧⲛ-).
2. ⲁⲧ-/ⲁⲑ- "without": a word-start prefix before a consonant that applies again
   (next item); ⲁⲑ `not_in` ⲁⲑⲣ. As `anywhere` it failed (ϯ-ⲛⲁⲑ-ⲣⲉ, ϯ-ⲛⲁⲧ-ⲫⲱⲟⲩ).
   ⲛ̀-ⲁⲧ-ϣⲥⲁϫⲓ: ϣ- "can" goes with its verb (the maintainer's choice).
3. `again = true` on a word-start prefix: it also detaches right after a
   syllabic unit or another prefix, so prefixes chain (ⲙ̀-ⲡⲓ-ⲁⲧ-). On ⲡⲓ ⲛⲓ ⲟⲩ ϩⲁⲛ
   ⲫⲏ ⲛⲏ ⲡⲉⲛ ⲧⲉⲛ ⲛⲉⲛ ⲁⲧ ⲁⲑ; not ϯ (R3 keeps it with its noun after ⲛ̀) and not the
   conjugation bases or ⲉ. ⲟⲩ has `again_followed_by = ["consonant"]`. 1,077
   private words, about 8 wrong (ⲛⲉⲛ before a vowel that is ⲛⲉ + ⲛ…).
4. `[sonorants]`: in R4, a run of 3+ consonants whose second-to-last is ⲙ/ⲛ
   breaks before it (ⲁϥ-ⲙⲧⲟⲛ, ⲣⲉⲙ-ⲛϫⲱⲓⲗⲓ); after a vowel unchanged (ⲉⲙ-ⲧⲟⲛ, the
   prothetic-ⲉ forms ⲉⲛⲕⲟⲧ ⲉⲙⲧⲟⲛ ⲉⲙⲕⲁϩ). 168 words, cost ⲟⲩⲁϩ-ⲙⲙⲓⲥⲓ. It replaced a
   "stem list" idea (ⲛⲕⲟⲧ, ⲙⲧⲟⲛ, ⲙⲕⲁϩ as stems), which broke the ⲉ- forms
   (ⲁϥⲉ-ⲛⲕⲟⲧ).
- Then ⲧⲣ together by the method (76%, 132 private words, all Greek gains:
  ⲡⲁ-ⲧⲣⲓⲁⲣ-ⲭⲏⲥ, ⲡⲉ-ⲧⲣⲟⲥ), which changed ⲉ̀-ϯⲡⲉⲧⲣⲁ to ⲉ̀-ϯⲡⲉ-ⲧⲣⲁ. ⲧⲛ and ⲧⲙ pass
  the method (79%, 100%) but only on Coptic SCRIPTORIUM's joined preposition +
  article (P8), and every private word they change gets worse (ⲁⲩⲉ-ⲣⲁ-ⲧⲛⲁϩϯ,
  ⲛⲁϣ-ⲧⲛⲁ-ϩⲃⲓ, ⲥⲧⲁ-ⲧⲙⲟⲥ): decided apart (next round).
- Found on the way, still open: ⲟⲩ before a vowel at the start of a word splits
  native ⲟⲩ- stems (ⲟⲩ-ⲱⲛϩ, ⲟⲩ-ⲟⲛϩ, ⲟⲩ-ⲁϩ-ⲥⲁϩⲛⲓ), 55 of the 137 such private words
  Coptic SCRIPTORIUM divides. An exception list of stems was tried and is
  fragile (short stems ⲟⲩⲉⲙ, ⲟⲩⲱⲛ are prefixes of ⲟⲩ + ⲉⲙⲓ, ⲟⲩ + ⲱⲛⲓ).

**2026-11-22, the ten pairs that passed 75% under the new rules**
- ⲥⲙ ⲥⲛ ⲥⲭ ⲥϩ ⲥⲗ ϩⲗ together, one new `[[onsets]]` group. Their cost was the
  pronoun ⲥ "she" pulled into the verb after bases that were not yet prefixes
  (ⲉⲑⲣⲉ-ⲥⲙⲓⲥⲓ), so more conjugation bases became prefixes before a consonant:
  ⲑⲣⲉⲕ/ⲑⲣⲉⲥ (`anywhere`, `only_after`), ⲙⲁⲣⲉⲕ/ⲙⲁⲣⲉⲥ, ⲉ̀ⲁⲕ/ⲉ̀ⲁⲥ, ⲉⲁⲕ/ⲉⲁⲥ (with the
  ⲁⲥ Greek `not_in` list), ⲉ̀ⲛⲁⲕ/ⲉ̀ⲛⲁⲥ (not ⲉ̀ⲛⲁⲥⲛⲁⲩϩ), ⲉ̀ϣⲁⲕ/ⲉ̀ϣⲁⲥ, ⲙ̀ⲡⲁⲕ/ⲙ̀ⲡⲁⲥ (not
  ⲙ̀ⲡⲁⲕⲣⲓⲙⲁ, ⲙ̀ⲡⲁⲥⲛⲟϥ: ⲡⲁ "my"); `again` on ⲉⲧⲁⲕ/ⲉⲧⲁⲥ (not ⲉⲧⲁⲥⲙⲟⲥ, ἐτασμός); and
  ⲑⲏ as an `again` article before ⲉ only (ⲑⲏ-ⲉⲧⲁⲥ-ⲙⲓⲥⲓ; ⲑⲏⲛⲟⲩ is "you"). About 2
  pronoun costs remain (ⲙⲡⲁ-ⲥⲙⲉⲩⲓ without its jinkim, ambiguous ⲙ̀ⲡⲁⲥⲙⲟⲩ).
- ⲡⲥ ⲧⲗ ⲧⲛ ⲧⲙ apart, recorded in an `[[apart]]` table that the reference ignores
  (`Rules.apart`; a test keeps it disjoint from the onsets). Their private costs
  were ⲥⲟⲡ-ⲥⲉⲡ (reduplicated ⲥⲟⲡⲥⲉⲡ/ⲥⲉⲡⲥⲉⲡ) and ⲥⲗⲁⲧ-ⲗⲉⲧ, against ⲧⲗ's Greek gains
  ⲧⲓⲧⲗⲟⲥ, ⲁⲛⲧⲗⲏⲙⲁ.
- 586 private words changed (392 moved, 136 gained a break, 58 lost one).

**2026-11-22, the 34 pairs that depend on the word** (all approved as proposed)
- New mechanism: an `[[onsets]]` entry may carry `not_in` and `only_in`; each
  string applies to the entry's pairs it contains (`rules._contexts`,
  `Hyphenator._onset`). Only R4's last-two-consonants check reads them.
- 14 together with exceptions: ⲥⲑ ⲡⲧ ⲕⲣ ⲥⲫ ⲅⲣ ⲫⲑ (Greek-led; exceptions ⲧⲁⲥⲑⲟ
  "return", ⲟⲩⲉⲥⲑⲱⲛ "broaden", verb + ⲧⲉⲛ/ⲧⲟⲩ, πρός/εἰς), ⲡϣ ⲧϩ ⲫⲙ ⲫⲗ (article;
  exceptions the dove ϭⲣⲟⲙⲡϣⲁⲗ, ⲧ + ϩⲏⲧ, ⲧⲁⲧϩⲟ, ⲧⲁⲫⲙⲏⲓ), ϧⲣ ϣϣ ϣϫ ϣⲛ (native
  stems, ϣ- "can" with its verb; exceptions ⲫⲁϧⲣⲓ, ⲙⲉϣϣⲱⲧ, ϫⲟϣϫⲉϣ, ϣⲁϣⲛⲓ). 9 only
  in named stems: ϩⲙ ϭⲛ ⲧⲥ ⲑⲙ ⲥⲣ ϧⲙ ϣⲣ (native), ⲭⲛ ⲃⲇ (Greek). 11 apart in a
  second `[[apart]]` entry.
- Kept as they break, words that could not be identified (the maintainer's
  call): ⲧⲁⲫⲙⲏⲓ/ⲧⲁⲫⲙⲏ, ⲫⲁϣⲛⲓ, ϣⲉⲡϣⲱⲡ/ϣⲟⲡϣⲉⲡ. Known losses: ⲉⲣⲡⲣⲟⲕⲟⲡⲧⲉⲛ (Greek,
  caught by ⲟⲡⲧⲉⲛ) stays apart; three-consonant onsets still cannot be kept
  (ⲁϥⲙ-ⲡϣⲁ, ⲣⲉϥϣ-ϭⲛⲏⲛ, ⲉϥⲧ-ϧⲙⲟ).
- 1,155 private words changed (833 moved, 316 gained a break, 6 lost one). The
  rules file's own `cases` lists are now tested too.
- Counts now: 89 pairs listed (23 with contexts, 9 of them `only_in`), 15
  decided apart.

**2026-11-22, syllables, not morphemes.** The rules work was paused after these
rounds to judge the method from the pattern-file comparison below; the
maintainer chose to keep it.

## The pattern file

`generate.py` hyphenates a word list with the reference, maps each code point
to an ASCII stand-in, runs patgen through 9 levels (lengths up to 12, weights
1 1 1), maps the patterns back and checks them with `liang.py`. Marks are
letters to patgen; minimums are carried by the patterns (engine minimums 1
and 1).

Learned patterns keep a break away from a mark only in the words they were
learned from, so the generator then adds a **guard** for each combining mark
(`guard_marks`, since 2026-12-08): the value 8 before it, which beats every odd
value up to 7 and so forbids a break before that mark in any word. The learned
patterns' highest value is 8; the generator refuses a file whose learned
patterns hold a 9. A learned pattern on the mark alone (such as `̀1`, a break
after a jinkim) is merged into its guard (`8̀1`), because TeX keeps one pattern
per run of letters (see the constraints below).

- **On the words it is learned from, a file is exact.** Learned from the private
  words and Coptic SCRIPTORIUM together (71,894 words): 3,647 patterns, 42 KB.
  The size follows the word list, not the rules' complexity (3,217 patterns
  under the rules before the word-level rounds, 3,634 after the first).
- **LuaTeX agrees with `liang.py`** on every word tried: the 71,894 above, and
  for the public file below 99,035 words (`tools/luatex_check.py`).
- **On other words it is not.** Learned from 90%, the other 10% come out 97.3%
  exact (99.3% of breaks right). Learned from the private words only, the
  SCRIPTORIUM words not among them come out 85.5% exact.
- **Beccari's TeX Live file** (627 patterns): 28.7% of words as the rules have
  them; 9,617 words with a piece without a vowel (ⲉ-ⲑ-ⲃⲉ, ϩⲁ-ⲛⲉ-ⲫ-ⲗⲏ-ⲟⲩ); never
  breaks after ⲛ̀/ⲙ̀; splits vowel sequences (ⲛⲏ-ⲟⲩ).
- **TeX Live's Greek files** were tried for Greek words. Transliterated to
  Coptic letters, on the Greek words SCRIPTORIUM tags they agree with the rules
  on 84% (Ancient) and 93.5% (Modern polytonic) of words. They cannot go into
  the pattern file: on native words they split vowel groups (ⲑⲱ-ⲟⲩⲧ) and never
  break next to ϣ ϩ ϧ ϭ. Used through a list of Greek words they did worse than
  the rules (the list misses most Greek words, and matches native ones by
  substring). Dropped. Where the Ancient file and the rules differ on Greek
  words: stop + ⲙ/ⲛ (ⲡⲣⲁ-ⲅⲙⲁ), vowel pairs (ⲑⲉ-ⲁ-ⲧⲣⲟⲛ), compounds (ⲡⲣⲟⲥ-ⲉⲩ-ⲭⲏ).

**The published file can only be learned from public words.** Measured on the
private words (exact; share of the file's breaks the rules make; share of the
rules' breaks found; words with a piece without a vowel):

| Learned from | Patterns | All private words | Private words not learned from |
|---|---|---|---|
| 4 SCRIPTORIUM corpora, morpheme-divided words (27,642) | 2,164 | 91.3% | 89.1%, 98.1%, 95.5%, 557 |
| + the Old Testament (62,423) | 3,268 | 95.5% | 92.5%, 98.3%, 97.6%, 324 |
| + 5 more corpora, CONLLU (65,605) | 3,375 | 95.6% | 92.7%, 98.3%, 97.7%, 313 |
| `public-words.txt`: all ten, TT where there is one (65,723), with the mark guards | 3,427 | 96.7% | 94.5%, 98.6%, 98.3%, 301 |

Words with a mark are the weak spot: in the last row, 93.8% exact against 95.6%
without (they were 90.8% against 95.7% before the TT versions brought 1,720
marked words in). 37% of the private words carry a mark. The errors are at
jinkims (missed: ⲛ̀ⲧ-ⲥⲃⲱ for ⲛ̀-ⲧⲥⲃⲱ, ⲉ̀ⲉⲣ-ϩⲏⲃⲓ; extra: ⲛ̀-ϥ-ⲣⲁⲛⲁ) and in stroked
abbreviations and numerals (ⲛⲓ-ⲏ︦ⲥ︦, ⲛ̀-ⲣ︦-ⲡ︦ⲉ︦), which no public text has. Before the
mark guards, six unseen words got a break before a mark (ϩⲁⲛ-̀-ϫⲉⲃⲥ for
ϩⲁ-ⲛ̀-ϫⲉⲃⲥ, each a ⲛ̀ after ϩⲁ or ⲡⲉ); now none can, and those six come out
ϩⲁⲛ̀-ϫⲉⲃⲥ, still not the rules' break.

## Next

1. **Marked words for training.** Public texts have few jinkims and no strokes.
   Either another public source with jinkims, or training words built from the
   rules (marked forms of the public words, covering the contexts above).
2. ⲥⲧ and ⲥⲕ (pinned): weigh them like the 34 (Greek ⲭⲣⲓ-ⲥⲧⲟⲥ against native
   ⲙⲉⲥⲧⲉ, ⲙⲟⲥϯ, the pronoun in ⲁⲥ-ⲧⲱⲛⲥ). Then the ten listed pairs that come out
   at 53–74% under the new rules (ϩⲃ ⲫⲣ ϯⲛ ϯϫ ϯⲧ ϯⲣ ⲙⲑ ϣϥ ϯⲭ ⲡϧ): show what a
   `not_in` or `only_in` list would change.
3. ⲟⲩ before a vowel at the start of a word (above), and the other inner
   morphemes: ⲣⲉϥ-, ϣⲉⲡ-, ⲉⲣ- (light verb), ϣⲧⲉⲙ-, the subject ⲧⲉⲛ- and ⲧⲉⲧⲉⲛ-.
   ⲉⲣ- would also fix ⲉⲣⲁⲧ + stem words (ⲉⲣⲁⲧϩⲙⲟⲩ).
4. The reviewed word list (SPEC section 8): real words with their breaks, read
   by someone who reads Coptic.
5. Before submitting: check the file's header with tex-hyphen's
   `tools/yaml/validate-header.rb`.

## Constraints on the pattern file

- hypher reads only `\patterns{}` and ignores `\hyphenation{}`: every rule and
  exception must be a pattern.
- TeX and hypher count the minimums in code points; the rules count units (ⲛ̀
  is two code points, one unit). The patterns carry the unit minimums.
- hypher matches UTF-8 bytes and may break between a letter and its mark unless
  a pattern forbids it: the mark guards do.
- **No two patterns may hold the same letters.** LuaTeX keeps only the last one
  (Knuth's TeX reports a duplicate pattern), while `liang.py` merges them by
  taking the highest value at each position, so the two would disagree. patgen
  never writes duplicates; the guards merge with any learned pattern they
  would duplicate. `tools/luatex_check.py` catches it if anything else does.
- hypher's `Lang::from_iso` takes two-letter codes only, and Typst's `lang_at`
  asks only for two-letter codes, so `cop` needs a code change in both.
- The rules reach past a single pair: `anywhere` prefixes with `not_in` words,
  `again` prefixes that chain (ⲙ̀-ⲡⲓ-ⲁⲧ-, ⲟⲩ-ⲙⲉⲧ-ⲁⲧ-), and `[sonorants]`, which looks
  at a run of three consonants. All are bounded local contexts, so patterns can
  express them, but the chains multiply the patterns: generate them, never
  write them by hand.
