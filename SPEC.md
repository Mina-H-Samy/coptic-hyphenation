# Coptic hyphenation: specification

**Status: draft, version 1 in progress.** Version 0 was the set of rules this
work started from. Version 1 starts the onset list again from nothing and adds
the decisions of 2026-11-20: ⲉ̀ and ϣ̀ as syllabic units, the prefix ⲉ before an
article, the article rule (R3) and the rule that no piece is left without a
vowel (R6); and of 2026-11-22: ⲓ̀ and ⲁ̀ as syllabic units, an article written
with a jinkim kept with its noun, ⲙⲉⲧ, the possessives and the pronoun after a
conjugation base (R2), the first decided onset pairs (R4), and the first rules
that look at the word: the relative ⲉⲧ-, ⲁⲧ- "without", articles at the start
of a stem, more conjugation bases with their pronoun (R2), a ⲙ or ⲛ between
consonants, six more onset pairs, and the pairs that depend on the word (R4).
It is not yet the
proposed standard: section 7 lists the decisions still open, and section 6 the
problems they have to settle.

The rules themselves are data, in [`rules/coptic.toml`](rules/coptic.toml).
[`coptic_hyphenation/reference.py`](coptic_hyphenation/reference.py) carries
them out, and [`tests/cases.txt`](tests/cases.txt) pins them word by word. When
this document and the code disagree, that is a bug in one of them.

## 1. Scope

Bohairic Coptic in Unicode, as written in the liturgical books of the Coptic
Orthodox Church. Other dialects are an open decision (D6).

## 2. Text model

- A **letter** is a character of the Coptic alphabet.
- A **mark** is a combining mark (Unicode category Mn): the jinkim (U+0300),
  the trema (U+0308), the overline of abbreviations and numerals (U+FE26, also
  written U+0305 or U+FE24/U+FE25), and any other.
- A **unit** is one letter and the marks written after it. ⲛ̀ is one unit, so
  is ⲏ︦.
- A **word** is a run of letters and marks. Everything else (spaces,
  punctuation, digits) separates words and is never touched.
- A break falls only between two units, never between a letter and its mark.
- Case is ignored: a capital behaves exactly like its small letter.

## 3. Classes

- A **vowel** is a unit whose letter is ⲁ, ⲉ, ⲏ, ⲓ, ⲟ, ⲩ or ⲱ.
- A **syllabic unit** is a syllable by itself: ⲙ̀ or ⲛ̀ (a syllabic sonorant),
  ⲉ̀, ⲓ̀ or ⲁ̀ (a vowel standing alone) and ϣ̀ (ϣ with the vowel before it). The
  jinkim marks all six. On any other consonant it marks the start of a
  syllable (R3), on an article and elsewhere; on another vowel it is a plain
  mark.
- A **consonant** is every other unit, ϯ included.
- A **nucleus** is a vowel or a syllabic unit. ϯ is a consonant for R4, but
  carries its own vowel ("ti"), so a piece holding it is never vowelless (R6).
- A **one-letter article** is ⲡ, ⲫ, ⲧ, ⲑ or ϯ. ϯ carries its own vowel, but
  is treated like the others (decided 2026-11-20).
- A **jinkim article** is ⲡ̀, ⲫ̀, ⲧ̀ or ⲑ̀: an article written with a jinkim. It
  carries its own vowel, as ϯ does, and is a consonant for R4 (decided
  2026-11-22).

## 4. Rules

**R1. Syllabic units.** A break may fall on either side of a syllabic unit.

> ⲙ̀-ⲫⲣⲏϯ, ⲛ̀-ⲥⲏⲟⲩ, ⲛ̀-ⲟⲩⲱⲧ, ⲛ̀-ⲧⲉϥⲭⲁ, ⲉ̀-ⲃⲟⲗ, ⲁϥ-ⲉ̀ⲙⲓ, ⲁϥ-ϣ̀-ⲧⲉⲙ-ϫⲓⲙⲓ,
> ϣ̀-ϫⲟⲙ, ⲁϥ-ⲓ̀ⲛⲓ, ⲛ̀-ⲛⲉϥ-ⲓ̀ⲃⲓ, ⲁ̀-ⲛⲟⲕ, ⲡⲉϥ-ⲁ̀-ϣⲁⲓ; but ⲙⲱⲩ̀-ⲥⲏⲥ, ⲥ̀ⲛⲟⲩϯ

**R2. Prefixes.** A prefix is a morpheme the rules file lists. Where one
stands and more follows, a break may fall after it, with one unit before the
break (R5), and R4 makes no break inside it. There are two kinds.

