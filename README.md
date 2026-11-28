# Photo Archive Mapper

Agent Skill for developing and operating a private, local-first photographic archive on Windows. Version 0.2.0. **This repository contains agent instructions and a package validator, not a functioning photo search application.**

## Capabilities specified
- Incremental inventory of approved internal and removable drives, RAW/JPEG relationships and duplicates.
- Natural-language visual search in Russian, English, European Portuguese and German, including exhibition themes.
- Virtual collections, thumbnails, archive map, chronology and GPS map.
- Original files and metadata protected by default; optional staged metadata additions.

## Installation
Clone or extract this repository. Copy the entire `photo-archive-mapper` directory (including `SKILL.md` and `references/`) to the skills directory supported by your local agent. Common project locations: `.agents/skills/` (Codex), `.claude/skills/` (Claude Code), `.github/skills/` (GitHub Copilot). Check the current client documentation. A cloud agent cannot directly scan your Windows drives without an explicitly configured local execution environment.

Example request: “Use photo-archive-mapper to implement a read-only inventory of D:\\Photos, then prepare multilingual visual search and a collection for the exhibition ‘Geometria da luz’.”

## Validation and publishing
Run `python -m pip install PyYAML` and `python scripts/validate.py` from the repository root. GitHub Actions runs this structural check on Windows and Linux. Create a GitHub repository named `photo-archive-mapper`, extract this ZIP and commit the contents of the enclosed directory (including dotfiles). The ZIP can also be attached to a release tagged `v0.2.0`. Do not commit actual archive indexes, photos, credentials or model weights. A source ZIP is not a Git repository and is not automatically published by uploading it as a single file.

## References
See [design](references/design.md), [search](references/search.md), [safety](references/safety.md), [testing](references/testing.md). Format: https://agentskills.io/specification

## Licensing
No public reuse license has been selected. The repository owner should select one before public distribution if open-source reuse is intended. Upstream tools and models retain their own licenses; none are bundled.
