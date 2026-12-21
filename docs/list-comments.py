import os
import re
import subprocess
import sys

SLASH = r"//[^\n]*|/\*.*?\*/"
DOUBLE = r'"(?:\\.|[^"\\\n])*"'
SINGLE = r"'(?:\\.|[^'\\\n])*'"

JS = re.compile(
    rf"(?P<comment>{SLASH})|{DOUBLE}|{SINGLE}|`(?:\\.|[^`\\])*`"
    r"|(?:(?<=[=(,:;!&|?{}\[\n>])|(?<=return))[ \t]*/(?![/*])(?:\\.|\[(?:\\.|[^\]\\\n])*\]|[^/\\\[\n])+/",
    re.S,
)
GO = re.compile(rf"(?P<comment>{SLASH})|{DOUBLE}|{SINGLE}|`[^`]*`", re.S)
RUST = re.compile(
    rf'(?P<comment>{SLASH}|#!?\[(?:doc|allow|expect)\b[^\n]*)|\bb?r(?P<hashes>#*)".*?"(?P=hashes)'
    r'|"(?:\\.|[^"\\])*"|\'(?:\\.[^\'\n]*|[^\'\\\n])\'',
    re.S,
)
PYTHON = re.compile(
    r"(?P<comment>\#[^\n]*)"
    r'|(?P<string>\b[rRuUbBfFtT]{1,2}(?:"""(?:\\.|[^\\])*?"""|\'\'\'(?:\\.|[^\\])*?\'\'\')'
    r'|"""(?:\\.|[^\\])*?"""|\'\'\'(?:\\.|[^\\])*?\'\'\''
    rf"|{DOUBLE}|{SINGLE})",
    re.S,
)

LANGUAGES = {
    **dict.fromkeys(["js", "jsx", "mjs", "cjs", "ts", "tsx", "mts", "cts"], JS),
    "go": GO,
    "rs": RUST,
    "py": PYTHON,
    "pyi": PYTHON,
}


def git(*args):
    return subprocess.run(
        ["git", "-c", "core.quotePath=false", *args],
        check=True,
        capture_output=True,
        encoding="utf-8",
        errors="replace",
    ).stdout


def is_docstring(source, match):
    line_start = source.rfind("\n", 0, match.start()) + 1
    if source[line_start : match.start()].strip():
        return False
    before = re.sub(r"(?m)^\s*#[^\n]*$", "", source[:line_start]).rstrip()
    if match["string"].lstrip("rRuUbBfFtT")[:3] in ('"""', "'''"):
        return not before or before[-1] not in "(,=+[{%\\"
    return not before or before[-1] == ":"


def comments(source, pattern):
    for match in pattern.finditer(source):
        text = match["comment"]
        if text is None and pattern is PYTHON and is_docstring(source, match):
            text = match["string"]
        if text is not None:
            first = source.count("\n", 0, match.end() - len(text)) + 1
            yield first, first + text.count("\n"), text


def changed_files(diff_range):
    fields = iter(
        git("diff", "--no-ext-diff", "-M", "--diff-filter=d", "--name-status", "-z", diff_range)
        .rstrip("\0")
        .split("\0")
    )
    for status in filter(None, fields):
        yield [next(fields) for _ in range(2 if status[0] in "RC" else 1)]


def changed_spans(diff_range, paths):
    diff = git("diff", "--no-ext-diff", "--no-color", "-M", "-U0", diff_range, "--", *paths)
    for start, count in re.findall(r"(?m)^@@ -\S+ \+(\d+)(?:,(\d+))? @@", diff):
        start, count = int(start), int(count or 1)
        yield (start, start + count - 1) if count else (start + 1, start)


def main():
    if len(sys.argv) != 2 or ".." not in sys.argv[1]:
        sys.exit("usage: list-comments.py <from>...<to>")
    diff_range = sys.argv[1]
    head = re.split(r"\.{2,3}", diff_range)[-1] or "HEAD"
    os.chdir(git("rev-parse", "--show-toplevel").strip())
    total = 0
    unread = []
    for paths in changed_files(diff_range):
        path = paths[-1]
        pattern = LANGUAGES.get(path.rsplit(".", 1)[-1])
        if pattern is None:
            unread.append(path)
            continue
        spans = list(changed_spans(diff_range, paths))
        source = git("show", f"{head}:{path}")
        for first, last, text in comments(source, pattern):
            if any(first <= end and start <= last for start, end in spans):
                total += 1
                print(f"{path}:{first}: {text}")
    print(f"{total} comments")
    for path in unread:
        if not path.startswith("work/"):
            print(f"not read: {path}")


main()