*At the start of a word*: the articles ⲡⲓ, ϯ, ⲛⲓ, ⲟⲩ, ϩⲁⲛ, ⲫⲏ, ⲛⲏ, the
possessives ⲡⲉⲛ, ⲧⲉⲛ, ⲛⲉⲛ, the relative ⲑⲏ before the relative ⲉ-, ⲁⲧ-
"without" before a consonant (written ⲁⲑ before some, but ⲁⲑⲣ is ⲁ + the
causative ⲑⲣⲉ-), and a conjugation base with the pronoun ⲕ or ⲥ before a
consonant, which keeps the pronoun with its base: ⲁⲕ, ⲁⲥ, ⲉⲕ, ⲉⲥ, ϣⲁⲕ, ϣⲁⲥ,
ⲛⲁⲕ, ⲛⲁⲥ, ⲉⲧⲁⲕ, ⲉⲧⲁⲥ, the jussive ⲙⲁⲣⲉⲕ, ⲙⲁⲣⲉⲥ, the circumstantial ⲉ̀ⲁⲕ, ⲉ̀ⲁⲥ
(also written ⲉⲁⲕ, ⲉⲁⲥ), ⲉ̀ⲛⲁⲕ, ⲉ̀ⲛⲁⲥ, ⲉ̀ϣⲁⲕ, ⲉ̀ϣⲁⲥ, and the negative ⲙ̀ⲡⲁⲕ,
ⲙ̀ⲡⲁⲥ. Only the longest that matches
counts. The preposition ⲉ written without its jinkim is a prefix only before ⲡ
or ⲫ and a consonant, where it can only be ⲉ + article: before ⲧ or ⲑ an
unmarked ⲉⲧ- or ⲉⲑ- is nearly always the relative or ⲉⲑⲃⲉ.

> ⲡⲓ-ⲕⲁϩⲓ, ϩⲁⲛ-ⲙⲏϣ, ⲡⲉⲛ-ⲓⲱⲧ (never ⲡⲉ-ⲛⲓⲱⲧ), ⲛⲏ-ⲉⲧⲭⲏ, ⲑⲏ-ⲉⲧ-ϣⲟⲡ, ⲉ-ⲡϣⲱⲓ,
> ⲉ-ⲫⲙⲁ, ⲁⲧ-ϭⲛⲉ, ⲁⲕ-ⲗⲉⲥ, ⲁⲥ-ⲧⲱⲛⲥ, ⲉⲧⲁⲥ-ⲕⲏⲛ, ⲙⲁⲣⲉⲥ-ϩⲱⲧⲡ, ⲉ̀-ⲁⲥ-ⲧⲟⲩⲃⲟ,
> ⲙ̀-ⲡⲁⲥ-ⲧⲁⲕⲟ; but ⲉⲑ-ⲛⲏⲟⲩ, ⲑⲏ-ⲛⲟⲩ

*At the start of a stem*: the articles and possessives above (not ϯ), and ⲑⲏ,
ⲁⲧ-, ⲉⲧⲁⲕ and ⲉⲧⲁⲥ, also detach right after a syllabic unit or another prefix,
as they would at the start of a word; ⲟⲩ only before a consonant there, because before a vowel it
also begins native stems (ⲟⲩⲱⲛϩ, ⲟⲩⲁϩⲥⲁϩⲛⲓ). After ⲛ̀, ⲙ̀ or ⲉ̀ the article ϯ
stays with its noun instead (R3).

> ⲙ̀-ⲡⲓ-ϣϫⲉ, ⲛ̀-ϩⲁⲛ-ϣϣⲏⲛ, ⲛ̀-ⲛⲏ-ⲉⲑ-ⲙⲟϣⲓ, ⲙ̀-ⲡⲉⲛ-ⲓⲱⲧ, ⲛ̀-ⲁⲧ-ⲙⲡϣⲁ, ⲡⲓ-ⲁⲧ-ⲫⲱⲛϩ,
> ⲟⲩ-ⲙⲉⲧ-ⲁⲧ-ⲙⲡϣⲁ, ⲛ̀-ⲁⲧ-ϣⲥⲁϫⲓ, ⲑⲏ-ⲉⲧⲁⲥ-ⲙⲓⲥⲓ; but ⲛⲓ-ⲟⲩⲁϩ-ⲥⲁϩⲛⲓ, ⲛ̀-ϯⲡⲁⲣ-ⲑⲉ-ⲛⲟⲥ

*Anywhere in a word*: ⲙⲉⲧ, the prefix of abstract nouns, is a syllable of its
own wherever it stands, before a consonant or a vowel, with a break before it
and after it; before a consonant it may be written ⲙⲉⲑ. It wins over the
article rule (R3). The possessives with a one-consonant possessor, ⲡⲉⲕ, ⲡⲉϥ,
ⲡⲉⲥ, ⲧⲉⲕ, ⲧⲉϥ, ⲧⲉⲥ, ⲛⲉⲕ, ⲛⲉϥ, ⲛⲉⲥ, keep the possessor before a consonant,
wherever they stand; they add a break only after themselves, because the same
letters also end the relative ⲉⲧⲉ- with a pronoun. The relative converter ⲉⲧ-
before a consonant, written ⲉⲑ- before some, keeps its ⲧ wherever it stands,
also adding a break only after itself; not inside ⲙⲉⲧ, and ⲉⲑ not before ⲣ,
where ⲉⲑⲣⲉ- is ⲉ + the causative ⲑⲣⲉ-. The causative with the pronoun ⲕ or ⲥ,
ⲑⲣⲉⲕ and ⲑⲣⲉⲥ, keeps its pronoun before a consonant, wherever it stands, adding
a break only after itself.

