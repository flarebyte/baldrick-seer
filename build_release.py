"""Build configured Go CLI release binaries and a SHA-256 manifest."""

import argparse
import hashlib
import json
import os
import re
import subprocess
from datetime import UTC, datetime
from pathlib import Path

VERSION_RE = re.compile(
    r"(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)"
    r"(?:-(?:0|[1-9][0-9]*|[0-9A-Za-z-]*[A-Za-z-][0-9A-Za-z-]*)"
    r"(?:\.(?:0|[1-9][0-9]*|[0-9A-Za-z-]*[A-Za-z-][0-9A-Za-z-]*))*)?"
    r"(?:\+[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*)?"
)


def cue_block(source, name):
    match = re.search(r"(?m)^" + re.escape(name) + r"\s*:\s*\{([^{}]*)\}", source)
    if not match:
        raise ValueError(f".gh-flarebyte.cue requires a {name} block")
    return match.group(1)


def cue_string(block, name, required=True):
    match = re.search(r"\b" + re.escape(name) + r'\s*:\s*("(?:[^"\\]|\\.)*")', block)
    if not match:
        if required:
            raise ValueError(f".gh-flarebyte.cue requires {name}")
        return None
    value = json.loads(match.group(1))
    if not value or any(ord(char) < 32 for char in value):
        raise ValueError(f"Invalid .gh-flarebyte.cue value for {name}")
    return value


def release_version(root, release):
    direct = cue_string(release, "version", required=False)
    source = cue_string(release, "versionSource", required=False)
    if bool(direct) == bool(source):
        raise ValueError("Set exactly one of release.version or release.versionSource")
    if direct:
        version = direct
    else:
        relative = Path(source)
        if relative.is_absolute() or ".." in relative.parts:
            raise ValueError("release.versionSource must be repository-relative")
        text = (root / relative).read_text(encoding="utf-8")
        if relative.suffix.lower() == ".json":
            version = json.loads(text).get("version")
        else:
            values = re.findall(r"(?m)^\s*version\s*:\s*[\"']?([^\s\"'#]+)", text)
            version = values[0] if len(values) == 1 else None
    if not isinstance(version, str) or not VERSION_RE.fullmatch(version):
        raise ValueError(f"Invalid release version: {version!r}")
    return version


def configured_targets(build):
    match = re.search(r"\btargets\s*:\s*\[([^\]]*)\]", build, re.DOTALL)
    if not match:
        raise ValueError(".gh-flarebyte.cue build block requires targets")
    targets = re.findall(r'"([a-z]+-(?:amd64|arm64))"', match.group(1))
    if not targets or len(targets) != len(set(targets)):
        raise ValueError("build.targets must contain unique Go OS and architecture values")
    return targets


def run_capture(command, cwd, env=None):
    return subprocess.check_output(command, cwd=cwd, env=env, text=True).strip()


def build(root, output_dir):
    config = (root / ".gh-flarebyte.cue").read_text(encoding="utf-8")
    project = cue_block(config, "project")
    build_config = cue_block(config, "build")
    release = cue_block(config, "release")
    version = release_version(root, release)
    repo = cue_string(project, "repo")
    main_package = cue_string(build_config, "mainPackage")
    module = run_capture(["go", "list", "-m"], root)
    commit = run_capture(["git", "rev-parse", "--short=12", "HEAD"], root)
    date = datetime.now(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    output_dir.mkdir(parents=True, exist_ok=True)

    ldflags = []
    buildinfo = root / "internal/buildinfo"
    if buildinfo.is_dir():
        import_path = module + "/internal/buildinfo"
        ldflags = [
            "-X", f"{import_path}.Version={version}",
            "-X", f"{import_path}.Commit={commit}",
            "-X", f"{import_path}.Date={date}",
        ]

    artifacts = []
    for target in configured_targets(build_config):
        goos, goarch = target.split("-", 1)
        env = os.environ.copy()
        env["GOOS"] = goos
        env["GOARCH"] = goarch
        if goos == "darwin":
            # Pure-Go macOS targets cross-compile on Linux without an Apple SDK.
            env["CGO_ENABLED"] = "0"
        output = output_dir / f"{repo}-{goos}-{goarch}"
        command = ["go", "build", "-o", str(output)]
        if ldflags:
            command.extend(["-ldflags", " ".join(ldflags)])
        command.append(main_package)
        print(f"Building {target}", flush=True)
        subprocess.run(command, cwd=root, env=env, check=True)
        artifacts.append(output)

    checksum_name = Path(cue_string(build_config, "checksumFile", required=False) or "checksums.txt").name
    checksum_path = output_dir / checksum_name
    lines = []
    for artifact in artifacts:
        digest = hashlib.sha256(artifact.read_bytes()).hexdigest()
        lines.append(f"{digest}  {artifact.name}")
    checksum_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return artifacts + [checksum_path]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path)
    args = parser.parse_args()
    root = Path.cwd()
    config = (root / ".gh-flarebyte.cue").read_text(encoding="utf-8")
    build_config = cue_block(config, "build")
    release = cue_block(config, "release")
    destination = args.output_dir or root / (cue_string(release, "artifactDir", required=False) or cue_string(build_config, "outputDir"))
    destination = destination if destination.is_absolute() else root / destination
    artifacts = build(root, destination)
    print(f"Built {len(artifacts) - 1} release binaries and {artifacts[-1].name}")


if __name__ == "__main__":
    main()
