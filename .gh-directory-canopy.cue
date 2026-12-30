rules: [{
	name:               "app"
	description:        "Application entry points for validate and report generate."
	purpose:            "Expose Seer's two decision-model use cases to command adapters."
	architecture_notes: "validate.go and report_generate.go delegate to the pipeline runner. Validation stops after checking the model; report generation continues through scoring, aggregation, and rendering."
	responsibilities: [
		"Accept domain command requests and return domain results to the CLI.",
		"Keep the command-specific use case entry points separate from Cobra wiring.",
	]
	filters: {
		include: {
			extensions: [".go"]
			pathPrefixes: ["internal/app/"]
		}
		exclude: {names: ["*_test.go"]}
	}
	scripts: [{
		name:    "package-files"
		path:    "script/check_canopy_package_files.py"
		version: 1
	}]
}, {
	name:               "buildinfo"
	description:        "Version, commit, and build date shown by Seer."
	purpose:            "Tie a Seer binary to the build that produced it."
	architecture_notes: "buildinfo.go holds defaults for development binaries and exposes variables that release builds override through Go linker flags. The Cobra root command consumes the formatted value."
	responsibilities: [
		"Store the version, commit, and build date embedded in the binary.",
		"Format the build identity used in CLI version output.",
	]
	filters: {
		include: {
			extensions: [".go"]
			pathPrefixes: ["internal/buildinfo/"]
		}
		exclude: {names: ["*_test.go"]}
	}
	scripts: [{
		name:    "package-files"
		path:    "script/check_canopy_package_files.py"
		version: 1
	}]
}, {
	name:               "cli"
	description:        "Cobra commands and terminal presentation."
	purpose:            "Translate shell invocations into Seer use cases and return readable output and stable exit statuses."
	architecture_notes: "root.go owns commands, flags, help, and application dispatch. output.go owns stdout, stderr, and the exit status returned to the executable."
	responsibilities: [
		"Turn validate and report generate flags into domain command requests.",
		"Keep successful output on stdout and diagnostics on stderr.",
	]
	filters: {
		include: {
			extensions: [".go"]
			pathPrefixes: ["internal/cli/"]
		}
		exclude: {names: ["*_test.go"]}
	}
	scripts: [{
		name:    "package-files"
		path:    "script/check_canopy_package_files.py"
		version: 1
	}]
}, {
	name:               "domain"
	description:        "Decision results, diagnostics, and failure contracts shared across layers."
	purpose:            "Give validation and report generation a common vocabulary for decisions and their outcomes."
	architecture_notes: "contracts.go describes requests, reports, and scenario and aggregate rankings. failure.go maps structured failures to exit statuses and guidance. order.go canonicalizes results for reproducible output."
	responsibilities: [
		"Define the data exchanged by the CLI, application entry points, and decision pipeline.",
		"Centralize diagnostic ordering, failure categories, and ranking result ordering.",
	]
	filters: {
		include: {
			extensions: [".go"]
			pathPrefixes: ["internal/domain/"]
		}
		exclude: {names: ["*_test.go"]}
	}
	scripts: [{
		name:    "package-files"
		path:    "script/check_canopy_package_files.py"
		version: 1
	}]
}, {
	name:               "pipeline"
	description:        "Scenario-based decision analysis from CUE input through report output."
	purpose:            "Validate decision models, rank alternatives within each scenario, and combine scenario results for reporting."
	architecture_notes: "run.go sequences the stages declared in stages.go; default_stages.go loads CUE. validation*.go checks model structure, references, constraints, and report options. strategy.go connects AHP weighting in weighting.go to TOPSIS in ranking*.go. aggregation.go combines scenario rankings, and rendering*.go handles focused Markdown, JSON, and CSV output."
	responsibilities: [
		"Load and validate criteria, alternatives, scenarios, evaluations, and report definitions.",
		"Apply hard constraints before TOPSIS scores eligible alternatives with AHP-derived weights.",
		"Aggregate scenario scores and render the requested report views.",
	]
	filters: {
		include: {
			extensions: [".go"]
			pathPrefixes: ["internal/pipeline/"]
		}
		exclude: {names: ["*_test.go"]}
	}
	scripts: [{
		name:    "package-files"
		path:    "script/check_canopy_package_files.py"
		version: 1
	}]
}]
