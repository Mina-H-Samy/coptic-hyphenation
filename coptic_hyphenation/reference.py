import unicodedata
from functools import lru_cache

from .rules import Rules, load

SOFT_HYPHEN = "­"


def is_mark(ch: str) -> bool:
    return unicodedata.category(ch) == "Mn"


def is_word_char(ch: str) -> bool:
    return ch.isalpha() or is_mark(ch)


def units(word: str) -> list[str]:
    out: list[str] = []
    for ch in word:
        if is_mark(ch) and out:
            out[-1] += ch
        else:
            out.append(ch)
    return out


@lru_cache(maxsize=None)
def default_rules() -> Rules:
    return load()


class Hyphenator:
    def __init__(self, rules: Rules | None = None):
        self.rules = rules or default_rules()
        self._prefixes = sorted(
            ((units(p.text), p.followed_by, [units(e) for e in p.not_in]) for p in self.rules.prefixes if not p.anywhere),
            key=lambda entry: len(entry[0]),
            reverse=True,
        )
        self._inner = [
            (units(p.text), p.followed_by, [units(e) for e in p.not_in], p.only_after)
            for p in self.rules.prefixes
            if p.anywhere
        ]
        self._contexts = {
            pair: (None if only is None else [units(e) for e in only], [units(e) for e in ex])
            for pair, (only, ex) in self.rules.onset_contexts.items()
        }
        self._again = sorted(
            (
                (units(p.text), p.followed_by if p.again_followed_by is None else p.again_followed_by, [units(e) for e in p.not_in])
                for p in self.rules.prefixes
                if p.again and not p.anywhere
            ),
            key=lambda entry: len(entry[0]),
            reverse=True,
        )

    def kind(self, unit: str) -> str:
        lower = unit.lower()
        if lower in self.rules.syllabic:
            return "syllable"
        if lower[0] in self.rules.vowels:
            return "vowel"
        return "consonant"

    @staticmethod
    def _covered(lower: list[str], exceptions, size: int) -> set[int]:
        n = len(lower)
        return {
            k
            for e in exceptions
            for j in range(n - len(e) + 1)
            if lower[j : j + len(e)] == e
            for k in range(j, j + len(e) - size + 1)
        }

    @staticmethod
    def _matches(lower: list[str], kinds: list[str], start: int, slots) -> bool:
        if start + len(slots) > len(lower):
            return False
        for offset, slot in enumerate(slots):
            unit, kind = lower[start + offset], kinds[start + offset]
            if slot in ("consonant", "vowel"):
                if kind != slot:
                    return False
            elif unit not in slot:
                return False
        return True

    @staticmethod
    def _inside(lower: list[str], at: int, strings) -> bool:
        n = len(lower)
        for e in strings:
            for j in range(max(0, at + 2 - len(e)), min(at, n - len(e)) + 1):
                if lower[j : j + len(e)] == e:
                    return True
        return False

    def _onset(self, lower: list[str], at: int) -> bool:
        pair = lower[at] + lower[at + 1]
        if pair not in self.rules.onsets:
            return False
        if pair not in self._contexts:
            return True
        only, exceptions = self._contexts[pair]
        if only is not None and not self._inside(lower, at, only):
            return False
        return not self._inside(lower, at, exceptions)

    def unit_breaks(self, us: list[str]) -> set[int]:
        r = self.rules
        n = len(us)
        lower = [u.lower() for u in us]
        kinds = [self.kind(u) for u in us]

        standalone: set[int] = set()
        for i, kind in enumerate(kinds):
            if kind == "syllable":
                standalone |= {i, i + 1}
        after_article: set[int] = set()
        jinkim_onset: set[int] = set()
        for i, unit in enumerate(lower):
            if unit in r.jinkim_articles:
                standalone.add(i)
                after_article.add(i + 1)
            elif unit in r.jinkim_onsets:
                jinkim_onset.add(i)
                after_article.add(i + 1)

        prefix_length = 0
        for prefix, followed_by, exceptions in self._prefixes:
            size = len(prefix)
            if 0 in self._covered(lower, exceptions, size):
                continue
            if n > size and lower[:size] == prefix and self._matches(lower, kinds, size, followed_by):
                prefix_length = size
                standalone.add(prefix_length)
                break

        hosts = {i + 1 for i, kind in enumerate(kinds) if kind == "syllable"}
        if prefix_length:
            hosts.add(prefix_length)
        inside_prefix: set[int] = set()
        for prefix, followed_by, exceptions, only_after in self._inner:
            size = len(prefix)
            excluded = self._covered(lower, exceptions, size)
            for i in range(n - size):
                if i in excluded:
                    continue
                if lower[i : i + size] == prefix and self._matches(lower, kinds, i + size, followed_by):
                    standalone |= {i + size} if only_after else {i, i + size}
                    hosts.add(i + size)
                    inside_prefix |= set(range(i + 1, i + size))
        todo = sorted(hosts)
        while todo:
            at = todo.pop(0)
            for prefix, followed_by, exceptions in self._again:
                size = len(prefix)
                if at in self._covered(lower, exceptions, size):
                    continue
                if n > at + size and lower[at : at + size] == prefix and self._matches(lower, kinds, at + size, followed_by):
                    standalone.add(at + size)
                    inside_prefix |= set(range(at + 1, at + size))
                    if at == prefix_length:
                        prefix_length = at + size
                    if at + size not in hosts:
                        hosts.add(at + size)
                        todo.append(at + size)
                    break
        held: set[int] = set()
        for h in hosts:
            if h + 1 < n and kinds[h] == kinds[h + 1] == "consonant" and lower[h] in r.articles:
                end = h
                while end < n and kinds[end] == "consonant":
                    end += 1
                held |= set(range(h + 1, end))

        onset_rule: set[int] = set()
        i = 0
        while i < n:
            if kinds[i] != "consonant":
                i += 1
                continue
            end = i
            while end < n and kinds[end] == "consonant":
                end += 1
            if i > 0 and end < n:
                if end - i == 1:
                    onset_rule.add(i)
                elif self._onset(lower, end - 2):
                    onset_rule.add(end - 2)
                elif end - i >= 3 and lower[end - 2] in r.sonorants:
                    onset_rule.add(end - 2)
                else:
                    onset_rule.add(end - 1)
            i = end

        breaks = {b for b in standalone if b >= r.min_before_syllable}
        breaks |= {b for b in jinkim_onset if b >= r.min_before_syllable and b not in held}
        breaks |= {
            b
            for b in onset_rule
            if b >= r.min_before and b >= prefix_length and b not in held and b not in inside_prefix
        }
        breaks = {b for b in breaks if n - b >= r.min_after and b not in after_article}
        if not r.lone_consonants:
            breaks = self._join_lone_consonants(lower, kinds, hosts, breaks)
        return breaks

    def _has_vowel(self, lower: list[str], kinds: list[str]) -> bool:
        carriers = self.rules.carry_a_vowel | self.rules.jinkim_articles | self.rules.jinkim_onsets
        return any(k != "consonant" or u in carriers for u, k in zip(lower, kinds))

    def _join_lone_consonants(self, lower, kinds, hosts, breaks: set[int]) -> set[int]:
        n = len(lower)
        if not self._has_vowel(lower, kinds):
            return set()
        breaks = set(breaks)
        while True:
            cuts = sorted(breaks)
            for a, z in zip([0] + cuts, cuts + [n]):
                if self._has_vowel(lower[a:z], kinds[a:z]):
                    continue
                if a == 0:
                    breaks.discard(z)
                elif z == n:
                    breaks.discard(a)
                elif a in hosts and kinds[z] != "syllable":
                    breaks.discard(z)
                else:
                    breaks.discard(a)
                break
            else:
                return breaks

    def word_breaks(self, word: str) -> list[int]:
        us = units(word)
        chosen = self.unit_breaks(us)
        offsets, offset = [], 0
        for i, u in enumerate(us):
            if i in chosen:
                offsets.append(offset)
            offset += len(u)
        return offsets

    def breaks(self, text: str) -> list[int]:
        offsets: list[int] = []
        i = 0
        while i < len(text):
            if not is_word_char(text[i]):
                i += 1
                continue
            end = i
            while end < len(text) and is_word_char(text[end]):
                end += 1
            offsets.extend(i + o for o in self.word_breaks(text[i:end]))
            i = end
        return offsets

    def hyphenate(self, text: str, mark: str = SOFT_HYPHEN) -> str:
        out, last = [], 0
        for offset in self.breaks(text):
            out.append(text[last:offset])
            out.append(mark)
            last = offset
        out.append(text[last:])
        return "".join(out)


def hyphenate(text: str, mark: str = SOFT_HYPHEN) -> str:
    return Hyphenator().hyphenate(text, mark)
