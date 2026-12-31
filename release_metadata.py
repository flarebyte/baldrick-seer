"""Pass the configured release tag and checksum filename to the publish job.

Reuse the Reserve builder's config readers so the build and publish jobs use
the same version and checksum settings. Emit GitHub Actions output lines
without creating tags or contacting GitHub.
"""

import subprocess
from pathlib import Path

from build_release import cue_block, cue_string, release_version


def main():
    root = Path.cwd()
    config = (root / ".gh-flarebyte.cue").read_text(encoding="utf-8")
    release = cue_block(config, "release")
    build = cue_block(config, "build")

    prefix = cue_string(release, "tagPrefix", required=False) or "v"
    tag = prefix + release_version(root, release)
    subprocess.run(["git", "check-ref-format", f"refs/tags/{tag}"], check=True)

    checksum = cue_string(build, "checksumFile", required=False) or "checksums.txt"
    print(f"tag={tag}")
    print(f"checksum={Path(checksum).name}")


if __name__ == "__main__":
    main()
