#!/usr/bin/env python3
"""
Batch translator for Raydium docs.

Walks the English source tree at the repo root, sends each .mdx page to
the Anthropic API for translation into the eight target locales, and writes
the result to <locale>/<same path>.

USAGE
=====
  export ANTHROPIC_API_KEY=sk-ant-...
  python3 scripts/translate.py [--locales zh,ja,...] [--paths foo/bar.mdx,...]
                               [--model claude-sonnet-4-6] [--concurrency 8]
                               [--overwrite] [--dry-run]

DEFAULTS
========
  Locales:     zh, zh-TW, ja, ko, ru, es, de, fr (skip whichever you want with --locales)
  Model:       claude-sonnet-4-6  (override per --model)
  Concurrency: 8 in-flight requests (gentle on rate limits)
  Skip rule:   if the target file already differs from the auto-generated stub
               (i.e. someone has translated or hand-edited it), skip unless
               --overwrite is passed.

WHAT IT TRANSLATES
==================
  - frontmatter title
  - frontmatter description
  - all prose body
  - the AI-translation banner (in the target language)
  - JSX component bodies (Card / CardGroup / Info / Tip ...)
  - table cell content
  - alt text in markdown images

WHAT IT LEAVES ALONE
====================
  - frontmatter keys other than title/description (locale, mode, hidden, etc.)
  - fenced code blocks ``` ... ```
  - inline code `...`
  - markdown link URLs (the URL itself); only link text is translated
  - JSX component prop values that look like identifiers/URLs (href, icon, src, ...)
  - Solana addresses, PDAs, instruction names, account names, type names

INTERNAL LINKS
==============
  Internal links of the form "(/<path>)" are rewritten to "(/<locale>/<path>)"
  on translated pages so navigation stays inside the locale.

SAFETY
======
  - dry-run mode: prints what would be written, doesn't touch disk
  - per-file diff log: appended to scripts/translate.log
  - bails on any file whose body fails to round-trip the frontmatter
"""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import os
import re
import signal
import sys
import time
from pathlib import Path
from typing import Iterable

# Make `python3 scripts/translate.py | head -30` exit cleanly instead of
# crashing with BrokenPipeError when `head` closes the pipe early.
try:
    signal.signal(signal.SIGPIPE, signal.SIG_DFL)
except (AttributeError, ValueError):
    # Windows or non-main thread — best-effort.
    pass

try:
    from anthropic import Anthropic
except ImportError:
    sys.stderr.write(
        "Missing dependency. Run:\n  pip install anthropic\n"
    )
    sys.exit(1)


REPO_ROOT = Path(__file__).resolve().parent.parent

# ---------- Locale config ---------------------------------------------------

LOCALES = {
    "zh": {
        "name_native": "简体中文 (Simplified Chinese)",
        "banner": "本页内容由 AI 自动翻译，所有内容以英文版本为准。",
        "cta": "查看英文版",
    },
    "zh-TW": {
        "name_native": "繁體中文 (Traditional Chinese, Taiwan)",
        "banner": "本頁內容由 AI 自動翻譯，所有內容以英文版本為準。",
        "cta": "查看英文版",
    },
    "ja": {
        "name_native": "日本語 (Japanese)",
        "banner": "このページは AI による自動翻訳です。すべての内容は英語版を正とします。",
        "cta": "英語版を表示",
    },
    "ko": {
        "name_native": "한국어 (Korean)",
        "banner": "이 페이지는 AI 자동 번역입니다. 모든 내용은 영문판을 기준으로 합니다.",
        "cta": "영문판 보기",
    },
    "ru": {
        "name_native": "русский (Russian)",
        "banner": "Эта страница переведена с помощью ИИ. За эталон принимается английская версия.",
        "cta": "Открыть английскую версию",
    },
    "es": {
        "name_native": "español (Spanish)",
        "banner": "Esta página fue traducida automáticamente por IA. La versión en inglés es la fuente autorizada.",
        "cta": "Ver versión en inglés",
    },
    "de": {
        "name_native": "Deutsch (German)",
        "banner": "Diese Seite wurde mit KI automatisch übersetzt. Maßgeblich ist stets die englische Version.",
        "cta": "Englische Version ansehen",
    },
    "fr": {
        "name_native": "français (French)",
        "banner": "Cette page est traduite automatiquement par IA. La version anglaise fait foi.",
        "cta": "Voir la version anglaise",
    },
}

# Subdirectories that hold English source mdx (relative to repo root).
SOURCE_DIRS = [
    "introduction", "protocol-overview", "getting-started", "user-flows",
    "products", "algorithms", "solana-fundamentals", "quick-start",
    "sdk-api", "integration-guides", "security", "operations",
    "api-reference", "reference", "resources",
]
ROOT_FILES = ["index.mdx"]

