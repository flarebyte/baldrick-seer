# Contributing

See the [README](README.md) for CLI usage and the [implementation design](doc/design/implementation.md) for the project structure.

## Development setup

This repository uses:

- Go for the CLI and unit tests
- Python 3 and Go for E2E tests
- Bun for TypeScript build and release tooling
- Biome for TypeScript/tooling formatting and linting

Build the CLI locally with:

```sh
make build
```

The binary is written to:

```text
.e2e-bin/seer
```

## Main Make targets

Use these public commands for day-to-day development:

```sh
make build
make test
make test-unit
make test-race
make test-e2e
make lint
make format
make review
make coverage
```

The public targets delegate to more specific targets:

- `make build` -> `make build-go`
- `make test` -> `make test-go` and `make test-e2e`
- `make test-go` -> `make test-unit`
- `make coverage` -> `make coverage-go`
- `make lint` -> `make lint-go` and `make lint-e2e`
- `make format` -> `make format-go` and `make format-e2e`
- `make review` -> `make format`, `make test`, and `make lint`

Run `make help` to see the full target list.

## Test workflow

Recommended local verification before opening a change:

```sh
make review
make test-race
```

`make test-unit` runs verbose Go tests, writes a coverage profile to:

```text
tmp/test-unit.coverage.out
```

and prints a package/function summary.

`make coverage` additionally writes:

```text
tmp/test-unit.coverage.html
```

## End-to-end tests

Run `gh flarebyte e2e` or `make test-e2e` from the repository root. The Python suite builds Seer from the current checkout in a temporary directory and checks CLI behavior against the committed golden files. It also runs shared repository checks.

The shared checks, Python metadata pipeline, and `ready.sh` come from Baldrick Reserve. Run `gh arrow sync --dry-run` to preview changes, `gh arrow sync` to apply them, and `gh arrow sync check` to verify alignment.

Run `./ready.sh` on a feature branch before opening a PR. It runs the Flarebyte checks, including formatting, which can update files in the checkout.

## Build metadata

The build supports deterministic metadata injection through linker flags:

```sh
make build VERSION=v1.0.0 COMMIT=$(git rev-parse --short HEAD) BUILD_DATE=2026-03-12T00:00:00Z
```

## GitHub checks

The [Reserve CI workflow](.github/workflows/ci.yml) runs `gh flarebyte lint`, `gh flarebyte test`, `gh flarebyte build`, and `gh flarebyte e2e` on Ubuntu for pull requests and pushes to `main`. Its `CI passed` job requires every configured target to build. Confirm that check on a pull request before syncing branch protection to GitHub.

## Release preparation

Run the [Go CLI release workflow](.github/workflows/release.yml) from the default branch. It runs the Go tests and uploads the build artifacts for inspection. Select **Publish** to create a GitHub release from that run's verified build.

The workflow reads the version, tag prefix, and targets from `.gh-flarebyte.cue`. The [shared Reserve builder](build_release.py) stamps the version, commit, and date and writes checksums. To build the same artifacts locally:

```sh
gh flarebyte test
python3 build_release.py --output-dir build/flarebyte
```

The release build currently targets:

- macOS ARM64 as `baldrick-seer-darwin-arm64`
- Linux AMD64 as `baldrick-seer-linux-amd64`

After publication, update the Homebrew formula to use the new macOS binary and its checksum. The installed command remains `seer`.

## Source layout

See the [source layout](doc/design-meta/source-layout.md) for package responsibilities. With the [Directory Canopy extension](https://github.com/flarebyte/gh-directory-canopy) and Python 3 installed, run:

```sh
gh directory-canopy describe --all
gh directory-canopy filter --all
gh directory-canopy run --all
```

## Design docs

The product and execution design lives under:

```text
doc/design/
```

If you need to regenerate derived design docs:

```sh
make doc-design
```

Decision records live under:

```text
doc/decision-meta/
doc/decision/
```

Each `*.seer.cue` file under `doc/decision-meta/` is treated as one decision config and generates a mirrored markdown report under `doc/decision/`.

To validate all decision configs and regenerate their markdown reports:

```sh
make doc-decision
```
