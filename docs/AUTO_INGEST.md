# Optional native capture with SMURF Full

[Back to SMURF](../README.md)

Full uses the configured local palace for both search and writing within a profile. To protect a historical archive, keep its profile read-only and use a separate profile with a separate native conversation palace for capture. Use MemPalace 3.7.0 and a local embedding model for the tested writer setup.

1. In the conversation profile set `ingest.enabled` to `true`. Choose one literal write wing present in `allowed_wings`, a room and the absolute `ingest.native_python` path. `ingest.embedding_device: "cpu"` can run the writer without GPU dependencies.
2. Set `ingest.auto_project` to the exact absolute working directory. Start Codex with the conversation profile in its process environment. If the host's MCP launcher filters environment variables, configure the same profile explicitly for its MCP registration or use the isolated default profile. Preserve normal system variables, including `SystemDrive` on Windows.
3. Review both bundled hooks with `/hooks` in Codex CLI or **Review hooks** in the desktop app. Trust the packaged commands for this installation. Restart the session when changing the tool set. Verify `save_enabled=true` before using the profile.

`UserPromptSubmit` stores the prompt and `Stop` stores the final answer when available. Source references include session, turn and role. An interrupted turn may have only a prompt record. Replaying a write with the same content and IDs uses native deduplication. The first CPU write may take longer while the local model starts.

Remove `auto_project` to stop automatic capture while keeping explicit saves available. Set `ingest.enabled=false` to stop both write modes. Existing records stay in MemPalace. The read-only Recall distribution omits the writer and hooks and rejects direct save requests even with an enabled profile. [Privacy](../PRIVACY.md) · [Security](../SECURITY.md)
