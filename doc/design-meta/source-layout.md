# Source layout

Seer is a standalone Go CLI. The executable passes arguments and streams to Cobra, and the application entry points invoke a staged pipeline that validates CUE decision models and produces rankings and reports.

| Path | Responsibility |
| --- | --- |
| `cmd/seer/` | Executable entry point and process exit status. |
| `internal/cli/` | Cobra commands, flags, output, and error presentation. Calls the application layer. |
| `internal/app/` | Application entry points for validation and report generation. Delegates to the pipeline. |
| `internal/domain/` | Tool-independent request, result, ordering, and diagnostic types. |
| `internal/pipeline/` | Stage contracts and orchestration for CUE loading, validation, AHP weighting, TOPSIS ranking, aggregation, and rendering. |
| `internal/buildinfo/` | Build identity embedded by the build and release tooling. |

The pipeline uses stage interfaces to keep computation callable independently of CUE loading and report-file writes. Those stages currently share the same Go package. See the [implementation design](../design/implementation.md) for the underlying I/O and computation boundary.

Go unit tests sit beside their packages. Python CLI and repository checks live in `e2e/`, with CUE inputs and golden output in `testdata/`. `examples/` contains user-facing inputs, `script/` contains developer tooling, and `thoth-meta/` contains source metadata.

Directory Canopy maps the implementation packages under `internal/`. Run `gh directory-canopy describe --all` for each package’s role and `gh directory-canopy filter pipeline` to find the files that implement the decision workflow.