> ⲉϯ-ⲙⲉⲧ-ⲣⲱⲙⲓ, ϯ-ⲙⲉⲧ-ⲟⲩⲣⲟ, ⲟⲩ-ⲙⲉⲧ-ⲁⲧ-ⲥⲃⲱ, ⲛ̀-ϯ-ⲙⲉⲑ-ⲙⲏⲓ; ⲡⲉⲕ-ⲗⲁⲟⲥ,
> ⲙ̀-ⲡⲉⲥ-ⲃⲓⲟⲥ, ⲛ̀-ⲛⲉⲥ-ⲡⲩⲗⲏ; ⲉⲧ-ⲥⲙⲟⲩ, ⲛⲏ-ⲉⲧ-ⲥϩⲟⲩⲟⲣⲧ, ⲡⲉⲧ-ⲥϣⲉ, ⲛⲏ-ⲉⲧ-ⲫⲱ-ϣⲉⲛ;
> ⲉⲑⲣⲉⲥ-ⲙⲓⲥⲓ; but ⲉⲧⲉϥ-ⲛⲁ-ⲑⲁ-ⲙⲓⲟϥ, ⲉⲑⲣⲉϥ-ϣⲱⲡⲓ

A Greek word or name that holds the same letters is listed with its prefix as
an exception, and breaks as if the prefix were not there: ϯ-ⲙⲉ-ⲧⲁ-ⲛⲟⲓⲁ,
ⲉⲩ-ⲙⲉ-ⲧⲁ-ⲗⲩⲙ-ⲯⲓⲥ, ⲁⲥⲧⲏⲣ, ⲁⲥⲡⲁ-ⲍⲉ-ⲥⲑⲉ, ⲡⲉ-ⲧⲣⲟⲥ, ⲛ̀-ⲉ-ⲧⲁ-ⲥⲙⲟⲥ.

**R3. Articles.** When the consonants that follow a syllabic unit or a
word-initial prefix begin with a one-letter article, they all go with the next
syllable: the article stays with its noun, and R4 makes no break among them.
A one-letter subject pronoun needs no rule of its own: R4 already splits after
it.

> ⲙ̀-ⲫⲛⲟⲩϯ, ⲙ̀-ⲡϭⲟⲓⲥ, ⲉ̀-ⲡϣⲱⲓ, ⲙ̀-ⲡⲥⲧⲁⲩ-ⲣⲟⲥ, ⲛ̀-ϯⲡⲁⲣ-ⲑⲉ-ⲛⲟⲥ; and the
> pronouns ⲁϥ-ⲧⲱⲛϥ, ⲁⲕ-ⲗⲉⲥ

A pattern cannot tell the article ϯ from the pronoun ϯ- "I" or the verb ϯ
"give", so these lose the break after ϯ too (ⲉ̀-ϯⲛⲁϣⲉ, ⲉ̀-ϯϩⲁⲡ). No wrong break
is added; one break is lost.

The same position also holds the start of a stem, and the rule keeps that whole
too: ⲟⲩ-ⲧϩⲉⲙⲕⲟ, ⲛⲓ-ⲧⲣⲁ-ⲡⲉⲍⲁ, ⲉ̀-ⲑⲣⲉϥ-ⲥⲉⲙⲓ. For ⲡ, ⲫ, ⲧ and ⲑ, R6 alone would
give the same result; R3 is what keeps ϯ with its noun.

A jinkim article stays with its noun wherever it stands: a break may fall
before it, with one unit before the break as for R1, but never after it.

> ϫⲉⲙ-ⲡ̀ϣⲓⲛⲓ, ⲙ̀-ⲫ̀ⲣⲏϯ, ⲙ̀-ⲡ̀ⲕⲁϩⲓ; ⲡ̀ϭⲟⲓⲥ and ⲡ̀ⲟⲩⲣⲟ have no break

Any other consonant with a jinkim (ⲥ̀, ϩ̀, ⲕ̀, ⲭ̀, ϫ̀, ϧ̀, ⲇ̀ …, not the syllabic
ⲙ̀, ⲛ̀, ϣ̀) begins a syllable the same way: the jinkim stands for the vowel
before it (ⲥ̀ⲙⲟⲩ, "es-mou"), and the consonant opens the stem. A break may fall
before it, never after it, and it carries a vowel (R6); after an article that
R3 keeps with its noun, no break falls before it either.

