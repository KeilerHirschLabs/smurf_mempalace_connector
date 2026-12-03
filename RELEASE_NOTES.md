# SMURF 0.4.6 · beta candidate

A single quoted phrase now matches contiguous Chroma text or adjacent tokens on SQLite-exact. Plain keyword queries keep their existing AND semantics. The search skill covers short technical terms, bilingual queries and multiple sources for the same passage. The optional writer honors native backend discovery and accepts valid MemPalace names containing spaces or Unicode letters. Full and read-only Recall packages share the same search code. See the [installation instructions and host matrix](README.md). Large scope inventories can still time out on slow storage.

# SMURF 0.4.5

Chroma uses the existing metadata index to detect missing rooms and to bound FTS lookups in small room scopes. Searches that exhaust the SQLite read budget return a specific error. The search time and operation limits stay the same.

# SMURF 0.4.4

Chroma recall seeks directly to matching drawer IDs for small, indexed wing scopes. This keeps narrow searches within the read budget even when the query matches many other drawers across the palace. The existing FTS query still handles larger scopes and Chroma databases without the metadata index.

# SMURF 0.4.3

The portable and compatibility MCP manifests use the same package-relative launch path. The account package can preserve that path when it regenerates the compatibility manifest.

# SMURF 0.4.2

Both manifests declare the existing lifecycle hooks. The Codex compatibility package uses a plugin-relative stdio launch path and enables hook discovery on builds that skip hooks in portable packages. Optional `ingest.embedding_device` selects the local MemPalace device for the writer subprocess. Use `cpu` when CUDA dependencies are unavailable.

# SMURF 0.4.1

The MCP registration key is now `smurf-recall`. This prevents legacy probe packages from claiming the product's transport. Tool names, storage and wing permissions are unchanged. Clients with server-specific policies should move their policy to the new key before use.

# SMURF 0.4.0

Scoped Chroma collection and room filtering, optional scope inventory, and a separate opt-in native writer. Project-scoped Work/Codex event hooks require host trust. Existing recall configurations remain read-only by default.

# SMURF – MemPalace Connector v0.3.0 (MCP tool naming)

- Renamed public MCP tool identifiers to `smurf_recall_status` and `smurf_recall_search` to match the SMURF brand across the Skill, server, tests, and review metadata.
- **Breaking change for callers:** update prompts, saved tool references and integrations using v0.2.x tool identifiers. Search logic, read-only boundary, index configuration and filtering are unchanged.
- Kept the plugin private; public GitHub source does not imply a public OpenAI Marketplace listing.

# SMURF – MemPalace Connector (0.2.2, branding alignment)

- Unified display name, Skill metadata, MCP server alias, README and public publisher text as SMURF – MemPalace Connector by KeilerHirsch Labs.
- Aligned licence metadata and Terms to the repository's EUPL-1.2 (canonical full text on GitHub).
- Retained `khl_recall_status` and `khl_recall_search` APIs and unchanged read-only implementation.
- OpenAI plugin remains PRIVATE. GitHub source updates do not publish the Marketplace listing or establish general host compatibility.

## Previous 0.2.0 technical scope

- Read-only SQLite FTS5 search against MemPalace `sqlite_exact`/`rust_exact` and Chroma indices.
- Explicit local wing allowlist, bounded source excerpts and source-reference metadata.
- No database writes or telemetry; availability depends on supported local MCP hosts.
