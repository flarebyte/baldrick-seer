# Contributing

See the [README](README.md) for CLI usage and the [implementation design](doc/design/implementation.md) for the project structure.

## Development setup

This repository uses:

- Go for the CLI and unit tests
- Python 3 and Go for E2E tests
- Bun and Biome for tooling formatting and linting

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

Set the release version in [internal/buildinfo/version.json](internal/buildinfo/version.json). Flarebyte reads that file for the GitHub tag, and Seer embeds it for `seer -v`. Go supplies the VCS revision for builds from a Git checkout.

To test and build the configured targets locally:

```sh
gh flarebyte test
gh flarebyte build
```

The release build currently targets:

- macOS ARM64 as `baldrick-seer-darwin-arm64`
- Linux AMD64 as `baldrick-seer-linux-amd64`

Push the configured `v<version>` tag for the commit to release, then run the [Go CLI release workflow](.github/workflows/release.yml) from the default branch at that commit. The workflow verifies the tag before running `gh flarebyte release`. After publication, update the Homebrew formula with the published macOS asset and checksum. The installed command remains `seer`.

Flarebyte v0.38.0 does not inject a build timestamp into Seer or enforce the tag-to-checkout match itself. The workflow performs the tag check, and `seer -v` leaves the build date as `unknown` unless explicitly supplied.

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
