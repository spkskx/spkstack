import ast
import io
import os
import re
import subprocess
import sys
import tokenize
import warnings

OPENER = re.compile(r"""["`][A-Za-z][\w+.-]*://|'https?://|(?=(?P<line>//)|(?P<block>/\*))""")
BLOCK_EDGE = re.compile(r"/\*|\*/")
ATTRIBUTE = re.compile(r"#\s*!?\s*\[")
ATTRIBUTE_TOKEN = re.compile(
    r'\b[bc]?r(?P<hashes>#*)".*?"(?P=hashes)|"(?:\\.|[^"\\])*"'
    r"|'(?:\\[^\n][^'\n]*|[^'\\\n])'|//[^\n]*|(?P<block>/\*)|(?P<bracket>[\[\]])",
    re.S,
)
LISTED_ATTRIBUTE = re.compile(r"\b(?:doc|allow|expect|rustfmt)\b")

C_LIKE = {"js", "jsx", "mjs", "cjs", "ts", "tsx", "mts", "cts", "go", "rs"}
PYTHON = {"py", "pyi"}


def git(*args):
    command = ["git", "--literal-pathspecs", "-c", "core.quotePath=false", *args]
    return subprocess.run(command, check=True, stdout=subprocess.PIPE).stdout.decode("utf-8", "replace")


def block_end(source, start, nests):
    if not nests:
        return source.find("*/", start + 2) + 2 if "*/" in source[start + 2 :] else None
    depth = 0
    for edge in BLOCK_EDGE.finditer(source, start):
        depth += 1 if edge[0] == "/*" else -1
        if depth == 0:
            return edge.end()
    return None


def attribute_end(source, position):
    depth = 1
    while token := ATTRIBUTE_TOKEN.search(source, position):
        position = token.end()
        if token["block"]:
            position = block_end(source, token.start(), nests=True) or position
        elif token["bracket"]:
            depth += 1 if token["bracket"] == "[" else -1
            if depth == 0:
                return position
    return None


def possible_comments(source, is_rust):
    for opener in OPENER.finditer(source):
        start = opener.start()
        if opener["line"]:
            yield start, (source + "\n").index("\n", start)
        elif opener["block"] and (end := block_end(source, start, is_rust)):
            yield start, end
    for opener in ATTRIBUTE.finditer(source) if is_rust else ():
        end = attribute_end(source, opener.end())
        if end and LISTED_ATTRIBUTE.search(source, opener.end(), end):
            yield opener.start(), end


def c_like_comments(source, is_rust):
    shown_to = 0
    for start, end in sorted(possible_comments(source, is_rust)):
        text = source[start:end]
        if start < shown_to and (end <= shown_to or text.startswith("//")):
            continue
        first, last = (source.count("\n", 0, at) + 1 for at in (start, end))
        code_before = source[source.rfind("\n", 0, start) + 1 : start].strip()
        if first < last and code_before and "/*" in text[2:]:
            text = f"{text.splitlines()[0]} ... to line {last}"
        else:
            shown_to = max(shown_to, end)
        yield first, last, text


def python_comments(source):
    found = []
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Expr) and (
            isinstance(node.value, ast.JoinedStr)
            or isinstance(node.value, ast.Constant) and isinstance(node.value.value, str)
        ):
            text = ast.get_source_segment(source, node.value)
            found.append((node.value.lineno, node.value.end_lineno, text))
    for token in tokenize.generate_tokens(io.StringIO(source, newline="").readline):
        if token.type == tokenize.COMMENT:
            found.append((token.start[0], token.end[0], token.string))
    return sorted(found)


def comments(source, extension):
    if extension in PYTHON:
        return python_comments(source.removeprefix("\ufeff"))
    return c_like_comments(source, extension == "rs")


def changed_files(diff_range):
    fields = iter(
        git("diff", "--no-ext-diff", "-M", "--diff-filter=d", "--name-status", "-z", diff_range)
        .rstrip("\0")
        .split("\0")
    )
    for status in filter(None, fields):
        yield [next(fields) for _ in range(2 if status[0] in "RC" else 1)]


def changed_spans(diff_range, paths):
    flags = ["--no-ext-diff", "--no-textconv", "--text", "--no-color", "-M", "-U0"]
    diff = git("diff", *flags, diff_range, "--", *paths)
    for start, count in re.findall(r"(?m)^@@ -\S+ \+(\d+)(?:,(\d+))? @@", diff):
        start, count = int(start), int(count or 1)
        yield (start, start + count - 1) if count else (start + 1, start)


def main():
    if len(sys.argv) != 2 or ".." not in sys.argv[1]:
        sys.exit("usage: list-comments.py <from>...<to>")
    warnings.simplefilter("ignore")
    diff_range = sys.argv[1]
    head = re.split(r"\.{2,3}", diff_range)[-1] or "HEAD"
    os.chdir(git("rev-parse", "--show-toplevel").strip())
    total = 0
    unread = []
    for paths in changed_files(diff_range):
        path = paths[-1]
        extension = path.rsplit(".", 1)[-1]
        if extension not in C_LIKE | PYTHON:
            unread.append(path)
            continue
        try:
            found = list(comments(git("show", f"{head}:{path}"), extension))
        except (SyntaxError, ValueError, RecursionError, tokenize.TokenError) as error:
            unread.append(f"{path} ({type(error).__name__}: {error})")
            continue
        spans = list(changed_spans(diff_range, paths))
        for first, last, text in found:
            if any(first <= end and start <= last for start, end in spans):
                total += 1
                print(f"{path}:{first}: {text}")
    print(f"{total} comments")
    for path in unread:
        if not path.startswith("work/"):
            print(f"not read: {path}")


main()
