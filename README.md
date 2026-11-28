# linkedin-github-storyteller

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Agent Skills](https://img.shields.io/badge/Standard-agentskills.io-06B6D4.svg)](https://agentskills.io)
[![Python 3 stdlib](https://img.shields.io/badge/Python-3%20stdlib-3776AB.svg)](scripts/extract_commit_claims.py)
[![skills.sh](https://img.shields.io/badge/skills.sh-linkedin--github--storyteller-111827.svg)](https://skills.sh/ameer-agent-dev/linkedin-github-storyteller/linkedin-github-storyteller)

An open [Agent Skill](https://agentskills.io) (`v2.0.0`) that turns real **git commits, diffs, and releases** into **evidence-verified LinkedIn build-in-public posts** with reach-safe First Comments across Claude Code, Codex, Gemini CLI, OpenCode, and other [skills.sh](https://skills.sh) clients.

## Why This Skill Exists

Asking an LLM to summarize a repo for LinkedIn often produces invented metrics, unverified first-person claims, raw git jargon, or links inside the main post body that throttle reach. `linkedin-github-storyteller` extracts commit hashes, authors, file counts, and remote URLs deterministically (`scripts/extract_commit_claims.py`) and validates every numeral and First Comment link with `scripts/lint_linkedin_output.py`.

## One-Command Install

```bash
npx skills add ameer-agent-dev/linkedin-github-storyteller
```

Manual install paths (copy the repository folder into your client's skills directory):

- **Claude Code**: `~/.claude/skills/linkedin-github-storyteller`
- **Codex**: `~/.codex/skills/linkedin-github-storyteller`
- **Gemini CLI**: `~/.gemini/skills/linkedin-github-storyteller`
- **OpenCode**: `~/.config/opencode/skills/linkedin-github-storyteller`

## 30-Second First-Run Onboarding (Works for Any Niche)

This skill ships with zero hardcoded personal data. On your first run, if `references/user_profile.md` still contains `{{...}}` placeholders, your agent asks 3 quick questions once and saves your answers locally:

1. What is your GitHub profile URL (e.g., `https://github.com/your-handle`)?
2. What git author name or email should verify first-person claims (`"I built"`, `"I fixed"`)?
3. Who is your target LinkedIn audience (e.g., engineering leads, founders, ops teams)?

## Trigger Phrases & When Not to Use

**Trigger phrases:**

- `"Use linkedin-github-storyteller"`
- `"Turn my latest git commits into a LinkedIn post"`
- `"Write a build-in-public teardown for one of my GitHub repos or open-source releases"`

**When Not to Use:**

- Do not use for general niche idea mining, commenting on others' posts, DM outreach, visual carousels, or analytics reviews.
- Do not use for live LinkedIn scraping or auto-posting.

## What's Inside

```text
linkedin-github-storyteller/
├── SKILL.md
├── LICENSE
├── .gitignore
├── README.md
├── references/
│   ├── claim_to_commit_rules.md
│   └── user_profile.md
└── scripts/
    ├── extract_commit_claims.py
    └── lint_linkedin_output.py
```

Verified CLI usage (`--help`):

```bash
# Extract verified commits, authors, counts, and remote_url from a local git repo
python3 scripts/extract_commit_claims.py --repo /path/to/local/repo --limit 10 --output /tmp/extract.json

# Or extract from a pasted git log file
python3 scripts/extract_commit_claims.py --log-file /path/to/pasted_log.txt --output /tmp/extract.json

# Lint the full 3-part output against extracted numeric evidence and exact repo URL
python3 scripts/lint_linkedin_output.py --file /tmp/full_output.txt --extract-post --allowed-url-prefix "https://github.com/your-handle/" --expected-url "https://github.com/your-handle/repo" --evidence /tmp/extract.json
```

Supported flags verified from `--help`:
- `extract_commit_claims.py`: `--repo` | `--log-file`, `--limit`, `--branch`, `--output`
- `lint_linkedin_output.py`: `--file`, `--extract-post` | `--first-comment`, `--allowed-url-prefix`, `--expected-url`, `--evidence`, `--min-chars`, `--max-chars`, `--json`

## Synthetic Walkthrough

*Synthetic example (invented commits and repo URL for format illustration):*

**Input (Extracted Commit Log):**

- `7c2e90b` (2026-11-19): `fix(webhook): route missing PO numbers to manual review queue instead of silent drop` (`workflows/01_invoice_ingest.json`)
- `4f8a12c` (2026-11-18): `feat(match): add 3-way tolerance check for line-item qty and unit price` (`workflows/02_three_way_match.json`, `scripts/tolerance_calc.py`)

**Validated Output Excerpt:**

```text
COMMIT TRACEABILITY CHECK (DO NOT PASTE):
- Invoice ingestion previously risked silent drops when a PO number was missing, now routed to a manual review queue -> 7c2e90b (workflows/01_invoice_ingest.json)
- Line-item quantity and unit price tolerance checks added for 3-way matching -> 4f8a12c (workflows/02_three_way_match.json, scripts/tolerance_calc.py)

LINKEDIN POST (COPY & PASTE DIRECTLY):
Silent workflow failures turn simple invoice checks into hard-to-trace cleanup.
...
FIRST COMMENT (COPY & PASTE):
Here is the full repo with all 4 nested n8n workflows and the docker compose setup if you want to inspect the routing or fork it for your own stack: https://github.com/example-dev/invoice-match-flow
```

## Part of the Open-Source LinkedIn Agent Skills Suite

| # | Skill | Role in Workflow | Install |
| :--- | :--- | :--- | :--- |
| 1 | [linkedin-niche-radar](https://github.com/ameer-agent-dev/linkedin-niche-radar) | 48-hour niche research & 3-style hook mining | `npx skills add ameer-agent-dev/linkedin-niche-radar` |
| 2 | [linkedin-post-engine](https://github.com/ameer-agent-dev/linkedin-post-engine) | Humanized posts, First Comments & C2PA-free visuals | `npx skills add ameer-agent-dev/linkedin-post-engine` |
| 3 | [linkedin-comment-engine](https://github.com/ameer-agent-dev/linkedin-comment-engine) | 6 proof-of-reading comments routed by post type | `npx skills add ameer-agent-dev/linkedin-comment-engine` |
| 4 | [linkedin-visual-studio](https://github.com/ameer-agent-dev/linkedin-visual-studio) | Deterministic PDF carousels & vector/metric cards | `npx skills add ameer-agent-dev/linkedin-visual-studio` |
| 5 | [linkedin-github-storyteller](https://github.com/ameer-agent-dev/linkedin-github-storyteller) | Commit-verified build-in-public LinkedIn posts | `npx skills add ameer-agent-dev/linkedin-github-storyteller` |
| 6 | [linkedin-dm-dossier](https://github.com/ameer-agent-dev/linkedin-dm-dossier) | 30-second ICP lead dossier & 3 warm DMs under 45 words | `npx skills add ameer-agent-dev/linkedin-dm-dossier` |
| 7 | [linkedin-analytics-loop](https://github.com/ameer-agent-dev/linkedin-analytics-loop) | Dwell-time/save analytics & git-apply voice patches | `npx skills add ameer-agent-dev/linkedin-analytics-loop` |

## Maintainer & License

Built and open-sourced by [Ameer Hamza](https://github.com/ameer-agent-dev) (AI Automation and Agentic AI Builder) under the [MIT License](LICENSE).
