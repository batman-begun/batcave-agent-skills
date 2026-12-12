"""Bundle identity includes relative paths and bytes, independent of OS modes."""
import hashlib
import json
from pathlib import Path


def digest(folder: Path) -> str:
    if folder.is_symlink() or not folder.is_dir():
        raise ValueError(f'Expected regular directory: {folder}')
    rows = []
    for path in sorted(folder.rglob('*')):
        if path.is_symlink():
            raise ValueError(f'Unexpected symlink: {path}')
        if path.is_dir():
            continue
        if not path.is_file():
            raise ValueError(f'Unexpected special file: {path}')
        rows.append((path.relative_to(folder).as_posix(), hashlib.sha256(path.read_bytes()).hexdigest()))
    return hashlib.sha256(json.dumps(rows, separators=(',', ':')).encode()).hexdigest()
