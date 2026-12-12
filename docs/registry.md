# Distribution and recovery

A single registry can serve multiple hosts. Each host needs an initial instruction or configured source. No daemon pushes changes. Identify the approved Git commit independently. Use a clean checkout at that commit, preserving file bytes and hidden files. A branch name is useful for discovery only.

| Host capability | Method | Evidence |
| --- | --- | --- |
| Native sources such as Hermes taps | Resolve and inspect the selected version before native import. If pinning or recovery is unavailable, use the folder method when supported. | Native inventory and a task probe |
| Project skill folders with Python 3.9+ | Use [manager commands](../skills/batcave-skill-manager/SKILL.md) with the host-confirmed root. | Digest receipt, host reload and probe |
| Read-only browser or cloud agent | Read selected files at the pinned revision for this session. | Paths consulted and any gaps |

For a local smoke test on a clean checkout, run the following from the repository root. The temporary folder simulates storage only.

```sh
ROOT="$(mktemp -d)"
python3 -I scripts/manage.py install modern-web-guidance --root "$ROOT"
python3 -I scripts/manage.py verify modern-web-guidance --root "$ROOT"
grep 'dialog.md' "$ROOT/modern-web-guidance/INDEX.md"
```

## Integrity contract

The catalog retains v1 IDs and paths. Strict validators must use the updated schema for the added sha256 field. It hashes compact JSON pairs of relative POSIX path and file SHA-256 in Python Path order, including supporting files. File modes and empty directories are outside the digest. Review permissions separately. Keep caches and host metadata outside packages. Extra files intentionally block updates. This is drift detection, not signature verification.

Run updates from the new reviewed checkout using the previous trusted digest. The helper stages and verifies a copy, moves the old package to a sibling backup directory and checks the replacement. Roll back from the same checkout with the same previous digest. A repeated install never overwrites drift. Retain receipts separately. Use a single writer, trusted local folders and one filesystem. Pause host reloads during swaps. After an abrupt process kill between renames, check the sibling directory named .<root-name>-batcave-backups for <id>-<old-digest>, verify against the previous checkout and restore only to an absent destination.

## Updating the upstream snapshot

Review GoogleChrome release content, provenance, licensing, notices and changes before updating upstream.json. In a clean branch remove the previous generated guides directory, then run `python3 scripts/import_guides.py /path/to/local/upstream`. It reads Git objects at the pinned SHA without executing upstream code. Review the generated diff for new commands, external resources and dangling references. Bump package metadata and update the source link and count. Rebuild the catalog and run the tests in the README. Submit the exact diff for owner review. Never auto-promote a moving upstream revision.
