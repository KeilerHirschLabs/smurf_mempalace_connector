# Privacy — SMURF – MemPalace Connector

SMURF is an independent, community-built, local MCP connector published by **KeilerHirsch Labs**. It has no independent cloud backend, telemetry service or account system. It reads the configured MemPalace SQLite index and returns limited search results, source paths and provenance metadata to the invoking MCP host. Recall opens the configured index read-only. Versions through 0.3.0 and the Recall-only package have no writer. Full packages from 0.4.0 can save new messages through a separately installed MemPalace writer when the operator explicitly enables it.

## Host disclosure

When a user invokes SMURF, retrieved text and source paths become visible to the ChatGPT/Codex host and may be transmitted to that provider under its own service settings. This transmission is outside SMURF's control. The user decides which local database and wings are authorized through the connector configuration. **Do not authorize SECRET or other sensitive wings unless disclosure to the invoking host is acceptable.**

When Work or a Dot uses a connected computer, the cloud coordinator may receive the excerpts and their source metadata. A local executor or private plugin listing does not restrict provider-side processing.

## Optional native saving in Full

An explicit save sends the supplied text and source identifiers to the configured native writer. If the operator also enables automatic capture for a specific local project and trusts the command hooks in a compatible host, the plugin passes the user prompt and final assistant response with session, turn and role identifiers to MemPalace. These become persistent records in the configured destination. Each Full profile searches and writes to its configured database. To protect a historical archive, keep its profile read-only and configure a separate conversation profile and write target. The stored final answer can include retrieved excerpts and source paths.

Remove `ingest.auto_project` to stop automatic capture or set `ingest.enabled` to `false` to stop all new SMURF writes. Existing records remain in MemPalace until removed through the operator's native data controls.

## Retention and deletion

Recall does not create its own search history. Optional capture can retain recalled material when it appears in the stored prompt or final answer. Original MemPalace sources, SQLite files, OS logs and host-side chat or service records have separate retention and deletion controls. Uninstalling SMURF does not erase those records. SMURF does not obtain automatic remote access to your machine.

## Contact

For bugs, privacy questions and security reports, use the GitHub repository and its `SECURITY.md` reporting guidance. Project: https://github.com/KeilerHirschLabs/smurf_mempalace_connector
