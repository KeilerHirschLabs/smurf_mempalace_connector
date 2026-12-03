# SMURF – MemPalace Connector

**Secure MemPalace Utility for Retrieval & Filtering · KeilerHirsch Labs · EUPL-1.2**

SMURF connects a locally running MCP host to a MemPalace index. Recall uses Python 3.10+ and SQLite FTS5. Optional writes use the separately installed MemPalace runtime. The connector needs neither an API key nor a network listener.

## Install on Windows

1. Install Python with FTS5 and check that `python -c "import sqlite3; sqlite3.connect(':memory:').execute('create virtual table f using fts5(t)')"` succeeds in the executor environment.
2. Copy `config.example.json` to `%APPDATA%\KeilerHirschLabs\MemPalaceRecall\config.json`. Enter the absolute path to the active `chroma.sqlite3` or `sqlite_exact.sqlite3` and explicitly allowed wings. To locate the native palace, run `python -c "from mempalace.config import MempalaceConfig as C; c=C(); print(c.palace_path,c.backend,c.collection_name)"` with the interpreter that owns MemPalace. On macOS/Linux use `~/.config/keilerhirschlabs/mempalace-recall/config.json`. The process can also use an absolute `KHL_RECALL_CONFIG` override.
3. In ChatGPT Desktop, select Work, open a local folder for the task, and explicitly select SMURF from the installed marketplace in the composer. Start a fresh conversation after a package update. In Codex, run these commands from the repository to install the local plugin. [ChatGPT Work and Codex](https://help.openai.com/en/articles/20001275-chatgpt-work-and-codex)

```powershell
codex plugin marketplace add .
codex plugin add smurf-mempalace-connector@smurf-mempalace
```

Ask the host to call `smurf_recall_status`, then `smurf_recall_search` with a known term from a configured wing. Verify both tool results. Work with access to the computer can use local stdio. A new conversation needs its own local access and plugin selection. If either tool is missing, verify the conversation's execution mode and marketplace selection before troubleshooting the index. [MCP in ChatGPT and Codex](https://learn.chatgpt.com/docs/extend/mcp)

## Recall

Status reports the detected backend and configured filters. Optional scope enumeration returns up to 100 accessible wing/room pairs. Search accepts a query, optional wing, room and limit (1–10). Results include the drawer ID, bounded text and available source reference and line range. Missing source fields stay empty. The Chroma adapter restricts both collection and wing. Ambiguous drawer collections fail closed.

This adapter uses lexical search on the existing FTS5 index. It can read an active native database without starting an embedding service or taking the native writer lease. Chroma trigram queries require three characters per token. Index references describe the indexed state. Verify original sources when freshness matters.

### Read-only production profile

Point `database` at the native index and list only reviewed wings in `allowed_wings`. Each allowed wing makes its rooms and source references eligible for retrieval by the host. For a mixed chat archive, use a wing that contains only material approved for that host. Set `ingest.enabled` to `false` for production recall.

Keep the synthetic profile available for verification. The server rereads the configuration on each call, so replacing the default `config.json` affects every session using it. Apply a profile change between sessions. In a fresh local session, verify `ready`, the expected wing filter and `save_enabled: false`, then retrieve one known approved source. With a named allowlist, also verify that a wing outside it is rejected. [Privacy](PRIVACY.md)

A large historical index can use `["*"]` when its full scope is authorized for the host. A byte-verified snapshot on fast local storage preserves the archival original and reduces random I/O. SMURF searches the drawer collection within the selected native database. Keep new writes in a separate native palace when the archive needs to stay read-only. Where the host supports separate MCP registrations, each registration can use its own `KHL_RECALL_CONFIG`.

A running stdio query continues until completion or until its SQLite read budget expires. The client can abort it by terminating its local server process.

## Optional native saving

The bundled hooks are inactive until configured and trusted by a compatible host. Leave `ingest.enabled` false for recall alone. For explicit `smurf_save_message`, set it to true and set the absolute `native_python` path to the MemPalace environment. Select one literal write wing present in `allowed_wings` and one room. Restart the MCP session after changing the tool set. The writer sends one supplied text to native `mempalace_add_drawer` over local stdio. Native preflight, writer lease, chunking and deduplication apply. The verified writer version is MemPalace 3.7.0. Use a configured local embedding model. When the CUDA provider is missing dependencies such as cuDNN, set `ingest.embedding_device` to `cpu`. This setting selects the device for the writer subprocess. Omit it to use the native runtime’s device selection.

Automatic text capture requires a host that runs bundled command hooks. In Work, this requires a local-only conversation with local orchestration and execution. Cloud-orchestrated Work can provide local MCP tools and uses a separate managed MCP hook mechanism where available. [ChatGPT hook support](https://learn.chatgpt.com/docs/hooks)

Set `ingest.auto_project` to the exact absolute working directory to capture. Review and trust this plugin's two hooks in the host. `UserPromptSubmit` supplies the prompt, and `Stop` supplies the available final answer. SMURF records the session ID, turn ID and role with the event text. Intermediate tool output, hidden instructions, attachments and prior turns are outside those event fields. An interrupted turn may have only a user record. A failed hook reports failure locally and the source can be replayed with the same IDs. There is no background retry queue. Removing `auto_project` disables automatic capture. Setting `enabled` to false also disables explicit saves. Each event checks the current config.

### Codex compatibility package for hooks

Codex `0.171.0-alpha.13.2` skips bundled hooks when it selects a portable Agent Plugins manifest. For automatic capture on this build, install the compatibility package containing `.codex-plugin/plugin.json`. Build it from the release commit and install it through the same local marketplace. [Codex plugin loader](https://github.com/openai/codex/blob/ad9d659a8491fc5169a00dcf7b7e6ca8a87adf69/codex-rs/core-plugins/src/loader.rs#L942-L954)

```powershell
git archive --format=zip -o ../smurf-codex.zip HEAD -- .agents .codex-plugin .mcp.json skills hooks server assets README.md LICENSE
Expand-Archive -LiteralPath ../smurf-codex.zip -DestinationPath ../smurf-codex
codex plugin marketplace add ../smurf-codex
codex plugin add smurf-mempalace-connector@smurf-mempalace
```

If the marketplace already points to the checkout, set `marketplaces.smurf-mempalace.source` in Codex configuration to the absolute path of the extracted package and run the final command to refresh the installation.

## Authorized ChatGPT exports

Use the installed native CLI for a selected export. Keep the original unchanged. Use a separate input path per source and keep the path stable across repeated imports.

```powershell
& $MemPalacePython -I -m mempalace.cli --palace $TargetPalace mine $ExportJson --mode convos --wing $TargetWing
```

This is a local operator command with its own destination selection. Use the same write wing as the SMURF configuration. MemPalace 3.7.0 splits the export array and normalizes text exchanges. Its parser walks the first branch and discards some whitespace and metadata. Preserve the export for exact source evidence. Test coverage for repeated imports concerns unchanged, single-branch text exports.

## Build and test

```powershell
python -m unittest discover -s tests -v
git archive --format=zip -o ../smurf-private.zip HEAD -- plugin.json mcp.json .codex-plugin .mcp.json skills hooks server assets config.example.json README.md RELEASE_NOTES.md PRIVACY.md SECURITY.md TERMS.md LICENSE docs tests
```

The archive is built from committed files and excludes local configuration, model files and databases. Private installation and local MCP execution have separate verification requirements. See [Privacy](PRIVACY.md), [Security](SECURITY.md) and [Terms](TERMS.md).
