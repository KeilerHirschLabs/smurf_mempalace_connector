# Verification cases

Use isolated synthetic indices for scope checks. Exercise status, scope enumeration, a successful search with provenance, an empty search, an unknown room, a rejected wing, a different Chroma collection using the same wing name, and a missing index. In two fresh Work conversations with local computer access, verify both recall tools and retrieve the same known drawer with provenance. Record the marketplace and the evidence of local execution for each conversation.

For writes, use an isolated native palace and fixed destination. Save the same message and IDs twice and verify a single native drawer. For automatic capture, verify that the host lists both bundled hooks and skips them until trusted. Work command-hook tests require a local-only Work conversation. Submit a marker prompt and check the recorded prompt, final answer, session ID and turn ID. Then check an interrupted turn, a different project directory, removal of `auto_project`, and full write deactivation. Retrieve the retained synthetic records from a fresh session.

For production recall, verify the exact allowed wings and disabled writer before the first search. Use a known source approved for the host, verify the returned provenance, and confirm rejection of a query aimed at a different wing.

For a large archive, exercise single and compound terms, common and rare terms, missing terms, Wing and Room filters, and limits of 1, 5 and 10. Repeat selected cases in fresh and concurrent stdio sessions. Record timeouts separately from empty results. Check that the same known drawer and source are returned after restarting an interrupted test client.

## Search quality fixture

Run `python tools/search_quality.py PATH_TO_CHECKOUT direct` and repeat with `guided`. The driver uses its own synthetic Chroma database and sends the same seven tasks over local MCP stdio. It reports expected and relevant hits, source checks and median round-trip time across five trials. Each trial makes one search call. The guided inputs are predefined examples of the search instructions. They do not measure an autonomous model's choices.

On the reference reader (0.4.5), direct inputs returned the expected result set for 1 of 7 tasks. Guided inputs reached 4 of 7. The 0.4.6 reader with the same guided inputs reached 7 of 7, preserving both independent sources for the duplicated passage. Small-fixture latency is machine-specific. Use the script to compare on your executor.
