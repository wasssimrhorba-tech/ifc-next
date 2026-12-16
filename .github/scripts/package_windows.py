"""Build a distribution from the optimized Windows CLI and test the extracted copy."""

import argparse
import hashlib
from pathlib import Path
import subprocess
import sys
import tempfile
import tomllib
import zipfile

ROOT = Path(__file__).resolve().parents[2]
NOTICES = ("FORK.md", "CHANGELOG.md", "COPYING", "COPYING.LESSER", "THIRD-PARTY-LICENSES.txt")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--exe", type=Path, default=ROOT / "target/release/ifcnext.exe")
    parser.add_argument("--output", type=Path, default=ROOT / "dist")
    parser.add_argument("--tag", help="Require this release tag to match the CLI version")
    args = parser.parse_args()
    manifest = ROOT / "crates/ifcnext-cli/Cargo.toml"
    version = tomllib.loads(manifest.read_text(encoding="utf-8"))["package"]["version"]
    tag = "ifcnext-" + version.replace("+", "-")
    if args.tag is not None and args.tag != tag:
        parser.error(f"Expected tag {tag} for CLI version {version}, got {args.tag}")

    args.output.mkdir(parents=True, exist_ok=True)
    archive = args.output / f"{tag}-windows-x86_64.zip"
    with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as bundle:
        bundle.write(args.exe, "ifcnext.exe")
        for name in NOTICES:
            bundle.write(ROOT / name, name)

    with tempfile.TemporaryDirectory() as work:
        with zipfile.ZipFile(archive) as bundle:
            bundle.extractall(work)
        exe = Path(work) / "ifcnext.exe"
        if digest(exe) != digest(args.exe):
            raise SystemExit("Extracted executable differs from the release build")
        reported = subprocess.check_output([exe, "--version"], text=True, timeout=20).strip()
        if reported != f"ifcnext {version}":
            raise SystemExit(f"Expected ifcnext {version}, got {reported}")
        subprocess.run([sys.executable, Path(__file__).with_name("verify_mcp.py"), exe, version], check=True)
        sums = "".join(f"{digest(path)}  {path.name}\n" for path in (archive, exe))
    (args.output / "SHA256SUMS.txt").write_bytes(sums.encode("ascii"))
    print(sums)


if __name__ == "__main__":
    main()