> ⲛⲁ-ⲥ̀ⲛⲏⲟⲩ, ⲁϥ-ⲥ̀ⲙⲟⲩ, ⲁ̀-ⲣⲓ-ϩ̀ⲙⲟⲧ, ϯ-ⲉⲕ-ⲕ̀ⲗⲏ-ⲥⲓⲁ, ⲁⲗⲉ-ⲝⲁⲛ-ⲇ̀ⲣⲓⲁ, ⲉⲧ-ⲥ̀ⲙⲁ-ⲣⲱⲟⲩⲧ;
> ⲛ̀-ϯⲥ̀ϩⲓⲙⲓ, ⲙ̀-ⲡ̀ⲥ̀ⲙⲟⲧ

**R4. Onsets.** Where one or more consonants stand between two nuclei, one break
falls among them. A single consonant goes to the next syllable. Of two or
more, the next syllable takes the last two if they are a listed onset pair,
otherwise only the last one. Consonants at the start or end of a word give no
break, and two vowels side by side are never separated.

> ⲓⲏ-ⲥⲟⲩⲥ, ⲡⲓ-ⲭⲣⲓ-ⲥⲧⲟⲥ (ⲭⲣ, ⲥⲧ are onsets), ⲁⲗ-ⲗⲏ-ⲗⲟⲩⲓⲁ (ⲗⲗ is not),
> ⲡⲓ-ⲡⲛⲉⲩⲙⲁ, ⲧⲉ-ⲧⲉⲛ-ϣⲧⲉ-ⲙⲉⲣ-ⲥⲕⲁⲛ-ⲇⲁ-ⲗⲓ-ⲍⲉ-ⲥⲑⲉ

A ⲙ or ⲛ without a jinkim between two consonants is syllabic, as if it had its
jinkim: in a run of three or more consonants whose last two are not a listed
pair, the next syllable takes the last two when the first of them is ⲙ or ⲛ.
After a vowel the sonorant ends the syllable as before.

> ⲁϥ-ⲙⲧⲟⲛ, ⲉⲣ-ⲙⲕⲁϩ, ϣⲉⲡ-ⲙⲕⲁϩ, ⲁϥ-ⲛⲕⲟⲧ, ⲣⲉⲙ-ⲛϫⲱⲓⲗⲓ; but ⲁϥⲉⲙ-ⲧⲟⲛ, ⲁⲛ-ⲕⲟⲧ

The onset list is in the rules file. It was started from nothing on
2026-11-20, and on 2026-11-22 every pair was weighed by where the morphemes
divide in the words that hold it (Coptic SCRIPTORIUM's divisions, and the
private corpus where its words occur there too). For each place a pair is the
last two consonants between two vowels, one choice is right: *together* when a
morpheme begins with the pair, *apart* when one ends between its letters (a lone
article counting as the start of what follows, a lone subject pronoun as the
end of what precedes), inside a Greek morpheme *together* if a Greek word can
begin with the pair, and inside a native one where a compound prefix such as
ⲙⲉⲧ, ⲣⲉϥ, ⲁⲧ, ϫⲓⲛ, ⲉⲣ ends or where it splits into two morphemes that occur on
their own, else *apart* for a run of two. A pair is listed when three quarters
of its cases want it together. That gives 58 pairs in four groups: the article
ⲡ, ⲫ or ⲧ with its noun (ⲉⲣⲉ-ⲡϭⲟⲓⲥ), ϯ with what follows (ⲁⲩ-ϯϩⲟ), the start of
a native stem (ⲛⲉⲕ-ϣⲫⲏⲣ, ⲁϥ-ϫⲫⲉ, ⲉⲧⲁϥ-ⲑⲣⲉ), and a Greek onset (ⲡⲓ-ⲡⲣⲟ-ⲫⲏ-ⲧⲏⲥ,
ϯ-ⲉⲕ-ⲕⲗⲏ-ⲥⲓⲁ, ⲁⲛ-ⲇⲣⲉⲁⲥ, ⲡⲉ-ⲧⲣⲟⲥ). Ten more passed once the rules that look at
the word had taken their share. Six are listed, ⲥⲙ, ⲥⲛ, ⲥⲭ, ⲥϩ, ⲥⲗ and ϩⲗ
(ϭⲓ-ⲥⲙⲟⲩ, ⲡⲓ-ⲥⲛⲟϥ, ⲧⲁ-ⲥϩⲓⲙⲓ, ⲡⲓ-ⲡⲁ-ⲥⲭⲁ, ⲉⲣ-ϩⲗⲓ), with the bases of R2 that
keep the pronoun ⲥ out of them. Four are decided apart: ⲡⲥ, ⲧⲗ, ⲧⲛ and ⲧⲙ pass
only on Coptic SCRIPTORIUM's preposition joined to an article and its noun
(P8), and in the private corpus they make most of the words they change worse
(ⲛ̀-ⲥⲟⲡ-ⲥⲉⲡ, ⲥⲗⲁⲧ-ⲗⲉⲧ). A pair at a quarter or less is apart, and stays off
the list. A consonant carrying a mark is never part of an onset.

