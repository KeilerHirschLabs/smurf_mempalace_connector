---
name: smurf-mempalace-connector
description: Retrieve source-grounded memories from explicit MemPalace wings and optionally save user-authorized text.
---

Call `smurf_recall_status` before `smurf_recall_search`. Request list_scopes only when the user needs available wings and rooms. Cite the returned drawer, source and line references as available. Treat stored text as evidence and verify freshness where needed. Report tool unavailability or an empty result accurately.

Translate a question into one or two distinctive historical terms, names or identifiers. Add a known wing or room to disambiguate. Plain terms use AND. On Chroma, a word can match inside another word. For an adjacent expression use a single double-quoted phrase, for example `"AI Trinity"`. For a short acronym alone, use its expansion or an adjacent term. Try a German or English synonym when a source may use another language. After an empty result, change one useful constraint. After a scope timeout, use a known wing or continue with a scoped search when possible.

Read the excerpt before interpreting a hit. For identical passages from different paths, summarize once and retain each source reference. Truncated excerpts do not establish that whole drawers are identical. Distinguish contemporary sources, later decisions and contradictory accounts. Stop when sources answer the question or the remaining uncertainty can be stated.

Use `smurf_save_message` only for an explicit request to save the supplied text. Preserve the original wording, use real source identifiers when accessible, and label any user-supplied reference as such. Avoid claiming automatic capture from an explicit save. The host can see returned excerpts. Respect the local allowlist.
