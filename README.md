# SMURF – MemPalace Connector

**Secure MemPalace Utility for Retrieval & Filtering · KeilerHirsch Labs · EUPL-1.2**

SMURF connects a locally running MCP host to a MemPalace index. Recall uses Python 3.10+ and SQLite FTS5. Optional writes use the separately installed MemPalace runtime. The connector needs neither an API key nor a network listener.

## Host support

| Environment | Historical recall | Automatic prompt and answer capture |
| --- | --- | --- |
| Native Codex | Verified on 0.4.5 and in a clean 0.4.6 installation | End-to-end prompt and answer capture verified on 0.4.5 in a trusted project. On 0.4.6, both hooks were discovered before trust and native writing was tested separately |
| ChatGPT Plus Work with a connected local Windows executor | Verified in three fresh conversations on 0.4.5 | Cloud-coordinated Work cannot run bundled command hooks |
| Fully local Work | Requires a local executor and the installed plugin | Host supports command hooks. SMURF capture here is unverified |
| OpenAI Dot connected to a Windows desktop | One reported direct test on 0.4.5 returned known drawers with sources. Fresh-session repeatability and profile identity are unverified | Unverified, including delegated Work |
| Dot without a connected desktop | Local tools were unavailable in that test | Unverified |
| Ordinary ChatGPT Plus chat | Local SMURF tools were unavailable in the tested desktop chat | Unverified |

