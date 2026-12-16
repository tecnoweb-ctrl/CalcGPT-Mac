#!/usr/bin/env python3
"""Keep the public shortcut reference in sync with calculator/src/shortcuts.c."""
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
HEADER = """# Statistics shortcuts

On the question screen press **2nd**, choose a category, then a topic. A menu
page has seven numbered entries. **Right** opens page two; **Left** returns.
**MODE** goes back. Selecting a topic inserts a prompt at the cursor without
sending it. Enter inputs in the displayed order, then press **ENTER**.

These are AI prompt templates for study, not built-in offline calculations.
For exams, AI and the external computer connection must be explicitly allowed.

## Examples

| Goal | Keys | Type after the inserted prompt |
| --- | --- | --- |
| P(X=3), binomial n=10, p=.4 | 2nd → 4 → 4 | `10,.4,=3` |
| P(X>12), normal mean 10, SD 2 | 2nd → 5 → 2 | `10,2,>12` |
| P(T>5), exponential rate .2 | 2nd → 6 → Right → 1 | `.2,>5` |
| Mean of 2, 5, 8 | 2nd → 1 → 1 | `2,5,8` |

Use explicit event syntax: `=3`, `>=3`, `<5`, or `2<=X<=6`. For probability
pairs use `0:.2,1:.8`. Gamma uses **shape, rate**, Weibull uses **shape, scale**,
normal uses **standard deviation**, and geometric/negative binomial prompts
count **trials including the success**. State a different convention explicitly.
For complex supports or joint distributions, spell out the valid region and
ask for clarification if the 240-character prompt limit is too short.

## Typing

| Key | Character/action |
| --- | --- |
| ALPHA | Toggle ABC / 123; numeric templates automatically select 123 |
| Y= | `<` |
| WINDOW | `>` |
| STO in 123 | `=` |
| TRACE | Space |
| GRAPH | `:` |
| ZOOM | Vertical bar, for conditional probability |
| 0 in ABC | Space |
| (-) in ABC | `?` |
| Left / Right | Move the editor cursor |
| DEL | Delete before cursor |

## All presets

The table is generated from the calculator source. `123` indicates numeric
entry after insertion; `ABC` indicates letters. You can toggle modes anytime.

"""


def render():
    source = (ROOT / "calculator/src/shortcuts.c").read_text()
    arrays = dict(re.findall(r"static const shortcut_t (\w+)\[\] = \{(.*?)\n\};", source, re.S))
    groups = re.findall(r'\{"([^\"]+)",(\w+),COUNT\(\w+\)\}', source)
    text = HEADER
    total = 0
    for number, (group, identifier) in enumerate(groups, 1):
        text += f"### {number}. {group}\n\n| Keys after 2nd | Topic | Inserted prompt | Mode |\n| --- | --- | --- | --- |\n"
        for index, (mode, label, prompt) in enumerate(re.findall(r'([NT])\("([^\"]+)", "([^\"]*)"\)', arrays[identifier])):
            selector = f"{number} → " + ("Right → " if index >= 7 else "") + str(index % 7 + 1)
            prompt = prompt.rstrip().replace("|", "\\|")
            text += f"| {selector} | {label} | `{prompt}` | {'123' if mode == 'N' else 'ABC'} |\n"
            total += 1
        text += "\n"
    if total != 62:
        raise ValueError(f"Expected 62 presets, found {total}; update reference expectations.")
    return text.rstrip() + "\n"


if __name__ == "__main__":
    target = ROOT / "docs/SHORTCUTS.md"
    result = render()
    if "--check" in sys.argv:
        if not target.exists() or target.read_text() != result:
            raise SystemExit("Shortcut docs are stale. Run python3 scripts/generate_shortcuts.py.")
        print("Shortcut reference matches all 62 source presets.")
    else:
        target.write_text(result)
