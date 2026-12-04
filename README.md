# SMURF – MemPalace Connector

![SMURF by KeilerHirsch Labs. Local MemPalace recall with source references.](assets/banner.png)

**Find the memory. Check the source.**

Search your local MemPalace index in supported MCP hosts. Get source references and line ranges when the index provides them.

**by KeilerHirsch Labs** · Secure MemPalace Utility for Retrieval & Filtering

> DE: Durchsuche deinen lokalen MemPalace-Index in unterstützten MCP-Hosts. Treffer zeigen, soweit vorhanden, die Originalquelle und Zeilen.

| Edition | Install and use |
| --- | --- |
| [Full 0.4.6 Beta](https://github.com/KeilerHirschLabs/smurf_mempalace_connector/releases/tag/v0.4.6) | GitHub beta release for manual installation in native Codex on the verified Windows setup. Start with read-only recall. Native saving and auto-ingest are opt-in on compatible, explicitly configured hosts. |
| [SMURF Recall](docs/RECALL.md) | Desktop-only Directory candidate. Read-only recall with no writer or hooks. Public listing pending. |

Use one SMURF edition per host. [v0.2.0](https://github.com/KeilerHirschLabs/smurf_mempalace_connector/releases/tag/v0.2.0) is a legacy release.

[![Tests](https://github.com/KeilerHirschLabs/smurf_mempalace_connector/actions/workflows/test.yml/badge.svg?branch=main)](https://github.com/KeilerHirschLabs/smurf_mempalace_connector/actions/workflows/test.yml)
[![License: EUPL-1.2](https://img.shields.io/badge/license-EUPL--1.2-0e7490)](LICENSE)

[Quick start](#quick-start-on-windows) · [Host support](#host-support) · [Optional capture](docs/AUTO_INGEST.md) · [Changelog](RELEASE_NOTES.md) · [Privacy](PRIVACY.md)

## Quick start on Windows

1. Install native Codex and Python 3.10+ with SQLite FTS5. Make sure `python` is on the executor's `PATH`. Chroma also requires the FTS5 trigram tokenizer.
2. Download `smurf-full-0.4.6.zip` from the [Full 0.4.6 Beta](https://github.com/KeilerHirschLabs/smurf_mempalace_connector/releases/tag/v0.4.6). Extract it into a permanent folder. Run these commands from that folder.

```powershell
codex plugin marketplace add .
codex plugin add smurf-mempalace-connector@smurf-mempalace
```

3. Download the separate [synthetic index generator](https://raw.githubusercontent.com/KeilerHirschLabs/smurf_mempalace_connector/v0.4.6/examples/demo/make_index.py). Save it as `make_index.py` in a new folder and run `python make_index.py` there. It creates `sqlite_exact.sqlite3` next to the script. If you already have a SMURF installation, use a separate Codex test profile. For a fresh installation, copy [config.example.json](config.example.json) to `%APPDATA%\KeilerHirschLabs\MemPalaceRecall\config.json` and set these values. Use the actual absolute path to the generated file.

```json
{
  "database": "C:/path/to/demo/sqlite_exact.sqlite3",
  "allowed_wings": ["lab"],
  "ingest": {"enabled": false}
}
```

4. Open a fresh Codex chat. Call `smurf_recall_status` with `{"list_scopes":false}`. Expect `state=ready`, `wing_filter=["lab"]` and `save_enabled=false`.
5. Call `smurf_recall_search` with `{"query":"LAB-ORION-7319","wing":"lab","limit":1}`. Expect one result with drawer `match`, source [test.md](https://github.com/KeilerHirschLabs/smurf_mempalace_connector/blob/v0.4.6/examples/demo/test.md), lines 1–5.

Then choose your own index. Set `database` to an absolute path ending in `chroma.sqlite3` or `sqlite_exact.sqlite3`. Set `allowed_wings` to the exact wings this host may see. On macOS and Linux the default profile path is `~/.config/keilerhirschlabs/mempalace-recall/config.json`. A process can select another profile with the absolute `KHL_RECALL_CONFIG` path. The Windows flow above is the verified installation.

To locate the index, run this with the interpreter that has MemPalace installed.

```powershell
python -c "from mempalace.config import MempalaceConfig; from mempalace.palace import resolve_backend_name; c = MempalaceConfig(); print(c.palace_path, resolve_backend_name(c.palace_path), c.collection_name)"
```

| What you see | Check |
| --- | --- |
| Both tools are missing | Verify that the plugin is installed and the host offers its local executor. Start a fresh supported session. |
| Status is unconfigured or unavailable | Check that the host loaded the intended profile and that the configured file is a supported MemPalace index. |
| Status is ready but the search returns zero hits | Check wing and room filters and try a distinctive term actually present in the index. |

## Recall with sources

> Find the earlier design review in my project wing. Quote only the relevant lines and cite the drawer and source file.

An MCP client can ask for one complete phrase and a wing.

```json
{"query":"\"design review\"","wing":"my-project","limit":5}
```

Use these arguments with `smurf_recall_search`. Results carry the drawer ID, bounded text and available source reference and line range. An optional room narrows the search within a wing. Returned lines describe the indexed state. Check original sources when freshness matters.

Plain queries combine 1–12 words with AND within 160 characters. Chroma requires at least three characters per plain token. Chroma uses substring matching, so add a distinctive search term or scope for precision. A single quoted phrase matches contiguous Chroma characters or adjacent SQLite-exact tokens. Short technical terms can be used within a longer phrase such as `"AI Trinity"` or `"C++ renderer"`. Search for English and German wording separately when material may use either. Distinct sources keep distinct drawer references.

Mixed quoted and unquoted expressions, nested quotes, wildcards, column filters and raw FTS expressions are outside the search syntax. Optional scope enumeration returns up to 100 wing/room pairs and can reach its four-second budget on large indexes backed by slower storage. Search can continue using a known wing or the configured allowlist.

## How it works

```mermaid
flowchart LR
    Host["Codex or compatible MCP host"] <-->|"Local stdio"| Recall["SMURF recall"]
    Recall -->|"Read-only FTS5"| Index["Configured MemPalace index"]
    Host -.->|"Trusted project hooks, Full only"| Writer["Native MemPalace writer"]
    Writer -.->|"Opt-in storage"| Target["Configured conversation palace"]
```

Recall uses lexical SQLite FTS5. It does not run embedding-based semantic search. The optional writer uses the separately installed MemPalace runtime and its configured embedding model. SMURF requires no API key or separate network listener. The host controls its model, sync and retention. Only authorize wings whose content and source paths may be sent to that host. A literal `["*"]` authorizes every wing.

## Host support

| Environment | Recall | Automatic capture with Full |
| --- | --- | --- |
| Native Codex on Windows | Verified | Verified end to end on 0.4.6 in a trusted, explicitly configured project |
| ChatGPT Plus Work with a connected local Windows executor | Verified on 0.4.5 with the installed plugin and a local executor | Cloud-coordinated Work does not run bundled command hooks |
| Fully local Work | Requires the local executor and an available plugin | The host supports command hooks. SMURF capture here is unverified |
| OpenAI Dot with connected Windows desktop | One reported direct recall test on 0.4.5. Fresh-session repeatability is unverified | Unverified |
| Normal ChatGPT Plus chat or disconnected Dot | Local SMURF tools were unavailable in the tested scenarios | Unverified |

For Work, select the installed plugin in a desktop session with computer access. A Dot needs a connected computer and an available plugin. If a conversation offers neither tool, check the plugin catalog and execution mode before troubleshooting the index. [OpenAI MCP guide](https://learn.chatgpt.com/docs/extend/mcp) · [Hook support](https://learn.chatgpt.com/docs/hooks)

## Optional native capture

Full can store prompts and final answers through native MemPalace in a trusted, explicitly configured Codex project. Start from the [separate Auto-Ingest guide](docs/AUTO_INGEST.md) to choose a write target, approve the hooks and disable capture when needed.

## Contribute and build

Report reproducible issues with synthetic data. Use the private channel in [Security](SECURITY.md) for sensitive reports. See [Contributing](CONTRIBUTING.md) and [Changelog](RELEASE_NOTES.md).

```powershell
python -m unittest discover -s tests -v
python tools/package.py full ../smurf-full-0.4.6.zip
python tools/package.py recall ../smurf-recall-0.4.6-preview.zip
```

Packages are built from the committed Git tree. GitHub distributes Full. Any public OpenAI Directory listing is subject to a separate approval process. SMURF is licensed under [EUPL-1.2](LICENSE). The independently installed MemPalace runtime and embedding models ship under their own licenses. [Terms](TERMS.md)
