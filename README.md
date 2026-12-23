# File Hash Manifest

Create and verify reproducible SHA-256 manifests of a directory. Compare contents to detect modifications, missing files and extra files without loading whole files into memory.

```
python hash_manifest.py create ./data > snapshot.json
python hash_manifest.py verify ./data snapshot.json
python -m unittest -v
```

Python 3.10+; standard library only. Manifest keys are sorted relative POSIX paths. Symbolic links (including linked directories) are skipped; empty directories, permissions and timestamps are not represented. Keep the manifest outside the data directory. Verification returns exit 1 for any difference and 2 for invalid input.

This is an integrity check, not a substitute for a signed manifest or an immutable snapshot. Files modified during the scan can yield inconsistent results.

MIT licensed.
