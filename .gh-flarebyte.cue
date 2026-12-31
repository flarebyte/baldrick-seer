package ghflarebyte

project: {
	org:  "flarebyte"
	repo: "baldrick-seer"
}

sync: {mode: "push"}

repository: {
	description:   "CLI for scenario-based decision support for comparing alternatives across multiple criteria and multiple future contexts."
	defaultBranch: "main"
	homepage:      "https://github.com/flarebyte/baldrick-seer"
	visibility:    "public"
	template:      false
	topics: ["go", "cli", "cue", "decision-support"]
	labels: [
		{name: "bug", color: "d73a4a", description: "Something isn't working"},
		{name: "enhancement", color: "a2eeef", description: "New feature or request"},
		{name: "documentation", color: "0075ca", description: "Improvements or additions to documentation"},
		{name: "duplicate", color: "cfd3d7", description: "This issue or pull request already exists"},
		{name: "good first issue", color: "7057ff", description: "Good for newcomers"},
		{name: "help wanted", color: "008672", description: "Extra attention is needed"},
		{name: "invalid", color: "e4e669", description: "This doesn't seem right"},
		{name: "question", color: "d876e3", description: "Further information is requested"},
		{name: "wontfix", color: "ffffff", description: "This will not be worked on"},
	]
	// Verify the "CI passed" check on a pull request before syncing this policy.
	branchProtection: {
		enabled:            true
		allowAdminCIBypass: false
	}
	features: {
		mergeCommit:         false
		rebaseMerge:         false
		squashMerge:         true
		deleteBranchOnMerge: true
	}
}

devOutput: {color: "auto", style: "summary", showPassed: true}

e2e: {
	runtime: "python3"
	root:    "e2e"
}

build: {
	language:     "go"
	mode:         "binary"
	mainPackage:  "./cmd/seer"
	outputDir:    "build/flarebyte"
	checksumFile: "build/flarebyte/checksums.txt"
	targets: ["linux-amd64", "darwin-arm64"]
}

coverage: {
	min:        85
	enforceMin: true
}

release: {
	version: "1.3.0"
	tagPrefix:     "v"
	notesMode:     "generate-notes"
	// Binary publishing is pending Flarebyte build stamping and release commit binding.
	includeArtifacts: false
}
