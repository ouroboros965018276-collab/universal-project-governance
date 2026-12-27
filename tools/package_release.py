#!/usr/bin/env python3
"""Build a deterministic ZIP from the compiler-verified installable runtime."""
from __future__ import annotations
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

REPO = Path(__file__).resolve().parents[1]
RUNTIME = REPO / "universal-project-governance"
sys.path.insert(0, str(REPO / "compiler"))
from compile_governance import compare_dirs, compile_runtime


def run(*args):
    subprocess.run([sys.executable, "-B", *map(str, args)], cwd=str(REPO), check=True,
                   env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})


def write_archive(skill, output):
    """Package only the verified compiler output, with portable names and modes."""
    with zipfile.ZipFile(output, "w") as archive:
        files = (p for p in skill.rglob("*") if p.is_file())
        for path in sorted(files, key=lambda p: p.relative_to(skill).as_posix()):
            relative = path.relative_to(skill).as_posix()
            entry = zipfile.ZipInfo(skill.name + "/" + relative, date_time=(1980, 1, 1, 0, 0, 0))
            entry.create_system = 3
            script = relative.startswith("scripts/") and path.suffix == ".py"
            entry.external_attr = (0o100755 if script else 0o100644) << 16
            archive.writestr(entry, path.read_bytes(), compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)


def publish(files, output):
    """Never overwrite an existing release. An interrupted matching pair can be completed."""
    pending = []
    for staged in files:
        target = output / staged.name
        if os.path.lexists(target):
            if target.is_symlink() or not target.is_file() or target.read_bytes() != staged.read_bytes():
                raise ValueError("conflicting release file: %s" % target)
        else:
            pending.append((staged, target))
    for staged, target in pending:
        # Staging is on the destination volume. Linking creates the name exclusively.
        os.link(staged, target)
    for staged in files:
        if (output / staged.name).read_bytes() != staged.read_bytes():
            raise ValueError("published release differs from staged bytes")


def build(skill, output):
    if skill.resolve() != RUNTIME or getattr(RUNTIME.lstat(), "st_file_attributes", 0) & 0x400:
        raise ValueError("package the canonical repository runtime only")
    output = output.resolve()
    if RUNTIME == output or RUNTIME in output.parents:
        raise ValueError("release output must be outside the runtime")
    with tempfile.TemporaryDirectory() as work:
        staged = Path(work) / RUNTIME.name
        compile_runtime(REPO, staged)
        run(staged / "scripts/validate_integrity.py", RUNTIME)
        errors = compare_dirs(staged, RUNTIME)
        if errors:
            raise ValueError("\n".join(errors))
        run("tools/governance_lint.py", ".")
        run("tools/validate_skill_bundle.py", staged)
        version = json.loads((staged / "policy-index.json").read_bytes())["version"]
        name = "%s-v%s.zip" % (staged.name, version)
        if Path(name).name != name or "\\" in name:
            raise ValueError("invalid version for archive")
        output.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=str(output)) as publishing:
            archive = Path(publishing) / name
            write_archive(staged, archive)
            digest = hashlib.sha256(archive.read_bytes()).hexdigest()
            checksum = archive.with_suffix(".zip.sha256")
            checksum.write_bytes(("%s  %s\n" % (digest, name)).encode("ascii"))
            publish((archive, checksum), output)
    print("archive: %s" % (output / name))
    print("sha256:  %s" % digest)
    print("checksum: %s" % (output / checksum.name))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("skill", nargs="?", default=str(RUNTIME), type=Path)
    parser.add_argument("--output-dir", default="dist", type=Path)
    args = parser.parse_args()
    try:
        build(args.skill, args.output_dir)
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as exc:
        print("error: %s" % exc, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