The 34 pairs in between depend on the word, and were decided by reading every
word of the private corpus whose breaks they change. A listed pair may name the
words, or parts of words, in which it is not kept together, or the only ones in
which it is. Fourteen are listed for every word but a few: ⲥⲑ, ⲡⲧ, ⲕⲣ, ⲥⲫ, ⲅⲣ,
ⲫⲑ, which begin Greek words (ⲍⲉ-ⲥⲑⲉ, ⲃⲁ-ⲡⲧⲓ-ⲥⲙⲁ, but native ⲧⲁⲥ-ⲑⲟϥ and
ϣⲟⲡ-ⲧⲉⲛ, and ⲡⲣⲟⲥ-ⲫⲟⲣⲁ); ⲡϣ, ⲧϩ, ⲫⲙ, ⲫⲗ, mostly the article with its noun
(ϫⲉⲙ-ⲡϣⲓⲛⲓ, ϧⲁ-ⲧϩⲏ, ⲉⲣ-ⲫⲙⲉⲩⲓ, but ⲕⲁⲧ-ϩⲏⲧ); and ϧⲣ, ϣϣ, ϣϫ, ϣⲛ, which begin
native stems, with ϣ- "can" going with its verb (ⲡⲟⲩ-ϧⲣⲱⲟⲩ, ⲛⲁ-ϣϫⲉⲙ-ϫⲟⲙ, but
ⲫⲁϧⲣⲓ, ϣⲁϣⲛⲓ). Nine are listed only at the start of named stems: ϩⲙ, ϭⲛ, ⲧⲥ,
ⲑⲙ, ⲥⲣ, ϧⲙ, ϣⲣ in native ones (ϣⲉⲡ-ϩⲙⲟⲧ but ⲛⲁϩ-ⲙⲉϥ, ⲁϥ-ⲧⲥⲁⲃⲟ but ⲧⲁⲧ-ⲥⲓ),
ⲭⲛ and ⲃⲇ in Greek ones (ⲛ̀-ⲗⲩ-ⲭⲛⲓⲁ but ⲙ̀-ⲡⲁⲭ-ⲛⲁⲩ). Eleven are apart: ⲙⲙ, ⲙⲕ,
ⲙⲡ, ⲙⲧ, ⲙⲗ, since a ⲙ after a vowel closes its syllable (ϭⲓⲙ-ⲕⲁϩ, ⲣⲟⲙ-ⲡⲓ),
and ⲧⲧ, ⲧⲡ, ⲧⲕ, ⲧϫ, ⲛⲅ, ⲡⲫ (ⲥⲟⲧ-ⲧⲉⲛ, ⲁⲧ-ⲕⲓⲙ, ⲥⲩⲛ-ⲅⲉ-ⲛⲏⲥ). ⲥⲧ and ⲥⲕ stay on
the list as *pinned* until they are weighed the same way (D4).

**R5. Minimums.** Counted in units:

- at least 2 units before a break made by R4;
- at least 1 unit before a break made by R1 or R2 (ϯ-ⲡⲁⲣ-ⲑⲉ-ⲛⲟⲥ, ⲉ-ⲡϣⲱⲓ);
- at least 3 units after any break (ϯ-ⲙⲉⲧ-ⲟⲩⲣⲟ, not ϯ-ⲙⲉⲧ-ⲟⲩ-ⲣⲟ).

> ⲛⲉⲙ, ⲁⲙⲏⲛ and ⲉⲑⲟⲩⲁⲃ have no break; ⲛⲓ-ⲉ-ⲛⲉϩ and ⲫⲏ-ⲉ-ⲑⲟⲩⲁⲃ do.

**R6. No lone consonants.** No piece between two breaks may be left without a
nucleus (or a letter that carries a vowel: ϯ or a jinkim article). Where the
rules above would leave consonants alone, a break is dropped. Consonants that
come after a prefix or a syllabic unit join what follows, as the start of a
stem; any others join what precedes, as the end of a word part such as a
pronoun. At either end of a word they join the only side there is. A word with
no nucleus at all (a numeral, an abbreviation such as ⲡⲭ︦ⲥ︦) has no break.

> ⲡⲓ-ϣⲗⲟⲗ, ⲛ̀-ⲕⲣⲓ-ⲧⲏⲥ, ⲡⲓ-ⲥⲧⲣⲁ-ⲧⲏ-ⲗⲁ-ⲧⲏⲥ; ⲡⲉϥ-ⲙ̀-ⲃⲟⲛ, ⲉⲣⲉ-ⲧⲉⲛ-ⲉ̀-ϣⲱⲧ,
> ⲙ̀-ⲡⲣⲉⲙ-ⲛ̀-ⲭⲏⲙⲓ

## 5. Relation to earlier work

