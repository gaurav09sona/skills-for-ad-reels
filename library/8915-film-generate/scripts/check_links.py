#!/usr/bin/env python3
"""Check markdown files for trailing whitespace and broken internal file links."""
import pathlib
import re
import sys


def main() -> int:
    trailing = []
    broken = []

    for path in pathlib.Path('.').rglob('*.md'):
        text = path.read_text(encoding='utf-8')

        for line_no, line in enumerate(text.splitlines(), 1):
            if line != line.rstrip():
                trailing.append((path, line_no))

        for match in re.finditer(r'(?<!!)\[([^\]]+)\]\(([^)]+)\)', text):
            link = match.group(2)
            if link.startswith('#') or link.startswith('http') or link.startswith('mailto:'):
                continue
            # Resolve relative to the file's parent directory, not CWD
            parent_dir = path.parent
            target = (parent_dir / link).resolve()
            if not target.exists():
                broken.append((path, link))

    if trailing:
        print('Trailing whitespace:')
        for path, line_no in trailing[:20]:
            print(f'  {path}:{line_no}')

    if broken:
        print('Broken internal links:')
        for path, link in broken:
            print(f'  {path} -> {link}')

    if trailing or broken:
        return 1

    print('OK')
    return 0


if __name__ == '__main__':
    sys.exit(main())
