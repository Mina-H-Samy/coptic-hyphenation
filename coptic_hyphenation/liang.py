import re
from pathlib import Path

_COMMENT = re.compile(r"%.*")
_BLOCK = re.compile(r"\\(patterns|hyphenation)\s*\{([^}]*)\}", re.S)
_SETTING = re.compile(r"^%\s*(typesetting|left|right|hyphenationmin)\s*:\s*(\d*)\s*$")


def header_settings(text: str) -> dict[str, int]:
    found, section = {}, None
    for line in text.splitlines():
        if not line.startswith("%"):
            break
        m = _SETTING.match(line)
        if not m:
            if re.match(r"^%\s*\w+\s*:", line):
                section = None
            continue
        key, value = m.groups()
        if key == "typesetting":
            section = "typesetting"
        elif key == "hyphenationmin" and value:
            found["hyphenationmin"] = int(value)
        elif section == "typesetting" and value:
            found[key] = int(value)
    return found


def parse_pattern(pattern: str) -> tuple[str, list[int]]:
    letters, values = [], [0]
    for ch in pattern:
        if ch.isdigit():
            values[-1] = int(ch)
        else:
            letters.append(ch)
            values.append(0)
    return "".join(letters), values


class Patterns:
    def __init__(self, patterns, exceptions=(), left: int = 1, right: int = 1, shortest: int = 0):
        self.table: dict[str, list[int]] = {}
        for p in patterns:
            letters, values = parse_pattern(p)
            if letters in self.table:
                values = [max(a, b) for a, b in zip(self.table[letters], values)]
            self.table[letters] = values
        self.longest = max((len(k) for k in self.table), default=0)
        self.exceptions = {e.replace("-", "").lower(): e.lower() for e in exceptions}
        self.left, self.right, self.shortest = left, right, shortest

    @classmethod
    def load(cls, path: Path, exceptions: bool = True) -> "Patterns":
        text = Path(path).read_text(encoding="utf-8")
        if not Path(path).suffix == ".tex":
            return cls(text.split())
        settings = header_settings(text)
        body = "\n".join(_COMMENT.sub("", line) for line in text.splitlines())
        found = {"patterns": [], "hyphenation": []}
        for kind, block in _BLOCK.findall(body):
            found[kind].extend(block.split())
        return cls(
            found["patterns"],
            found["hyphenation"] if exceptions else (),
            settings.get("left", 1),
            settings.get("right", 1),
            settings.get("hyphenationmin", 0),
        )

    def values(self, word: str) -> list[int]:
        w = "." + word.lower() + "."
        v = [0] * (len(w) + 1)
        for i in range(len(w)):
            for j in range(i + 1, min(len(w), i + self.longest) + 1):
                found = self.table.get(w[i:j])
                if found:
                    for k, x in enumerate(found):
                        if x > v[i + k]:
                            v[i + k] = x
        return v

    def word_breaks(self, word: str) -> list[int]:
        n = len(word)
        if n < self.shortest:
            return []
        lower = word.lower()
        if lower in self.exceptions:
            found, k = set(), 0
            for ch in self.exceptions[lower]:
                if ch == "-":
                    found.add(k)
                else:
                    k += 1
        else:
            v = self.values(word)
            found = {k for k in range(1, n) if v[k + 1] % 2}
        return [k for k in range(self.left, n - self.right + 1) if k in found]

    def hyphenate(self, word: str, mark: str = "-") -> str:
        out, last = [], 0
        for k in self.word_breaks(word):
            out.append(word[last:k])
            out.append(mark)
            last = k
        out.append(word[last:])
        return "".join(out)

    def __len__(self) -> int:
        return len(self.table)
