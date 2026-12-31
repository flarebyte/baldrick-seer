package buildinfo

import (
	_ "embed"
	"encoding/json"
	"fmt"
	"runtime/debug"
)

//go:embed version.json
var releaseVersion []byte

var (
	Version = ""
	Commit  = "unknown"
	Date    = "unknown"
)

func String() string {
	version := Version
	if version == "" {
		var config struct {
			Version string `json:"version"`
		}
		if err := json.Unmarshal(releaseVersion, &config); err == nil {
			version = config.Version
		}
		if version == "" {
			version = "dev"
		}
	}

	commit := Commit
	if commit == "unknown" {
		if info, ok := debug.ReadBuildInfo(); ok {
			for _, setting := range info.Settings {
				if setting.Key == "vcs.revision" && setting.Value != "" {
					commit = setting.Value
					break
				}
			}
		}
	}
	return fmt.Sprintf("%s (commit=%s, date=%s)", version, commit, Date)
}
