import tomllib
from dataclasses import dataclass
from pathlib import Path

DEFAULT_RULES = Path(__file__).resolve().parent.parent / "rules" / "coptic.toml"

Slot = frozenset[str] | str


@dataclass(frozen=True)
class Prefix:
    text: str
    followed_by: tuple[Slot, ...] = ()
    anywhere: bool = False
    not_in: tuple[str, ...] = ()
    only_after: bool = False
    again: bool = False
    again_followed_by: tuple[Slot, ...] | None = None


@dataclass(frozen=True)
class Rules:
    version: str
    vowels: frozenset[str]
    carry_a_vowel: frozenset[str]
    syllabic: frozenset[str]
    prefixes: tuple[Prefix, ...]
    articles: frozenset[str]
    jinkim_articles: frozenset[str]
    onsets: frozenset[str]
    onset_contexts: dict[str, tuple[tuple[str, ...] | None, tuple[str, ...]]]
    apart: frozenset[str]
    sonorants: frozenset[str]
    overline_marks: frozenset[str]
    overline_blocks_after: bool
    lone_consonants: bool
    min_before: int
    min_before_syllable: int
    min_after: int


def _slot(value) -> Slot:
    return value if isinstance(value, str) else frozenset(value)


def _contexts(entries) -> dict[str, tuple[tuple[str, ...] | None, tuple[str, ...]]]:
    out = {}
    for entry in entries:
        if "only_in" not in entry and "not_in" not in entry:
            continue
        for pair in entry["pairs"]:
            only = tuple(s for s in entry["only_in"] if pair in s) if "only_in" in entry else None
            out[pair] = (only, tuple(s for s in entry.get("not_in", ()) if pair in s))
    return out


def load(path: Path = DEFAULT_RULES) -> Rules:
    data = tomllib.loads(Path(path).read_text(encoding="utf-8"))
    minimums = data["minimums"]
    return Rules(
        version=data["meta"]["version"],
        vowels=frozenset(data["letters"]["vowels"]),
        carry_a_vowel=frozenset(data["letters"].get("carry_a_vowel", ())),
        syllabic=frozenset(data["syllabic"]["units"]),
        prefixes=tuple(
            Prefix(
                p["text"],
                tuple(_slot(s) for s in p.get("followed_by", ())),
                p.get("anywhere", False),
                tuple(p.get("not_in", ())),
                p.get("only_after", False),
                p.get("again", False),
                tuple(_slot(s) for s in p["again_followed_by"]) if "again_followed_by" in p else None,
            )
            for p in data["prefix"]
        ),
        articles=frozenset(data.get("articles", {}).get("letters", ())),
        jinkim_articles=frozenset(data.get("articles", {}).get("with_jinkim", ())),
        onsets=frozenset(pair for entry in data.get("onsets", []) for pair in entry["pairs"]),
        onset_contexts=_contexts(data.get("onsets", [])),
        apart=frozenset(pair for entry in data.get("apart", []) for pair in entry["pairs"]),
        sonorants=frozenset(data.get("sonorants", {}).get("letters", ())),
        overline_marks=frozenset(data.get("overline", {}).get("marks", ())),
        overline_blocks_after=data.get("overline", {}).get("block_after", False),
        lone_consonants=data.get("lone_consonants", {}).get("allowed", True),
        min_before=minimums["before"],
        min_before_syllable=minimums["before_syllable"],
        min_after=minimums["after"],
    )
