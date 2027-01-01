"""Find broken local Markdown links and suggest unique replacements."""
import argparse
from collections import defaultdict
import json
from pathlib import Path
import posixpath
import re
import sys
from urllib.parse import unquote

LINK = re.compile(r'!?\[[^\]]*\]\(\s*(?:<([^>]+)>|([^\s()]+))(?:\s+"[^"]*")?\s*\)')
FENCE = re.compile(r'^ {0,3}(`{3,}|~{3,})')
IGNORE = {'.git', '.venv', 'node_modules', '__pycache__', 'venv'}


def links(content):
    fence = None
    for number, line in enumerate(content.splitlines(), 1):
        if fence:
            if re.fullmatch(r' {0,3}' + fence[0] + '{' + str(len(fence)) + r',}\s*', line):
                fence = None
            continue
        if start := FENCE.match(line):
            fence = start[1]
            continue
        for match in LINK.finditer(re.sub(r'`[^`]*`', '', line)):
            raw = match[1] or match[2]
            if re.match(r'^(?:[a-zA-Z][\w+.-]*:|/)', raw):
                continue
            path = unquote(re.split('[?#]', raw, maxsplit=1)[0])
            if path:
                yield number, path


def audit(root):
    paths = set()
    names = defaultdict(list)
    docs = []
    for folder, dirs, files in root.walk(on_error=raise_error):
        dirs[:] = [d for d in dirs if d not in IGNORE and not (folder / d).is_symlink()]
        for name in dirs + files:
            item = folder / name
            if item.is_symlink():
                continue
            rel = item.relative_to(root).as_posix()
            paths.add(rel)
            names[name.casefold()].append(rel)
            if item.suffix.lower() == '.md' and item.is_file():
                docs.append(rel)
    for doc in sorted(docs):
        parent = posixpath.dirname(doc)
        for line, target in links((root / doc).read_text(encoding='utf-8')):
            dest = posixpath.normpath(posixpath.join(parent, target))
            if dest == '.' or dest in paths:
                continue
            matches = names[posixpath.basename(dest).casefold()]
            suggestion = posixpath.relpath(matches[0], parent or '.') if len(matches) == 1 else None
            yield dict(file=doc, line=line, missing=target, suggestion=suggestion)


def raise_error(error):
    raise error


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', nargs='?', default='.', type=Path)
    parser.add_argument('--json', action='store_true')
    args = parser.parse_args()
    try:
        problems = list(audit(args.root.resolve()))
    except (OSError, UnicodeError) as error:
        print(error, file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(problems, indent=2))
    else:
        for p in problems:
            print(f"{p['file']}:{p['line']} missing {p['missing']!r}" +
                  (f" -> try {p['suggestion']!r}" if p['suggestion'] else ""))
        print(f'{len(problems)} broken links')
    return int(bool(problems))


if __name__ == '__main__':
    sys.exit(main())
