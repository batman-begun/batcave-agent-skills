"""Single-writer, offline folder adapter. Never execute a skill during installation."""
import argparse
import json
import re
import shutil
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from integrity import digest
from registry_core import SLUG


def check(folder, expected):
    if digest(folder) != expected:
        raise ValueError(f'Unexpected contents: {folder}')


def manage(repo, action, slug, root=None, previous=None):
    if not SLUG.fullmatch(slug):
        raise ValueError('Invalid ID')
    catalog = json.loads((repo / 'catalog.json').read_text())
    entry = next((e for e in catalog['skills'] if e['id'] == slug), None)
    if not entry:
        raise ValueError('Unknown ID')
    source = repo / 'skills' / slug
    current = entry['sha256']
    check(source, current)
    if action == 'plan':
        return entry
    if not root or root.is_symlink() or not root.is_dir():
        raise ValueError('Specify an existing, regular --root')
    root = root.resolve()
    target = root / slug
    if target.is_symlink() or repo.resolve() in target.parents or target in repo.resolve().parents:
        raise ValueError('Unsafe destination')
    receipt = dict(id=slug, sha256=current, path=str(target), action=action)
    if action == 'verify' or (action == 'install' and target.exists()):
        check(target, current)
        return receipt
    incoming, expected = source, current
    backup = None
    if action in ('update', 'rollback'):
        if not previous or not re.fullmatch('[0-9a-f]{64}', previous):
            raise ValueError('Supply trusted --previous SHA-256')
        old, expected = (previous, current) if action == 'update' else (current, previous)
        check(target, old)
        if old == expected:
            return receipt
        vault = root.parent / ('.' + root.name + '-batcave-backups')
        if vault.is_symlink():
            raise ValueError('Unsafe backup directory')
        vault.mkdir(mode=0o700, exist_ok=True)
        backup = vault / f'{slug}-{old}'
        if backup.exists() or backup.is_symlink():
            check(backup, old)
        if action == 'rollback':
            incoming = vault / f'{slug}-{previous}'
            check(incoming, previous)
        receipt.update(sha256=expected, backup=str(backup))
    elif action != 'install':
        raise ValueError('Unknown action')
    with tempfile.TemporaryDirectory(dir=root.parent) as tmp:
        stage = Path(tmp) / 'stage'
        displaced = Path(tmp) / 'old'
        shutil.copytree(incoming, stage, symlinks=True)
        check(stage, expected)
        if backup:
            check(target, old)
            if backup.exists():
                target.rename(displaced)
            else:
                target.rename(backup)
                displaced = backup
        try:
            stage.rename(target)
            check(target, expected)
        except BaseException:
            if not stage.exists() and target.exists():
                target.rename(stage)
            if backup:
                displaced.rename(target)
            raise
    return receipt


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('action', choices=['plan', 'verify', 'install', 'update', 'rollback'])
    parser.add_argument('slug')
    parser.add_argument('--root', type=Path)
    parser.add_argument('--previous')
    try:
        print(json.dumps(manage(HERE.parent, **vars(parser.parse_args())), indent=2))
    except (ValueError, OSError, KeyError) as exc:
        parser.error(str(exc))
