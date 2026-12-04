# Contributing to SMURF

Use [GitHub Issues](https://github.com/KeilerHirschLabs/smurf_mempalace_connector/issues) for product feedback or reproducible defects. Include the SMURF version, host mode, backend and a minimal synthetic example. For a sensitive issue, use the [private reporting route](SECURITY.md).

Run the tests from the repository root before opening a pull request.

```powershell
python -m unittest discover -s tests -v
```

Keep changes focused. Add tests for behavior or schema changes. [Verification cases](docs/REVIEW_CASES.md) describe the fixtures and search matrix. Leave real chat text, indexes, personal paths and credential-bearing logs out of submitted material. Report changes to MemPalace itself in the upstream project.