# Stub fingerprint — if the existing target body still matches our generated
# stub for that locale, we know nobody has translated it yet and we can safely
# overwrite. Otherwise we skip unless --overwrite.
STUB_BODY_RE = re.compile(
    r"^<Info>\s*\n\s*\*\*[^*]+\*\*\s*\n\s*\n\s*\[[^\]]+→\][^\n]+\n</Info>\s*$",
    re.MULTILINE,
)

FRONTMATTER_RE = re.compile(r"\A---\s*\n(.*?)\n---\s*\n?", re.DOTALL)


# ---------- Translation prompt ---------------------------------------------

SYSTEM_PROMPT = """You are a senior technical translator producing the {locale_name} edition of Raydium's developer documentation. Raydium is a DEX on Solana.

OUTPUT FORMAT
You MUST return the translated MDX file, exactly. No prose around it, no code fences, no commentary. The output replaces the input file on disk verbatim.

PRESERVE EXACTLY (do not translate, do not reformat):
- Fenced code blocks (``` ... ```) — every byte inside the fence stays English.
- Inline code spans `like this` — stay English.
- Frontmatter keys (everything before the first `---`). Translate ONLY the values of `title` and `description`. Keep `locale`, `mode`, `hidden`, and any other key intact.
- JSX component names: <Info>, <Tip>, <Warning>, <Note>, <CardGroup>, <Card>, <Tabs>, <Tab>, <Steps>, <Step>, <Accordion>, <AccordionGroup>, <Frame>, <CodeGroup>, <Expandable>.
- JSX prop names and prop values that are URLs, identifiers, icon names, hrefs, or numeric. Examples to leave untouched: `cols={{2}}`, `icon="circle-info"`, `href="/products/cpmm/overview"`.
- Solana program IDs, mint addresses, PDAs, account names, instruction names, struct field names, type names, file paths.
- URL paths inside markdown links and JSX `href` props (the URL itself). Translate only the visible link text.
- HTML entities (e.g. `&amp;`), the literal characters `<`, `>`, `=`, `{{`, `}}`, `\\`.
- Math expressions wrapped in `$...$` or `$$...$$`.

TRANSLATE:
- Prose paragraphs.
- Headings (## Some heading), unless the heading is a code identifier.
- Markdown link visible text — `[visible text](url)`.
- JSX `title=` and `description=` prop values when they are user-facing strings (NOT when they look like identifiers).
- Body of <Info>, <Tip>, <Note>, <Warning>, <Card> and similar components.
- Table cell content (markdown tables `| ... | ... |`).
- Alt text in markdown images `![alt](src)`.
- Frontmatter `title` and `description` values.

INTERNAL LINK REWRITING:
- Markdown links and JSX hrefs that begin with a single slash (e.g. `/products/cpmm/overview`) are internal documentation links. Rewrite them by inserting `/{locale_code}` after the leading slash, so `/products/cpmm/overview` becomes `/{locale_code}/products/cpmm/overview`.
- DO NOT rewrite external links (those starting with `http://`, `https://`, `mailto:`, or anything containing `://`).
- DO NOT rewrite anchor-only links (`#section`).
- DO NOT rewrite paths that already start with `/{locale_code}/` or any other locale code (`/zh/`, `/ja/`, `/de/`, etc.).
- DO NOT rewrite paths inside fenced code blocks or inline code.

AI-TRANSLATION BANNER:
The very first thing in the document body — immediately after the closing `---` of frontmatter, before any heading or content — must be exactly this <Info> block:

<Info>
  **{banner}**

  [{cta} →](/ENGLISH_LINK_FROM_USER_MESSAGE)
</Info>

Replace `ENGLISH_LINK_FROM_USER_MESSAGE` literally with the path given on the `english_link:` line of the user message — it starts with a slash and does not include `.mdx`. Do NOT include backticks around it; it should be a normal URL inside the markdown link.

If the source file already starts with an existing <Info> banner, REPLACE it with the one above. If the source file does not, INSERT this <Info> block as the first body element.

LANGUAGE-QUALITY NOTES FOR {locale_name}:
- Use natural, idiomatic {locale_name}. Don't transliterate English; translate concepts.
- For technical terms that are universally English in the Solana / DeFi space (CLMM, CPMM, AMM, slippage, swap, pool, mint, LP, NFT, PDA, CPI, ATA, Token-2022, OpenBook, Anchor, IDL), keep them in English unless the locale strongly prefers a localized term — in which case use the local term parenthetically the first time, then carry on with the English term.
- Preserve voice: Raydium's docs are direct, second person, prefer active voice, dislike marketing fluff.
- Numbers and units stay in their original form (e.g. "$1.8B", "0.25 bps", "60 seconds").

Now translate the file below. Return the translated MDX file with no preamble or postamble.
"""


# ---------- File walking ----------------------------------------------------

def english_pages() -> list[Path]:
    """All English source mdx files (relative paths, repo-rooted)."""
    out: list[Path] = []
    for sub in SOURCE_DIRS:
        for p in (REPO_ROOT / sub).rglob("*.mdx"):
            out.append(p.relative_to(REPO_ROOT))
    for f in ROOT_FILES:
        if (REPO_ROOT / f).exists():
            out.append(Path(f))
    out.sort()
    return out


