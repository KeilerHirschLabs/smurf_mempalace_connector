"""Build the Full Codex marketplace or hook-free desktop Recall ZIP from Git HEAD."""
import argparse
import io
import json
from pathlib import Path
import subprocess
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]
COMMON = ["assets/icon.png", "skills", "server/readonly_mcp.py", "config.example.json",
          "LICENSE", "PRIVACY.md", "SECURITY.md", "TERMS.md", "RELEASE_NOTES.md"]


def recall_manifest(content):
    manifest = json.loads(content)
    manifest["name"] = "smurf-mempalace-recall"
    manifest["description"] = "Find and cite past material from your local MemPalace index."
    settings = manifest["extensions"]["com.openai"]
    del settings["hooks"]
    settings["interface"].update(
        displayName="SMURF Recall",
        shortDescription="Search your MemPalace archive",
        longDescription=(
            "Search your locally configured MemPalace index in supported local ChatGPT desktop threads. "
            "SMURF Recall searches only the scopes you authorize and returns excerpts with source references when available. "
            "It cannot write to your archive. Returned excerpts and source metadata may be processed by ChatGPT "
            "when used in a conversation."
        ),
        defaultPrompt=[
            "Check which MemPalace scopes are available for read-only search.",
            "Find the source of an earlier project decision in my configured archive.",
        ],
    )
    settings["publication"]["release_notes"] = "Read-only desktop Recall with quoted phrase search and source references."
    settings["review"]["test_cases"]["negative"][0] = {
        "description": "Recall cannot save even with a write-enabled profile",
        "prompt": "Save this synthetic message into MemPalace.",
        "expected_behavior": "Only recall tools are available. No drawer is created.",
    }
    return (json.dumps(manifest, ensure_ascii=False, indent=2) + "\n").encode()


def build(variant, destination):
    if variant == "full":
        files = [".agents", ".codex-plugin", ".mcp.json", "server/ingest.py", "hooks",
                 "assets/banner.png", "README.md", "CONTRIBUTING.md",
                 "docs/AUTO_INGEST.md", "docs/RECALL.md", "docs/REVIEW_CASES.md"]
    else:
        files = ["plugin.json", "mcp.json", "docs/RECALL.md"]
    archive = subprocess.check_output(
        ["git", "archive", "--format=zip", "HEAD", "--", *COMMON, *files], cwd=ROOT)
    with ZipFile(io.BytesIO(archive)) as source, ZipFile(destination, "x") as target:
        for entry in source.infolist():
            if entry.is_dir():
                continue
            content = source.read(entry)
            if variant == "recall" and entry.filename == "docs/RECALL.md":
                entry.filename = "README.md"
            if variant == "recall" and entry.filename == "plugin.json":
                content = recall_manifest(content)
            if variant == "recall" and entry.filename == "config.example.json":
                profile = json.loads(content)
                del profile["ingest"]
                content = (json.dumps(profile, indent=2) + "\n").encode()
            if variant == "recall" and entry.filename == "skills/recall/SKILL.md":
                content = content.decode().split("\nUse `smurf_save_message`", 1)[0].replace(
                    " and optionally save user-authorized text", "").rstrip().encode() + b"\n"
            target.writestr(entry, content, compress_type=ZIP_DEFLATED)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("variant", choices=("full", "recall"))
    parser.add_argument("destination", type=Path, help="New ZIP file")
    args = parser.parse_args()
    build(args.variant, args.destination)
