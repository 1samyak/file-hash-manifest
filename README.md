# File Hash Manifest

Snapshot the content hashes of a directory so another run can detect missing, extra or changed files. Use it to check a dataset transfer or compare a known artifact set after processing.

## Create and verify

```sh
mkdir -p data
printf 'example data\n' > data/sample.txt
python hash_manifest.py create ./data > snapshot.json
python hash_manifest.py verify ./data snapshot.json
```

The snapshot is a JSON map of relative POSIX paths to SHA-256 digests. Verification returns valid plus added, missing and changed filename lists.

```sh
printf 'updated\n' > data/sample.txt
python hash_manifest.py verify ./data snapshot.json
```

The second verification flags sample.txt as changed and exits 1. Keep snapshot.json outside the data directory to avoid hashing the manifest itself.

## Scope

Regular files are hashed in 1 MiB chunks using Python's hashlib, and entries are sorted for deterministic output. Symlinks, including linked directories, are skipped. Empty folders, permissions and timestamps are not represented. The root must be a real directory.

Exit 0 means no difference (or manifest creation succeeded), 1 means file content/set differences, and 2 means invalid input or I/O failure. This verifies content, not authenticity: it cannot replace signatures or an immutable source snapshot. Concurrent changes to files while reading can produce inconsistent results.

Python 3.10+; no dependencies.

```sh
python -m unittest -v
```

MIT licensed.