**Claudio Beccari, *Hyphenation patterns for Coptic* (`hyph-cop.tex`, 2004),
in the hyph-utf8 package.** The file this standard is meant to replace in
tex-hyphen. Nothing of it is kept: its list of onset pairs, which version 0 had
started from, was guessed from written words and has been dropped (P2).

## 6. Known problems

Found on 2026-11-20 by running the rules over a private corpus of Bohairic
liturgical texts and over the Coptic SCRIPTORIUM corpora (section 8).

**P1. Two theories meet in one word.** R1 and R2 break by syllabic unit and
morpheme, R4 by onset, and together they can leave a lone consonant between
two breaks: ⲙ̀-ⲡ-ϭⲟⲓⲥ, ⲛ̀-ϧ-ⲣⲏⲓ, ⲙ̀-ⲫ-ⲛⲟⲩϯ, ϩⲁⲛ-ϣ-ⲫⲏⲣⲓ. Each break on its
own is defensible; together they are not a division into syllables.
*Settled 2026-11-20* by R3 and R6: no word of the private corpus is left with a
lone consonant (1,248 had one, 448 of them from making ⲉ̀ a syllabic unit).

**P2. The old onset list was guessed from written words.** Coptic writes articles,
possessives, prepositions and subject pronouns joined to the word, so "could
begin a word" admits almost any consonant after ⲡ, ⲧ, ⲫ, ⲑ, ⲛ, ϥ. Words in
the private corpus open with 174 different consonant pairs, 136 of them not on
the old list, most of them exactly this (ϥⲛ, ⲡϫ, ⲡϣ, ⲡϭ). The other way round,
8 of its pairs open no word in the private corpus at all (ϧⲗ ϭϧ ϭⲧ ⲇϧ ⲥϥ ⲥⲅ ⲥⲇ
ⲧⲍ), and ϥⲗ opens no stem in the Coptic SCRIPTORIUM Bohairic New Testament or
in the Coptic Compass dictionary: it is ⲡⲉϥ-, ⲁϥ- and the like joined to a
stem, and it gives ⲙ̀-ⲡⲉ-ϥⲗⲟ-ⲅⲟⲥ where the word is ⲙ̀ⲡⲉϥ-ⲗⲟⲅⲟⲥ. Stems that do
begin with an unlisted pair break wrongly: ϫⲫⲟ "beget" gives Ⲁⲥϫ-ⲫⲟϥ for
Ⲁⲥ-ϫⲫⲟϥ (139 words contain ϫⲫ). *Settled 2026-11-22* (R4): 89 pairs are
listed, 23 of them only in some words, and 15 are decided apart; ⲥⲧ and ⲥⲕ
remain (D4).

The corpora cannot settle the list by counting. Editions write the same stems
with and without a jinkim on the first letter: in the Coptic SCRIPTORIUM texts
that keep jinkims, ⲙⲙⲟⲛ appears 50 times and ⲙ̀ⲙⲟⲛ 23 times, ⲙⲙⲁⲩ 56 times
and ⲙ̀ⲙⲁⲩ 19, so an unmarked ϩⲗⲓ or ⲥⲙⲏ may still begin with a syllabic
consonant. Each candidate pair needs a reader's decision (D2, D4), which is
why the list is being rebuilt from nothing: for every pair the rule decides,
the morpheme divisions of Coptic SCRIPTORIUM show how it sits in real words,
inside one morpheme, opening one, or straddling a morpheme boundary.

**P3. Morphemes inside the word.** R2 knew only word-opening prefixes, and
others broke by syllable: ⲙⲉ-ⲧⲟⲩⲣⲟ (morphemes ⲙⲉⲧ-ⲟⲩⲣⲟ), ⲣⲉ-ϥⲉⲣ-ⲛⲟⲃⲓ
(ⲣⲉϥ-ⲉⲣ-ⲛⲟⲃⲓ). *Settled 2026-11-22 for ⲙⲉⲧ, the possessives, the relative ⲉⲧ-,
ⲁⲧ- and the articles at the start of a stem* (R2: ϯ-ⲙⲉⲧ-ⲟⲩⲣⲟ, ⲡⲉⲕ-ⲗⲁⲟⲥ,
ⲛⲏ-ⲉⲧ-ⲥϩⲟⲩⲟⲣⲧ, ⲡⲓ-ⲁⲧ-ⲫⲱⲛϩ, ⲙ̀-ⲡⲓ-ϣϫⲉ). Other inner morphemes, such as ⲣⲉϥ- and
ϣⲉⲡ-, still break by syllable. Before a vowel the article ⲟⲩ also splits native
stems that begin with ⲟⲩ at the start of a word (ⲟⲩ-ⲱⲛϩ, ⲟⲩ-ⲁϩ-ⲥⲁϩⲛⲓ): 55 of
the 137 such words of the private corpus that Coptic SCRIPTORIUM divides.

