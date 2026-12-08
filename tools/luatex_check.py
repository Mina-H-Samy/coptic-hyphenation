"""Check that LuaTeX breaks words the way liang.py says a pattern file does.

    python3 tools/luatex_check.py PATTERNS.tex WORDLIST [WORDLIST ...]

Loads the file's patterns (and exceptions) into a new LuaTeX language, hyphenates
every word of the lists, and compares the breaks with coptic_hyphenation.liang.
The minimums are the ones liang.py reads from the file's header. Needs luatex
(TeX Live).
"""

import argparse
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from coptic_hyphenation.generate import read_words  # noqa: E402
from coptic_hyphenation.liang import Patterns  # noqa: E402

DRIVER = """\
local function slurp(n) local f = io.open(n); local s = f:read("a"); f:close(); return s end
local pats, exc = slurp("patterns.txt"), slurp("exceptions.txt")
local seen = {}
for _, s in ipairs({pats, exc}) do for _, c in utf8.codes(s) do seen[c] = true end end
for word in io.lines("words.txt") do for _, c in utf8.codes(word) do seen[c] = true end end
for c in pairs(seen) do if c > 127 then tex.setlccode(c, c) end end
local l = lang.new(); l:patterns(pats); if #exc > 0 then l:hyphenation(exc) end; l:hyphenationmin(SHORTEST)
local id = l:id()
local out = io.open("breaks.txt", "w")
for word in io.lines("words.txt") do
  local head = node.new("glue"); local last = head
  for _, c in utf8.codes(word) do
    local g = node.new("glyph"); g.char = c; g.lang = id; g.left = LEFT; g.right = RIGHT
    g.font = font.current(); g.subtype = 1
    head, last = node.insert_after(head, last, g)
  end
  head, last = node.insert_after(head, last, node.new("glue"))
  lang.hyphenate(head)
  local pos, offs = 0, {}
  for n in node.traverse(head) do
    if n.id == node.id("disc") then offs[#offs + 1] = pos elseif n.id == node.id("glyph") then pos = pos + 1 end
  end
  out:write(word, "\\t", table.concat(offs, " "), "\\n")
  node.flush_list(head)
end
out:close()
"""
BLOCK = re.compile(r"\\(patterns|hyphenation)\s*\{([^}]*)\}", re.S)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("patterns", type=Path)
    parser.add_argument("words", nargs="+", type=Path)
    args = parser.parse_args()
    if not shutil.which("luatex"):
        sys.exit("luatex not found (it comes with TeX Live)")
    matcher = Patterns.load(args.patterns)
    body = "\n".join(re.sub(r"%.*", "", line) for line in args.patterns.read_text(encoding="utf-8").splitlines())
    blocks = {kind: text for kind, text in BLOCK.findall(body)}
    words = read_words(args.words)
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        (work / "patterns.txt").write_text(blocks.get("patterns", ""), encoding="utf-8")
        (work / "exceptions.txt").write_text(blocks.get("hyphenation", ""), encoding="utf-8")
        (work / "words.txt").write_text("\n".join(words) + "\n", encoding="utf-8")
        driver = DRIVER.replace("LEFT", str(matcher.left)).replace("RIGHT", str(matcher.right))
        (work / "check.lua").write_text(driver.replace("SHORTEST", str(max(matcher.shortest, 1))), encoding="utf-8")
        (work / "check.tex").write_text('\\font\\x=cmr10 \\x\\hyphenchar\\x=45\n\\directlua{dofile("check.lua")}\n\\end\n')
        run = subprocess.run(["luatex", "--interaction=nonstopmode", "check.tex"], cwd=work, capture_output=True, text=True)
        breaks = work / "breaks.txt"
        if not breaks.exists():
            sys.exit(f"luatex failed:\n{run.stdout[-2000:]}")
        differ = []
        for line in breaks.read_text(encoding="utf-8").splitlines():
            word, offsets = line.split("\t")
            tex = [int(k) for k in offsets.split()]
            if tex != matcher.word_breaks(word):
                differ.append((word, tex, matcher.word_breaks(word)))
    print(f"{len(words):,} words; LuaTeX and liang.py differ on {len(differ)}")
    for word, tex, ours in differ[:20]:
        print(f"  {word}: LuaTeX {tex}, liang.py {ours}")
    sys.exit(1 if differ else 0)


if __name__ == "__main__":
    main()
