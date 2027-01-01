# VOID Docwatch

A small, offline documentation agent for repositories with Markdown guides.
It checks relative links and images against the project tree. When a missing
file has a single case-insensitive filename match, Docwatch suggests a new path
relative to the source page. Ambiguous matches are left for a human to review.

## Quick start

Use Python 3.12 or newer. No packages, network access or credentials required.

```sh
python3 docwatch.py .
python3 docwatch.py --json /path/to/project
python3 -m unittest -v
```

For example, after moving a setup guide, you might see

```text
README.md:8 missing 'old/setup.md' -> try 'docs/setup.md'
1 broken links
```

Run the first command in CI from a clean checkout. Exit codes are 0 for
a clean scan, 1 for broken links and 2 for input errors. The agent never
modifies your files. Suggestions are filesystem paths. Preserve fragments and
encode spaces when applying them.

## Scope

Docwatch reads UTF-8 .md files and checks ordinary single-line inline links
and images. It skips external URLs, root-relative paths, fragments, fenced
examples and simple inline code. It does not validate anchors or parse full
CommonMark, reference links, HTML, nested parentheses or multiline links.
Symlinks, .git, venv, .venv, node_modules and __pycache__ are excluded.
Other untracked files count as targets.

## Contributing

Include a minimal Markdown example with bug reports. For parser changes,
add a regression test in test_docwatch.py and run the commands above.

[MIT license](LICENSE)
