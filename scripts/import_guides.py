"""Generate an offline derivative from a local, explicitly pinned Git object."""
import json
import re
import subprocess
import sys
from pathlib import Path
from posixpath import relpath

DEST = Path(__file__).resolve().parents[1] / 'skills/modern-web-guidance'


def main(repo):
    pin = json.loads((DEST / 'upstream.json').read_text())
    commit = pin['commit']

    def git(*args):
        return subprocess.check_output(['git', '-C', repo, *args])

    prefix = 'skills/modern-web-guidance/guides/'
    paths = git('ls-tree', '-r', '--name-only', commit, prefix).decode().splitlines()
    files = {Path(p).stem: p[len(prefix):] for p in paths}
    if len(files) != len(paths) or len(paths) != pin['guides']:
        raise ValueError('unexpected corpus or duplicate slug')
    index = ['# Offline guides', '']
    for slug, path in sorted(files.items()):
        if not re.fullmatch(r'[a-z0-9-]+/[a-z0-9-]+\.md', path):
            raise ValueError(path)
        target = DEST / 'guides' / path
        text = git('show', commit + ':' + prefix + path).decode()

        def link(match):
            key = match[1]
            return f'[{key}]({relpath(files[key], target.parent.name)})' if key in files else key

        adjusted = re.sub(r'`npx -y modern-web-guidance@latest retrieve "([^"]+)"`', link, text)
        if 'npx ' in adjusted:
            raise ValueError(path)
        adjusted = '\n'.join(line.rstrip() for line in adjusted.splitlines()).strip()
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(adjusted + '\n\n<!-- Batcave adaptation: offline references and normalized whitespace. -->\n')
        index.append(f'- [{slug}](guides/{path}) — {adjusted.splitlines()[0].lstrip("# ")}')
    (DEST / 'INDEX.md').write_text('\n'.join(index) + '\n')
    (DEST / 'LICENSE.upstream').write_bytes(git('show', commit + ':LICENSE'))


if __name__ == '__main__':
    main(sys.argv[1])
