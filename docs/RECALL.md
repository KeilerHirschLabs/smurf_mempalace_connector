# SMURF Recall

**Desktop-only, read-only Directory candidate.** Search authorized wings and rooms in a local MemPalace index and cite the source. This package contains the two recall tools and a lexical SQLite FTS5 reader. It has no writer or lifecycle hooks. There is no public Directory listing yet.

## Start with the synthetic index

1. Use a supported ChatGPT desktop session with local execution and an available SMURF Recall plugin. The local executor needs Python 3.10+ and SQLite FTS5. Install only one SMURF edition in a host.
2. Download the [synthetic index generator](https://raw.githubusercontent.com/KeilerHirschLabs/smurf_mempalace_connector/v0.4.6/examples/demo/make_index.py). Save it as `make_index.py` and run `python make_index.py` in a new folder. It creates `sqlite_exact.sqlite3` next to the script. Use an isolated local profile with `database` set to its absolute path and `allowed_wings` set to `["lab"]`. On Windows the default profile lives at `%APPDATA%\KeilerHirschLabs\MemPalaceRecall\config.json`. A process can select an isolated file with `KHL_RECALL_CONFIG`.
3. Check `smurf_recall_status` for `ready`, `read_only=true` and `save_enabled=false`. Search `LAB-ORION-7319` in the `lab` wing. Expect one result with drawer `match`, source `test.md`, lines 1–5.

Switch to your own index and an explicitly approved wing after the synthetic check. If tools are unavailable, check the installed plugin and local executor. If status is unconfigured or unavailable, check the profile path and index format. An empty result means the terms did not match in the selected scope.

Your host can receive queries, excerpts and source metadata. [Privacy](https://github.com/KeilerHirschLabs/smurf_mempalace_connector/blob/main/PRIVACY.md) · [Security](https://github.com/KeilerHirschLabs/smurf_mempalace_connector/blob/main/SECURITY.md) · [EUPL-1.2](https://github.com/KeilerHirschLabs/smurf_mempalace_connector/blob/main/LICENSE)