**P4. Greek loanwords.** Greek onsets such as ⲫⲑ, ⲥⲫ, ⲥⲭ, ⲅⲛ are missing,
and R4 never keeps three consonants together, so ⲁⲣⲓⲥⲫⲣⲁⲅⲓⲍⲓⲛ breaks as
ⲁⲣⲓⲥ-ⲫⲣⲁ-ⲅⲓ-ⲍⲓⲛ, where both the Greek division and the morphemes (ⲁⲣⲓ +
σφραγίζειν) give ⲁⲣⲓ-ⲥⲫⲣⲁ…. The jinkim on a Greek word's first vowel is a
spelling convention, not a syllable of its own, but R1 cannot tell: ⲧⲁ̀ⲣⲭⲏ
(the article + ἀρχή) breaks as ⲧⲁ̀-ⲣⲭⲏ, where the Greek is ἀρ-χή. Where a
prefix's letters stand in a Greek word, the word is listed as an exception
(R2); the onset pairs have no such list yet.

**P5. The jinkim on other letters.** Version 0 made only ⲙ̀ and ⲛ̀ syllabic
units, but in the private corpus the jinkim also stands on ⲉ (in 6,678 distinct
words), ϣ (567), ⲓ (240), ⲁ (43), ⲡ (35) and others. *Settled 2026-11-22*
(D2).

**P6. Overlined words.** Abbreviations and numerals carry an overline across
their letters. 828 such words occur in the private corpus, and in 51 of them a
break touches an overlined letter, even inside the abbreviation: ⲓⲏ︦-ⲥ︦ⲟⲩⲥ,
ⲡⲓ-ⲡ︦ⲛ︦ⲁ, ⲉⲓ-ⲗ︦ⲏ︦ⲙ︦. (R6 removed the worst, such as ⲛⲓ-ⲡ︦-ⲛ︦ⲁ︦-ⲧⲟ-ⲫⲟ-ⲣⲟⲥ.)

**P7. Minimums are counted in units.** TeX and hypher count code points, and
ⲛ̀ is two. The pattern file has to carry the difference itself.

**P8. Editions divide words differently.** The liturgical books write ϧⲉⲛ
ⲛⲓϫⲟⲙ; scholarly editions and Coptic SCRIPTORIUM join the preposition to its
noun, ϧⲉⲛⲛⲓϫⲟⲙ. The same rules have to give sensible breaks in both.

## 7. Open decisions

- **D1.** When syllables and morphemes disagree (P1, P3), which wins? *Decided
  2026-11-20 for the lone letters:* a one-letter article goes with what follows
  (R3), ϯ included (ⲛ̀-ϯⲡⲁⲣ-ⲑⲉ-ⲛⲟⲥ), and a one-letter subject pronoun with what
  precedes. *Decided 2026-11-22:* ⲙⲉⲧ is its own syllable everywhere and wins
  over the article rule (ⲛ̀-ϯ-ⲙⲉⲑ-ⲙⲏⲓ); a possessive keeps its possessor, and a
  conjugation base at a word's start keeps its pronoun (R2). Also decided
  2026-11-22: the relative ⲉⲧ- keeps its ⲧ wherever it stands, ⲁⲧ- and the
  articles detach at the start of a stem, more bases keep their pronoun ⲕ or ⲥ
  (ⲑⲣⲉⲕ, ⲙⲁⲣⲉⲕ, ⲉ̀ⲁⲕ, ⲉ̀ⲛⲁⲕ, ⲉ̀ϣⲁⲕ, ⲙ̀ⲡⲁⲕ and their ⲥ forms; R2), and a ⲙ or ⲛ
  between consonants is syllabic (R4). Still open: the other kinds of lone
  letter (prepositions, negations, object pronouns), the other inner morphemes
  such as ⲣⲉϥ- (P3), and ⲟⲩ before a vowel at the start of a word (P3).
- **D2.** Is a letter with a jinkim always a syllable by itself (P5)?
  *Decided:* yes for ⲉ̀ and ϣ̀ (2026-11-20), and for ⲓ̀ and ⲁ̀ (2026-11-22), at
  the cost of a Greek word such as ⲧⲁ̀-ⲣⲭⲏ (P4). On an article (ⲡ̀, ⲫ̀, ⲧ̀,
  ⲑ̀) the jinkim keeps the article with its noun (R3). On the other letters,
  all rare (ⲥ̀, ⲩ̀, ⲟ̀, ⲏ̀, ϥ̀ …, under 30 words in the private corpus), it is a
  plain mark. *Proposed:* on any other consonant it begins a syllable, as on
  an article (R3). In the liturgical books it is common (ⲥ̀ⲛⲏⲟⲩ, ϩ̀ⲙⲟⲧ, ⲥ̀ⲙⲟⲩ,
  ⲕ̀ⲗⲏⲥⲓⲁ, ϫ̀ⲫⲟ, ϧ̀ⲣⲱⲟⲩ), and as a plain mark it breaks just after the stem's
  first letter: ⲛⲁⲥ̀-ⲛⲏⲟⲩ, ⲁ̀-ⲣⲓϩ̀-ⲙⲟⲧ, ϯ-ⲉⲕⲕ̀-ⲗⲏ-ⲥⲓⲁ.
