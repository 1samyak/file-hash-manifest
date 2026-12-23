"""Generate deterministic SHA-256 manifests and compare directory contents."""
import argparse
import hashlib
import json
import os
from pathlib import Path


def digest(path):
    sha = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            sha.update(chunk)
    return sha.hexdigest()


def manifest(root):
    directory = Path(root)
    if directory.is_symlink() or not directory.is_dir():
        raise ValueError("expected a real directory")
    files = {}
    def onerror(exc):
        raise exc
    for current, dirs, names in os.walk(directory, followlinks=False, onerror=onerror):
        base = Path(current)
        dirs[:] = sorted(d for d in dirs if not (base / d).is_symlink())
        for name in sorted(names):
            path = base / name
            if not path.is_symlink() and path.is_file():
                files[path.relative_to(directory).as_posix()] = digest(path)
    return dict(sorted(files.items()))


def compare(old, current):
    if not isinstance(old, dict) or any(not isinstance(k, str) or not isinstance(v, str) or len(v) != 64 or set(v) - set("0123456789abcdef") for k, v in old.items()):
        raise ValueError("invalid manifest: expected path-to-SHA256 mapping")
    added = sorted(current.keys() - old.keys())
    missing = sorted(old.keys() - current.keys())
    changed = sorted(name for name in old.keys() & current.keys() if old[name] != current[name])
    return {"valid": not (added or missing or changed), "added": added, "missing": missing, "changed": changed}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="action", required=True)
    create = sub.add_parser("create")
    create.add_argument("directory")
    verify = sub.add_parser("verify")
    verify.add_argument("directory")
    verify.add_argument("manifest_file")
    args = p.parse_args()
    try:
        current = manifest(args.directory)
        if args.action == "create":
            print(json.dumps(current, indent=2))
            return 0
        old = json.loads(Path(args.manifest_file).read_text(encoding="utf-8"))
        result = compare(old, current)
        print(json.dumps(result, indent=2))
        return int(not result["valid"])
    except (OSError, ValueError) as exc:
        p.error(str(exc))


if __name__ == "__main__":
    raise SystemExit(main())
