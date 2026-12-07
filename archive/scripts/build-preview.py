#!/usr/bin/env python3
"""Check or build a committed knowledge snapshot; never deploy or execute simulation code."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import tempfile
import tomllib
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
REPO = "https://github.com/Annouimo/Claristruct"
ASSET = "claristruct-x86_64-unknown-linux-musl"


def run(*args, check=True):
    print("+", *args, flush=True)
    return subprocess.run(args, cwd=ROOT, check=check).returncode


def git(*args, check=True):
    result = subprocess.run(("git", *args), cwd=ROOT, text=True,
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if check and result.returncode:
        raise RuntimeError(result.stderr.strip() or "Git command failed")
    return result.stdout.strip() if result.returncode == 0 else None


def fetch_history():
    if git("rev-parse", "--is-shallow-repository") == "true":
        run("git", "fetch", "--unshallow", "origin")


def resolve_base(value, target):
    if value == "empty":
        return value
    if value == "previous":
        # Read the actual parent from the commit object even for shallow clones.
        parents = [line[7:] for line in git("cat-file", "-p", target).split("\n\n", 1)[0].splitlines()
                   if line.startswith("parent ")]
        if not parents:
            return "empty"
        value = parents[0]
    if not re.fullmatch(r"[0-9a-f]{40}", value):
        raise ValueError("base must be previous, empty, or a full lowercase commit SHA")
    if not git("rev-parse", "--verify", value + "^{commit}", check=False):
        fetch_history()
        if not git("rev-parse", "--verify", value + "^{commit}", check=False):
            run("git", "fetch", "origin", value)
    return git("rev-parse", "--verify", value + "^{commit}")


def download(url, path):
    print("Download", url, flush=True)
    with urllib.request.urlopen(url, timeout=90) as response, path.open("wb") as out:
        shutil.copyfileobj(response, out)


def install_tool(version, expected_sha256, temp):
    if platform.system() != "Linux" or platform.machine() not in ("x86_64", "AMD64"):
        raise RuntimeError("Release builder currently requires Linux x86_64")
    source = f"{REPO}/releases/download/v{version}"
    binary = temp / "claristruct"
    sums = temp / "SHA256SUMS"
    download(f"{source}/SHA256SUMS", sums)
    matches = []
    for line in sums.read_text(encoding="utf-8").splitlines():
        fields = line.split(maxsplit=1)
        if len(fields) == 2 and fields[1].strip().lstrip("*") == ASSET:
            matches.append(fields[0])
    if len(matches) != 1 or not re.fullmatch(r"[0-9a-fA-F]{64}", matches[0]):
        raise RuntimeError("Missing or ambiguous binary checksum")
    download(f"{source}/{ASSET}", binary)
    with binary.open("rb") as f:
        actual = hashlib.file_digest(f, "sha256").hexdigest()
    if actual != matches[0].lower() or actual != expected_sha256:
        raise RuntimeError("Claristruct checksum mismatch")
    binary.chmod(0o755)
    reported = subprocess.check_output([binary, "--version"], text=True).strip()
    if reported != f"claristruct {version}":
        raise RuntimeError(f"Unexpected tool version: {reported}")
    return binary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check-only", action="store_true", help="Check the exact checkout, return its status, and do not build")
    parser.add_argument("--gate-base", metavar="SHA", help="Additionally compare against an explicitly trusted full commit SHA")
    options = parser.parse_args()
    config = tomllib.loads((ROOT / "preview.toml").read_text(encoding="utf-8"))
    version = config["tool"]["version"]
    expected_sha256 = config["tool"]["sha256"]
    if not re.fullmatch(r"[0-9a-f]{64}", expected_sha256):
        raise ValueError("Pin the binary SHA-256 in preview.toml")
    build = config["build"]
    if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+(?:-[0-9A-Za-z.-]+)?", version):
        raise ValueError("Use a fixed release version, without v or latest")
    if not isinstance(build["interactive"], bool):
        raise ValueError("interactive must be boolean")
    workspace = (ROOT / build["workspace"]).resolve()
    if not workspace.is_relative_to(ROOT) or not (workspace / "claristruct.toml").is_file():
        raise ValueError("Invalid workspace")
    target = git("rev-parse", "HEAD")
    ci_target = os.environ.get("WORKERS_CI_COMMIT_SHA") or os.environ.get("GITHUB_SHA")
    if ci_target and ci_target != target:
        raise RuntimeError(f"Build checkout {target} differs from requested {ci_target}")
    if git("diff", "--quiet", "HEAD", "--", "preview.toml", "scripts/build-preview.py", check=False) is None:
        raise RuntimeError("Commit preview configuration and script before building")
    base = resolve_base(build["base"], target)
    print(f"Claristruct={version} base={base} target={target}", flush=True)
    # No old output is deployed on failure. Build in a fresh temporary location.
    with tempfile.TemporaryDirectory(prefix="pic-preview-") as directory:
        temp = Path(directory)
        binary = install_tool(version, expected_sha256, temp)
        args = ("--project", str(workspace), "--base", base, "--target", target)
        gate = ("--gate-base", options.gate_base) if options.gate_base else ()
        status = run(str(binary), "check", *args, *gate, check=False)
        if status not in (0, 1, 2):
            raise RuntimeError(f"Unexpected check exit status {status}")
        print(f"Knowledge check exit: {status} (0=pass, 1=errors, 2=unknown)", flush=True)
        if options.check_only or status != 0:
            return status
        extra = []
        if build["interactive"]:
            # This opt-in executes trusted external MDX build code on the build host.
            source = temp / "claristruct-source"
            run("git", "clone", "--depth", "1", "--branch", f"v{version}", REPO + ".git", str(source))
            builder = source / "mdx-builder"
            run("npm", "--prefix", str(builder), "ci")
            for snapshot in dict.fromkeys([base, target]):
                if snapshot != "empty":
                    run(str(binary), "mdx", "--project", str(workspace), "--target",
                        snapshot, "--builder", str(builder), "--allow-build")
            extra = ["--include-mdx"]
        output = temp / "site"
        run(str(binary), "build", *args, "--scope", ".", "--output", str(output), *extra)
        if not (output / "index.html").is_file():
            raise RuntimeError("Static site missing index.html")
        (output / "build-info.json").write_text(json.dumps({
            "claristruct": version, "base": base, "target": target,
            "branch": os.environ.get("WORKERS_CI_BRANCH") or git("branch", "--show-current"),
            "check_exit": status, "interactive": build["interactive"],
        }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        dist = ROOT / "dist"
        if dist.is_symlink() or (dist.exists() and not dist.is_dir()):
            raise RuntimeError("dist must be a normal directory")
        if dist.exists():
            shutil.rmtree(dist)
        shutil.move(str(output), str(dist))
    print("Static preview ready: dist/", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
