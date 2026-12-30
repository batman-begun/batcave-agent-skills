"""Create a human review record without automatically approving appearance."""
import argparse
import hashlib
import json
from pathlib import Path


def record(paths, intent):
    if len(paths) != 3:
        raise ValueError('Supply close, medium and wide renders')
    views = {}
    for name, path in zip(('close', 'medium', 'wide'), paths):
        views[name] = dict(file=path.name, sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                           identity='', intended_sensation='', response_model='', contact='', history='', repair='')
    return dict(intent=intent, views=views, relighting='', motion='', encoded_playback='',
                evidence='', decision='pending')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--intent', required=True)
    p.add_argument('views', nargs=3, type=Path, help='Close, medium, wide in order')
    args = p.parse_args()
    print(json.dumps(record(args.views, args.intent), indent=2))
