"""Check the paths of production Go files selected by Directory Canopy."""

import json
import sys

VERSION = 1
ENTRY_POINT = "cmd/seer/main.go"
SOURCE_ROOTS = ("cmd/seer/", "internal/")


def respond(request):
    command = request["command"]
    response = {"command": command, "version": VERSION}
    if command == "help":
        return dict(
            response,
            description="Require the Seer entry point and check production Go file locations.",
            fields=[],
        )

    if request["version"] != VERSION:
        return dict(
            response,
            status="invalid",
            issues=[
                {
                    "field": "/version",
                    "code": "version_mismatch",
                    "message": f"Set the source-paths script version to {VERSION}.",
                }
            ],
        )
    if command == "validate":
        return dict(response, status="valid")

    files = request["files"]
    entry_point = {"test": "entry-point", "action": "pass"}
    if ENTRY_POINT not in files:
        entry_point.update(action="fail", message=f"Expected {ENTRY_POINT}.")

    misplaced = [path for path in files if not path.startswith(SOURCE_ROOTS)]
    roots = " or ".join(SOURCE_ROOTS)
    locations = [
        {
            "test": "source-location",
            "action": "fail",
            "message": f"Move {path} under {roots}.",
            "location": {"file": path},
        }
        for path in misplaced
    ]
    if not locations:
        locations.append({"test": "source-location", "action": "pass"})
    return dict(response, status="completed", checks=[entry_point, *locations])


if __name__ == "__main__":
    print(json.dumps(respond(json.load(sys.stdin))))
