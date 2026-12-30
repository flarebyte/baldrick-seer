rules: [{
	name:               "go-source"
	description:        "Production Go source for the Seer CLI."
	purpose:            "Keep the executable entry point and its implementation easy to find."
	architecture_notes: "The command under cmd/seer delegates to repository-private packages under internal. See doc/design-meta/source-layout.md for package responsibilities."
	responsibilities: [
		"Keep the Seer entry point at cmd/seer/main.go.",
		"Keep production Go source under cmd/seer or internal.",
	]
	scripts: [{
		name:    "source-paths"
		path:    "script/check_go_source_paths.py"
		version: 1
	}]
	filters: {
		include: {extensions: [".go"]}
		exclude: {
			names: ["*_test.go"]
			pathPrefixes: ["testdata/", "e2e/", "examples/", "doc/"]
		}
	}
}]
