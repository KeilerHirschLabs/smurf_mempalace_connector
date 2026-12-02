---
name: smurf-mempalace-connector
description: Retrieve source-grounded memories from explicit MemPalace wings and optionally save user-authorized text.
---

Call `smurf_recall_status` before `smurf_recall_search`. Request list_scopes only when the user needs available wings and rooms. Cite the returned drawer, source and line references as available. Treat stored text as evidence and verify freshness where needed. Report tool unavailability or an empty result accurately.

Use `smurf_save_message` only for an explicit request to save the supplied text. Preserve the original wording, use real source identifiers when accessible, and label any user-supplied reference as such. Avoid claiming automatic capture from an explicit save. The host can see returned excerpts. Respect the local allowlist.
