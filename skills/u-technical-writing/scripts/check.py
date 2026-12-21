#!/usr/bin/env python3
"""Check markdown prose for mechanical technical-writing violations."""
import re
import sys
from pathlib import Path

VOCABULARY = (
    (7, r"additionally|crucial|delve|enhance|foster|landscape|pivotal|showcase|testament|"
        r"underscore|vibrant|robust|seamless"),
    (26, r"substrate|wedge|vector|nexus|primitive|harness|surface|scaffolding|paradigm|"
         r"ratchet|north[ \t]+star|flywheel"),
    (31, r"utilize|leverage"),
)
PATTERNS = (
    (8, r"\b(?:serves\s+as|stands\s+as|boasts)\b", "use 'is' or 'has'"),
    (9, r"\bnot\s+just\b[^.!?]*?\bbut\b", "state the point without 'not just ... but'"),
    (13, r"[—–]|(?<=[^\s|])[ \t]+-[ \t]+(?=[^\s|])", "dash used as punctuation"),
    (18, r"[\U0001F1E6-\U0001F1FF\U0001F300-\U0001F6FF\U0001F900-\U0001FAFF⏩✅❌✨⚠❗❓]"
         r"|[^\s]\ufe0f|[0-9#*]\ufe0f?\u20e3", "decorative emoji"),
    (19, r"[‘’‚‛“”„‟]", "use straight quotes"),
    (20, r"\b(?:i\s+hope\s+this\s+helps|let\s+me\s+know\s+if)\b", "chatbot phrase"),
)
FENCE = re.compile(r"^( {0,3})(?:(?:[-+*]|\d{1,9}[.)])[ \t]+)?(`{3,}|~{3,})(.*)$")
INLINE = re.compile(r"(?<![`\\])(`+)(?!`).*?(?<!`)\1(?!`)", re.S)
ATX_HEADING = re.compile(r"^ {0,3}#{1,6}[ \t]+(.+?)\s*#*\s*$")
SETEXT_UNDERLINE = re.compile(r"^ {0,3}(?:=+|-+)\s*$")
TITLE_WORDS = set("a an and as at but by for from in nor of on or per the to via with".split())
CODE = "\x00"


def prose_blocks(text):
    fence = None
    lines = []
    for number, line in enumerate([*text.splitlines(), ""], 1):
        line = re.sub(r"^(?: {0,3}>[ \t]?)+", "", line)
        if fence:
            if fence.fullmatch(line):
                fence = None
            continue
        marker = FENCE.match(line)
        if marker and (marker[2][0] == "~" or "`" not in marker[3]):
            run = marker[2]
            indent = marker.start(2) if marker.start(2) > len(marker[1]) else 0
            fence = re.compile(rf" {{0,{indent + 3}}}{run[0]}{{{len(run)},}}[ \t]*")
        if fence or not line.strip():
            if lines:
                yield start, INLINE.sub(lambda match: CODE + ("\n" + CODE) * match[0].count("\n"), "\n".join(lines))
                lines = []
        else:
            if not lines:
                start = number
            lines.append(line)


def looks_title_case(heading):
    words = re.findall(r"[A-Za-z][A-Za-z'-]*", heading)
    significant = [word for word in words if word.lower() not in TITLE_WORDS and not word.isupper()]
    return len(significant) >= 2 and all(word.istitle() for word in significant)


def check_text(text, filename="<text>"):
    findings = []
    for start, block in prose_blocks(text):
        for rule, pattern, message in PATTERNS:
            for match in re.finditer(pattern, block, re.I):
                findings.append((filename, start + block.count("\n", 0, match.start()), rule, message))
        lines = block.split("\n")
        for offset, line in enumerate(lines):
            number = start + offset
            for rule, words in VOCABULARY:
                for match in re.finditer(rf"\b(?:{words})\b", line, re.I):
                    findings.append((filename, number, rule, f"banned vocabulary: {match[0]}"))
            heading = ATX_HEADING.match(line)
            if heading and looks_title_case(heading[1]):
                findings.append((filename, number, 17, "use sentence case for headings"))
            elif offset and SETEXT_UNDERLINE.fullmatch(line):
                previous = lines[offset - 1].strip()
                if re.match(r"[A-Za-z]", previous) and looks_title_case(previous):
                    findings.append((filename, number - 1, 17, "use sentence case for headings"))
    return sorted(findings, key=lambda finding: finding[1:3])


def self_test():
    clean = (
        "# Run the CLI\n\n- Re-run with `leverage —` or ``a ` crucial``.\n"
        "It has three features and checks the YAML file.\n\n"
        "Use `not just\ncrucial but useful` here.\n\n"
        "````md\n```\n    ````\n— crucial\n````\n\n"
        "> ~~~ sh\n> ```\n> crucial 🎉\n> ~~~\n\nDone.\n"
    )
    assert check_text(clean) == []
    sample = (
        "# How to Run Tests\n\n"
        "It stands as a “robust” tool – and boasts results — but not just speed,\n"
        "but lower cost. It serves as a north star - and helps utilize tools. 🎉\n"
        "Let me know if you agree. I hope this helps!\n\n"
        "More Test Results\n-----------------\n"
    )
    assert [(line, rule) for _, line, rule, _ in check_text(sample)] == [
        (1, 17), (3, 7), (3, 8), (3, 8), (3, 9), (3, 13), (3, 13), (3, 19),
        (3, 19), (4, 8), (4, 13), (4, 18), (4, 26), (4, 31), (5, 20), (5, 20), (7, 17),
    ]


def main(argv):
    if argv == ["--self-test"]:
        self_test()
        return 0

    status = 0
    for arg in argv:
        path = Path(arg)
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeError) as error:
            print(f"{path}: {error}", file=sys.stderr)
            status = 2
            continue
        for filename, line, rule, message in check_text(text, str(path)):
            print(f"{filename}:{line}: rule {rule}: {message}")
            status = max(status, 1)
    return status


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
