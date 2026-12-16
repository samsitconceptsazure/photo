#!/usr/bin/env python3
"""Create reviewed SHA256 lock candidates from previously downloaded Linux amd64 CPython 3.12 wheels."""
import argparse
import hashlib
from pathlib import Path

from packaging.utils import parse_wheel_filename


def entries(directory):
    result = {}
    for path in sorted(directory.glob("*.whl")):
        name, version, _, tags = parse_wheel_filename(path.name)
        # Input wheels must be resolved for this target in a CPython 3.12 Linux amd64 environment.
        if not any(t.platform == "any" or ("linux" in t.platform and "x86_64" in t.platform) for t in tags):
            raise ValueError(f"Not a Linux amd64-compatible wheel: {path.name}")
        if name in result:
            raise ValueError(f"Duplicate wheel for {name}")
        result[name] = (str(version), hashlib.sha256(path.read_bytes()).hexdigest())
    if not result:
        raise ValueError("No wheels found")
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--runtime", type=Path, required=True)
    p.add_argument("--dev", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True, help="A new output directory for candidate locks")
    a = p.parse_args()
    runtime, dev = entries(a.runtime), entries(a.dev)
    if any(dev.get(n) != value for n, value in runtime.items()):
        p.error("Dev resolution must contain exactly the runtime wheel versions and hashes")
    a.out.mkdir(parents=True, exist_ok=False)
    for name, values in (("requirements.lock", runtime), ("requirements-dev.lock", dev)):
        (a.out / name).write_text(
            "# Candidate Linux x86_64 / CPython 3.12 wheel lock; review provenance and diffs.\n"
            + "".join(f"{n}=={v} --hash=sha256:{h}\n" for n, (v, h) in sorted(values.items()))
        )
    print("Candidate locks generated; review before replacing committed locks.")


if __name__ == "__main__":
    main()
