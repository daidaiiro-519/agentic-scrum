"""Update only the configured, enabled Codex plugins. No external packages."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

SOURCES = {
    "agent-coordinator": "agent-coordinator",
    "agents-skills-builder": "agents-skills-schema",
    "knowledge-consult": "daidaiiro-lab",
    "diagram-check": "daidaiiro-lab",
    "tsutawaru-slides": "daidaiiro-lab",
}
MARKETS = sorted(set(SOURCES.values()))


def require(ok, reason):
    if not ok:
        raise RuntimeError(reason)


def url(market):
    return f"https://github.com/daidaiiro-519/{market}.git"


def cli(home, *args):
    command = [shutil.which("codex") or "codex", "plugin", *args]
    result = subprocess.run(command, cwd=home, timeout=120, capture_output=True,
                            env=dict(os.environ, CODEX_HOME=str(home),
                                     GIT_TERMINAL_PROMPT="0", GCM_INTERACTIVE="Never"))
    require(not result.returncode, f"codex plugin {' '.join(args)} failed ({result.returncode})")
    return result.stdout


def installed(home):
    rows = json.loads(cli(home, "list", "--json"))["installed"]
    found = {}
    for row in rows:
        name, market = row["name"], row["marketplaceName"]
        if name not in SOURCES and market not in MARKETS:
            continue
        require(SOURCES.get(name) == market and name not in found,
                f"Unexpected source or duplicate: {name}@{market}")
        src = row["marketplaceSource"]
        require(src["sourceType"] == "git" and src["source"] == url(market)
                and not src.get("ref"), f"Check source/ref: {market}")
        require(row["enabled"], f"Disabled plugin: {name}. No changes made.")
        found[name] = row["version"]
    require(set(found) == set(SOURCES), f"Missing plugins: {sorted(set(SOURCES)-set(found))}")
    return found


def version(v):
    require(isinstance(v, str) and re.fullmatch(r'[0-9]+\.[0-9]+\.[0-9]+', v),
            f"Unsupported version: {v}")
    return tuple(map(int, v.split(".")))


def digest(home, name, v):
    version(v)
    root = home / "plugins/cache" / SOURCES[name] / name / v
    require(root.is_dir() and not root.is_symlink(), f"Invalid cache: {name}")
    manifest = json.loads((root / "plugin.json").read_text(encoding="utf-8"))
    require(manifest["name"] == name and manifest["version"] == v, f"Bad manifest: {name}")
    files = {}
    for path in root.rglob("*"):
        require(not path.is_symlink(), f"Unexpected symlink: {path.name}")
        if path.is_file() and "__pycache__" not in path.parts and path.suffix != ".pyc":
            files[path.relative_to(root)] = hashlib.sha256(path.read_bytes()).digest()
    require(any(p.name == "SKILL.md" for p in files), f"Missing skills: {name}")
    return files


def snapshot(home):
    return {n: (v, digest(home, n, v)) for n, v in installed(home).items()}


def plan(before, after):
    changes = []
    for n in SOURCES:
        require(version(after[n][0]) >= version(before[n][0]), f"Refusing downgrade: {n}")
        if before[n] != after[n]:
            changes.append(n)
    return changes


def apply(home, before, after, changes):
    markets = sorted({SOURCES[n] for n in changes})
    paths = [Path(base) / m for m in markets for base in (".tmp/marketplaces", "plugins/cache")]
    backup = Path(tempfile.mkdtemp(prefix="jamlow-backup-", dir=home))
    for rel in paths:
        path = home / rel
        require(path.resolve() == path and path.is_dir(), f"Unsupported layout: {rel}")
        shutil.copytree(path, backup / rel, symlinks=True)
    require(snapshot(home) == before, "Installation changed during check")
    try:
        for m in markets:
            cli(home, "marketplace", "upgrade", m)
        actual = snapshot(home)
        for n in changes:
            if actual[n] != after[n]:
                cli(home, "add", f"{n}@{SOURCES[n]}")
        require(snapshot(home) == after, "Content verification failed")
    except BaseException:
        print(f"Restoring original plugins from {backup}", file=sys.stderr)
        for rel in paths:
            dest = home / rel
            if dest.exists():
                dest.rename(backup / ("failed-" + rel.parent.name + "-" + rel.name))
            (backup / rel).rename(dest)
        require(snapshot(home) == before, f"Check recovery: {backup}")
        shutil.rmtree(backup)
        raise
    shutil.rmtree(backup)


def sync(home, write, quiet):
    before = snapshot(home)
    with tempfile.TemporaryDirectory(prefix="jamlow-stage-") as tmp:
        stage = Path(tmp)
        for m in MARKETS:
            cli(stage, "marketplace", "add", url(m))
        for n, m in SOURCES.items():
            cli(stage, "add", f"{n}@{m}")
        after = snapshot(stage)
    changes = plan(before, after)
    if not quiet:
        for n in SOURCES:
            old, new = before[n][0], after[n][0]
            status = "unchanged" if n not in changes else ("content changed" if old == new else new)
            print(f"{n}: {old} -> {status}")
    if write and changes:
        apply(home, before, after, changes)
        if not quiet:
            print("Verified. Start a new Codex session.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true", help="Apply verified updates")
    parser.add_argument("--quiet", action="store_true", help="Report errors only")
    args = parser.parse_args()
    home = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex").resolve()
    if not args.apply:
        sync(home, False, args.quiet)
        return
    lock = home / "jamlow-sync.lock"
    lock.mkdir()
    try:
        sync(home, True, args.quiet)
    finally:
        lock.rmdir()


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(f"Jamlow sync failed: {error}", file=sys.stderr)
        sys.exit(1)
