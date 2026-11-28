#!/usr/bin/env python3
"""Deterministic LinkedIn post and First Comment linter for linkedin-github-storyteller.

Verifies that drafted LinkedIn copy satisfies the Merged 2026 Humanized LinkedIn
Writing Standard and Reach-Safe Link Placement rules:
  - Post body: character length between 1,000 and 1,600 chars (configurable), zero URLs,
    mobile paragraph rhythm (max 3 lines per block; Unicode bullet lists require 3+ items),
    optional numeric grounding against Step 1 JSON (--evidence)
  - First Comment (--first-comment or dual-section --extract-post): 1 to 2 sentences,
    exactly one valid https://github.com/<owner>/<repo> or https://skills.sh/<owner>/<repo>
    URL, optional owner/org prefix enforcement (--allowed-url-prefix), and optional exact
    URL match (--expected-url)
  - Shared plain-text hygiene across BOTH sections:
    - Zero Markdown formatting (bold, italic, headings, brackets, dash bullets)
    - Zero raw HTML character entities
    - Zero Unicode dashes (em, en, horizontal bar U+2015, figure dash, minus), double
      hyphens, or spaced prose hyphens
    - Unified lowercase tool/company names and strictly uppercase AI
    - Zero banned AI vocabulary/stems, superficial participial tails, contrastive
      reframing, colon subtitle headings, engagement bait, or out-of-scope legacy terms

Uses Python 3 standard library only. Exits 0 on pass, 1 on fail.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any


POST_SECTION_RE = re.compile(
    r"LINKEDIN POST \(COPY & PASTE DIRECTLY\):\s*\n(.*?)(?:\nFIRST COMMENT \(COPY & PASTE\):|\Z)",
    re.DOTALL,
)

FIRST_COMMENT_SECTION_RE = re.compile(
    r"FIRST COMMENT \(COPY & PASTE\):\s*\n(.*?)\Z",
    re.DOTALL,
)

URL_PATTERNS = [
    re.compile(r"https?://\S+", re.IGNORECASE),
    re.compile(r"(?<!://)\bwww\.\S+", re.IGNORECASE),
    re.compile(r"(?<!://)\bgithub\.com/\S+", re.IGNORECASE),
    re.compile(r"(?<!://)\bskills\.sh/\S+", re.IGNORECASE),
]

VERIFIED_FIRST_COMMENT_URL_RE = re.compile(
    r"^https://(?:github\.com|skills\.sh)/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+(?:/[^\s]*)?$"
)

MARKDOWN_PATTERNS = [
    ("markdown_bold", re.compile(r"\*\*[^*\n]+\*\*")),
    ("markdown_italic", re.compile(r"(?<!\*)\*[^*\s][^*\n]*?\*(?!\*)")),
    ("markdown_underline_bold", re.compile(r"__[^_\n]+__")),
    ("markdown_heading", re.compile(r"(?m)^\s*#{1,6}\s+\S")),
    ("markdown_brackets", re.compile(r"\[[^\]\n]+\]")),
    ("dash_bullet", re.compile(r"(?m)^\s*[-*]\s+\S")),
]

HTML_ENTITY_RE = re.compile(r"&(?:#\d+|#x[0-9a-fA-F]+|[a-zA-Z]{2,12});")

DASH_PATTERNS = [
    ("em_dash", re.compile(r"\u2014")),
    ("en_dash", re.compile(r"\u2013")),
    ("horizontal_bar", re.compile(r"\u2015")),
    ("figure_dash", re.compile(r"\u2012")),
    ("minus_sign_dash", re.compile(r"\u2212")),
    ("double_hyphen", re.compile(r"--")),
    ("spaced_prose_hyphen", re.compile(r"(?<=\S)\s-\s(?=\S)")),
]

LOWERCASE_TOOLS = (
    "n8n",
    "claude",
    "gemini",
    "chatgpt",
    "openclaw",
    "hermes",
    "python",
    "github",
    "mcp",
    "docker",
    "slack",
    "notion",
    "cursor",
    "langchain",
    "make",
    "zapier",
    "openai",
    "anthropic",
    "linkedin",
    "reddit",
    "shopify",
    "stripe",
    "woocommerce",
    "terraform",
)

CONTEXT_MAKE_RE = re.compile(
    r"\b(?:Make(?:\.com|\s+(?:scenarios?|workflows?|automations?|integrations?))|MAKE)\b"
)
BAD_AI_CASE_RE = re.compile(r"(?<![A-Za-z0-9_-])(?:ai|Ai|aI)(?![A-Za-z0-9_-])")

CONTRASTIVE_PATTERNS = [
    re.compile(r"\bit(?:'s| is) not\b[^.\n]{1,70},\s*it(?:'s| is)\b", re.IGNORECASE),
    re.compile(r"\bthis (?:isn't|is not)\b[^.\n]{1,70}[.,]\s*it(?:'s| is)\b", re.IGNORECASE),
    re.compile(r"\bnot just\b[^.\n]{1,60},\s*but\b", re.IGNORECASE),
]

PARTICIPIAL_TAIL_RE = re.compile(
    r",\s+(?:ensuring|driving|enabling|fostering|empowering|transforming|unlocking|streamlining|elevating|highlighting|underscoring|showcasing|maximizing|optimizing|enhancing)\b",
    re.IGNORECASE,
)

ENGAGEMENT_BAIT_PATTERNS = [
    re.compile(r"\bthoughts\?", re.IGNORECASE),
    re.compile(r"\bwhat do you think\?", re.IGNORECASE),
    re.compile(r"\bagree\?", re.IGNORECASE),
    re.compile(r"\bdrop a comment\b", re.IGNORECASE),
    re.compile(r"\bcomment below\b", re.IGNORECASE),
]

COLON_SUBTITLE_RE = re.compile(r"^[A-Z][A-Za-z0-9\s]{1,32}:$")
NUMERAL_RE = re.compile(r"\b\d+(?:\.\d+)?\b")

BANNED_STEM_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("delve*", re.compile(r"(?<![a-z0-9])delv(?:e|es|ed|ing)(?![a-z0-9])")),
    ("leverage*", re.compile(r"(?<![a-z0-9])leverag(?:e|es|ed|ing)(?![a-z0-9])")),
    ("synerg*", re.compile(r"(?<![a-z0-9])synerg(?:y|ies|istic|ize|ized|izing)(?![a-z0-9])")),
    ("transformative*", re.compile(r"(?<![a-z0-9])transformative(?:ly)?(?![a-z0-9])")),
    ("game changer*", re.compile(r"(?<![a-z0-9])game[\s-]+changers?(?![a-z0-9])")),
    ("unlock*", re.compile(r"(?<![a-z0-9])unlock(?:s|ed|ing)?(?![a-z0-9])")),
    ("elevate*", re.compile(r"(?<![a-z0-9])elevat(?:e|es|ed|ing)(?![a-z0-9])")),
    ("empower*", re.compile(r"(?<![a-z0-9])empower(?:s|ed|ing|ment)?(?![a-z0-9])")),
    ("seamless*", re.compile(r"(?<![a-z0-9])seamless(?:ly|ness)?(?![a-z0-9])")),
    ("robust*", re.compile(r"(?<![a-z0-9])robust(?:ly|ness)?(?![a-z0-9])")),
    ("cutting edge", re.compile(r"(?<![a-z0-9])cutting[\s-]+edge(?![a-z0-9])")),
    ("groundbreaking", re.compile(r"(?<![a-z0-9])groundbreaking(?![a-z0-9])")),
    ("landscape*", re.compile(r"(?<![a-z0-9])landscapes?(?![a-z0-9])")),
    ("tapestr*", re.compile(r"(?<![a-z0-9])tapestr(?:y|ies)(?![a-z0-9])")),
    ("moreover", re.compile(r"(?<![a-z0-9])moreover(?![a-z0-9])")),
    ("furthermore", re.compile(r"(?<![a-z0-9])furthermore(?![a-z0-9])")),
    ("whereas", re.compile(r"(?<![a-z0-9])whereas(?![a-z0-9])")),
    ("crucial*", re.compile(r"(?<![a-z0-9])crucial(?:ly)?(?![a-z0-9])")),
    ("it is worth noting", re.compile(r"(?<![a-z0-9])it(?:'s| is) worth noting(?![a-z0-9])")),
    ("as someone who", re.compile(r"(?<![a-z0-9])as someone who(?![a-z0-9])")),
    ("in today's world", re.compile(r"(?<![a-z0-9])in today'?s world(?![a-z0-9])")),
    ("i am excited to share", re.compile(r"(?<![a-z0-9])i(?:'m| am) excited to share(?![a-z0-9])")),
    ("let's dive in", re.compile(r"(?<![a-z0-9])let'?s dive in(?![a-z0-9])")),
]

OUT_OF_SCOPE_TERMS = [
    "upwork",
    "fiverr",
    "freelancer.com",
]


def normalize_text(text: str, collapse_whitespace: bool = False) -> str:
    """Normalize curly apostrophes/quotes and repeated horizontal spaces.

    Preserves newlines by default so paragraph/line checks stay accurate.
    """
    normalized = (
        text.replace("\u2018", "'")
        .replace("\u2019", "'")
        .replace("\u02bc", "'")
        .replace("\u2032", "'")
        .replace("\u201c", '"')
        .replace("\u201d", '"')
        .replace("\u00a0", " ")
    )
    if collapse_whitespace:
        normalized = re.sub(r"\s+", " ", normalized).strip()
    else:
        normalized = re.sub(r"[ \t]+", " ", normalized)
    return normalized


def find_urls(text: str) -> list[str]:
    """Return all deduplicated URL strings found in text."""
    seen_spans: list[tuple[int, int]] = []
    found: list[str] = []
    for pattern in URL_PATTERNS:
        for match in pattern.finditer(text):
            start, end = match.span()
            if any(s <= start and end <= e for s, e in seen_spans):
                continue
            seen_spans.append((start, end))
            raw = match.group(0).rstrip(".,;:!?)")
            found.append(raw)
    return found


def strip_urls(text: str, replacement: str = "URL") -> str:
    """Replace URL tokens with a neutral placeholder while preserving trailing punctuation."""
    def _repl(match: re.Match[str]) -> str:
        raw = match.group(0)
        core = raw.rstrip(".,;:!?)")
        trailing = raw[len(core):]
        return f"{replacement}{trailing}"

    result = text
    for pattern in URL_PATTERNS:
        result = pattern.sub(_repl, result)
    return result


def count_sentences(text: str) -> int:
    """Count sentences in prose after masking URLs so dots in domains do not split."""
    masked = strip_urls(normalize_text(text, collapse_whitespace=True), replacement="URL")
    if not masked:
        return 0
    parts = [p.strip() for p in re.split(r"[.!?]+(?:\s+|$)", masked) if p.strip()]
    return len(parts)


def url_matches_prefix(url: str, allowed_prefix: str) -> bool:
    """Return True if url strictly starts with allowed_prefix on a path boundary."""
    prefix = allowed_prefix.strip()
    if not prefix:
        return True
    if prefix.endswith("/"):
        return url.startswith(prefix)
    return url == prefix or url.startswith(f"{prefix}/")


def extract_post_body(raw_text: str) -> str:
    """Extract the LINKEDIN POST section from a full 3-part storyteller output."""
    match = POST_SECTION_RE.search(raw_text)
    if not match:
        raise ValueError(
            "Could not find 'LINKEDIN POST (COPY & PASTE DIRECTLY):' section in input."
        )
    return match.group(1).strip()


def extract_first_comment(raw_text: str) -> str:
    """Extract the FIRST COMMENT section from a full 3-part storyteller output."""
    match = FIRST_COMMENT_SECTION_RE.search(raw_text)
    if not match:
        raise ValueError(
            "Could not find 'FIRST COMMENT (COPY & PASTE):' section in input."
        )
    return match.group(1).strip()


def load_evidence_string(evidence_path: str) -> str:
    """Load an evidence JSON file and return its stringified representation."""
    path = Path(evidence_path).resolve()
    if not path.exists():
        raise FileNotFoundError(f"Evidence file does not exist: {path}")
    raw = path.read_text(encoding="utf-8")
    parsed = json.loads(raw)
    return json.dumps(parsed, ensure_ascii=False)


def _lint_shared_hygiene(
    text: str,
    *,
    section: str,
    mask_urls_for_prose: bool = False,
) -> list[dict[str, str]]:
    """Run shared plain-text, dash, capitalization, and banned-vocabulary checks."""
    violations: list[dict[str, str]] = []

    def add_violation(rule: str, detail: str) -> None:
        violations.append({"section": section, "rule": rule, "detail": detail})

    prose = strip_urls(text, replacement="URL") if mask_urls_for_prose else text
    norm_prose = normalize_text(prose)
    collapsed_lower = normalize_text(prose, collapse_whitespace=True).lower()

    # Zero Markdown leakage
    for rule_name, pattern in MARKDOWN_PATTERNS:
        for match in pattern.finditer(prose):
            add_violation(rule_name, f"Found disallowed Markdown syntax: '{match.group(0).strip()}'")

    # Zero raw HTML entities
    for match in HTML_ENTITY_RE.finditer(prose):
        add_violation("html_entity", f"Found raw HTML entity: '{match.group(0)}'")

    # Zero prose dashes (including U+2015)
    for rule_name, pattern in DASH_PATTERNS:
        if pattern.search(prose):
            add_violation(rule_name, f"Found disallowed dash pattern ({rule_name}).")

    # Signature capitalization: unified lowercase tools
    for tool in LOWERCASE_TOOLS:
        if tool == "make":
            continue
        tool_re = re.compile(rf"(?<![A-Za-z0-9_-]){re.escape(tool)}(?![A-Za-z0-9_-])", re.IGNORECASE)
        for match in tool_re.finditer(norm_prose):
            found = match.group(0)
            if found != tool:
                add_violation(
                    "tool_capitalization",
                    f"Tool name must be lowercase '{tool}', found '{found}'.",
                )

    for match in CONTEXT_MAKE_RE.finditer(norm_prose):
        add_violation(
            "tool_capitalization",
            f"Tool name 'make' must be lowercase, found '{match.group(0)}'.",
        )

    # Signature capitalization: uppercase AI
    for match in BAD_AI_CASE_RE.finditer(norm_prose):
        add_violation(
            "ai_capitalization",
            f"'AI' must always be uppercase, found '{match.group(0)}'.",
        )

    # Contrastive reframing
    for pattern in CONTRASTIVE_PATTERNS:
        for match in pattern.finditer(norm_prose):
            add_violation("contrastive_reframing", f"Found contrastive reframing: '{match.group(0)}'")

    # Superficial -ing participial tails
    for match in PARTICIPIAL_TAIL_RE.finditer(norm_prose):
        add_violation(
            "participial_tail",
            f"Found superficial participial tail: '{match.group(0)}'",
        )

    # Manufactured engagement bait
    for pattern in ENGAGEMENT_BAIT_PATTERNS:
        for match in pattern.finditer(norm_prose):
            add_violation("engagement_bait", f"Found engagement bait: '{match.group(0)}'")

    # Banned vocabulary & stems (runs on apostrophe- and whitespace-normalized text)
    for label, pattern in BANNED_STEM_PATTERNS:
        match = pattern.search(collapsed_lower)
        if match:
            add_violation(
                "banned_vocabulary",
                f"Found banned vocabulary/stem '{match.group(0)}' (rule: {label}).",
            )

    # Out-of-scope legacy freelance terms
    for term in OUT_OF_SCOPE_TERMS:
        term_re = re.compile(rf"(?<![a-z0-9]){re.escape(term)}(?![a-z0-9])")
        if term_re.search(collapsed_lower):
            add_violation("out_of_scope", f"Found out-of-scope legacy reference: '{term}'")

    return violations


def lint_post(
    text: str,
    min_chars: int = 1000,
    max_chars: int = 1600,
    evidence_str: str | None = None,
) -> dict[str, Any]:
    """Run all deterministic LinkedIn post body checks and return a structured report."""
    cleaned = text.strip()
    char_count = len(cleaned)
    violations: list[dict[str, str]] = []

    def add_violation(rule: str, detail: str) -> None:
        violations.append({"section": "post", "rule": rule, "detail": detail})

    # 1. Character count window
    if char_count < min_chars:
        add_violation("char_count_min", f"Post length is {char_count} chars (minimum {min_chars}).")
    elif char_count > max_chars:
        add_violation("char_count_max", f"Post length is {char_count} chars (maximum {max_chars}).")

    # 2. Zero raw URLs in post body
    for url in find_urls(cleaned):
        add_violation("url_in_body", f"Found URL in post body: '{url}'")

    # 3. Shared plain-text, dash, capitalization, and anti-AI checks
    violations.extend(_lint_shared_hygiene(cleaned, section="post", mask_urls_for_prose=False))

    # 4. Mobile paragraph rhythm, bullet count & colon subtitle rule
    raw_blocks = re.split(r"\n\s*\n", cleaned)
    non_empty_blocks: list[list[str]] = []
    for block in raw_blocks:
        lines = [line for line in block.splitlines() if line.strip()]
        if lines:
            non_empty_blocks.append(lines)

    for idx, lines in enumerate(non_empty_blocks, start=1):
        bullet_lines = [line for line in lines if line.lstrip().startswith("•")]
        if bullet_lines:
            if len(bullet_lines) < 3:
                add_violation(
                    "bullet_list_min",
                    f"Block {idx} uses Unicode bullets with only {len(bullet_lines)} item(s); use '•' only for 3+ items.",
                )
        else:
            if len(lines) > 3:
                add_violation(
                    "paragraph_line_limit",
                    f"Block {idx} has {len(lines)} lines (maximum 3 lines per mobile paragraph block).",
                )
            next_is_bullet_block = (
                idx < len(non_empty_blocks)
                and non_empty_blocks[idx][0].lstrip().startswith("• ")
            )
            for line_idx, line in enumerate(lines):
                stripped = line.strip()
                is_last_line = line_idx == len(lines) - 1
                if COLON_SUBTITLE_RE.match(stripped):
                    if not (is_last_line and next_is_bullet_block):
                        add_violation(
                            "colon_subtitle_heading",
                            f"Avoid colon subtitle headings: '{stripped}'",
                        )

    # 5. Optional numeric grounding against Step 1 evidence JSON
    if evidence_str is not None:
        seen_ungrounded: set[str] = set()
        for match in NUMERAL_RE.finditer(cleaned):
            num = match.group(0)
            if num in seen_ungrounded:
                continue
            if not re.search(rf"(?<![0-9.]){re.escape(num)}(?![0-9.])", evidence_str):
                seen_ungrounded.add(num)
                add_violation(
                    "ungrounded_number",
                    f"[ungrounded_number] Numeral '{num}' in post body is absent from evidence JSON.",
                )

    return {
        "section": "post",
        "passed": len(violations) == 0,
        "char_count": char_count,
        "min_chars": min_chars,
        "max_chars": max_chars,
        "violation_count": len(violations),
        "violations": violations,
    }


def lint_first_comment(
    text: str,
    expected_url: str | None = None,
    allowed_url_prefix: str | None = None,
) -> dict[str, Any]:
    """Run all deterministic First Comment checks and return a structured report."""
    cleaned = text.strip()
    violations: list[dict[str, str]] = []

    def add_violation(rule: str, detail: str) -> None:
        violations.append({"section": "first_comment", "rule": rule, "detail": detail})

    urls = find_urls(cleaned)
    sentence_count = count_sentences(cleaned)

    # 1. Sentence count (strictly 1 to 2 sentences)
    if sentence_count < 1 or sentence_count > 2:
        add_violation(
            "first_comment_sentence_count",
            f"First Comment must be 1 to 2 sentences, found {sentence_count}.",
        )

    # 2. Exactly one valid https://github.com/<owner>/<repo> or https://skills.sh/<owner>/<repo> URL
    if len(urls) == 0:
        add_violation(
            "first_comment_url_missing",
            "First Comment must include exactly one valid https://github.com/<owner>/<repo> or https://skills.sh/<owner>/<repo> URL.",
        )
    elif len(urls) > 1:
        add_violation(
            "first_comment_url_count",
            f"First Comment must include exactly 1 URL, found {len(urls)}: {urls}",
        )
    else:
        url = urls[0]
        if not VERIFIED_FIRST_COMMENT_URL_RE.match(url):
            add_violation(
                "first_comment_url_unverified",
                f"First Comment URL must match 'https://github.com/<owner>/<repo>' or 'https://skills.sh/<owner>/<repo>', found '{url}'.",
            )
        if allowed_url_prefix is not None and not url_matches_prefix(url, allowed_url_prefix):
            add_violation(
                "first_comment_url_prefix_mismatch",
                f"First Comment URL '{url}' does not match allowed prefix '{allowed_url_prefix.strip()}'.",
            )
        if expected_url is not None and url != expected_url.strip():
            add_violation(
                "first_comment_url_mismatch",
                f"First Comment URL '{url}' does not match expected URL '{expected_url.strip()}'.",
            )

    # 3. Shared plain-text hygiene (masking URLs so hyphens/slashes inside the verified URL do not false-positive)
    violations.extend(
        _lint_shared_hygiene(cleaned, section="first_comment", mask_urls_for_prose=True)
    )

    return {
        "section": "first_comment",
        "passed": len(violations) == 0,
        "char_count": len(cleaned),
        "sentence_count": sentence_count,
        "urls_found": urls,
        "violation_count": len(violations),
        "violations": violations,
    }


def lint_full_output(
    raw_text: str,
    min_chars: int = 1000,
    max_chars: int = 1600,
    expected_url: str | None = None,
    allowed_url_prefix: str | None = None,
    evidence_str: str | None = None,
) -> dict[str, Any]:
    """Extract and lint BOTH LINKEDIN POST and FIRST COMMENT from a full 3-part output."""
    post_text = extract_post_body(raw_text)
    comment_text = extract_first_comment(raw_text)
    post_report = lint_post(
        post_text,
        min_chars=min_chars,
        max_chars=max_chars,
        evidence_str=evidence_str,
    )
    comment_report = lint_first_comment(
        comment_text,
        expected_url=expected_url,
        allowed_url_prefix=allowed_url_prefix,
    )
    all_violations = post_report["violations"] + comment_report["violations"]
    return {
        "mode": "extract_post_dual",
        "passed": post_report["passed"] and comment_report["passed"],
        "post": post_report,
        "first_comment": comment_report,
        "violation_count": len(all_violations),
        "violations": all_violations,
    }


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Lint a LinkedIn post body, First Comment, or full 3-part storyteller output "
            "against 2026 anti-AI-tells and reach-safe rules."
        )
    )
    parser.add_argument(
        "--file",
        default="-",
        help="Path to the input text file, or '-' to read from stdin (default: '-').",
    )
    mode_group = parser.add_mutually_exclusive_group()
    mode_group.add_argument(
        "--extract-post",
        action="store_true",
        help=(
            "Extract and lint BOTH 'LINKEDIN POST (COPY & PASTE DIRECTLY):' and "
            "'FIRST COMMENT (COPY & PASTE):' from a full 3-part output."
        ),
    )
    mode_group.add_argument(
        "--first-comment",
        action="store_true",
        help=(
            "Lint the input as a standalone First Comment (1 to 2 sentences, exactly one "
            "valid https://github.com/<owner>/<repo> or https://skills.sh/<owner>/<repo> URL, "
            "and full plain-text hygiene)."
        ),
    )
    parser.add_argument(
        "--allowed-url-prefix",
        default=None,
        help=(
            "Require the First Comment URL to start with this owner/org prefix "
            "(e.g., https://github.com/your-handle/)."
        ),
    )
    parser.add_argument(
        "--expected-url",
        default=None,
        help="Require the First Comment URL to equal this exact URL (e.g., remote_url from Step 1).",
    )
    parser.add_argument(
        "--evidence",
        default=None,
        help="Path to Step 1 extracted JSON; verify every numeral in the post body appears in evidence.",
    )
    parser.add_argument(
        "--min-chars",
        type=int,
        default=1000,
        help="Minimum allowed character count for the post body (default: 1000).",
    )
    parser.add_argument(
        "--max-chars",
        type=int,
        default=1600,
        help="Maximum allowed character count for the post body (default: 1600).",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output lint report as JSON.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)

    try:
        if args.file == "-":
            raw_text = sys.stdin.read()
        else:
            path = Path(args.file).resolve()
            if not path.exists():
                raise FileNotFoundError(f"Input file does not exist: {path}")
            raw_text = path.read_text(encoding="utf-8")

        evidence_str = load_evidence_string(args.evidence) if args.evidence else None

        if args.extract_post:
            report = lint_full_output(
                raw_text,
                min_chars=args.min_chars,
                max_chars=args.max_chars,
                expected_url=args.expected_url,
                allowed_url_prefix=args.allowed_url_prefix,
                evidence_str=evidence_str,
            )
            if args.json:
                print(json.dumps(report, indent=2, ensure_ascii=False))
            else:
                status = "PASS" if report["passed"] else "FAIL"
                post_r = report["post"]
                fc_r = report["first_comment"]
                print(
                    f"{status}: POST {post_r['char_count']} chars "
                    f"(allowed {post_r['min_chars']}-{post_r['max_chars']}, {post_r['violation_count']} violation(s)) | "
                    f"FIRST COMMENT {fc_r['sentence_count']} sentence(s), {len(fc_r['urls_found'])} URL(s) "
                    f"({fc_r['violation_count']} violation(s))."
                )
                for item in report["violations"]:
                    print(f"  - [{item['section']}:{item['rule']}] {item['detail']}")
            return 0 if report["passed"] else 1

        if args.first_comment:
            report = lint_first_comment(
                raw_text,
                expected_url=args.expected_url,
                allowed_url_prefix=args.allowed_url_prefix,
            )
            if args.json:
                print(json.dumps(report, indent=2, ensure_ascii=False))
            else:
                status = "PASS" if report["passed"] else "FAIL"
                print(
                    f"{status}: FIRST COMMENT {report['sentence_count']} sentence(s), "
                    f"{len(report['urls_found'])} URL(s), {report['violation_count']} violation(s)."
                )
                for item in report["violations"]:
                    print(f"  - [{item['section']}:{item['rule']}] {item['detail']}")
            return 0 if report["passed"] else 1

        report = lint_post(
            raw_text,
            min_chars=args.min_chars,
            max_chars=args.max_chars,
            evidence_str=evidence_str,
        )
        if args.json:
            print(json.dumps(report, indent=2, ensure_ascii=False))
        else:
            status = "PASS" if report["passed"] else "FAIL"
            print(
                f"{status}: {report['char_count']} chars "
                f"(allowed {report['min_chars']}-{report['max_chars']}), "
                f"{report['violation_count']} violation(s)."
            )
            for item in report["violations"]:
                print(f"  - [{item['section']}:{item['rule']}] {item['detail']}")

        return 0 if report["passed"] else 1
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