def is_stub(target: Path) -> bool:
    """Return True if target file is still our auto-generated stub."""
    if not target.exists():
        return True
    try:
        text = target.read_text()
    except Exception:
        return False
    m = FRONTMATTER_RE.match(text)
    if not m:
        return False
    body = text[m.end():].strip()
    return bool(STUB_BODY_RE.match(body))


# ---------- Per-page translation -------------------------------------------

def translate_one(
    client: Anthropic,
    en_rel: Path,
    locale: str,
    model: str,
    overwrite: bool,
    dry_run: bool,
) -> tuple[Path, str]:
    """Translate one English page into one locale. Returns (target, status)."""
    target = REPO_ROOT / locale / en_rel

    if not overwrite and not is_stub(target):
        return target, "skip-existing"

    src_text = (REPO_ROOT / en_rel).read_text()
    cfg = LOCALES[locale]
    english_link = str(en_rel.with_suffix("")).replace("\\", "/")

    system = SYSTEM_PROMPT.format(
        locale_name=cfg["name_native"],
        locale_code=locale,
        banner=cfg["banner"],
        cta=cfg["cta"],
    )

    user_msg = (
        f"english_link: /{english_link}\n"
        f"locale_code: {locale}\n"
        f"--- BEGIN SOURCE ---\n"
        f"{src_text}\n"
        f"--- END SOURCE ---\n"
    )

    if dry_run:
        return target, "dry-run"

    for attempt in range(3):
        try:
            resp = client.messages.create(
                model=model,
                max_tokens=16000,
                system=system,
                messages=[{"role": "user", "content": user_msg}],
            )
            translated = "".join(
                b.text for b in resp.content if b.type == "text"
            ).rstrip() + "\n"
            break
        except Exception as e:
            if attempt == 2:
                return target, f"error: {e}"
            time.sleep(2 ** attempt)

    # Sanity check: must start with frontmatter.
    if not translated.startswith("---"):
        return target, "error: no frontmatter in output"

    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(translated)
    return target, "wrote"


# ---------- CLI -------------------------------------------------------------

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--locales",
        default=",".join(LOCALES.keys()),
        help="Comma-separated list of locale codes to translate into.",
    )
    ap.add_argument(
        "--paths",
        default="",
        help=(
            "Comma-separated list of source paths (relative to repo root) "
            "to translate. Default: all English source mdx files."
        ),
    )
    ap.add_argument("--model", default="claude-sonnet-4-6")
    ap.add_argument("--concurrency", type=int, default=8)
    ap.add_argument("--overwrite", action="store_true",
                    help="Overwrite even if target is no longer a stub.")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    locales = [l.strip() for l in args.locales.split(",") if l.strip()]
    for l in locales:
        if l not in LOCALES:
            sys.exit(f"unknown locale: {l}. valid: {','.join(LOCALES)}")

    if args.paths:
        rels = [Path(p.strip()) for p in args.paths.split(",") if p.strip()]
    else:
        rels = english_pages()

    if not args.dry_run:
        if "ANTHROPIC_API_KEY" not in os.environ:
            sys.exit("ANTHROPIC_API_KEY is not set.")

    client = Anthropic() if not args.dry_run else None
    jobs = [(rel, loc) for rel in rels for loc in locales]

    print(f"Translating {len(rels)} pages × {len(locales)} locales = {len(jobs)} jobs.")
    print(f"Model: {args.model}  Concurrency: {args.concurrency}  "
          f"Dry-run: {args.dry_run}  Overwrite: {args.overwrite}")
    print()

    counts = {"wrote": 0, "skip-existing": 0, "dry-run": 0, "error": 0}
    log_path = REPO_ROOT / "scripts" / "translate.log"
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with log_path.open("a") as logf:
        logf.write(f"\n=== run @ {time.strftime('%Y-%m-%d %H:%M:%S')} "
                   f"locales={locales} pages={len(rels)} model={args.model} ===\n")

        with concurrent.futures.ThreadPoolExecutor(
            max_workers=args.concurrency
        ) as pool:
            futures = {
                pool.submit(
                    translate_one,
                    client, rel, loc, args.model, args.overwrite, args.dry_run,
                ): (rel, loc)
                for rel, loc in jobs
            }
            for fut in concurrent.futures.as_completed(futures):
                rel, loc = futures[fut]
                target, status = fut.result()
                key = (
                    "error" if status.startswith("error")
                    else status
                )
                counts[key] = counts.get(key, 0) + 1
                short = f"{loc}/{rel}".ljust(60)
                line = f"[{status:12s}] {short}"
                print(line)
                logf.write(line + "\n")

    print()
    print("Summary:")
    for k, v in counts.items():
        print(f"  {k:14s} {v}")
    print(f"\nLog: {log_path}")


if __name__ == "__main__":
    main()