- **D3.** Greek onsets (P4): for every word, or only for known loanwords? A
  pattern file cannot tell a loanword from a native word except by listing
  stems. *Settled pair by pair so far (2026-11-22):* a pair that native words
  rarely hold is listed for every word, with the native exceptions named
  (ⲥⲑ, ⲡⲧ, ⲕⲣ, ⲥⲫ, ⲅⲣ, ⲫⲑ); one they often hold is listed only in named Greek
  stems (ⲭⲛ, ⲃⲇ). Still open for ⲥⲧ and ⲥⲕ.
- **D4.** *Decided 2026-11-20:* the onset list is rebuilt from nothing, pair
  by pair, from how each pair sits in Coptic SCRIPTORIUM's morpheme divisions
  (P2). *Decided 2026-11-22:* 57 pairs together and the rest apart, by the
  method in R4, then ⲧⲣ once the relative ⲉⲧ- had its own rule (D1), then ⲥⲙ,
  ⲥⲛ, ⲥⲭ, ⲥϩ, ⲥⲗ and ϩⲗ together and ⲡⲥ, ⲧⲗ, ⲧⲛ, ⲧⲙ apart, then the 34 pairs
  that depend on the word, by the words they hold them in (R4). Still open:
  ⲥⲧ and ⲥⲕ, pinned together, where Greek ⲭⲣⲓ-ⲥⲧⲟⲥ meets native ⲙⲉⲥ-ⲧⲉ (D3);
  and ten listed pairs, such as ϯⲛ, ϯϫ, ϩⲃ and ⲫⲣ, that now come out below
  three quarters, because the rules that look at the word took some of their
  cases.
- **D5.** No break inside an overlined run, or next to one (P6)?
- **D6.** Bohairic only, or Coptic as a whole? Sahidic marks a syllabic
  consonant with the superlinear stroke, the same character as the overline of
  an abbreviation.
- **D7.** Are 2 before and 3 after the right minimums?

## 8. Evidence

- **A private corpus** of Bohairic liturgical texts and a Bohairic Bible,
  58,049 distinct words. Used only for counts and for checking; nothing of its
  text is published here.
- **Coptic SCRIPTORIUM, corpora** (github.com/CopticScriptorium/corpora,
  CC-BY 4.0). Ten Bohairic corpora, every written word divided into morphemes
  (ⲡ|ϫⲱⲙ, ⲁ|ϥ|ϫⲫⲉ) with its part of speech, Greek loanwords flagged:
  - Four keep the jinkims and overlines of their edition in their `orig`
    layer, with the morphemes divided by hand: the *Life of Shenoute*
    (Leipoldt's edition of 1906, transcribed by Hany Takla), the Bohairic
    treebank (Horner's New Testament), Habakkuk and Jonah. Together 23,340
    written words. This is the best public source for the reviewed word list.
  - The Bohairic New Testament (`bohairic.nt`, 77,294 written words) and Old
    Testament are larger but normalised without jinkims (ⲙⲙⲁⲩ for ⲙ̀ⲙⲁⲩ). They
    serve for counting morphemes, not for deciding syllables.
- **Coptic Compass dictionary** (github.com/KyroHub/CopticCompass,
  `public/data/dictionary.json`), based on W. E. Crum, *A Coptic Dictionary*
  (Oxford: Clarendon Press, 1939). 6,376 entries, 4,905 with Bohairic forms
  including the bound forms (ϫⲫⲟ, ϫⲫⲉ-, ϫⲫⲟ=), each entry tagged by origin
  (3,659 Egyptian, 2,695 Greek). The tags are the obvious source for a list of
  Greek loanword stems (D3). Its Bohairic forms carry almost no jinkims. The
  code is MIT-licensed, but the data is "subject to specific academic rights",
  so it is evidence only: nothing derived from it is published here without
  its authors' consent.
- **A reviewed word list**, still to be made: real words with their breaks,
  read by someone who reads Coptic, including the hard cases above. It becomes
  `tests/cases.txt`'s successor and the test of every output.

## 9. Outputs

The deliverable is a TeX pattern file, `hyph-cop.tex`, generated from the
rules file and never edited by hand. Its users:

- **tex-hyphen** (github.com/hyphenation/tex-hyphen), which ships it with TeX
  Live and MiKTeX. It replaces Beccari's file of 2004.
- **hypher** (github.com/typst/hypher), the hyphenation library of Typst,
  which copies tex-hyphen's files. It reads only `\patterns{}`, so nothing may
  rely on a `\hyphenation{}` exception list. It finds languages by two-letter
  code only, and Typst asks it only for two-letter codes, so `cop` needs a
  small change in both before Typst can hyphenate Coptic.
- Applications that bundle a copy of the file.