These results describe the tested host configurations. A connected computer can run local searches while the conversation is coordinated in the cloud. [OpenAI MCP guide](https://learn.chatgpt.com/docs/extend/mcp) · [Hook support](https://learn.chatgpt.com/docs/hooks)

## Install SMURF Full on Windows

1. Install Python 3.10+ and Codex. Check that the executor can run `python -c "import sqlite3; sqlite3.connect(':memory:').execute('create virtual table f using fts5(t)')"`. Chroma also requires the FTS5 trigram tokenizer.
2. Extract the Full ZIP into a permanent folder. From that folder run the commands below. The package includes the Codex marketplace manifest and the optional command hooks.

```powershell
codex plugin marketplace add .
codex plugin add smurf-mempalace-connector@smurf-mempalace
```

3. Copy `config.example.json` to `%APPDATA%\KeilerHirschLabs\MemPalaceRecall\config.json` (create the parent directories). Set `database` to your absolute native `chroma.sqlite3` or `sqlite_exact.sqlite3` path and enter the wings you authorize. Keep `ingest.enabled` false for recall. On macOS/Linux the config path is `~/.config/keilerhirschlabs/mempalace-recall/config.json`. A process can select a separate profile with `KHL_RECALL_CONFIG`.
4. Start a fresh Codex chat, call `smurf_recall_status`, and search for a known term in one allowed wing. Check the source reference. In Work select the installed SMURF entry in a desktop session with computer access. A Dot needs a connected computer and an available plugin. If a chat offers neither tool, check the installed catalog and executor before diagnosing the index.

To locate a palace, use the MemPalace interpreter to run `python -c "from mempalace.config import MempalaceConfig as C; c=C(); print(c.palace_path,c.backend,c.collection_name)"`.

## Recall

Status reports the detected backend and configured filters. Optional scope enumeration returns up to 100 accessible wing/room pairs. Search accepts a query, optional wing, room and limit (1–10). Results include the drawer ID, bounded text and available source reference and line range. Missing source fields stay empty. The Chroma adapter restricts both collection and wing. Ambiguous drawer collections fail closed.

This adapter uses lexical search on the existing FTS5 index. It can read an active native database without starting an embedding service or taking the native writer lease. Plain queries combine 1–12 words with AND (up to 160 characters). On Chroma every plain token needs at least three characters. Its trigram index matches substrings, so a project name can also match a longer unrelated word. Add a distinctive word or narrow the wing or room.

Enclose one complete phrase in double quotes to match adjacent text, for example `"AI Trinity"`, `"UI design"` or `"C++ renderer"`. Chroma matches contiguous characters, including punctuation. A standalone quoted Chroma phrase needs at least three characters. For AI, KI, UI, C#, DX or 3D alone, use the expansion or add a known adjacent word. SQLite-exact uses the palace's FTS tokenizer, which may ignore punctuation. Quoting does not impose whole-word boundaries on Chroma. Mixed quoted/unquoted expressions, nested quotes, wildcards, column filters and raw FTS expressions are outside the query syntax. Each result keeps its original drawer and source, including repeated text from different files.

Scope enumeration is optional and may reach its four-second budget on large, slow storage. Search can proceed with a known scope or with the configured allowlist. Index references describe the indexed state. Verify original sources when freshness matters.

### Read-only production profile

Point `database` at the native index and list only reviewed wings in `allowed_wings`. Each allowed wing makes its rooms and source references eligible for retrieval by the host. For a mixed chat archive, use a wing that contains only material approved for that host. Set `ingest.enabled` to `false` for production recall.

Keep the synthetic profile available for verification. The server rereads the configuration on each call, so replacing the default `config.json` affects every session using it. Apply a profile change between sessions. In a fresh local session, verify `ready`, the expected wing filter and `save_enabled: false`, then retrieve one known approved source. With a named allowlist, also verify that a wing outside it is rejected. [Privacy](PRIVACY.md)

A large historical index can use `["*"]` when its full scope is authorized for the host. A byte-verified snapshot on fast local storage preserves the archival original and reduces random I/O. SMURF searches the drawer collection within the selected native database. Keep new writes in a separate native palace when the archive needs to stay read-only. Where the host supports separate MCP registrations, each registration can use its own `KHL_RECALL_CONFIG`.

A running stdio query continues until completion or until its SQLite read budget expires. The client can abort it by terminating its local server process.

## Optional native saving

The bundled hooks are inactive until configured and trusted by a compatible host. Leave `ingest.enabled` false for recall alone. For explicit `smurf_save_message`, set it to true and set the absolute `native_python` path to the MemPalace environment. Select one literal write wing present in `allowed_wings` and one room. Restart the MCP session after changing the tool set. The writer sends one supplied text to native `mempalace_add_drawer` over local stdio. Native preflight, writer lease, chunking and deduplication apply. The verified writer version is MemPalace 3.7.0. Use a configured local embedding model. When the CUDA provider is missing dependencies such as cuDNN, set `ingest.embedding_device` to `cpu`. This setting selects the device for the writer subprocess. Omit it to use the native runtime’s device selection.

Automatic text capture requires a host that runs bundled command hooks. In Work, this requires a local-only conversation with local orchestration and execution. Cloud-orchestrated Work can provide local MCP tools and uses a separate managed MCP hook mechanism where available. [ChatGPT hook support](https://learn.chatgpt.com/docs/hooks)

Set `ingest.auto_project` to the exact absolute working directory to capture. Review and trust this plugin's two hooks in the host. `UserPromptSubmit` supplies the prompt, and `Stop` supplies the available final answer. SMURF records the session ID, turn ID and role with the event text. Intermediate tool output, hidden instructions, attachments and prior turns are outside those event fields. An interrupted turn may have only a user record. A failed hook reports failure locally and the source can be replayed with the same IDs. There is no background retry queue. Removing `auto_project` disables automatic capture. Setting `enabled` to false also disables explicit saves. Each event checks the current config.

### Storage and first use

Configure each local process that runs the hooks with the intended conversation profile. A separate MCP registration can use an explicit read-only archive profile. Check both profiles with status before enabling capture. Trust only the two reviewed plugin hooks. The first native write on a cold CPU setup took about 70 seconds in one test. Allow it to finish and check its receipt before retrying. [Security](SECURITY.md)

## Authorized ChatGPT exports

Use the installed native CLI for a selected export. Keep the original unchanged. Use a separate input path per source and keep the path stable across repeated imports.

```powershell
& $MemPalacePython -I -m mempalace.cli --palace $TargetPalace mine $ExportJson --mode convos --wing $TargetWing
```

This is a local operator command with its own destination selection. Use the same write wing as the SMURF configuration. MemPalace 3.7.0 splits the export array and normalizes text exchanges. Its parser walks the first branch and discards some whitespace and metadata. Preserve the export for exact source evidence. Test coverage for repeated imports concerns unchanged, single-branch text exports.

## Build from source

From a clean checkout, build the chosen package from the committed HEAD into a new ZIP file.

```powershell
python -m unittest discover -s tests -v
python tools/package.py full ../smurf-full.zip
python tools/package.py recall ../smurf-recall.zip
```

Full includes the Codex compatibility manifest, local marketplace, writer and hooks. Recall is a portable desktop package containing only the reader, without the writer module or hook files. Choose one variant per host. Both register the same MCP server name and use the same search implementation. Public GitHub availability and OpenAI Directory approval are separate. [Privacy](PRIVACY.md) · [Security](SECURITY.md) · [Terms](TERMS.md)
