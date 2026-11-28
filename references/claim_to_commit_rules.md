# Claim-to-Commit Traceability & LinkedIn Writing Rules

## Contents

- [1. Write the Claim, Not the Commit](#1-write-the-claim-not-the-commit)
- [2. Traceability Evidence Hierarchy](#2-traceability-evidence-hierarchy)
- [3. Profile & Repository Anchor Rules](#3-profile--repository-anchor-rules)
- [4. Merged 2026 LinkedIn Plain-Text Standard](#4-merged-2026-linkedin-plain-text-standard)
- [5. Reach-Safe Link Placement & First Comment Patterns](#5-reach-safe-link-placement--first-comment-patterns)
- [6. Silent Self-Grading Rubric](#6-silent-self-grading-rubric)

## 1. Write the Claim, Not the Commit

Raw commit messages describe internal file edits. Engineering leads, founders, and operations teams care about what broke in production, what changed in behavior, and what manual work or operational risk disappeared.

Grounded in the "Write the claim, not the commit" traceability principle for GitHub-to-LinkedIn developer workflows, apply this translation rule to every commit cluster:

| Raw Git Commit Message | Bad Commit-Speak (Reject) | Good Operational Claim (Use) | Required Trace Anchor |
| :--- | :--- | :--- | :--- |
| `fix(webhook): route missing PO to queue` | "I pushed a fix to `01_invoice_ingest.json` for webhooks." | "Missing PO numbers now route to a manual review queue instead of dropping silently." | `<commit_hash> (workflows/01_invoice_ingest.json)` |
| `feat(contract): flag breaking schema removals` | "Added a new diff flag in `audit_contract.py`." | "Removed response fields now trigger a deterministic breaking-change flag before deploy." | `<commit_hash> (scripts/audit_contract.py)` |
| `refactor(sync): batch catalog price diffs` | "Refactored loop in `diff_prices.py` to batch." | "Supplier price sheet updates now compare in batches so ERP mismatches surface before checkout." | `<commit_hash> (scripts/diff_prices.py)` |
| `test(infra): verify terraform drift cases` | "Added 5 unit tests in `test_infra_drift.py`." | "Five automated drift scenarios now verify runbook steps against real infrastructure config." | `<commit_hash> (tests/test_infra_drift.py)` |

Rules for claim translation:

- Lead with the operational pain or failure mode the code prevents.
- Keep exact numbers strictly identical to the extracted JSON (if 4 workflows changed, write 4, never "dozens" or "several") and verify them with `--evidence`.
- Never exaggerate scope: a single validation script is a focused guardrail, not an enterprise platform.
- Apply the **Author-Verified First-Person Rule**: use first-person verbs ("I built", "I pushed", "I fixed", "I shipped") only when extracted `author_name` or `author_email` matches the user's saved identity in `references/user_profile.md` (or when the user explicitly confirms authorship for non-git sources). When authorship is missing, unverified, or belongs to another contributor, use neutral third-person, passive-free wording ("Three updates shipped...", "This release adds...").

## 2. Traceability Evidence Hierarchy

Every factual statement in `LINKEDIN POST (COPY & PASTE DIRECTLY):` must trace to at least one verified evidence source in `COMMIT TRACEABILITY CHECK (DO NOT PASTE):`.

Distinguish the two verification tiers accurately:

- **Commit-Verified**: Inputs backed by real git commit hashes (from `--repo` or a pasted git log with actual hashes).
- **Source-Verified**: Inputs backed by README diffs, workflow JSONs, config files, or test outputs without git history. Never call a source-verified post "commit-verified" and never fabricate commit hashes.

Evidence tiers from strongest to supporting:

1. **Commit Hash + Changed File Path (Commit-Verified, Strongest)**: Example `4f8a12c (scripts/tolerance_calc.py)`.
2. **File Path + Specific Function, Node, or JSON Key (Source-Verified)**: Used when the user shares a workflow JSON or script without git history (example: `workflows/01_invoice_ingest.json (node: Route Missing PO)`).
3. **README Section or Docker/Config File (Source-Verified)**: Used for setup architecture, workflow counts, or self-hosted deployment claims (example: `README.md (section: Docker Setup)`).
4. **Verified Test Output (Source-Verified)**: Used for passing test counts, exit codes, or edge-case coverage claims (example: `tests/test_contract_audit.py (6 passed)`).

Missing-Input & Non-Git Fallback Rules:

- If no repo path, git log, diff, workflow JSON, README, or test output is provided, stop and ask the user for the source artifact before drafting.
- When only non-git files are supplied, anchor every line in `COMMIT TRACEABILITY CHECK (DO NOT PASTE):` to exact file paths, node names, or test assertions and never fabricate commit hashes.
- When `--repo <path>` is used with `scripts/extract_commit_claims.py`, use the code-derived `remote_url` field from the JSON output for the First Comment and verify it with `--expected-url` rather than hand-typing a slug.

Zero-Hallucination & Per-Repository Evidence Rules:

- If a sentence mentions a time saved, day of the week, timeframe ("Last week"), cross-platform compatibility, revenue impact, client name, benchmark percentage, or feature not present in the input commits, README, workflow JSON, or test output, delete that sentence immediately.
- Require explicit per-repository evidence (for example a `docker-compose.yml`, `Dockerfile`, `.py` file, or README mention in that repo's input) before attributing `docker` or `python` to any repository.
- Never extrapolate from general knowledge about a repo if the provided input does not confirm it.

## 3. Profile & Repository Anchor Rules

Load `references/user_profile.md` to ground the author's identity, GitHub prefix, and target audience:

- **GitHub Handle & Prefix**: Use the saved `GitHub Profile URL` from `references/user_profile.md` as `--allowed-url-prefix` when linting First Comments so posts only link to the user's verified repositories or skill releases (unless the user explicitly provides another valid `https://github.com/<owner>/<repo>` or `https://skills.sh/<owner>/<repo>` URL).
- **Author Identity Verification**: Compare extracted `author_name` and `author_email` against the saved `Git Author Name` and `Git Author Email` before using first-person builder verbs.
- **Audience Framing**: Tailor operational outcomes to the saved `Target LinkedIn Audience` (for example engineering leads, founders, or ops teams).
- **Per-Repo Stack Evidence**: Even if `Core Stack` is populated in `references/user_profile.md`, attribute tools such as `docker`, `python`, `n8n`, or `terraform` to a post only when confirmed by that repository's own input files or commits.

Strictly out of scope:

- Never mention freelance bidding marketplaces or unrelated retired projects.
- Never fabricate repo URLs or assume a repo slug that was not provided or verified in input.

## 4. Merged 2026 LinkedIn Plain-Text Standard

All copy inside `LINKEDIN POST (COPY & PASTE DIRECTLY):` and `FIRST COMMENT (COPY & PASTE):` must pass `scripts/lint_linkedin_output.py` (`--extract-post` for full 3-part output, or `--first-comment` for standalone First Comment validation, plus `--allowed-url-prefix`, `--expected-url`, and `--evidence` when available) with exit code `0`.

### Plain-Text Hygiene

- Zero Markdown bold (`**text**`) or italics (`*text*`).
- Zero Markdown headings (`#`, `##`, `###`).
- Zero square brackets (`[...]`) in the post body or First Comment.
- Zero raw HTML character entities (for example encoded dash or ampersand entities).
- Zero hyphen or asterisk bullets (`- item`, `* item`).
- Use Unicode bullet (`•`) ONLY when listing 3 or more items.
- Use 1 real blank line between paragraph blocks.

### Signature Capitalization

- Always write tool and company names in lowercase (unified 24-tool list enforced by `scripts/lint_linkedin_output.py`): `n8n`, `claude`, `gemini`, `chatgpt`, `openclaw`, `hermes`, `python`, `github`, `mcp`, `docker`, `slack`, `notion`, `cursor`, `langchain`, `make`, `zapier`, `openai`, `anthropic`, `linkedin`, `reddit`, `shopify`, `stripe`, `woocommerce`, `terraform`.
- Always write `AI` in uppercase (`AI`, never `ai` or `Ai`).

### Mobile Paragraph Rhythm

- Target post body length: 1,000 to 1,600 characters.
- Maximum 2 to 3 lines per paragraph block.
- Vary sentence burstiness: pair crisp 4 to 6 word punch lines with concrete 12 to 16 word technical sentences.

### Hard Anti-AI Tells Ban

Reject and rewrite any draft containing:

- Unicode dashes (em dash, en dash, U+2015 horizontal bar, figure dash, minus sign), double hyphens (`--`), or spaced prose hyphens (` - `).
- Contrastive reframing ("it is not X, it is Y", "not just X, but Y", "this is not X. it is Y").
- Rule-of-three padding (unnecessary three-adjective stacks).
- Colon subtitle headings inside the post body (for example, `The Problem:` or `Key Takeaway:`), except a lead-in line ending with `:` whose immediately following non-empty block starts with `• `.
- Superficial "-ing" participial tails tacked onto the end of sentences (", ensuring ...", ", driving ...", ", enabling ...", ", fostering ...", ", empowering ...", ", transforming ...", ", unlocking ...", ", streamlining ...", ", elevating ...", ", highlighting ...", ", underscoring ...", ", showcasing ...", ", maximizing ...", ", optimizing ...", ", enhancing ...").
- Manufactured engagement bait ("Thoughts?", "Agree?", "What do you think?", "Drop a comment below").

### Banned Vocabulary & Stems

Never include any of the following words, phrases, or inflected stems (checked after curly-apostrophe and whitespace normalization):

- delve (delves, delved, delving)
- leverage (leverages, leveraged, leveraging)
- synergy (synergies, synergistic, synergize)
- transformative (transformatively)
- game changer (game-changer, game changers)
- unlock (unlocks, unlocked, unlocking)
- elevate (elevates, elevated, elevating)
- empower (empowers, empowered, empowering, empowerment)
- seamless (seamlessly, seamlessness)
- robust (robustly, robustness)
- cutting edge (cutting-edge)
- groundbreaking
- landscape (landscapes)
- tapestry (tapestries)
- moreover
- furthermore
- whereas
- crucial (crucially)
- it is worth noting (it's worth noting)
- as someone who
- in today's world (including curly apostrophe variants)
- I am excited to share (I'm excited to share)
- let's dive in (lets dive in)

## 5. Reach-Safe Link Placement & First Comment Patterns

External URLs inside the main LinkedIn post body suppress organic feed distribution. Enforce strict separation:

- **Main Post Body**: Zero raw URLs, zero bare `github.com/...` paths, zero `skills.sh/...` links.
- **First Comment**: Include **exactly one** verified `https://github.com/<owner>/<repo>` (preferring `remote_url` extracted by `scripts/extract_commit_claims.py`) or `https://skills.sh/<owner>/<repo>` URL plus 1 natural, low-friction invitation for builders to inspect the code, check the workflow JSON, or fork the repo. If the user did not supply a verified repo slug or URL, ask rather than inventing one.

Good First Comment structure (deterministically enforced by `--first-comment`, `--extract-post`, `--allowed-url-prefix`, and `--expected-url`):

- Strictly 1 to 2 sentences total.
- Same plain-text hygiene as the main post body (zero Markdown, zero dashes, zero HTML entities, lowercase tool names, uppercase `AI`, zero banned vocabulary/stems or participial tails).
- Exactly one verified `https://github.com/<owner>/<repo>` or `https://skills.sh/<owner>/<repo>` URL pasted cleanly without Markdown link brackets.

## 6. Silent Self-Grading Rubric

Score the drafted output silently from 1 to 10 on each dimension before returning it to the user. Revise and re-lint until every score reaches at least 9.5/10:

1. **Traceability (Target >= 9.5)**: Every claim, count, tool mention, author attribution, and behavior traces 1-to-1 to a commit hash (commit-verified) or source file/test output (source-verified) in `COMMIT TRACEABILITY CHECK (DO NOT PASTE):`.
2. **Claim Clarity (Target >= 9.5)**: Reads as an operational engineering lesson for the user's target audience, not a raw changelog.
3. **Human Voice & Zero AI Smell (Target >= 9.5)**: Zero banned words or stems, zero participial tails, zero dashes, zero contrastive reframing, authentic builder rhythm.
4. **Mobile Rhythm (Target >= 9.5)**: 1,000 to 1,600 chars, max 2 to 3 lines per block, clear visual breathing room.
5. **Reach Safety & Format (Target >= 9.5)**: Zero URLs in post body, zero Markdown artifacts, zero HTML entities, exact verified URL in First Comment (1 to 2 sentences), `scripts/lint_linkedin_output.py --extract-post` exits `0`.
